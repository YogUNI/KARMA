import json
import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.core.config import settings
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
        """Menyusun buffer riwayat percakapan dengan teknik Sliding Window."""
        recent_history = history[-max_history:] if len(history) > max_history else history

        parts = []
        if recent_history:
            parts.append("RIWAYAT PERCAKAPAN SEBELUMNYA:")
            for msg in recent_history:
                sender = "Mahasiswa" if msg.role == "user" else "KARMA Assistant"
                parts.append(f"{sender}: {msg.content}")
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

            return ChatResponse(
                reply=data.get("reply", "Halo! Ada yang bisa aku bantu seputar kampus UMB?"),
                detected_biro=data.get("detected_biro"),
                user_tone=data.get("user_tone", "santai"),
                suggested_followups=data.get("suggested_followups", [
                    "Apa saja wewenang 7 biro di UMB?",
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
                    "Aku siap bantu kamu menganalisis masalah perkuliahan, mencari biro yang berwenang (BSP, BAP, BPM, BTI, BAK, BIMA, PPKS), atau memandu alur pelaporan keluhan secara aman dan 100% anonim.\n\n"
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

        # 3f. Daftar 7 Biro UMB
        if any(w in norm_t for w in ["7 biro", "tujuh biro", "daftar biro", "wewenang biro", "biro apa saja"]):
            return ChatResponse(
                reply=(
                    "Di Universitas Mercu Buana, terdapat **7 Biro Resmi** yang menangani seluruh aspek perkuliahan dan operasional kampus:\n\n"
                    "1. **BSP (Biro Sarana dan Prasarana)**: AC, lift, proyektor, meja kursi, toilet, parkiran motor/mobil, dan pelayanan petugas keamanan/satpam pos gerbang.\n"
                    "2. **BAP (Biro Administrasi Pembelajaran)**: KRS online, penambahan kuota kelas, jadwal bentrok, KHS, transkrip, sidang skripsi, dan wisuda.\n"
                    "3. **BPM (Biro Penjaminan Mutu & Dekanat)**: Kedisiplinan dosen, dosen telat/kosong, transparansi rubrik penilaian, dan etika mengajar di kelas.\n"
                    "4. **BTI (Biro Teknologi Informasi)**: Server portal SIA, jaringan WiFi @UMB-Hotspot/Eduroam, Single Sign-On (SSO), email student, dan e-learning.\n"
                    "5. **BAK (Biro Administrasi Keuangan)**: Biaya kuliah semesteran, tagihan UKT/SPP, Virtual Account Bank, dispensasi cicilan, dan denda.\n"
                    "6. **DITMAWA (Direktorat Kemahasiswaan)**: Organisasi mahasiswa (BEM/HIMA/UKM), pencairan dana proposal kegiatan, surat izin/dispensasi lomba, beasiswa, dan poin SKP.\n"
                    "7. **PPKS (Satgas Pencegahan & Penanganan Kekerasan Seksual)**: Pengaduan pelecehan seksual, kekerasan fisik/verbal, perundungan (bullying), dan intimidasi."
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
        # 4. KELUHAN 7 BIRO RESMI UMB (SCORING-BASED TRIAGE & DEEP GROUNDING)
        # =========================================================================

        # 4.1 Definisi Leksikon Kata Kunci per Biro
        ppks_words = [
            "leceh", "pelecehan", "dilecehkan", "melecehkan", "kekerasan seksual",
            "cabul", "asusila", "catcalling", "sentuh", "disentuh", "menyentuh",
            "pemerkosaan", "relasi kuasa", "pemerasan seksual", "intimidasi",
            "bully", "bullying", "perundungan", "ancaman fisik", "diancam",
            "trauma", "ppks"
        ]
        satpam_words = [
            "satpam", "security", "sekuriti", "petugas keamanan", "pos satpam", "pos gerbang",
            "pos keamanan", "penjaga gerbang", "galak", "membentak", "arogan", "kasar",
            "akses gerbang", "palang gerbang"
        ]
        parkir_words = [
            "parkir", "parkiran", "helm", "karcis", "motor hilang", "lahan parkir",
            "semrawut", "becek parkir", "kehilangan helm"
        ]
        bsp_general_words = [
            "ac", "pendingin", "panas", "gerah", "pengap", "dingin", "bocor",
            "lift", "elevator", "menara", "tower", "tangga",
            "proyektor", "infocus", "hdmi", "vga", "kabel", "mic", "sound", "speaker",
            "kursi", "meja", "bangku", "papan tulis", "spidol", "lampu", "listrik", "colokan", "genset",
            "toilet", "wc", "kamar mandi", "wastafel", "kran", "air mati", "bau", "pesing",
            "kotor", "sampah", "kebersihan", "cleaning", "banjir", "gedung d", "gedung b", "gedung c", "fasilitas"
        ]
        bpm_words = [
            "dosen", "pengajar", "dosen killer", "dosen pengampu", "dosen pembimbing",
            "subjektif", "tidak transparan", "tidak adil", "nilai e", "nilai d", "nilai janggal",
            "tidak masuk", "kosong", "sering bolos", "telat", "terlambat", "tanpa kabar",
            "kelas pengganti", "rps", "silabus", "mutu", "etika mengajar", "diskriminatif",
            "tugas tidak rasional", "tugas numpuk"
        ]
        bti_words = [
            "sia", "portal sia", "siakad", "server", "server down", "error 500", "error 502",
            "error 504", "crash", "sso", "single sign on", "login gagal", "akun terkunci",
            "locked", "password", "reset password", "lupa password", "wifi", "wi-fi",
            "internet", "@umb-hotspot", "umb-hotspot", "eduroam", "koneksi lemot",
            "can't connect", "tidak bisa connect", "email student", "email kampus",
            "@student.mercubuana.ac.id", "elearning", "e-learning", "moodle", "postiga"
        ]
        bap_words = [
            "krs", "kartu rencana studi", "war krs", "isi krs", "revisi krs",
            "kuota", "kelas penuh", "kelas paralel", "paralel", "tambah kuota", "buka kelas",
            "matkul", "mata kuliah", "jadwal", "bentrok", "tabrakan jadwal",
            "khs", "transkrip", "nilai akhir", "ipk", "ips", "sks", "konversi sks",
            "surat aktif", "surat keterangan", "legalisir", "sidang", "skripsi", "tugas akhir",
            "ta", "yudisium", "wisuda", "cuti"
        ]
        bak_words = [
            "ukt", "spp", "biaya", "biaya kuliah", "uang kuliah", "uang semester", "tagihan",
            "bayar", "pembayaran", "virtual account", "va", "va bank", "bca", "mandiri",
            "bni", "bri", "belum lunas", "sudah bayar", "belum sinkron", "status pending",
            "bukti transfer", "dispensasi", "cicilan", "mencicil", "keringanan", "penundaan",
            "denda", "refund"
        ]
        bima_words = [
            "ormawa", "organisasi", "bem", "hima", "ukm", "kegiatan kampus", "acara",
            "dana proposal", "pencairan dana", "anggaran", "pinjam ruangan", "pinjam aula",
            "lomba", "kompetisi", "turnamen", "dispensasi lomba", "surat izin lomba",
            "skp", "satuan kredit partisipasi", "poin skp", "sertifikat", "beasiswa",
            "kip", "kip-k", "kip kuliah", "ditmawa", "birmawa", "kemahasiswaan"
        ]

        # 4.2 Hitung Skor Kecocokan Multi-Kata Kunci (Weighted Scoring)
        bsp_all_words = satpam_words + parkir_words + bsp_general_words

        scores = {
            "PPKS": sum(norm_t.count(w) for w in ppks_words) + (10 if any(w in norm_t for w in ["leceh", "pelecehan", "dilecehkan", "kekerasan seksual", "cabul", "intimidasi", "bully", "ppks"]) else 0),
            "BTI": sum(norm_t.count(w) for w in bti_words) + (5 if any(w in norm_t for w in ["server", "error 500", "bad gateway", "wifi", "eduroam", "login gagal", "akun terkunci", "sso"]) else 0),
            "BAK": sum(norm_t.count(w) for w in bak_words) + (5 if any(w in norm_t for w in ["ukt", "spp", "virtual account", "va bank", "dispensasi cicilan", "biaya kuliah", "uang semester"]) else 0),
            "BPM": sum(norm_t.count(w) for w in bpm_words) + (5 if any(w in norm_t for w in ["dosen", "dosen killer", "nilai e", "subjektif", "tidak transparan", "dosen kosong", "dosen telat"]) else 0),
            "BSP": sum(norm_t.count(w) for w in bsp_all_words) + (5 if any(w in norm_t for w in ["satpam", "security", "pos gerbang", "parkir", "lift", "toilet", "proyektor", "panas", "ac mati"]) else 0),
            "BAP": sum(norm_t.count(w) for w in bap_words) + (5 if any(w in norm_t for w in ["kuota", "kelas paralel", "jadwal bentrok", "transkrip", "skripsi", "yudisium", "wisuda"]) else 0),
            "BIMA": sum(norm_t.count(w) for w in bima_words) + (5 if any(w in norm_t for w in ["ormawa", "bem", "hima", "ukm", "dana proposal", "dispensasi lomba", "skp", "beasiswa"]) else 0),
        }

        best_biro = max(scores, key=scores.get)
        best_score = scores[best_biro]

        # 4.3 Konstruksi Respons Berdasarkan Biro Terbaik
        if best_score > 0:
            if best_biro == "PPKS":
                return ChatResponse(
                    reply=(
                        "Kami menegaskan bahwa **kamu berhak merasa aman di kampus UMB dan kamu tidak sendirian**. Tindakan tersebut sama sekali tidak dibenarkan, dan kamu berhak mendapatkan keadilan serta perlindungan penuh. 🛡️\n\n"
                        "Kasus ini ditangani secara khusus, tertutup, dan berkeadilan oleh **Satgas PPKS UMB (Pencegahan & Penanganan Kekerasan Seksual)** dengan jaminan kerahasiaan identitas total (*Whistleblower Protection*).\n\n"
                        "**SALURAN PENDAMPINGAN DARURAT SATGAS PPKS UMB:**\n"
                        "- **Hotline WhatsApp Siaga 24 Jam**: **`0811-9870-7757`**\n"
                        "- **Email Resmi**: `satgas.ppks@mercubuana.ac.id`\n"
                        "- **Ruang Konseling & Advokasi**: Gedung Rektorat Kampus Meruya Lt. 1\n\n"
                        "Kamu juga bisa membuat laporan kategori Kasus Sensitif di menu **Kirim Keluhan**. Laporan ini hanya dapat diakses secara tertutup oleh Satgas PPKS tanpa bisa dilihat oleh pihak biro lain."
                    ),
                    detected_biro="PPKS",
                    user_tone="panik_marah",
                    suggested_followups=[
                        "Apakah identitas saya benar-benar dirahasiakan oleh Satgas PPKS?",
                        "Apakah ada pendampingan hukum dan psikologis gratis dari kampus?"
                    ],
                    quick_action=ChatQuickAction(
                        type="contact_ppks",
                        label="Hubungi Hotline Satgas PPKS",
                        target_url="https://wa.me/6281198707757",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

            elif best_biro == "BTI":
                return ChatResponse(
                    reply=(
                        "Untuk kendala teknis infrastruktur digital kampus—seperti **server portal SIA down/error 500 saat war KRS, koneksi WiFi @UMB-Hotspot/Eduroam lemot, atau akun SSO terkunci**—biro penanggung jawab resminya adalah **BTI (Biro Teknologi Informasi)**.\n\n"
                        "**Langkah cepat yang bisa kamu lakukan:**\n"
                        "1. Buat tiket laporan di menu **Kirim Keluhan** pada kategori IT (**BTI**) sebagai bukti resmi (*timestamp*) adanya kendala sistem (sangat berguna jika tenggat KRS/tugas terlewati gara-gara server error).\n"
                        "2. Jika akun email student atau portal SIA terkunci, tim helpdesk BTI akan memverifikasi dan mereset kredensial akunmu."
                    ),
                    detected_biro="BTI",
                    user_tone="santai",
                    suggested_followups=[
                        "Bagaimana prosedur reset akun SSO jika lupa password?",
                        "Apakah ada perpanjangan waktu pengisian KRS jika server SIA down?"
                    ],
                    quick_action=ChatQuickAction(
                        type="create_complaint",
                        label="Lapor Kendala IT ke BTI",
                        target_url="/kirim?biro=BTI",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

            elif best_biro == "BPM":
                return ChatResponse(
                    reply=(
                        "Kekhawatiranmu sangat wajar dan bisa dipahami banget. Masalah transparansi nilai, etika mengajar, atau dosen yang sering tidak hadir memang isu krusial yang bikin mahasiswa serba salah. 😟\n\n"
                        "Untuk evaluasi kinerja pengajaran, transparansi nilai, kesesuaian materi silabus/RPS, dan kedisiplinan kehadiran dosen, unit penanggung jawab resminya adalah **BPM (Biro Penjaminan Mutu & Dekanat Fakultas)**.\n\n"
                        "**Jaminan Perlindungan di KARMA:**\n"
                        "- **Identitasmu 100% Anonim**: Nama dan NIM kamu otomatis disensor oleh masking engine sebelum laporan dibaca oleh tim BPM/Dekanat. Dosen tidak akan pernah mengetahui siapa yang melapor.\n"
                        "- **Tips pelaporan**: Sebutkan nama mata kuliah, kelas paralel, dan fakta pendukung (misal: presensi kehadiran di SIA selalu hadir, riwayat submit tugas di e-learning Moodle) agar BPM dapat melakukan audit mutu secara objektif."
                    ),
                    detected_biro="BPM",
                    user_tone="santai",
                    suggested_followups=[
                        "Bagaimana cara membuktikan nilai yang tidak transparan ke BPM?",
                        "Apakah BPM berwenang meminta dosen merevisi nilai akhir?"
                    ],
                    quick_action=ChatQuickAction(
                        type="create_complaint",
                        label="Laporkan Kendala Dosen ke BPM",
                        target_url="/kirim?biro=BPM",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

            elif best_biro == "BAK":
                return ChatResponse(
                    reply=(
                        "Mengenai urusan pembiayaan kuliah—seperti **status pembayaran UKT/SPP belum sinkron di portal SIA, nomor Virtual Account (VA) Bank mitra tidak aktif, atau permohonan dispensasi cicilan pembayaran**—biro penanggung jawab resminya adalah **BAK (Biro Administrasi Keuangan)** UMB.\n\n"
                        "**Prosedur pengajuannya lewat KARMA:**\n"
                        "1. Masuk ke menu **Kirim Keluhan** (kategori Keuangan / **BAK**).\n"
                        "2. Lampirkan bukti pembayaran (struk m-banking) atau jelaskan skema dispensasi cicilan yang diajukan.\n"
                        "3. Tim BAK akan memverifikasi dan memperbarui status keuangan di portal SIA."
                    ),
                    detected_biro="BAK",
                    user_tone="santai",
                    suggested_followups=[
                        "Kapan batas akhir pengajuan dispensasi cicilan UKT?",
                        "Bagaimana jika nomor Virtual Account belum terbit di portal?"
                    ],
                    quick_action=ChatQuickAction(
                        type="create_complaint",
                        label="Ajukan ke Biro Keuangan (BAK)",
                        target_url="/kirim?biro=BAK",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

            elif best_biro == "BSP":
                # Bedakan respon khusus satpam, parkir, atau fasilitas fisik umum
                if any(w in norm_t for w in satpam_words):
                    return ChatResponse(
                        reply=(
                            "Kalau keluhanmu terkait **petugas keamanan kampus (satpam)**—seperti sikap yang tidak ramah, nada bicara membentak di pos gerbang, atau perlakuan arogan saat penertiban akses—biro penanggung jawab resminya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                            "Di lingkungan UMB, operasional fasilitas umum, tata kelola area parkir, serta ketertiban pos gerbang (termasuk vendor keamanan) berada langsung di bawah koordinasi operasional BSP.\n\n"
                            f"**Biar aspirasimu efektif ditindaklanjuti{loc_str}:**\n"
                            "1. Buka menu **Kirim Keluhan** dan pilih kategori Fasilitas (**BSP**).\n"
                            "2. Tuliskan kronologi singkat, lokasi pos gerbang (misal: *Pos Gerbang Utama Meruya*, *Pos Parkir Belakang*, atau *Gerbang Kranggan*), serta perkiraan jam kejadian.\n"
                            "3. **Keamanan Identitas**: Sistem KARMA menerapkan perlindungan sensor otomatis (*PII Masking* 100% anonim), jadi nama dan NIM kamu tidak akan pernah disebarkan ke pihak petugas pos."
                        ),
                        detected_biro="BSP",
                        user_tone="santai",
                        suggested_followups=[
                            "Apakah satpam bisa tahu identitas mahasiswa yang melapor?",
                            "Berapa lama laporan pos keamanan biasanya ditindaklanjuti BSP?"
                        ],
                        quick_action=ChatQuickAction(
                            type="create_complaint",
                            label="Sampaikan Aspirasi ke BSP",
                            target_url="/kirim?biro=BSP",
                        ),
                        session_id=session_id,
                        latency_ms=latency_ms,
                    )
                elif any(w in norm_t for w in parkir_words):
                    return ChatResponse(
                        reply=(
                            "Terkait permasalahan **area parkir kampus**—seperti penataan motor/mobil yang semrawut, jalanan parkir becek, kehilangan helm, atau kendala sistem karcis parkir—unit penanggung jawabnya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                            f"**Langkah penanganan melalui KARMA{loc_str}:**\n"
                            "1. Masuk ke menu **Kirim Keluhan** pada kategori Fasilitas (**BSP**).\n"
                            "2. Sebutkan area parkir spesifik (misal: *Parkir Motor Barat Meruya* atau *Area Parkir Mobil Belakang*).\n"
                            "3. Laporanmu akan langsung didisposisikan ke tim tata kelola sarana prasarana untuk penertiban dan evaluasi pengawasan CCTV."
                        ),
                        detected_biro="BSP",
                        user_tone="santai",
                        suggested_followups=[
                            "Bagaimana prosedur klaim ganti rugi helm hilang di parkiran UMB?",
                            "Berapa hari estimasi penertiban area parkir oleh BSP?"
                        ],
                        quick_action=ChatQuickAction(
                            type="create_complaint",
                            label="Lapor Masalah Parkir ke BSP",
                            target_url="/kirim?biro=BSP",
                        ),
                        session_id=session_id,
                        latency_ms=latency_ms,
                    )
                else:
                    return ChatResponse(
                        reply=(
                            f"Untuk keluhan fasilitas fisik kampus{loc_str}—seperti **AC ruangan mati/kurang dingin/bocor, lift Gedung Menara Tower macet, proyektor buram/mati, meja-kursi rusak, hingga kebersihan toilet**—biro penanggung jawab resminya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                            "**Langkah pelaporan cepat agar teknisi segera meluncur:**\n"
                            "1. Masuk ke menu **Kirim Keluhan** (kategori Fasilitas / **BSP**).\n"
                            "2. Cantumkan nama gedung dan nomor ruangan secara spesifik (misal: *Ruang D-201* atau *Menara Tower Lt. 4*).\n"
                            "3. Laporanmu 100% anonim dan teknisi BSP akan menerima tiket perbaikan prioritas fasilitas."
                        ),
                        detected_biro="BSP",
                        user_tone="santai",
                        suggested_followups=[
                            "Berapa lama teknisi BSP biasanya datang memperbaiki?",
                            "Bagaimana cara mengecek apakah laporan fasilitas sudah selesai dikerjakan?"
                        ],
                        quick_action=ChatQuickAction(
                            type="create_complaint",
                            label="Lapor Fasilitas ke BSP",
                            target_url="/kirim?biro=BSP",
                        ),
                        session_id=session_id,
                        latency_ms=latency_ms,
                    )

            elif best_biro == "BAP":
                return ChatResponse(
                    reply=(
                        "Untuk urusan **pengisian KRS online, kuota kelas paralel yang habis di portal SIA, jadwal kuliah bentrok, hingga transkrip nilai akademik**, unit penanggung jawab resminya adalah **BAP (Biro Administrasi Pembelajaran)** berkoordinasi dengan Program Studi.\n\n"
                        "**Solusi taktis yang bisa kamu lakukan:**\n"
                        "1. Ajukan permohonan pembukaan kuota kelas tambahan melalui menu **Kirim Keluhan** (pilih kategori Akademik / **BAP**).\n"
                        "2. Cantumkan kode mata kuliah, nama mata kuliah, dan kelas paralel yang diinginkan.\n"
                        "3. BAP biasanya akan berkoordinasi dengan Kaprodi untuk membuka kelas paralel baru jika terdapat antrean mahasiswa yang membutuhkan."
                    ),
                    detected_biro="BAP",
                    user_tone="santai",
                    suggested_followups=[
                        "Kapan batas akhir masa perubahan jadwal dan pengisian KRS?",
                        "Berapa hari proses penambahan kuota kelas paralel oleh BAP?"
                    ],
                    quick_action=ChatQuickAction(
                        type="create_complaint",
                        label="Ajukan Permohonan ke BAP",
                        target_url="/kirim?biro=BAP",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

            elif best_biro == "BIMA":
                return ChatResponse(
                    reply=(
                        "Untuk urusan kemahasiswaan—seperti **pencairan dana proposal ormawa (BEM/HIMA/UKM), penerbitan surat dispensasi lomba tingkat regional/nasional, verifikasi poin SKP, serta beasiswa prestasi/KIP-Kuliah**—unit penanggung jawab resminya adalah **DITMAWA (Direktorat Kemahasiswaan)** UMB.\n\n"
                        "Kamu bisa mengajukan laporan atau koordinasi berkas melalui menu **Kirim Keluhan** (kategori Kemahasiswaan / **DITMAWA**).\n"
                        "Tim DITMAWA akan meninjau berkas administrasi dan memberikan balasan resmi terkait jadwal pencairan atau surat pengantar lomba."
                    ),
                    detected_biro="BIMA",
                    user_tone="santai",
                    suggested_followups=[
                        "Berapa hari proses verifikasi proposal dana kegiatan oleh DITMAWA?",
                        "Bagaimana cara klaim poin SKP untuk sertifikat lomba?"
                    ],
                    quick_action=ChatQuickAction(
                        type="create_complaint",
                        label="Lapor ke Ditmawa (Kemahasiswaan)",
                        target_url="/kirim?biro=BIMA",
                    ),
                    session_id=session_id,
                    latency_ms=latency_ms,
                )

        # =========================================================================
        # 5. FALLBACK INTERAKTIF CERDAS (TIDAK PERNAH MENGULANG DEFAULT KAKU)
        # =========================================================================
        # Bila input user adalah pertanyaan unik seputar kampus namun belum spesifik ke 1 biro:
        return ChatResponse(
            reply=(
                f"Aku paham konteks pertanyaanmu mengenai hal tersebut di lingkungan Universitas Mercu Buana{loc_str}.\n\n"
                "Biar penanganannya tepat sasaran dan tuntas, permasalahan di UMB dibagi ke dalam wewenang 7 biro:\n"
                "- **BSP**: Fasilitas fisik ruang kelas, AC, lift, kebersihan, parkir, dan satpam pos gerbang.\n"
                "- **BAP**: Urusan KRS, kuota kelas paralel, jadwal kuliah, transkrip, dan kelulusan.\n"
                "- **BPM**: Kinerja dosen, transparansi nilai, dan evaluasi mutu perkuliahan.\n"
                "- **BTI**: Portal SIA, WiFi kampus, akun SSO, dan sistem IT.\n"
                "- **BAK**: Biaya kuliah, UKT, Virtual Account, dan dispensasi cicilan.\n"
                "- **BIMA**: Ormawa, dana proposal, dispensasi lomba, SKP, dan beasiswa.\n"
                "- **PPKS**: Penanganan pelecehan seksual, bullying, dan perlindungan korban.\n\n"
                "Bisa kamu ceritakan lebih detail nama gedung, nama mata kuliah, atau kendala spesifik yang kamu alami? Aku siap bantu arahkan langsung ke biro terkait!"
            ),
            detected_biro=None,
            user_tone="santai",
            suggested_followups=[
                "Bagaimana cara membuat keluhan anonim di KARMA?",
                "Biro mana yang menangani masalah fasilitas di kampus UMB?",
                "Bagaimana cara mengajukan keringanan biaya kuliah ke BAK?"
            ],
            quick_action=ChatQuickAction(
                type="create_complaint",
                label="Buka Formulir Pengaduan",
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
