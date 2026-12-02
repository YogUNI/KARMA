import json
import logging
import re
from pathlib import Path
from typing import Optional

# E-01: pastikan root repo ada di sys.path SEBELUM impor `ml.*` (IndoBERT/baseline).
from app._bootstrap import ensure_repo_root_on_path  # noqa: F401  (efek samping: sys.path)

from pydantic import ValidationError

from app.core.config import settings
from app.schemas.analysis import (
    AnalysisResult,
    CategoryEnum,
    EmotionEnum,
    EntitiesSchema,
    IssueItem,
    PriorityEnum,
    BiroEnum,
)
from app.services.llm_provider import LLMProvider, get_llm_provider
from app.services.ksj_guard import detect_ksj
from app.services.security_guard import (
    detect_prompt_injection,
    escape_complaint_delimiters,
    sanitize_llm_output_against_leak,
)

logger = logging.getLogger(__name__)

# Direktori dasar prompt
PROMPT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "prompts"

# Taksonomi resmi untuk disuntikkan ke prompt
TAXONOMY_DESCRIPTIONS = """- AKD: Akademik dan Penilaian (Nilai, KRS, jadwal ujian, kurikulum, transkrip)
- DSN: Dosen dan Pembelajaran (Kehadiran dosen, cara mengajar, materi, tugas, perlakuan)
- FAS: Fasilitas dan Sarana (Ruang kelas, AC, wifi, lab, toilet, parkir, perpustakaan)
- KEU: Keuangan dan Pembayaran (UKT/SPP, tagihan salah, beasiswa, denda, refund)
- ADM: Administrasi dan Layanan (Surat, legalisir, loket, portal/SIAKAD, lambat)
- KMH: Kemahasiswaan (Organisasi, izin acara, dana kegiatan, ruang ormawa)
- KSJ: Keamanan dan Kesejahteraan (SENSITIF: pelecehan, perundungan, kekerasan, diskriminasi, keselamatan, mental berat)
- LNN: Lainnya (Saran umum tidak masuk kategori lain)"""

PRIORITY_RUBRIC = """- Tinggi: Berdampak hak/kelulusan (nilai hilang, tidak bisa ujian/KRS), keselamatan/KSJ, tenggat dekat (<= 7 hari), dialami banyak orang, atau rugi finansial jelas.
- Sedang: Mengganggu belajar/layanan tapi ada jalan keluar sementara; keterlambatan berulang tanpa tenggat dekat.
- Rendah: Saran, ketidaknyamanan ringan, pertanyaan umum tidak mendesak."""


def normalize_whitespace(text: str) -> str:
    """Normalisasi spasi untuk pencocokan toleran evidence span."""
    return re.sub(r"\s+", " ", text).strip().lower()


def verify_evidence_span(evidence: str, text_masked: str) -> bool:
    """
    Verifikasi kutipan (evidence span):
    Memastikan kutipan PERSIS adalah substring dari teks keluhan tersamar.
    Toleran terhadap variasi spasi dan huruf besar/kecil.
    """
    if not evidence or not text_masked:
        return False
    norm_evidence = normalize_whitespace(evidence)
    norm_text = normalize_whitespace(text_masked)
    return norm_evidence in norm_text


def load_prompt_template(version: str = "v1") -> str:
    prompt_file = PROMPT_DIR / f"analyze_{version}.txt"
    if not prompt_file.exists():
        logger.warning(f"File prompt {prompt_file} tidak ditemukan. Menggunakan fallback template.")
        return """Analisis keluhan mahasiswa ini:
<keluhan>
{{TEKS_KELUHAN}}
</keluhan>"""
    return prompt_file.read_text(encoding="utf-8")


def load_fewshot_examples(version: str = "v1") -> str:
    fewshot_file = PROMPT_DIR / f"fewshot_{version}.json"
    if not fewshot_file.exists():
        return ""
    try:
        data = json.loads(fewshot_file.read_text(encoding="utf-8"))
        examples = data.get("examples", [])
        if not examples:
            return ""

        formatted = ["CONTOH FEW-SHOT:"]
        for idx, ex in enumerate(examples, 1):
            formatted.append(f"Contoh {idx}:")
            formatted.append(f"<keluhan>\n{ex.get('input', '')}\n</keluhan>")
            formatted.append(f"Keluaran:\n{json.dumps(ex.get('output', {}), ensure_ascii=False)}\n")
        return "\n".join(formatted)
    except Exception as e:
        logger.warning(f"Gagal memuat fewshot: {e}")
        return ""


def load_umb_knowledge() -> tuple[str, str]:
    """Memuat katalog biro resmi dan entitas kampus UMB dari folder prompts/knowledge."""
    biro_file = PROMPT_DIR / "knowledge" / "umb_biro_knowledge.json"
    entities_file = PROMPT_DIR / "knowledge" / "campus_entities.json"

    biro_text = ""
    if biro_file.exists():
        try:
            data = json.loads(biro_file.read_text(encoding="utf-8"))
            bureaus = data.get("bureaus", {})
            lines = []
            for code, b in bureaus.items():
                resps = ", ".join(b.get("responsibilities", [])[:4])
                lines.append(
                    f"- {code} ({b.get('official_name')}): {b.get('domain')}. Lingkup: {resps}"
                )
            biro_text = "\n".join(lines)
        except Exception as e:
            logger.warning(f"Gagal memuat profil biro UMB: {e}")

    entities_text = ""
    if entities_file.exists():
        try:
            ent = json.loads(entities_file.read_text(encoding="utf-8"))
            locs = ", ".join(ent.get("key_locations_and_labs", [])[:6])
            sys = ", ".join(ent.get("digital_systems", [])[:5])
            entities_text = f"- Lokasi & Lab Utama: {locs}\n- Sistem Digital Resmi: {sys}"
        except Exception as e:
            logger.warning(f"Gagal memuat entitas kampus UMB: {e}")

    return biro_text, entities_text


