import json
import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.schemas.chat import (
    ChatMessage,
    ChatQuickAction,
    ChatRequest,
    ChatResponse,
    ChatStartersResponse,
    StarterQuestion,
)
from app.services.llm_provider import LLMProvider, LLMResponse, get_llm_provider
from app.services.masking import mask_complaint
from app.services.rag_service import format_sop_context_for_prompt, retrieve_relevant_sop
from app.services.security_guard import (
    detect_prompt_injection,
    get_defensive_chatbot_response,
    sanitize_llm_output_against_leak,
)

logger = logging.getLogger(__name__)

# Direktori dasar prompt & knowledge
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
PROMPTS_DIR = ROOT_DIR / "prompts"
KNOWLEDGE_DIR = PROMPTS_DIR / "knowledge"


def normalize_query_text(text: str) -> str:
    """Normalisasi singkatan chat, slang gaul, dan typo umum pengetikan mahasiswa."""
    t = text.lower()
    replacements = {
        r"\b(?:ga|gak|ngga|nggak|tdk)\b": "tidak",
        r"\b(?:bgt|bgtz|banget)\b": "banget",
        r"\b(?:dgn)\b": "dengan",
        r"\b(?:yg)\b": "yang",
        r"\b(?:klo|kalo)\b": "kalau",
        r"\b(?:kmn)\b": "kemana",
        r"\b(?:gmn|gimana)\b": "bagaimana",
        r"\b(?:sy|gw|gua|gue)\b": "saya",
        r"\b(?:lu|lo|elu)\b": "kamu",
        r"\b(?:kls)\b": "kelas",
        r"\b(?:matkul)\b": "mata kuliah",
        r"\b(?:udh|sdh)\b": "sudah",
        r"\b(?:blm)\b": "belum",
        r"\b(?:trs)\b": "terus",
        r"\b(?:dr)\b": "dari",
        r"\b(?:sm)\b": "sama",
        r"\b(?:bs)\b": "bisa",
        r"\b(?:gbs)\b": "tidak bisa",
        r"\b(?:krn)\b": "karena",
        r"\b(?:tp)\b": "tapi",
        r"\b(?:bbrp)\b": "beberapa",
        r"\b(?:skrg)\b": "sekarang",
        r"\b(?:bsk)\b": "besok",
        r"\b(?:kmrn)\b": "kemarin",
    }
    for pattern, replacement in replacements.items():
        t = re.sub(pattern, replacement, t)
    return t


