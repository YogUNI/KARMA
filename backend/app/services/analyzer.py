import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from app.core.config import settings
from app.schemas.analysis import (
    AnalysisResult,
    CategoryEnum,
    EmotionEnum,
    EntitiesSchema,
    IssueItem,
    PriorityEnum,
)
from app.services.llm_provider import LLMProvider, get_llm_provider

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
                lines.append(f"- {code} ({b.get('official_name')}): {b.get('domain')}. Lingkup: {resps}")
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

    # Ganti variabel template
    prompt = template.replace("{{KATALOG_BIRO_UMB}}", biro_knowledge)
    prompt = prompt.replace("{{ENTITAS_KAMPUS}}", campus_entities)
    prompt = prompt.replace("{{KATEGORI}}", TAXONOMY_DESCRIPTIONS)
    prompt = prompt.replace("{{RUBRIK_PRIORITAS}}", PRIORITY_RUBRIC)
    prompt = prompt.replace("{{CONTOH_FEWSHOT}}", fewshot_text)
    prompt = prompt.replace("{{TEKS_KELUHAN}}", text_masked)
    return prompt


def clean_json_markdown(raw_content: str) -> str:
    """Membersihkan format markdown ```json ... ``` dari respons LLM bila ada."""
    cleaned = raw_content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


async def analyze_complaint(
    text_masked: str,
    provider: Optional[LLMProvider] = None,
    prompt_version: Optional[str] = None,
    fewshot: bool = True,
    use_cache: bool = True,
    confidence_threshold: float = 0.6,
    max_retries: int = 2,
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

    base_prompt = build_analysis_prompt(text_masked, version, fewshot)
    current_prompt = base_prompt

    last_error: Optional[str] = None
    raw_content: str = ""

    # Loop retry validasi (maksimal max_retries kali jika JSON corrupt)
    for attempt in range(max_retries + 1):
        resp = await llm.generate(
            prompt=current_prompt,
            text_masked=text_masked,
            prompt_version=version,
            fewshot_flag=fewshot,
            use_cache=(use_cache and attempt == 0),  # Hanya gunakan cache untuk percobaan pertama
        )

        if resp.error:
            last_error = f"LLM provider error: {resp.error}"
            break

        raw_content = resp.content
        cleaned_json = clean_json_markdown(raw_content)

        try:
            # 1. Parse JSON
            parsed_data = json.loads(cleaned_json)

            # 2. Verifikasi evidence_span untuk tiap issue sebelum diparse Pydantic
            raw_issues = parsed_data.get("issues", [])
            for item in raw_issues:
                span = item.get("evidence_span", "")
                is_ok = verify_evidence_span(span, text_masked)
                item["evidence_ok"] = is_ok

            # 3. Validasi Skema Pydantic v2
            result = AnalysisResult(**parsed_data)
            result.raw_response = raw_content

            # 4. Aturan Tinjauan Manusia Tambahan (Threshold Confidence)
            if result.confidence < confidence_threshold:
                result.needs_human_review = True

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

    # Bila seluruh percobaan retry validasi gagal:
    # Kembalikan Fallback AnalysisResult dengan valid=False dan needs_human_review=True
    logger.error(f"Gagal menganalisis keluhan setelah {max_retries} retry: {last_error}")
    return AnalysisResult(
        issues=[
            IssueItem(
                category=CategoryEnum.LNN,
                detail="Gagal memproses analisis otomatis secara valid.",
                entities=EntitiesSchema(),
                evidence_span=text_masked[:50] if text_masked else "N/A",
                evidence_ok=False,
            )
        ],
        emotion=EmotionEnum.NETRAL,
        sarcasm=False,
        priority=PriorityEnum.SEDANG,
        priority_reason="Analisis otomatis gagal validasi; membutuhkan verifikasi manual oleh petugas.",
        sensitive=False,
        summary="Sistem gagal melakukan triase otomatis terhadap teks keluhan ini.",
        missing_info=["Analisis AI tidak menghasilkan format JSON valid"],
        confidence=0.0,
        needs_human_review=True,
        valid=False,
        error=last_error,
        raw_response=raw_content,
    )