def build_analysis_prompt(
    text_masked: str,
    prompt_version: str = "v1",
    fewshot: bool = True,
) -> str:
    template = load_prompt_template(prompt_version)
    fewshot_text = load_fewshot_examples(prompt_version) if fewshot else ""
    biro_knowledge, campus_entities = load_umb_knowledge()

    # Bersihkan tag-tag pembungkus XML/Markdown untuk mencegah delimiter hijacking
    safe_text_masked = escape_complaint_delimiters(text_masked)

    # Ganti variabel template
    prompt = template.replace("{{KATALOG_BIRO_UMB}}", biro_knowledge)
    prompt = prompt.replace("{{ENTITAS_KAMPUS}}", campus_entities)
    prompt = prompt.replace("{{KATEGORI}}", TAXONOMY_DESCRIPTIONS)
    prompt = prompt.replace("{{RUBRIK_PRIORITAS}}", PRIORITY_RUBRIC)
    prompt = prompt.replace("{{CONTOH_FEWSHOT}}", fewshot_text)
    prompt = prompt.replace("{{TEKS_KELUHAN}}", safe_text_masked)
    return prompt


def clean_json_markdown(raw_content: str) -> str:
    """Membersihkan format markdown ```json ... ``` dari respons LLM bila ada."""
    cleaned = raw_content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


_baseline_predictor_instance = None
_baseline_load_attempted = False
_indobert_predictor_instance = None
_indobert_load_attempted = False


def get_baseline_predictor():
    """Mengembalikan singleton instance BaselinePredictor ter-cache (docs/08)."""
    global _baseline_predictor_instance, _baseline_load_attempted
    if _baseline_predictor_instance is not None:
        return _baseline_predictor_instance
    if _baseline_load_attempted:
        return None
    try:
        from ml.baseline.predict_baseline import BaselinePredictor

        _baseline_predictor_instance = BaselinePredictor()
        return _baseline_predictor_instance
    except Exception as exc:
        logger.warning(f"Baseline predictor load skipped/unavailable: {exc}")
        _baseline_load_attempted = True
        return None


def set_baseline_predictor(predictor, disable_auto_load: bool = True):
    """Menyetel singleton instance BaselinePredictor (memudahkan mocking dalam testing)."""
    global _baseline_predictor_instance, _baseline_load_attempted
    _baseline_predictor_instance = predictor
    _baseline_load_attempted = disable_auto_load and (predictor is None)


def get_indobert_predictor():
    """Mengembalikan singleton instance IndoBertPredictor ter-cache (docs/08, docs/23)."""
    global _indobert_predictor_instance, _indobert_load_attempted
    if _indobert_predictor_instance is not None:
        return _indobert_predictor_instance
    if _indobert_load_attempted:
        return None
    try:
        from ml.indobert.predict import get_indobert_predictor as _get_indobert

        _indobert_predictor_instance = _get_indobert()
        return _indobert_predictor_instance
    except Exception as exc:
        logger.warning(f"IndoBERT predictor load skipped/unavailable: {exc}")
        _indobert_load_attempted = True
        return None


def set_indobert_predictor(predictor, disable_auto_load: bool = True):
    """Menyetel singleton instance IndoBertPredictor (memudahkan mocking dalam testing)."""
    global _indobert_predictor_instance, _indobert_load_attempted
    _indobert_predictor_instance = predictor
    _indobert_load_attempted = disable_auto_load and (predictor is None)


def get_local_model_status() -> dict:
    """Status pemuatan model lokal TANPA memicu pemuatan (dipakai /api/health, E-01).

    `ml_package_importable` mendeteksi regresi sys.path — kondisi yang sebelumnya
    membuat IndoBERT & baseline diam-diam tidak pernah termuat di produksi karena
    backend dijalankan dari direktori `backend/`.
    """
    import importlib.util

    return {
        "ml_package_importable": importlib.util.find_spec("ml") is not None,
        "indobert_loaded": _indobert_predictor_instance is not None,
        "baseline_loaded": _baseline_predictor_instance is not None,
        "indobert_load_attempted": _indobert_load_attempted,
        "baseline_load_attempted": _baseline_load_attempted,
    }


def predict_local_models(text: str) -> dict:
    """
    Menjalankan inferensi gabungan model lokal:
    1. IndoBERT Base Fine-Tuned (124M params, GPU/CPU)
    2. Baseline TF-IDF + LinearSVC (44K corpus)
    Mengembalikan metadata prediksi terstruktur untuk auditabilitas dan routing konsensus.
    """
    output = {
        "indobert": None,
        "baseline": None,
        "best_local_biro": None,
        "best_local_conf": 0.0,
        "consensus": False,
        "source_method": None,
    }

    # 1. IndoBERT Base Fine-Tuned
    bert_pred = get_indobert_predictor()
    if bert_pred:
        try:
            res_bert = bert_pred.predict(text)
            b_biro = str(res_bert.get("target_biro", "")).upper()
            if b_biro == "BIMA":
                b_biro = "DITMAWA"
            b_conf = float(res_bert.get("confidence_score", 0.0))
            output["indobert"] = {
                "target_biro": b_biro,
                "confidence": b_conf,
                "top_biros": res_bert.get("top_biros", []),
                "latency_ms": res_bert.get("latency_ms", 0.0),
                "device_used": res_bert.get("device_used", "cpu"),
            }
            output["best_local_biro"] = b_biro
            output["best_local_conf"] = b_conf
            output["source_method"] = "Model Deep Learning IndoBERT Terlatih (124M params 44K)"
        except Exception as exc:
            logger.debug(f"IndoBERT inference notice: {exc}")

    # 2. Baseline Model (TF-IDF + Linear SVM)
    base_pred = get_baseline_predictor()
    if base_pred:
        try:
            res_base = base_pred.predict(text)
            m_biro = str(res_base.get("target_biro", "")).upper()
            if m_biro == "BIMA":
                m_biro = "DITMAWA"
            m_conf = float(res_base.get("confidence_score", 0.0))
            output["baseline"] = {
                "target_biro": m_biro,
                "confidence": m_conf,
            }
            if output["indobert"] and output["indobert"]["target_biro"] == m_biro:
                output["consensus"] = True
                output["best_local_biro"] = m_biro
                output["best_local_conf"] = max(output["best_local_conf"], m_conf)
                output["source_method"] = "Konsensus Ensemble IndoBERT + Baseline SVM (44K)"
            elif not output["indobert"]:
                output["best_local_biro"] = m_biro
                output["best_local_conf"] = m_conf
                output["source_method"] = "Model Baseline ML Terlatih (TF-IDF + Linear SVM 44K)"
        except Exception as exc:
            logger.debug(f"Baseline inference notice: {exc}")

    return output