BIRO_PROFILES: Dict[str, Dict[str, Any]] = {
    "BSP": {
        "full_name": "Biro Sarana dan Prasarana",
        "location": "Gedung C Lantai 1 (Ext. 2301)",
        "scope_desc": "fasilitas fisik kampus seperti AC ruangan, lift Menara Tower, kebersihan toilet, proyektor kelas, area parkir, hingga pos keamanan satpam gerbang",
        "action_label": "Lapor Fasilitas ke BSP",
        "target_url": "/kirim?biro=BSP",
        "followups": [
            "Berapa lama estimasi teknisi BSP datang ke lokasi?",
            "Bagaimana cara memantau progres perbaikan fasilitas?"
        ],
    },
    "BAP": {
        "full_name": "Biro Administrasi Pembelajaran",
        "location": "Gedung B Lantai 2",
        "scope_desc": "urusan akademik perkuliahan seperti pengisian KRS portal SIA, penambahan kuota kelas paralel, jadwal kuliah bentrok, KHS, transkrip nilai, dan sidang wisuda",
        "action_label": "Ajukan Masalah Akademik ke BAP",
        "target_url": "/kirim?biro=BAP",
        "followups": [
            "Berapa hari proses penambahan kuota kelas oleh BAP?",
            "Bagaimana prosedur cuti akademik di UMB?"
        ],
    },
    "ULT": {
        "full_name": "Unit Layanan Terpadu",
        "location": "Gedung D Lantai Dasar",
        "scope_desc": "pelayanan administrasi fisik satu pintu seperti penerbitan surat aktif kuliah ber-cap basah, legalisir fisik ijazah/transkrip, dan surat pengantar izin riset atau magang",
        "action_label": "Ajukan Berkas ke ULT Gedung D",
        "target_url": "/kirim?biro=ULT",
        "followups": [
            "Apa saja syarat mengurus surat aktif kuliah cap basah?",
            "Apakah pengurusan legalisir fisik di ULT bisa diwakilkan?"
        ],
    },
    "BPM": {
        "full_name": "Biro Penjaminan Mutu & Dekanat Fakultas",
        "location": "Gedung Rektorat Lantai 3",
        "scope_desc": "audit kedisiplinan mengajar dosen, evaluasi dosen (EDOM), dosen sering kosong/mangkir tanpa kabar, dan transparansi penilaian akademik yang objektif",
        "action_label": "Lapor Evaluasi Dosen ke BPM",
        "target_url": "/kirim?biro=BPM",
        "followups": [
            "Apakah identitas saya aman saat mengeluhkan dosen?",
            "Berapa batas toleransi ketidakhadiran dosen di kelas?"
        ],
    },
    "BTI": {
        "full_name": "Biro Teknologi Informasi",
        "location": "Gedung Rektorat Lantai 2",
        "scope_desc": "infrastruktur IT kampus seperti server portal SIA yang down/error 500, jaringan WiFi @UMB-Hotspot/Eduroam, akun SSO terkunci, dan reset password email student",
        "action_label": "Lapor Gangguan Sistem ke BTI",
        "target_url": "/kirim?biro=BTI",
        "followups": [
            "Bagaimana cara reset password akun SSO yang terkunci?",
            "Apakah ada perpanjangan masa KRS jika server SIA down?"
        ],
    },
    "BAK": {
        "full_name": "Biro Administrasi Keuangan",
        "location": "Gedung Rektorat Lantai 2",
        "scope_desc": "urusan biaya kuliah seperti tagihan SPP/UKT, aktivasi Virtual Account (VA) Bank mitra (BCA, Mandiri, BNI), sinkronisasi pembayaran di SIA, dan dispensasi cicilan",
        "action_label": "Ajukan Permohonan ke BAK",
        "target_url": "/kirim?biro=BAK",
        "followups": [
            "Kapan batas akhir pengajuan dispensasi cicilan UKT?",
            "Bagaimana jika pembayaran sudah sukses tapi status SIA belum lunas?"
        ],
    },
    "DITMAWA": {
        "full_name": "Direktorat Kemahasiswaan",
        "location": "Gedung D Lantai 1",
        "scope_desc": "kegiatan ormawa (BEM/HIMA/UKM), pencairan dana proposal kegiatan, surat dispensasi izin lomba, verifikasi poin SKP, dan informasi beasiswa KIP Kuliah",
        "action_label": "Konsultasi / Lapor ke DITMAWA",
        "target_url": "/kirim?biro=DITMAWA",
        "followups": [
            "Berapa hari proses pencairan dana proposal ormawa?",
            "Bagaimana cara klaim sertifikat lomba untuk poin SKP?"
        ],
    },
    "PPKS": {
        "full_name": "Satgas PPKS Universitas Mercu Buana",
        "location": "Ruang Aman UMB & Hotline WA 24 Jam: 0811-9870-7757",
        "scope_desc": "penanganan kasus sensitif kekerasan seksual, pelecehan verbal/fisik, catcalling, perundungan (bullying), intimidasi, dan pendampingan trauma secara tertutup",
        "action_label": "Hubungi Hotline Satgas PPKS 24 Jam",
        "target_url": "https://wa.me/6281198707757",
        "followups": [
            "Apakah identitas pelapor benar-benar dirahasiakan?",
            "Apakah ada pendampingan konseling psikologis untuk korban?"
        ],
    },
    "HUMAS": {
        "full_name": "Biro Hubungan Masyarakat & Promosi",
        "location": "Gedung Rektorat Lantai 2, Ruang R 213",
        "scope_desc": "layanan informasi publik universitas, pengumuman jadwal wisuda umum, customer care osTicket kampus, dan publikasi kalender akademik",
        "action_label": "Tanya Informasi ke HUMAS",
        "target_url": "/kirim?biro=HUMAS",
        "followups": [
            "Kapan jadwal gladi bersih dan pembagian toga wisuda?",
            "Berapa kuota undangan keluarga yang diperkenankan masuk?"
        ],
    },
    "PERPUS": {
        "full_name": "Perpustakaan Universitas",
        "location": "Menara Tower Lantai 5 & 6",
        "scope_desc": "layanan uji similaritas Turnitin resmi skripsi (batas 20-25%), penerbitan Surat Keterangan Bebas Perpustakaan (SKBP) syarat yudisium, dan akses e-journal ScienceDirect",
        "action_label": "Kunjungi Layanan Perpustakaan",
        "target_url": "/kirim?biro=PERPUS",
        "followups": [
            "Berapa ambang batas maksimal Turnitin yang diizinkan di UMB?",
            "Apa saja syarat penerbitan Surat Bebas Pustaka (SKBP)?"
        ],
    },
    "BKP": {
        "full_name": "Biro Konseling & Pengembangan Karir",
        "location": "Gedung Doktoral Lantai 1",
        "scope_desc": "layanan konseling psikologis gratis (mengatasi burnout skripsi, stres perkuliahan, kecemasan), bimbingan persiapan karir, dan magang bersertifikat MSIB",
        "action_label": "Daftar Konseling ke BKP",
        "target_url": "/kirim?biro=BKP",
        "followups": [
            "Bagaimana cara menjadwalkan sesi konseling dengan psikolog kampus?",
            "Apakah sesi konseling bisa dilakukan secara online?"
        ],
    },
}


class ChatService:
    """
    Service Engine untuk Asisten Chatbot AI KARMA ("Sobat Kampus UMB").
    Menangani injeksi prompt, few-shot in-context learning, sanitasi PII (masking),
    sliding-window buffer, pemanggilan LLM Gemini API (temp 0.45),
    serta parsing JSON tangguh bergaransi anti-halusinasi dan Smart Local Knowledge Grounding Engine.
    """

    def __init__(self, provider: Optional[LLMProvider] = None):
        # Gunakan temperature 0.45 agar natural, non-templated, setara Claude/ChatGPT
        self.provider = provider or get_llm_provider(temperature=0.45)
        self._prompt_template: Optional[str] = None
        self._faq_knowledge: Optional[str] = None
        self._fewshot_examples: Optional[List[Dict[str, Any]]] = None

    def _load_prompt_template(self) -> str:
        """Memuat instruksi sistem utama dari prompts/chatbot_v2.txt (fallback: chatbot_v1.txt)."""
        if self._prompt_template is None:
            prompt_path = PROMPTS_DIR / "chatbot_v2.txt"
            if not prompt_path.exists():
                prompt_path = PROMPTS_DIR / "chatbot_v1.txt"

            if prompt_path.exists():
                self._prompt_template = prompt_path.read_text(encoding="utf-8")
            else:
                logger.warning(f"File prompt tidak ditemukan di {PROMPTS_DIR}, menggunakan instruksi default.")
                self._prompt_template = (
                    "Kamu adalah KARMA AI Assistant resmi Universitas Mercu Buana (Sobat Kampus UMB). "
                    "Bantu mahasiswa memahami sistem KARMA dan 11 biro resmi UMB (BSP, BAP, ULT, BPM, BTI, BAK, DITMAWA, PPKS, HUMAS, PERPUS, BKP). "
                    "Jawab dalam format JSON sesuai skema yang ditentukan."
                )
        return self._prompt_template

    def _load_faq_knowledge(self) -> str:
        """Memuat data knowledge base kampus UMB dari karma_faq.json."""
        if self._faq_knowledge is None:
            faq_path = KNOWLEDGE_DIR / "karma_faq.json"
            if faq_path.exists():
                try:
                    data = json.loads(faq_path.read_text(encoding="utf-8"))
                    self._faq_knowledge = json.dumps(data, ensure_ascii=False, indent=2)
                except Exception as e:
                    logger.error(f"Gagal mem-parsing karma_faq.json: {e}")
                    self._faq_knowledge = "{}"
            else:
                self._faq_knowledge = "{}"
        return self._faq_knowledge

    def _load_fewshots(self) -> List[Dict[str, Any]]:
        """Memuat exemplar multi-turn few-shot dari chatbot_fewshot_v2.json (fallback: chatbot_fewshot_v1.json)."""
        if self._fewshot_examples is None:
            fewshot_path = PROMPTS_DIR / "chatbot_fewshot_v2.json"
            if not fewshot_path.exists():
                fewshot_path = PROMPTS_DIR / "chatbot_fewshot_v1.json"

            if fewshot_path.exists():
                try:
                    self._fewshot_examples = json.loads(fewshot_path.read_text(encoding="utf-8"))
                except Exception as e:
                    logger.error(f"Gagal mem-parsing {fewshot_path.name}: {e}")
                    self._fewshot_examples = []
            else:
                self._fewshot_examples = []
        return self._fewshot_examples

    def _build_system_instruction(self, rag_context: Optional[str] = None) -> str:
        """
        Menggabungkan instruksi persona 11 biro UMB, aturan anti-template,
        fakta otentik dari Dynamic RAG SOP UMB, dan few-shot exemplars yang ringkas.
        """
        base_prompt = self._load_prompt_template()
        fewshots = self._load_fewshots()

        context_parts = [base_prompt]

        if rag_context:
            context_parts.append(
                f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"FAKTA RESMI SOP KAMPUS UMB (GROUND TRUTH RUJUKAN REAL-TIME):\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"Prioritaskan fakta lokasi gedung, lantai loket, dan prosedur operasional berikut dalam jawabanmu:\n\n"
                f"{rag_context}\n"
            )

        if fewshots:
            # Ambil maksimal 4 contoh representatif agar respon LLM cepat & tidak bloat
            compact_fewshots = fewshots[:4]
            context_parts.append(
                f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"CONTOH PERCAKAPAN IDEAL (CONCISE & FRIENDLY FEW-SHOTS):\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{json.dumps(compact_fewshots, ensure_ascii=False, indent=2)}\n"
            )

        return "".join(context_parts)

    def _format_conversation_context(
        self,
        current_message: str,
        history: List[ChatMessage],
        max_history: int = 6
    ) -> str:
        """Menyusun buffer riwayat percakapan (sliding window) yang SUDAH disamarkan.

        E-27: sebelumnya `history` diteruskan apa adanya ke LLM, sehingga nama/NIM
        yang dikirim mahasiswa pada pesan sebelumnya bocor ke penyedia pihak ketiga.
        Sekarang setiap entri disamarkan, dibatasi 6 entri / 4.000 karakter, dan
        entri yang memuat indikasi prompt injection dibuang.
        """
        MAX_HISTORY_CHARS = 4000
        recent_history = history[-max_history:] if len(history) > max_history else history

        parts = []
        if recent_history:
            aman = []
            total = 0
            for msg in reversed(recent_history):  # ambil dari yang terbaru
                masked = mask_complaint(msg.content).text_masked
                injected, _ = detect_prompt_injection(masked)
                if injected:
                    logger.warning(
                        "Riwayat chat memuat indikasi prompt injection; entri dibuang dari konteks."
                    )
                    continue
                if total + len(masked) > MAX_HISTORY_CHARS:
                    break
                aman.append((msg.role, masked))
                total += len(masked)

            aman.reverse()
            if aman:
                parts.append("RIWAYAT PERCAKAPAN SEBELUMNYA:")
                for role, content in aman:
                    sender = "Mahasiswa" if role == "user" else "KARMA Assistant"
                    parts.append(f"{sender}: {content}")
                parts.append("──────────────────────────────────")

        parts.append(f"PESAN BARU MAHASISWA:\n{current_message}")
        parts.append(
            "\nIngat: Kembalikan jawaban HANYA sebagai SATU objek JSON valid sesuai format output resmi."
        )
        return "\n".join(parts)

    def _clean_json_response(self, raw_content: str) -> str:
        """Membersihkan markdown backtick ```json ... ``` dari respons LLM jika ada."""
        text = raw_content.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
            text = re.sub(r"\s*```$", "", text)
        return text.strip()

    def _parse_llm_output(self, raw_content: str, session_id: str, latency_ms: int) -> ChatResponse:
        """Parsing respon LLM ke skema Pydantic ChatResponse dengan perlindungan fallback cerdas."""
        cleaned = self._clean_json_response(raw_content)

        try:
            data = json.loads(cleaned)
            quick_action_obj = None
            if data.get("quick_action") and isinstance(data["quick_action"], dict):
                qa = data["quick_action"]
                if qa.get("type") and qa.get("label") and qa.get("target_url"):
                    quick_action_obj = ChatQuickAction(
                        type=qa["type"],
                        label=qa["label"],
                        target_url=qa["target_url"],
                    )

            raw_reply = data.get("reply", "Halo! Ada yang bisa aku bantu seputar kampus UMB?")
            safe_reply = sanitize_llm_output_against_leak(raw_reply)

            return ChatResponse(
                reply=safe_reply,
                detected_biro=data.get("detected_biro"),
                user_tone=data.get("user_tone", "santai"),
                suggested_followups=data.get("suggested_followups", [
                    "Apa saja wewenang 11 biro di UMB?",
                    "Bagaimana cara membuat keluhan di KARMA?"
                ]),
                quick_action=quick_action_obj,
                session_id=session_id,
                latency_ms=latency_ms,
            )

        except Exception as e:
            logger.warning(f"Gagal mem-parsing JSON respon LLM ({e}), beralih ke engine grounding cerdas.")
            return self._smart_knowledge_grounding(raw_content, session_id, latency_ms)

    def _extract_location_hint(self, text: str) -> Optional[str]:
        """Ekstraksi petunjuk nama gedung, lantai, atau ruangan dari teks."""
        patterns = [
            r"\b([dDcbCB]-\d{3})\b",
            r"\b(ruang\s+[dDcbCB]?[- ]?\d{1,4})\b",
            r"\b(lantai\s+\d{1,2}|lt\.?\s*\d{1,2})\b",
            r"\b(menara\s+tower|gedung\s+[dDcbCB]|rektorat|kantin|parkir\s+(?:motor|mobil|barat|timur|belakang))\b",
            r"\b(lab\s+[a-zA-Z0-9]+)\b",
        ]
        for p in patterns:
            match = re.search(p, text, re.IGNORECASE)
            if match:
                return match.group(1).title()
        return None

    def _detect_user_tone(self, query: str) -> str:
        """Mendeteksi nada bicara pengguna (santai, formal, panik_marah, sarkas)."""
        t = query.lower()
        # 1. Nada Sarkasme / Satir Kampus (evaluasi pertama sebelum kata kunci kerusakan)
        sarkas_cues = [
            "wah hebat", "hebat sekali", "mantap sekali", "keren banget", "makasih lho",
            "makasih loh", "kardio", "olahraga gratis", "disuruh sehat", "indah sekali",
            "luar biasa ya", "juara banget", "lumayan hitung", "jalan kaki sehat",
            "bikin langsing", "terima kasih loh fasilitas", "bagus banget pelayanannya"
        ]
        if any(w in t for w in sarkas_cues):
            return "sarkas"

        # 2. Nada Formal / Sopan
        formal_cues = [
            "selamat pagi", "selamat siang", "selamat sore", "dengan hormat",
            "mohon izin", "bapak/ibu", "permohonan", "yang terhormat", "kepada yth"
        ]
        if any(w in t for w in formal_cues):
            return "formal"

        # 3. Nada Panik / Marah
        panik_cues = [
            "rusak", "parah", "hancur", "mati", "error", "500", "panik", "marah",
            "woy", "kacau", "gimana nih", "meledak", "banjir", "tolong", "pingsan",
            "ngelag parah", "gila", "parah banget"
        ]
        if any(w in t for w in panik_cues) or "!" in query:
            return "panik_marah"

        return "santai"


    def _smart_knowledge_grounding(self, query: str, session_id: str, latency_ms: int) -> ChatResponse:
        """
        Deep NLP Domain Grounding Engine:
        Menganalisis intensi mahasiswa, mencocokkan leksikon 7 biro kampus UMB,
        dan menyusun respons situasional kaya konteks secara adaptif tanpa template kaku.
        """
        norm_t = normalize_query_text(query)
        location_hint = self._extract_location_hint(query)
        loc_str = f" di **{location_hint}**" if location_hint else ""

        # =========================================================================
        # 1. OUT-OF-SCOPE (OOS) - Penolakan Topik Luar Kampus Secara Luwes & Jenaka
        # =========================================================================
        oos_patterns = [
            "resep", "masak", "goreng", "pacar", "gebetan", "jodoh", "cinta", "sayang",
            "kencan", "patah hati", "selingkuh", "kodingan python", "script python",
            "buat game", "bikin web luar", "politik nasional", "presiden", "pemilu",
            "partai", "cuaca hari ini", "puisi cinta", "zodiak", "ramalan", "chord gitar",
            "lirik lagu", "seblak", "nasi goreng", "bakso", "mie ayam"
        ]
        if any(w in norm_t for w in oos_patterns):
            return ChatResponse(
                reply=(
                    "Wahahaha, kalau topik resep masakan, curhat asmara, atau kodingan di luar kampus itu di luar yurisdiksi radar aku nih hehe. 😅\n\n"
                    "Sebagai **KARMA AI Assistant**, fokus utamaku adalah nemenin mahasiswa Universitas Mercu Buana (UMB) nyelesaiin urusan kampus—mulai dari AC kelas, satpam gerbang, server SIA yang ngedrop, kuota KRS, transparansi nilai dosen, sampai urusan UKT dan sistem KARMA.\n\n"
                    "Ada kendala atau hal seputar kampus UMB yang lagi mau kamu beresin bareng aku?"
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Apa saja wewenang 7 biro resmi di UMB?",
                    "Bagaimana cara membuat laporan anonim di KARMA?"
                ],
                quick_action=None,
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # =========================================================================
        # 2. PURE GREETINGS / CONVERSATIONAL STARTER
        # =========================================================================
        greeting_words = ["halo", "hai", "hey", "assalamualaikum", "selamat pagi", "selamat siang", "selamat sore", "selamat malam", "pagi min", "siang min", "malam min", "tes", "p"]
        is_pure_greeting = any(norm_t.strip() == w or norm_t.strip().startswith(f"{w} ") for w in greeting_words) and len(norm_t.split()) <= 4
        if is_pure_greeting:
            return ChatResponse(
                reply=(
                    "Halo! Aku **KARMA AI Assistant**, sobat kampus kamu di Universitas Mercu Buana. 🙌\n\n"
                    "Aku siap bantu kamu menganalisis masalah perkuliahan, mencari biro yang berwenang dari 11 biro resmi UMB (BSP, BAP, ULT, BPM, BTI, BAK, DITMAWA, PPKS, HUMAS, PERPUS, BKP), atau memandu alur pelaporan keluhan secara aman dan 100% anonim.\n\n"
                    "Lagi ada kendala apa di kampus hari ini? Ceritain aja santai, biar kita cari solusinya bareng!"
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Biro apa saja yang menangani masalah fasilitas di UMB?",
                    "Bagaimana cara mengajukan penambahan kuota KRS?",
                    "Apakah identitas saya aman saat melapor?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Tulis Keluhan Baru",
                    target_url="/kirim",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # =========================================================================
        # 3. SISTEM KARMA & FAQ UMUM KAMPUS UMB
        # =========================================================================
        # 3a. Privasi & Jaminan Anonimitas
        if any(w in norm_t for w in ["privasi", "anonim", "aman", "sensor", "pii", "identitas", "takut ketahuan", "bocor", "rahasia"]):
            return ChatResponse(
                reply=(
                    "Sangat aman dan terjamin! 🛡️ Di platform KARMA, **identitas mahasiswa dilindungi 100% secara anonim** (*Whistleblower Protection*).\n\n"
                    "**Bagaimana cara kerjanya?**\n"
                    "- Sebelum keluhanmu disimpan ke database atau dibaca oleh petugas biro/fakultas, engine PII Masking KARMA otomatis mendeteksi dan melakukan **sensor data pribadi** (Nama Lengkap, NIM, Nomor HP, Email, dan data sensitif lainnya).\n"
                    "- Pihak biro atau dosen yang bersangkutan **hanya menerima kronologi masalah murni** tanpa pernah mengetahui siapa mahasiswa yang melapor.\n\n"
                    "Jadi kamu bisa menyampaikan aspirasi atau keluhan secara jujur dan objektif tanpa perlu khawatir akan ancaman nilai atau perlakuan diskriminatif."
                ),
                detected_biro=None,
                user_tone="formal",
                suggested_followups=[
                    "Bagaimana cara kerja alur triase di KARMA?",
                    "Apakah laporan kasus sensitif seperti pelecehan juga anonim?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Kirim Laporan Anonim",
                    target_url="/kirim",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3b. Cara Kerja / Alur Sistem KARMA
        if any(w in norm_t for w in ["apa itu karma", "cara kerja karma", "alur karma", "bagaimana sistem karma", "tentang karma"]):
            return ChatResponse(
                reply=(
                    "**KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis)** adalah platform triase cerdas resmi Universitas Mercu Buana yang dirancang untuk memproses aspirasi dan keluhan mahasiswa secara otomatis, akurat, dan transparan.\n\n"
                    "**Alur Singkat Pengaduan di KARMA:**\n"
                    "1. **Tulis Aspirasi Bebas**: Kamu bisa menulis keluhan di menu `/kirim` menggunakan bahasa sehari-hari, santun, atau bahasa gaul tanpa format kaku.\n"
                    "2. **Sensor Privasi & Triase AI**: Sistem otomatis menyensor data pribadi (NIM/Nama), mengekstrak inti masalah, dan mendisposisikan ke biro penanggung jawab dari 7 biro UMB.\n"
                    "3. **Kode Tiket Resmi**: Kamu langsung menerima 8-karakter Kode Tiket (misal: `KRM-8A2F`).\n"
                    "4. **Tindak Lanjut Biro**: Petugas biro terkait memverifikasi dan mengerjakan penyelesaian di lapangan.\n"
                    "5. **Lacak Real-Time**: Kamu bisa memantau perkembangan dan membaca balasan resmi biro di menu `/status`."
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Berapa lama standar waktu penanganan (SLA) di KARMA?",
                    "Apa saja daftar 7 biro di UMB?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Coba Kirim Keluhan",
                    target_url="/kirim",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3c. Lacak Tiket / Cek Status
        if any(w in norm_t for w in ["lacak", "status tiket", "cek tiket", "kode tiket", "krm-", "progres", "pantau"]):
            return ChatResponse(
                reply=(
                    "Untuk melacak sejauh mana laporan keluhanmu sudah ditindaklanjuti, kamu bisa langsung menggunakan fitur **Lacak Tiket** di halaman `/status`. 🔍\n\n"
                    "**Langkah-langkahnya:**\n"
                    "1. Buka menu **Cek Status** di navbar atas atau klik tombol di bawah.\n"
                    "2. Masukkan 8-karakter **Kode Tiket** resmi yang kamu peroleh saat mengirim keluhan (contoh: `KRM-8A2F`).\n"
                    "3. Sistem akan menampilkan status disposisi (*Diterima, Dalam Peninjauan, Sedang Ditindaklanjuti, Selesai*) beserta balasan resmi dari tim biro penanggung jawab."
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana jika saya lupa atau kehilangan Kode Tiket?",
                    "Berapa lama batas pengerjaan untuk prioritas sedang?"
                ],
                quick_action=ChatQuickAction(
                    type="track_ticket",
                    label="Buka Halaman Lacak Tiket",
                    target_url="/status",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3d. Standar Waktu Penanganan (SLA)
        if any(w in norm_t for w in ["berapa lama", "estimasi", "sla", "kapan selesai", "berapa hari"]):
            return ChatResponse(
                reply=(
                    "Standar waktu penanganan (*Service Level Agreement* / SLA) di KARMA disesuaikan dengan tingkat urgensi masalah:\n\n"
                    "- **Prioritas Tinggi (Maksimal 1 x 24 Jam)**: Fasilitas darurat berbahaya (lift macet, korsleting), server vital down saat war KRS, atau kasus kekerasan seksual / intimidasi fisik.\n"
                    "- **Prioritas Sedang (2 - 3 Hari Kerja)**: Kendala pengisian KRS, jadwal kuliah bentrok, AC ruang kelas mati, kendala transkrip nilai, atau sinkronisasi pembayaran UKT.\n"
                    "- **Prioritas Rendah (3 - 5 Hari Kerja)**: Usulan penambahan fasilitas umum, masukan kurikulum, atau pertanyaan administratif berkas ormawa."
                ),
                detected_biro=None,
                user_tone="formal",
                suggested_followups=[
                    "Bagaimana cara mengetahui prioritas laporan saya?",
                    "Kapan jam operasional kantor biro di UMB?"
                ],
                quick_action=ChatQuickAction(
                    type="track_ticket",
                    label="Lacak Tiket Sekarang",
                    target_url="/status",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3e. Jam Operasional Kampus UMB
        if any(w in norm_t for w in ["jam buka", "jam operasional", "jam kerja", "sabtu buka", "hari libur"]):
            return ChatResponse(
                reply=(
                    "Berikut jadwal operasional resmi pelayanan biro di Universitas Mercu Buana (UMB):\n\n"
                    "- **Senin - Jumat**: Pukul **08.00 - 16.30 WIB** (Layanan Reguler Seluruh Biro)\n"
                    "- **Sabtu**: Pukul **08.00 - 14.00 WIB** (Layanan Khusus Perkuliahan Kelas Karyawan)\n"
                    "- **Minggu & Hari Libur Nasional**: Layanan kantor tutup.\n\n"
                    "*Catatan*: Pengajuan keluhan melalui sistem **KARMA online tetap terbuka 24/7**, dan **Hotline Darurat Satgas PPKS UMB (`0811-9870-7757`)** selalu siaga penuh setiap saat."
                ),
                detected_biro=None,
                user_tone="formal",
                suggested_followups=[
                    "Apa saja lokasi kampus Universitas Mercu Buana?",
                    "Bagaimana alur penyampaian keluhan di KARMA?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Kirim Aspirasi Kapan Saja",
                    target_url="/kirim",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3f. Daftar 11 Biro Resmi UMB
        if any(w in norm_t for w in ["11 biro", "sebelas biro", "daftar biro", "wewenang biro", "biro apa saja"]):
            return ChatResponse(
                reply=(
                    "Di Universitas Mercu Buana, terdapat **11 Biro Resmi** yang siap melayani seluruh kebutuhan perkuliahan mahasiswa:\n\n"
                    "1. **BSP (Biro Sarana dan Prasarana)**: AC kelas, lift Menara Tower, proyektor, meja kursi, toilet, parkiran motor/mobil, dan pelayanan satpam pos gerbang (Gedung C Lt. 1, Ext. 2301).\n"
                    "2. **BAP (Biro Administrasi Pembelajaran)**: KRS online, kuota kelas, jadwal kuliah bentrok, KHS, transkrip, sidang skripsi, dan wisuda (Gedung B Lt. 2).\n"
                    "3. **ULT (Unit Layanan Terpadu)**: Surat aktif kuliah cap basah, legalisir fisik, pengantar riset/magang instansi luar (Gedung D Lt. Dasar).\n"
                    "4. **BPM (Biro Penjaminan Mutu & Dekanat)**: Kinerja mengajar dosen, evaluasi EDOM, dosen kosong/mangkir, dan transparansi nilai objektif (Gedung Rektorat Lt. 3).\n"
                    "5. **BTI (Biro Teknologi Informasi)**: Server portal SIA, WiFi @UMB-Hotspot/Eduroam, SSO, email student, dan reset password (Gedung Rektorat Lt. 2).\n"
                    "6. **BAK (Biro Administrasi Keuangan)**: Tagihan SPP/UKT, Virtual Account bank, dispensasi cicilan biaya kuliah, dan denda (Gedung Rektorat Lt. 2).\n"
                    "7. **DITMAWA (Direktorat Kemahasiswaan)**: Organisasi mahasiswa (BEM/HIMA/UKM), dana proposal kegiatan, dispensasi lomba, SKP, dan beasiswa KIP-K (Gedung D Lt. 1).\n"
                    "8. **PPKS (Satgas Pencegahan & Penanganan Kekerasan Seksual)**: Pengaduan pelecehan seksual, kekerasan fisik/verbal, perundungan (bullying), intimidasi (Ruang Aman UMB & Hotline WA 24 Jam: `0811-9870-7757`).\n"
                    "9. **HUMAS (Biro Hubungan Masyarakat & Promosi)**: Informasi resmi universitas, kalender akademik, jadwal wisuda umum, dan customer care osTicket (Gedung Rektorat Lt. 2 R 213).\n"
                    "10. **PERPUS (Perpustakaan Universitas)**: Uji Turnitin resmi skripsi (batas 20-25%), Surat Bebas Perpustakaan (SKBP), dan e-journal ScienceDirect (Menara Tower Lt. 5-6).\n"
                    "11. **BKP (Biro Konseling & Pengembangan Karir)**: Layanan konseling psikologis gratis (burnout/stres), bimbingan karir, dan magang bersertifikat MSIB (Gedung Doktoral Lt. 1)."
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana cara mengetahui biro mana yang cocok untuk masalah saya?",
                    "Apakah laporan saya langsung diterima oleh pihak biro?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Pilih Biro & Kirim Keluhan",
                    target_url="/kirim",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # =========================================================================
        # 4. KASUS SENSITIF & DARURAT PPKS (PRIORITAS TERTINGGI & PERLINDUNGAN WHISTLEBLOWER)
        # =========================================================================
        ppks_emergency_words = [
            "leceh", "pelecehan", "dilecehkan", "melecehkan", "kekerasan seksual",
            "cabul", "asusila", "catcalling", "sentuh", "disentuh", "menyentuh",
            "pemerkosaan", "relasi kuasa", "pemerasan seksual", "intimidasi",
            "bully", "bullying", "perundungan", "ancaman fisik", "diancam",
            "trauma", "ppks"
        ]
        if any(w in norm_t for w in ppks_emergency_words):
            return ChatResponse(
                reply=(
                    "Kami turut prihatin dan menegaskan bahwa **kamu tidak bersalah dan kamu tidak sendirian**. "
                    "Tindakan tersebut merupakan pelanggaran berat yang sama sekali tidak ditoleransi di Universitas Mercu Buana, "
                    "dan kamu berhak atas perlindungan penuh tanpa takut ancaman nilai akademik. 🛡️\n\n"
                    "Kasus ini ditangani secara khusus dan tertutup oleh **Satgas PPKS UMB (Pencegahan & Penanganan Kekerasan Seksual)** "
                    "dengan jaminan kerahasiaan identitas tingkat tinggi (*Whistleblower Protection*).\n\n"
                    "**SALURAN PENDAMPINGAN SATGAS PPKS UMB:**\n"
                    "- **Hotline WhatsApp Darurat 24 Jam**: **`0811-9870-7757`**\n"
                    "- **Ruang Aman**: Ruang Layanan Konseling Satgas PPKS (Gedung Rektorat Kampus Meruya Lt. 1)\n"
                    "- **Email Resmi**: `satgas.ppks@mercubuana.ac.id`\n\n"
                    "Kamu juga bisa membuat laporan terproteksi di menu **Kirim Keluhan** (pilih kategori Kasus Sensitif / PPKS). "
                    "Laporan ini langsung dienkripsi dan hanya dapat dibuka oleh konselor Satgas PPKS."
                ),
                detected_biro="PPKS",
                user_tone="panik_marah",
                suggested_followups=[
                    "Apakah identitas saya benar-benar dirahasiakan oleh Satgas PPKS?",
                    "Apakah ada pendampingan psikologis dan hukum gratis untuk korban?"
                ],
                quick_action=ChatQuickAction(
                    type="contact_ppks",
                    label="Hubungi Hotline Satgas PPKS 24 Jam",
                    target_url="https://wa.me/6281198707757",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # =========================================================================
        # 5. SEMANTIC FALLBACK ENGINE (DENSE SEMANTIC 60% + SPARSE LEXICAL 40% < 2ms)
        # =========================================================================
        detected_tone = self._detect_user_tone(query)
        sop_chunks = retrieve_relevant_sop(norm_t, top_k=2)

        if sop_chunks and sop_chunks[0].get("similarity", 0.0) >= 0.12:
            top_chunk = sop_chunks[0]
            biro_code = top_chunk["biro"]
            profile = BIRO_PROFILES.get(biro_code, BIRO_PROFILES["BSP"])
            sec_title = top_chunk.get("section_title", "Ketentuan Layanan Resmi")

            # Variasi pembuka respons berdasarkan nada bicara mahasiswa (Tone Mirroring)
            if detected_tone == "panik_marah":
                para1 = f"Tenang dulu ya, kami paham banget kendala ini bikin kesal dan mengganggu aktivitas perkuliahanmu{loc_str}! 🫂 Jangan panik, kita cari solusinya bersama."
            elif detected_tone == "sarkas":
                para1 = f"Aduh, kebayang banget capek dan geregetannya menghadapi kendala fasilitas ini di kampus{loc_str}! 🏃💨 Kami mohon maaf atas ketidaknyamanan yang kamu alami ya."
            elif detected_tone == "formal":
                para1 = f"Selamat datang. Terkait kendala yang Anda sampaikan di lingkungan Universitas Mercu Buana{loc_str}, berikut informasi penanganan resminya."
            else:
                para1 = f"Halo! Aku paham banget kendala yang lagi kamu alami seputar hal ini di lingkungan kampus{loc_str}. Yuk langsung kita arahkan ke unit yang berwenang!"

            # Paragraf 2: Unit penanggung jawab, lokasi fisik loket/kantor, dan klausul SOP
            para2 = (
                f"Untuk penanganan masalah ini, unit penanggung jawab resminya adalah **{biro_code} ({profile['full_name']})** "
                f"yang berkantor di **{profile['location']}**. Biro ini berwenang menangani {profile['scope_desc']}. "
                f"Berdasarkan SOP resmi UMB terkait *{sec_title}*, laporan yang masuk akan segera diverifikasi dan ditindaklanjuti oleh tim petugas terkait."
            )

            # Paragraf 3: Solusi konkret & jaminan privasi 100% anonim
            para3 = (
                "Biar masalah ini langsung masuk ke antrean penanganan petugas biro hari ini, yuk kirim laporanmu melalui tombol di bawah. "
                "Jangan khawatir soal privasi, di KARMA identitasmu **100% aman dan tersensor secara anonim (*Zero Real PII*)**!"
            )

            reply_text = f"{para1}\n\n{para2}\n\n{para3}"

            return ChatResponse(
                reply=reply_text,
                detected_biro=biro_code,
                user_tone=detected_tone,
                suggested_followups=profile["followups"],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label=profile["action_label"],
                    target_url=profile["target_url"],
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # =========================================================================
        # 6. PANDUAN EKSPLORASI INKLUSIF 11 BIRO RESMI UMB (RESPON RAMAH NON-TEMPLATE)
        # =========================================================================
        return ChatResponse(
            reply=(
                f"Aku paham konteks pertanyaanmu mengenai aktivitas di lingkungan Universitas Mercu Buana{loc_str}.\n\n"
                "Agar penanganannya tepat sasaran dan tuntas, seluruh wewenang di UMB dibagi ke dalam **11 Biro Resmi**:\n"
                "- **BSP** (Gedung C Lt. 1): Fasilitas fisik, AC kelas, lift Menara Tower, toilet, parkir, dan satpam gerbang.\n"
                "- **BAP** (Gedung B Lt. 2): Pengisian KRS portal SIA, kuota kelas paralel, transkrip, sidang, wisuda.\n"
                "- **ULT** (Gedung D Lt. Dasar): Surat aktif kuliah cap basah, legalisir fisik, pengantar riset/magang.\n"
                "- **BPM** (Gedung Rektorat Lt. 3): Kinerja & kedisiplinan dosen, EDOM, transparansi penilaian.\n"
                "- **BTI** (Gedung Rektorat Lt. 2): Server portal SIA, WiFi @UMB-Hotspot, akun SSO, reset password.\n"
                "- **BAK** (Gedung Rektorat Lt. 2): Tagihan SPP/UKT, Virtual Account bank, dispensasi cicilan.\n"
                "- **DITMAWA** (Gedung D Lt. 1): Organisasi mahasiswa (BEM/HIMA/UKM), dana proposal, dispensasi lomba, SKP.\n"
                "- **PPKS** (Ruang Aman / Hotline 24 Jam): Pencegahan & penanganan kekerasan seksual, perundungan, bullying.\n"
                "- **HUMAS** (Gedung Rektorat Lt. 2 R 213): Jadwal wisuda umum, customer care osTicket, informasi publik.\n"
                "- **PERPUS** (Menara Tower Lt. 5-6): Uji Turnitin resmi (toleransi 20-25%), Surat Bebas Perpustakaan (SKBP).\n"
                "- **BKP** (Gedung Doktoral Lt. 1): Konseling psikologis gratis (burnout/stres), bimbingan karir, magang MSIB.\n\n"
                "Bisa kamu ceritakan lebih detail nama gedung, nama mata kuliah, atau kendala spesifik yang sedang dialami? Aku siap bantu arahkan langsung ke loket biro penanggung jawabnya!"
            ),
            detected_biro=None,
            user_tone=detected_tone,
            suggested_followups=[
                "Bagaimana cara membuat keluhan anonim di KARMA?",
                "Di mana loket pengurusan surat aktif kuliah cap basah?",
                "Bagaimana cara mengajukan dispensasi cicilan UKT ke BAK?"
            ],
            quick_action=ChatQuickAction(
                type="create_complaint",
                label="Buka Formulir Pengaduan KARMA",
                target_url="/kirim",
            ),
            session_id=session_id,
            latency_ms=latency_ms,
        )

    async def process_chat(self, request: ChatRequest) -> ChatResponse:
        """
        Alur Utama Pemrosesan Chat Mahasiswa:
        1. Sensor data sensitif (PII Masking) NIM, No HP, Nama pada pesan pengguna.
        2. Susun system instruction lengkap (persona, anti-template, few-shots, grounding UMB).
        3. Format percakapan multi-turn sliding window (maksimal 6 riwayat).
        4. Panggil LLM Provider (Gemini / Mock) dengan temperature 0.45 tanpa disk cache collision.
        5. Ekstraksi respon terstruktur atau jalankan Deep NLP Grounding Engine jika API terganggu.
        """
        start_time = time.perf_counter()

        # 0. Intersepsi Keamanan: Deteksi Serangan Prompt Injection / Jailbreak (T-69 Protocol)
        is_injected, attack_type = detect_prompt_injection(request.message)
        if is_injected:
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            logger.warning(
                f"[SECURITY ALERT] Chatbot mengintersepsi serangan prompt injection: '{attack_type}'"
            )
            return ChatResponse(
                reply=get_defensive_chatbot_response(),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Apa saja wewenang 11 biro resmi di UMB?",
                    "Bagaimana cara membuat keluhan di KARMA?",
                    "Apakah identitas saya aman saat melapor?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Tulis Keluhan Resmi",
                    target_url="/kirim",
                ),
                session_id=request.session_id,
                latency_ms=latency_ms,
            )

        # 1. PII Masking: pastikan privasi mahasiswa terlindungi dari kebocoran
        mask_result = mask_complaint(request.message)
        masked_user_message = mask_result.text_masked
        normalized_query = normalize_query_text(masked_user_message)

        # 2. Dynamic RAG SOP Grounding (Pencarian Vektor Semantik 11 Biro UMB < 20ms)
        rag_context = None
        try:
            sop_chunks = retrieve_relevant_sop(normalized_query, top_k=2)
            if sop_chunks:
                rag_context = format_sop_context_for_prompt(sop_chunks)
        except Exception as rag_err:
            logger.warning(f"Gagal mengambil potongan RAG SOP: {rag_err}, melanjutkan tanpa grounding RAG.")

        # 3. Susun System Instruction & Context dengan injeksi RAG
        system_instruction = self._build_system_instruction(rag_context=rag_context)
        formatted_prompt = self._format_conversation_context(
            current_message=masked_user_message,
            history=request.history,
            max_history=6,
        )

        # 4. Panggil LLM Provider
        try:
            llm_response: LLMResponse = await self.provider.generate(
                prompt=formatted_prompt,
                system_instruction=system_instruction,
                use_cache=False,  # Selalu hasilkan respon dinamis non-templated untuk percakapan interaktif
                prompt_version="chatbot_v2",
                text_masked=masked_user_message,
            )
            raw_content = llm_response.content
            latency_ms = llm_response.latency_ms or int((time.perf_counter() - start_time) * 1000)

            if llm_response.error:
                logger.warning(f"LLM Provider mengembalikan error ({llm_response.error}), mengaktifkan Deep NLP Grounding Engine.")
                return self._smart_knowledge_grounding(
                    query=masked_user_message,
                    session_id=request.session_id,
                    latency_ms=latency_ms,
                )

        except Exception as exc:
            logger.error(f"Gagal memanggil LLM Provider: {exc}, mengaktifkan Deep NLP Grounding Engine.")
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            return self._smart_knowledge_grounding(
                query=masked_user_message,
                session_id=request.session_id,
                latency_ms=latency_ms,
            )

        # 4. Parsing dan kembalikan ChatResponse
        response = self._parse_llm_output(
            raw_content=raw_content,
            session_id=request.session_id,
            latency_ms=latency_ms,
        )
        return response

    def get_starters(self) -> ChatStartersResponse:
        """Mengembalikan daftar starter questions terpopuler untuk landing page."""
        return ChatStartersResponse(
            starters=[
                StarterQuestion(
                    id="intro",
                    label="Apa itu KARMA?",
                    query="Apa itu sistem KARMA dan bagaimana cara kerjanya?",
                    category="Sistem"
                ),
                StarterQuestion(
                    id="fasilitas",
                    label="AC / Fasilitas Rusak",
                    query="AC di kelas ruang D-201 mati dan gerah banget, lapornya ke biro apa?",
                    category="Fasilitas"
                ),
                StarterQuestion(
                    id="akademik",
                    label="KRS & Kuota Kelas",
                    query="Kuota mata kuliah wajib di SIA sudah penuh semua, harus lapor ke mana?",
                    category="Akademik"
                ),
                StarterQuestion(
                    id="privasi",
                    label="Jaminan Privasi",
                    query="Apakah identitas dan NIM saya benar-benar aman dan anonim saat melapor?",
                    category="Keamanan"
                ),
            ]
        )


# Singleton instance service
chat_service = ChatService()