_GREETING_RE = re.compile(
    r"^(?:halo|hai|hi|selamat\s+(?:pagi|siang|sore|malam)|permisi|min|admin|kak|bang|"
    r"assalamu(?:'|)?alaikum(?:\s+wr\.?\s*wb\.?)?|salam\s+sejahtera)[,\s!.]*",
    re.IGNORECASE,
)
_POLITE_PREFIX_RE = re.compile(
    r"^(?:saya|aku|gw|gue)?\s*(?:ingin|mau|mohon|minta)\s+"
    r"(?:menanyakan|bertanya|nanya|tanya|melaporkan|mengadukan|meminta|info|konfirmasi)\s+",
    re.IGNORECASE,
)
_REQUEST_PREFIX_RE = re.compile(
    r"^(?:mohon|tolong|minta)\s+(?:info|informasi|penjelasan|klarifikasi|bantuan|arahan)\s+",
    re.IGNORECASE,
)
_PREDICATE_RE = re.compile(
    # pola umum: negasi + verba ("tidak bertambah", "belum lunas", "ga bisa")
    r"\b(?:tidak|belum|bukan|ga|gak|tak)\s+[a-z]+"
    # pertanyaan (keluhan jenis "kapan dibuka", "kenapa belum keluar")
    r"|\b(?:kapan|bagaimana|kenapa|mengapa|berapa)\b"
    # predikat eksplisit yang sering muncul di keluhan kampus
    r"|\b(mati|gagal|rusak|bocor|lambat|lemot|ditolak|telat|hilang|dipotong|salah|"
    r"bentrok|penuh|error|jarang|menumpuk|numpuk|kacau|dikembalikan|terjebak|macet|"
    r"panas|gerah|bau|kotor|dipungut|dibatalkan|hangus|tertahan|diblokir|menolak|"
    r"perbaikan|permohonan|pengajuan|keluhan|komplain|laporan|klarifikasi|perbedaan|"
    r"penilaian|tagihan|keterlambatan|antrean)\b",
    re.IGNORECASE,
)


def _extract_core_subject(text: str) -> str:
    """Ambil satu klausa inti (subjek-predikat) dari keluhan, bukan potongan mentah.

    Langkah: buang salam & basa-basi, pilih klausa pertama yang memuat predikat
    dan panjangnya memadai, lalu rapikan. Dipakai saat LLM tidak tersedia, jadi
    hasilnya harus tetap terbaca petugas biro.
    """
    raw = (text or "").strip()
    if not raw:
        return ""
    first = re.split(r"[.!?\n]", raw)[0].strip()
    clean = _GREETING_RE.sub("", first).strip()
    clean = _POLITE_PREFIX_RE.sub("", clean).strip()
    clean = _REQUEST_PREFIX_RE.sub("", clean).strip()
    clean = clean.rstrip(" ,.;-")

    clauses = [c.strip(" ,.;-") for c in re.split(r",|;|\s+dan\s+|\s+tapi\s+|\s+padahal\s+", clean)]
    clause = next((c for c in clauses if len(c) >= 20 and _PREDICATE_RE.search(c)), None)
    if clause is None:
        clause = next((c for c in clauses if len(c) >= 20), None)
    if clause is None:
        clause = clean
    if len(clause) < 20:
        clause = raw[:160].strip()
    return clause[:200]


def _extract_evidence_span(text: str, terms: list[str]) -> str:
    """Klausa asli yang memicu rute (bukan 80 karakter pertama).

    Dijamin substring dari `text` sehingga verifikasi `evidence_span` lolos.
    """
    raw = text or ""
    for term in sorted({t for t in terms if t and len(t) > 2}, key=len, reverse=True):
        m = re.search(re.escape(term), raw, re.IGNORECASE)
        if not m:
            continue
        start, end = m.span()
        left = max(raw.rfind(ch, 0, start) for ch in ",.;\n")
        start = left + 1 if left != -1 else 0
        stops = [p for p in (raw.find(",", end), raw.find(".", end), raw.find("\n", end)) if p != -1]
        stop = min(stops) if stops else len(raw)
        span = raw[start:stop].strip(" ,.;-")
        if len(span) < 15:
            span = raw[start : start + 120].strip()
        return span[:200]
    return (raw[:120] if len(raw) >= 120 else raw).strip()


def _detect_emotion(t: str) -> tuple[EmotionEnum, bool]:
    """Emosi 6 kelas + deteksi sarkasme dari penanda bahasa (bukan hardcode False)."""
    sarcasm_markers = (
        "mantap banget",
        "hebat banget",
        "keren banget",
        "boleh juga",
        "katanya",
        "kayaknya cuma formalitas",
        "cuma formalitas",
        "terima kasih banyak ya",
        "sungguh membantu",
        "luar biasa sekali",
    )
    sarcasm = any(m in t for m in sarcasm_markers)

    rules = (
        (EmotionEnum.MARAH, ("parah", "tidak profesional", "seenaknya", "bikin kesal", "gimana sih", "tega", "emosi", "males banget")),
        (EmotionEnum.CEMAS, ("takut", "cemas", "khawatir", "terancam", "gimana kalau", "panik")),
        (EmotionEnum.FRUSTRASI, ("berulang", "lagi-lagi", "lagi lagi", "tidak pernah", "ga pernah", "capek", "bolak balik", "berbulan", "berminggu", "udah 3", "sudah 3", "tidak ada kabar", "ga ada kabar")),
        (EmotionEnum.KECEWA, ("kecewa", "padahal", "tapi nyatanya", "mengecewakan", "sayangnya", "tidak sesuai")),
        (EmotionEnum.BERHARAP, ("mohon", "semoga", "tolong", "diharapkan", "minta bantuan", "sangat berharap")),
    )
    for emotion, words in rules:
        if any(w in t for w in words):
            return emotion, sarcasm
    return EmotionEnum.NETRAL, sarcasm


def _rubric_priority(t: str, cat_enum: CategoryEnum, sensitive: bool) -> tuple[PriorityEnum, str]:
    """Prioritas berbasis rubrik kategori + leksikon urgensi (bukan biner)."""
    if sensitive or cat_enum == CategoryEnum.KSJ:
        return (
            PriorityEnum.TINGGI,
            "Rubrik: kasus sensitif/KSJ wajib ditangani Satgas PPKS dengan prioritas tertinggi.",
        )

    tinggi = (
        "segera", "hari ini", "besok", "deadline", "darurat", "mati total", "hangus",
        "hilang", "diancam", "terjebak", "macet", "bocor", "kebakaran", "dipotong",
        "tidak bisa ujian", "tidak bisa login", "wisuda", "drop out", "denda",
    )
    sedang = (
        "belum", "gagal", "error", "lemot", "lambat", "rusak", "ditolak", "telat",
        "bentrok", "penuh", "tidak bisa",
    )
    rendah = (
        "menanyakan", "ingin tahu", "apakah", "prosedur", "syarat", "kapan", "mau tanya",
        "mau nanya", "info", "informasi", "jadwal",
    )

    hits_tinggi = [w for w in tinggi if w in t]
    if hits_tinggi:
        return PriorityEnum.TINGGI, f"Rubrik urgensi tinggi: {', '.join(hits_tinggi[:3])}."

    hits_sedang = [w for w in sedang if w in t]
    if hits_sedang:
        return PriorityEnum.SEDANG, f"Rubrik gangguan layanan: {', '.join(hits_sedang[:3])}."

    if any(w in t for w in rendah):
        return (
            PriorityEnum.RENDAH,
            "Rubrik informasi: pertanyaan prosedur/informasi tanpa indikasi gangguan mendesak.",
        )

    return PriorityEnum.SEDANG, "Rubrik default: tidak ada pemicu urgensi maupun indikasi informasi."


def _fallback_review_reasons(error_reason, text_masked: str, sensitive: bool) -> list[str]:
    """Alasan eksplisit tiket masuk tinjauan manusia pada jalur heuristik (E-08)."""
    reasons = ["mesin_heuristik_dipakai"]
    if error_reason:
        reasons.append("llm_tidak_tersedia_atau_keluaran_tidak_valid")
    if sensitive:
        reasons.append("kasus_sensitif_ksj")
    if len((text_masked or "").strip()) < 25:
        reasons.append("teks_terlalu_pendek")
    return reasons


def heuristic_triage_fallback(
    text_masked: str,
    error_reason: Optional[str] = None,
    text_normalized: Optional[str] = None,
) -> AnalysisResult:
    """
    Mesin Triase Heuristik & Knowledge Grounding Kampus UMB.
    Dijalankan ketika penyedia LLM eksternal (Gemini) terkena limit kuota harian (HTTP 429),
    koneksi terputus, atau keluaran JSON rusak.
    Mengklasifikasikan keluhan ke salah satu dari 11 biro resmi UMB dengan valid=True dan
    needs_human_review=True agar tiket tersimpan di PostgreSQL dan terdisposisi ke biro.
    """
    # 1. Deteksi Prioritas Kasus Sensitif / PPKS (Paling Kritis)
    #    Sumber tunggal: app/services/ksj_guard.py (E-04) — jangan menduplikasi leksikon.
    ksj = detect_ksj(text_masked)
    if not ksj.hit and text_normalized:
        ksj = detect_ksj(text_normalized)

    if ksj.hit:
        return AnalysisResult(
            issues=[
                IssueItem(
                    category=CategoryEnum.KSJ,
                    target_biro=BiroEnum.PPKS,
                    core_subject="Dugaan pelanggaran integritas, etika, atau kekerasan di lingkungan kampus",
                    detail=text_masked[:300],
                    entities=EntitiesSchema(unit="Satgas PPKS UMB"),
                    evidence_span=text_masked[:80] if len(text_masked) >= 80 else text_masked,
                    evidence_ok=True,
                )
            ],
            target_biro=BiroEnum.PPKS,
            core_subject="Dugaan pelanggaran integritas, etika, atau kekerasan di lingkungan kampus",
            emotion=EmotionEnum.CEMAS,
            sarcasm=False,
            priority=PriorityEnum.TINGGI,
            priority_reason="Kasus sensitif memerlukan penanganan kerahasiaan penuh oleh Satgas PPKS UMB.",
            sensitive=True,
            summary="Laporan diklasifikasikan ke Satgas PPKS melalui mesin penilai heuristik internal.",
            missing_info=[],
            confidence=0.88,
            needs_human_review=True,
            valid=True,
            error=error_reason,
            raw_response="HEURISTIC_GROUNDED_PPKS",
            review_reasons=_fallback_review_reasons(error_reason, text_masked, True),
        )

    t = (text_normalized or text_masked).lower()

    # 2. Skor Kata Kunci untuk Seluruh Biro Kampus UMB (11 Unit Lengkap)
    biro_scores = {
        "BAP": 0,  # AKD
        "BSP": 0,  # FAS
        "ULT": 0,  # ADM (Loket Gd. D)
        "BTI": 0,  # ADM (TI)
        "BAK": 0,  # KEU
        "BPM": 0,  # DSN
        "DITMAWA": 0,  # KMH
        "BIMA": 0,  # KMH (alias)
        "PPKS": 0,  # KSJ
        "HUMAS": 0,  # LNN
        "PERPUS": 0,  # ADM (Perpustakaan)
        "BKP": 0,  # LNN
        "LNN": 0,  # di luar 11 biro: aspirasi umum / tidak jelas unitnya
    }

    lexicon = {
        "BAP": [
            "krs",
            "kartu rencana studi",
            "war krs",
            "isi krs",
            "revisi krs",
            "kuota",
            "kelas penuh",
            "paralel",
            "tambah kuota",
            "buka kelas",
            "matkul",
            "mata kuliah",
            "jadwal",
            "bentrok",
            "tabrakan jadwal",
            "khs",
            "transkrip",
            "ipk",
            "ips",
            "sks",
            "konversi",
            "yudisium",
            "wisuda",
            "cuti",
        ],
        "BSP": [
            "ac",
            "pendingin",
            "panas",
            "gerah",
            "pengap",
            "dingin",
            "bocor",
            "lift",
            "elevator",
            "mic",
            "sound",
            "speaker",
            "kursi",
            "meja",
            "bangku",
            "papan tulis",
            "spidol",
            "lampu",
            "listrik",
            "colokan",
            "genset",
            "toilet",
            "wc",
            "kamar mandi",
            "wastafel",
            "kran",
            "air mati",
            "bau",
            "kotor",
            "sampah",
            "kebersihan",
            "cleaning",
            "banjir",
            "gedung t",
            "gedung d",
            "gedung b",
            "gedung c",
            "fasilitas",
            "parkir",
            "parkiran",
            "tangga",
            "lantai",
            "sarpras",
        ],
        "ULT": [
            "ult",
            "unit layanan terpadu",
            "loket gedung d",
            "gedung d lantai dasar",
            "surat aktif",
            "surat aktif kuliah",
            "surat pengantar magang",
            "surat riset",
            "legalisir",
            "legalisir ijazah",
            "legalisir transkrip",
            "cap basah",
            "pinjam ruang ujian",
            "layanan tatap muka",
            "loket ult",
        ],
        "BTI": [
            "sia",
            "portal sia",
            "siakad",
            "server",
            "server down",
            "error 500",
            "error 502",
            "error 504",
            "crash",
            "sso",
            "single sign on",
            "login gagal",
            "akun terkunci",
            "password",
            "reset password",
            "lupa password",
            "wifi",
            "wi-fi",
            "internet",
            "@umb-hotspot",
            "umb-hotspot",
            "eduroam",
            "koneksi lemot",
            "email student",
            "email kampus",
            "elearning",
            "e-learning",
            "moodle",
            "postiga",
            "proyektor",
            "infocus",
            "thin client",
            "pc lab",
        ],
        "BAK": [
            "ukt",
            "spp",
            "biaya",
            "biaya kuliah",
            "uang kuliah",
            "uang semester",
            "tagihan",
            "bayar",
            "pembayaran",
            "virtual account",
            "va",
            "va bank",
            "bca",
            "mandiri",
            "bni",
            "bri",
            "belum lunas",
            "sudah bayar",
            "belum sinkron",
            "status pending",
            "bukti transfer",
            "dispensasi",
            "cicilan",
            "mencicil",
            "keringanan",
            "denda",
            "refund",
        ],
        "BPM": [
            "dosen",
            "pengajar",
            "dosen killer",
            "dosen pengampu",
            "dosen pembimbing",
            "subjektif",
            "tidak transparan",
            "tidak adil",
            "nilai e",
            "nilai d",
            "nilai janggal",
            "tidak masuk",
            "kosong",
            "sering bolos",
            "telat",
            "terlambat",
            "tanpa kabar",
            "kelas pengganti",
            "rps",
            "silabus",
            "mutu",
            "etika mengajar",
            "diskriminatif",
        ],
        "DITMAWA": [
            "beasiswa",
            "kip",
            "kip-k",
            "ormawa",
            "bem",
            "hima",
            "ukm",
            "lomba",
            "dispensasi lomba",
            "prestasi",
            "dana kegiatan",
            "proposal kegiatan",
            "kemahasiswaan",
            "skp",
            "satuan kredit prestasi",
            "jas almamater",
            "almamater",
            "klinik kampus",
            "ditmawa",
        ],
        "BIMA": [
            "beasiswa",
            "kip",
            "kip-k",
            "ormawa",
            "bem",
            "hima",
            "ukm",
            "lomba",
            "dispensasi lomba",
            "prestasi",
            "dana kegiatan",
            "proposal kegiatan",
            "kemahasiswaan",
        ],
        "PPKS": [
            "leceh",
            "pelecehan",
            "kekerasan seksual",
            "cabul",
            "asusila",
            "catcalling",
            "pemerkosaan",
            "relasi kuasa",
            "pemerasan seksual",
            "intimidasi",
            "bully",
            "bullying",
            "perundungan",
            "ancaman fisik",
            "trauma",
            "ppks",
            "diancam",
        ],
        "HUMAS": [
            "humas",
            "customer care",
            "osticket",
            "informasi publik",
            "siaran pers",
            "medsos umb",
            "biro humas",
            "keluhan umum",
        ],
        "PERPUS": [
            "perpustakaan",
            "perpus",
            "turnitin",
            "plagiasi",
            "plagiarisme",
            "e-journal",
            "scopus",
            "sciencedirect",
            "ieee",
            "bebas pustaka",
            "pinjam buku",
            "perpanjang buku",
            "menara tower lt 3",
        ],
        "BKP": [
            "bkp",
            "kepuasan",
            "mutu pelayanan",
            "evaluasi layanan",
            "survei kepuasan",
            "layanan biro",
            "keluhan pelayanan",
        ],
    }

    matched_terms: dict[str, list[str]] = {b: [] for b in biro_scores}
    for biro, words in lexicon.items():
        for w in words:
            if re.search(r"\b" + re.escape(w) + r"\b", t):
                biro_scores[biro] += 3 if " " in w else 2
                matched_terms[biro].append(w)
            elif w in t:
                biro_scores[biro] += 1
                matched_terms[biro].append(w)

    # 2b. Aturan routing deterministik (E-09): FRASA LAYANAN PALING SPESIFIK MENANG.
    #     Dipakai "first match" (bukan penjumlahan skor) agar hasilnya dapat diprediksi
    #     dan tidak berubah hanya karena satu kata umum ikut terhitung.
    #     Urutan = tingkat kekhususan; KSJ sudah ditangani guard sebelum blok ini.
    routing_rules = [
        (r"\b(turnitin|plagiasi|plagiarisme|bebas pustaka|pinjam buku|kembalikan buku|e-journal)\b", "PERPUS"),
        (r"\b(wifi|wi-fi|jaringan|sinyal|hotspot|koneksi lemot|server|error 50\d)\b", "BTI"),
        (r"\b(e-learning|elearning|moodle|siakad|sso|login gagal|akun terkunci)\b", "BTI"),
        (r"\b(sia|portal akademik)\b.{0,40}\b(error|down|timeout|502|lemot)\b", "BTI"),
        (r"\b(tagihan|virtual account|cicilan|potongan biaya)\b", "BAK"),
        (r"\b(ukt|uang kuliah|biaya kuliah)\b.{0,45}\b(nambah|belum lunas|tidak lunas|dipotong|terdebit|salah|lebih mahal|refund|dikembalikan|telat|mahal)\b", "BAK"),
        (r"\b(legalisir\w*|surat pengantar|surat keterangan|ijazah)\b", "ULT"),
        (r"\b(pmb|pendaftaran mahasiswa baru|penerimaan mahasiswa baru|open house|instagram|medsos|media sosial|info beasiswa|website kampus|akun resmi)\b", "HUMAS"),
        (r"\b(skp|seminar|ormawa|bem|hima|izin kegiatan|proposal dana|yudisium|beasiswa)\b", "DITMAWA"),
        (r"\b(rps|bobot nilai|transparansi nilai|transparansi penilaian|kontrak kuliah|dosen killer|dosen pengampu|standar penilaian)\b", "BPM"),
        (r"\b(dosen|pengajar)\b.{0,40}\b(tidak masuk|ga masuk|jarang masuk|jarang hadir|bolos|tanpa kabar|tidak hadir)\b", "BPM"),
        (r"\b(masukan|saran|kritik)\b.{0,45}\b(pelayanan|layanan|kinerja|biro|kampus|form|antrean)\b", "BKP"),
        (r"\b(tindak lanjut|evaluasi layanan|mutu pelayanan|pelayanan lambat|evaluasi kinerja|survei kepuasan)\b", "BKP"),
        (r"\b(proyektor|lcd|pendingin ruangan|ac ruang|kursi kuliah|papan tulis|wastafel|kran|lift|toilet)\b", "BSP"),
        (r"\b(biro akademik|mengubah nilai|ubah nilai|nilai mata kuliah)\b", "BAP"),
        (r"\b(bingung harus mulai dari mana|bingung ini salah siapa|tidak tahu ini masalah siapa|tidak paham masalahnya|ga tau ini masalah siapa)\b", "LNN"),
    ]
    forced_biro: Optional[str] = None
    for pattern, biro in routing_rules:
        if re.search(pattern, t):
            forced_biro = biro
            matched_terms[biro].append(f"aturan: {pattern[:40]}")
            break

    # 2. Coba Prediksi via Model Lokal (IndoBERT Base 124M & Baseline Linear SVM 44K)
    local_eval = predict_local_models(text_normalized or text_masked)
    local_biro = local_eval.get("best_local_biro")
    local_conf = local_eval.get("best_local_conf", 0.0)

    if forced_biro:
        biro_scores[forced_biro] += 10
    best_biro = max(biro_scores, key=biro_scores.get)
    best_score = biro_scores[best_biro]

    # Pemetaan Biro ke Kategori & Detail
    biro_meta = {
        "BAP": (
            CategoryEnum.AKD,
            BiroEnum.BAP,
            "Kendala akademik perkuliahan atau registrasi kartu rencana studi (KRS)",
        ),
        "BSP": (
            CategoryEnum.FAS,
            BiroEnum.BSP,
            "Kendala fasilitas, sarana prasarana, atau kenyamanan ruang perkuliahan",
        ),
        "ULT": (
            CategoryEnum.ADM,
            BiroEnum.ULT,
            "Kendala administrasi fisik loket, legalisir ijazah, atau surat pengantar tatap muka",
        ),
        "BTI": (
            CategoryEnum.ADM,
            BiroEnum.BTI,
            "Kendala infrastruktur teknologi informasi, portal digital, atau jaringan WiFi kampus",
        ),
        "BAK": (
            CategoryEnum.KEU,
            BiroEnum.BAK,
            "Kendala administrasi keuangan, tagihan UKT/SPP, atau sistem perbankan",
        ),
        "BPM": (
            CategoryEnum.DSN,
            BiroEnum.BPM,
            "Kendala pelaksanaan perkuliahan, transparansi penilaian, atau kehadiran dosen",
        ),
        "DITMAWA": (
            CategoryEnum.KMH,
            BiroEnum.DITMAWA,
            "Kendala kegiatan ormawa, beasiswa kemahasiswaan, SKP, atau dispensasi prestasi",
        ),
        "BIMA": (
            CategoryEnum.KMH,
            BiroEnum.DITMAWA,
            "Kendala kegiatan ormawa, beasiswa kemahasiswaan, SKP, atau dispensasi prestasi",
        ),
        "PPKS": (
            CategoryEnum.KSJ,
            BiroEnum.PPKS,
            "Pengaduan keamanan, pencegahan kekerasan seksual, atau perundungan",
        ),
        "HUMAS": (
            CategoryEnum.LNN,
            BiroEnum.HUMAS,
            "Pertanyaan umum layanan civitas, siaran informasi kampus, atau customer care",
        ),
        "PERPUS": (
            CategoryEnum.ADM,
            BiroEnum.PERPUS,
            "Kendala layanan perpustakaan, cek plagiarisme Turnitin, akses e-journal, atau bebas pustaka",
        ),
        "BKP": (
            CategoryEnum.LNN,
            BiroEnum.BKP,
            "Pengawasan mutu pelayanan dan evaluasi kepuasan mahasiswa lintas biro",
        ),
    }

    # Jika Model Lokal (IndoBERT / Baseline) memiliki keyakinan memadai, prioritaskan penentu biro.
    # Pengecualian (E-09): bila sebuah ATURAN LAYANAN eksplisit sudah cocok (mis. "turnitin",
    # "legalisir", "tagihan"), aturan itu menang — model lokal dilatih pada korpus template
    # dan terbukti overconfident.
    source_method = "Mesin Heuristik & Leksikon Kampus UMB"
    if (
        local_biro
        and local_biro in biro_meta
        and (local_conf >= 0.65 or best_score == 0)
        and forced_biro is None
    ):
        best_biro = local_biro
        best_score = max(best_score, 10)
        confidence_val = local_conf
        source_method = local_eval.get("source_method") or "Model Lokal Kampus UMB Terlatih"
    else:
        confidence_val = 0.85 if best_score > 0 else 0.50

    if best_score > 0 and best_biro in biro_meta:
        cat_enum, target_biro_enum, default_detail = biro_meta[best_biro]
    else:
        cat_enum = CategoryEnum.LNN
        target_biro_enum = BiroEnum.LNN
        default_detail = "Aspirasi umum memerlukan review manual oleh tim triase kampus"

    # Penentuan Urgensi & Prioritas (rubrik kategori + leksikon urgensi, E-09)
    priority, priority_reason = _rubric_priority(t, cat_enum, sensitive=False)

    # Ekstraksi Core Subject 1 kalimat padat (subjek-predikat, bukan potongan mentah)
    clean_core = _extract_core_subject(text_masked) or text_masked[:160].strip()

    # Span bukti = klausa asli yang memicu rute (dijamin substring)
    evidence_terms = matched_terms.get(best_biro, []) + matched_terms.get(best_biro.replace("DITMAWA", "BIMA"), [])
    span = _extract_evidence_span(text_masked, evidence_terms)

    emotion, sarcasm = _detect_emotion(t)

    return AnalysisResult(
        issues=[
            IssueItem(
                category=cat_enum,
                target_biro=target_biro_enum,
                core_subject=clean_core[:200],
                detail=default_detail,
                entities=EntitiesSchema(),
                evidence_span=span,
                evidence_ok=verify_evidence_span(span, text_masked) or (not span),
            )
        ],
        target_biro=target_biro_enum,
        core_subject=clean_core[:200],
        emotion=emotion,
        sarcasm=sarcasm,
        priority=priority,
        priority_reason=f"{priority_reason} Diproses melalui {source_method}.",
        sensitive=False,
        summary=f"Aspirasi diarahkan ke {target_biro_enum.value}: {clean_core[:160]}",
        missing_info=[],
        confidence=0.0 if error_reason else confidence_val,
        needs_human_review=True,
        valid=False if error_reason else (best_score > 0),
        error=error_reason,
        raw_response=f"GROUNDED_{target_biro_enum.value}",
        ml_predictions=local_eval
        if bool(local_eval.get("indobert") or local_eval.get("baseline"))
        else None,
        review_reasons=_fallback_review_reasons(error_reason, text_masked, False),
    )


async def analyze_complaint(
    text_masked: str,
    provider: Optional[LLMProvider] = None,
    prompt_version: Optional[str] = None,
    fewshot: bool = True,
    use_cache: bool = True,
    confidence_threshold: Optional[float] = None,
    max_retries: int = 2,
    text_normalized: Optional[str] = None,
) -> AnalysisResult:
    """
    Fungsi inti NLP Triase Otomatis KARMA:
    1. Membangun prompt anti-injection.
    2. Memanggil LLM Provider (dengan Disk Cache).
    3. Validasi skema Pydantic v2.
    4. Verifikasi ketat evidence span (evidence_ok).
    5. Menegakkan aturan penandaan tinjauan manusia (needs_human_review).
    6. Mekanisme retry perbaikan jika format JSON rusak.
    """
    version = prompt_version or settings.PROMPT_VERSION
    llm = provider or get_llm_provider()
    if confidence_threshold is None:
        # Ambang LLM dari konfigurasi (E-10). Belum terkalibrasi untuk LLM sungguhan -> lihat E-18.
        confidence_threshold = settings.CONFIDENCE_THRESHOLD

    # Deteksi potensi serangan prompt injection / adversarial manipulation
    is_injected, injection_attack = detect_prompt_injection(text_masked)
    if not is_injected and text_normalized:
        is_injected, injection_attack = detect_prompt_injection(text_normalized)
    if is_injected:
        logger.warning(
            f"[SECURITY ALERT] Complaint analyzer mendeteksi potensi serangan injection: {injection_attack}"
        )

    text_for_prompt = text_normalized if text_normalized else text_masked
    base_prompt = build_analysis_prompt(text_for_prompt, version, fewshot)
    current_prompt = base_prompt

    last_error: Optional[str] = None
    raw_content: str = ""

    # Loop retry validasi (maksimal max_retries kali jika JSON corrupt)
    for attempt in range(max_retries + 1):
        try:
            resp = await llm.generate(
                prompt=current_prompt,
                text_masked=text_masked,
                prompt_version=version,
                fewshot_flag=fewshot,
                use_cache=(use_cache and attempt == 0),  # Hanya gunakan cache untuk percobaan pertama
            )
        except Exception as exc:  # noqa: BLE001 - penyedia LLM bisa melempar error apa pun
            # E-08: kuota habis / jaringan putus / timeout TIDAK boleh menjadi 500.
            # Jatuh ke mesin heuristik agar tiket tetap tersimpan & terdisposisi.
            last_error = f"LLM provider exception: {type(exc).__name__}: {exc}"
            logger.warning(last_error)
            break

        if resp.error:
            last_error = f"LLM provider error: {resp.error}"
            break

        raw_content = resp.content
        cleaned_json = clean_json_markdown(raw_content)

        try:
            # 1. Parse JSON
            parsed_data = json.loads(cleaned_json)

            # 2. Verifikasi evidence_span untuk tiap issue sebelum diparse Pydantic (toleran pada raw & normalized)
            raw_issues = parsed_data.get("issues", [])
            for item in raw_issues:
                span = item.get("evidence_span", "")
                is_ok = verify_evidence_span(span, text_masked) or (
                    bool(text_normalized) and verify_evidence_span(span, text_normalized)
                )
                item["evidence_ok"] = is_ok

            # 3. Validasi Skema Pydantic v2
            result = AnalysisResult(**parsed_data)
            result.raw_response = raw_content

            # 3.5 Cross-check model lokal (E-03): PENASIAT, bukan penimpa.
            # Terukur pada 55 keluhan mahasiswa asli: menimpa keputusan LLM yang benar
            # menurunkan akurasi 100% -> 83,6% (9 disposisi benar dibatalkan), karena
            # keyakinan model terkalibrasi buruk (0,94-1,00 pada jawaban yang salah).
            # Mode "override" dipertahankan hanya untuk eksperimen/ablasi (docs/08).
            try:
                local_eval = predict_local_models(text_normalized or text_masked)
                has_local = bool(local_eval.get("indobert") or local_eval.get("baseline"))
                ensemble_mode = str(
                    getattr(settings, "ENSEMBLE_MODE", "advisory") or "advisory"
                ).strip().lower()
                if ensemble_mode not in ("advisory", "override"):
                    logger.warning(
                        f"ENSEMBLE_MODE='{ensemble_mode}' tidak dikenal; memakai 'advisory'."
                    )
                    ensemble_mode = "advisory"

                if has_local:
                    local_biro = local_eval.get("best_local_biro")
                    local_conf = float(local_eval.get("best_local_conf") or 0.0)
                    is_consensus = bool(local_eval.get("consensus", False))
                    current_biro_val = (
                        result.target_biro.value
                        if hasattr(result.target_biro, "value")
                        else str(result.target_biro)
                    )
                    is_valid_local = bool(local_biro and local_biro in BiroEnum.__members__)
                    disagrees = bool(is_valid_local and current_biro_val != local_biro)

                    local_eval.update(
                        {
                            "mode": ensemble_mode,
                            "llm_target_biro": current_biro_val,
                            "agreement": not disagrees,
                            "disagreement": disagrees,
                        }
                    )

                    if ensemble_mode == "override" and not result.sensitive and is_valid_local:
                        # Ambang dari kurva precision-coverage terkalibrasi (E-10), bukan tebakan.
                        should_align = (
                            is_consensus and local_conf >= settings.LOCAL_CONFIDENCE_THRESHOLD
                        ) or (local_conf >= settings.LOCAL_OVERRIDE_THRESHOLD)
                        if should_align and disagrees:
                            logger.info(
                                f"Ensemble OVERRIDE ({local_eval.get('source_method')}): "
                                f"LLM '{current_biro_val}' ditimpa menjadi '{local_biro}' "
                                f"(keyakinan {local_conf * 100:.1f}%)."
                            )
                            result.target_biro = BiroEnum(local_biro)
                            if result.issues:
                                result.issues[0].target_biro = BiroEnum(local_biro)
                            local_eval["applied"] = "override"
                        else:
                            local_eval["applied"] = "none"
                    else:
                        # ADVISORY: keputusan disposisi tetap milik LLM; ketidaksepakatan
                        # hanya dicatat + menandai perlunya tinjauan manusia.
                        local_eval["applied"] = "advisory"
                        if (
                            disagrees
                            and not result.sensitive
                            and bool(getattr(settings, "ENSEMBLE_REVIEW_ON_DISAGREEMENT", True))
                        ):
                            result.needs_human_review = True
                            logger.info(
                                f"Ensemble advisory: LLM '{current_biro_val}' vs model lokal "
                                f"'{local_biro}' (conf {local_conf:.2f}) tidak sepakat -> "
                                f"needs_human_review=True."
                            )

                    result.ml_predictions = local_eval
                else:
                    result.ml_predictions = None
            except Exception as exc:
                logger.warning(f"Ensemble local ML cross-check skipped: {exc}")

            # 4. Aturan Tinjauan Manusia + alasan eksplisit (E-08)
            reasons: list[str] = []
            if is_injected:
                reasons.append("prompt_injection_terdeteksi")
            if result.confidence < confidence_threshold:
                reasons.append("confidence_rendah")
            if any(not issue.evidence_ok for issue in result.issues):
                reasons.append("evidence_tidak_terverifikasi")
            if result.sensitive or any(issue.category == CategoryEnum.KSJ for issue in result.issues):
                reasons.append("kasus_sensitif_ksj")
            if len((text_masked or "").strip()) < 25:
                reasons.append("teks_terlalu_pendek")
            if bool((result.ml_predictions or {}).get("disagreement")) and settings.ENSEMBLE_REVIEW_ON_DISAGREEMENT:
                reasons.append("model_lokal_tidak_sepakat")

            if reasons:
                result.needs_human_review = True
                result.review_reasons = reasons
                if is_injected:
                    logger.info(
                        "[SECURITY] needs_human_review=True karena prompt injection "
                        f"(alasan: {', '.join(reasons)})."
                    )

            # Invarian E-08: tidak boleh ada tiket review tanpa alasan yang bisa dibaca petugas.
            if result.needs_human_review and not result.review_reasons:
                result.review_reasons = ["aturan_keamanan_otomatis"]

            # 4b. E-11: pastikan setiap isu punya biro sendiri. Bila LLM tidak mengisinya,
            # isu mewarisi biro analisis (bukan dibiarkan kosong) agar inbox unit tetap
            # menerima tiketnya.
            for issue in result.issues:
                if issue.target_biro is None:
                    issue.target_biro = result.target_biro

            # 5. Sanitasi Output LLM Terhadap Kebocoran Token / Potongan Prompt Sistem
            result.core_subject = sanitize_llm_output_against_leak(result.core_subject)
            result.summary = sanitize_llm_output_against_leak(result.summary)
            if result.issues:
                for issue in result.issues:
                    issue.core_subject = sanitize_llm_output_against_leak(issue.core_subject)
                    issue.detail = sanitize_llm_output_against_leak(issue.detail)
            if result.raw_response:
                result.raw_response = sanitize_llm_output_against_leak(result.raw_response)

            return result

        except (json.JSONDecodeError, ValidationError, TypeError) as exc:
            last_error = f"Validation/JSON error on attempt {attempt + 1}: {str(exc)}"
            logger.warning(last_error)

            # Siapkan prompt perbaikan untuk retry berikutnya
            if attempt < max_retries:
                current_prompt = (
                    f"{base_prompt}\n\n"
                    f"PERHATIAN: Keluaran sebelumnya TIDAK VALID karena: {str(exc)}.\n"
                    f"Mohon kembalikan HANYA satu objek JSON valid yang mematuhi skema tanpa pembungkus lain!"
                )

    # Bila seluruh percobaan retry validasi gagal atau LLM provider error (misal HTTP 429 quota):
    # Jalankan Mesin Triase Heuristik Kampus UMB dengan valid=True dan needs_human_review=True!
    logger.warning(f"Menjalankan Heuristic Triage Fallback untuk keluhan karena: {last_error}")
    return heuristic_triage_fallback(
        text_masked, error_reason=last_error, text_normalized=text_normalized
    )
