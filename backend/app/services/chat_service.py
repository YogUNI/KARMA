import json
import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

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

logger = logging.getLogger(__name__)

# Direktori dasar prompt & knowledge
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
PROMPTS_DIR = ROOT_DIR / "prompts"
KNOWLEDGE_DIR = PROMPTS_DIR / "knowledge"


class ChatService:
    """
    Service Engine untuk Asisten Chatbot AI KARMA ("Sobat Kampus UMB").
    Menangani injeksi prompt, few-shot in-context learning, sanitasi PII (masking),
    sliding-window buffer, pemanggilan LLM Gemini API (temp 0.45),
    serta parsing JSON tangguh bergaransi anti-halusinasi dan Smart Local Knowledge Fallback.
    """

    def __init__(self, provider: Optional[LLMProvider] = None):
        # Gunakan temperature 0.45 agar natural, non-templated, setara Claude/ChatGPT
        self.provider = provider or get_llm_provider(temperature=0.45)
        self._prompt_template: Optional[str] = None
        self._faq_knowledge: Optional[str] = None
        self._fewshot_examples: Optional[List[Dict[str, Any]]] = None

    def _load_prompt_template(self) -> str:
        """Memuat instruksi sistem utama dari prompts/chatbot_v1.txt."""
        if self._prompt_template is None:
            prompt_path = PROMPTS_DIR / "chatbot_v1.txt"
            if prompt_path.exists():
                self._prompt_template = prompt_path.read_text(encoding="utf-8")
            else:
                logger.warning(f"File {prompt_path} tidak ditemukan, menggunakan instruksi default.")
                self._prompt_template = (
                    "Kamu adalah KARMA AI Assistant resmi Universitas Mercu Buana. "
                    "Bantu mahasiswa memahami sistem KARMA dan 7 biro UMB (BSP, BAP, BPM, BTI, BAK, BIMA, PPKS). "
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
        """Memuat exemplar multi-turn few-shot dari chatbot_fewshot_v1.json."""
        if self._fewshot_examples is None:
            fewshot_path = PROMPTS_DIR / "chatbot_fewshot_v1.json"
            if fewshot_path.exists():
                try:
                    self._fewshot_examples = json.loads(fewshot_path.read_text(encoding="utf-8"))
                except Exception as e:
                    logger.error(f"Gagal mem-parsing chatbot_fewshot_v1.json: {e}")
                    self._fewshot_examples = []
            else:
                self._fewshot_examples = []
        return self._fewshot_examples

    def _build_system_instruction(self) -> str:
        """Menggabungkan instruksi persona, aturan anti-template, few-shot exemplars, dan knowledge FAQ UMB."""
        base_prompt = self._load_prompt_template()
        faq_json = self._load_faq_knowledge()
        fewshots = self._load_fewshots()

        fewshots_str = ""
        if fewshots:
            fewshots_str = (
                f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"CONTOH PERCAKAPAN IDEAL (FEW-SHOT IN-CONTEXT LEARNING):\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{json.dumps(fewshots, ensure_ascii=False, indent=2)}\n"
            )

        system_instruction = (
            f"{base_prompt}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"BASIS PENGETAHUAN RESMI KARMA & KAMPUS UMB (TRUTH GROUNDING):\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{faq_json}\n"
            f"{fewshots_str}"
        )
        return system_instruction

    def _format_conversation_context(
        self,
        current_message: str,
        history: List[ChatMessage],
        max_history: int = 6
    ) -> str:
        """
        Menyusun buffer riwayat percakapan dengan teknik Sliding Window (maksimal 6 pesan terakhir)
        agar hemat kuota token dan menjaga fokus konteks.
        """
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
        """
        Parsing respon LLM ke skema Pydantic ChatResponse dengan perlindungan fallback cerdas.
        """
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
            logger.warning(f"Gagal mem-parsing JSON respon LLM ({e}), beralih ke fallback cerdas.")
            inferred_biro = self._infer_biro_from_text(raw_content)
            quick_action = None
            if inferred_biro:
                quick_action = ChatQuickAction(
                    type="create_complaint",
                    label=f"Lapor ke {inferred_biro} Sekarang",
                    target_url=f"/kirim?biro={inferred_biro}",
                )

            return ChatResponse(
                reply=raw_content.strip() or "Halo! Aku KARMA AI Assistant. Ada kendala seputar kampus UMB yang bisa aku bantu?",
                detected_biro=inferred_biro,
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana cara membuat laporan baru di KARMA?",
                    "Biro apa yang berwenang menangani masalah saya?"
                ],
                quick_action=quick_action,
                session_id=session_id,
                latency_ms=latency_ms,
            )

    def _infer_biro_from_text(self, text: str) -> Optional[str]:
        """Heuristik cadangan untuk mendeteksi biro jika JSON parsing mengalami anomali."""
        t = text.lower()
        if any(w in t for w in ["pelecehan", "kekerasan seksual", "ppks", "cabul", "intimidasi", "bullying"]):
            return "PPKS"
        if any(w in t for w in ["satpam", "security", "sekuriti", "pos gerbang", "parkir", "ac ", "lift", "toilet", "proyektor", "kursi", "meja", "gedung d", "menara"]):
            return "BSP"
        if any(w in t for w in ["krs", "kuota", "khs", "transkrip", "jadwal kuliah", "sidang", "skripsi", "yudisium"]):
            return "BAP"
        if any(w in t for w in ["dosen", "pengampu", "telat", "tidak masuk", "silabus", "rps", "nilai tidak keluar"]):
            return "BPM"
        if any(w in t for w in ["wifi", "internet", "sso", "portal sia", "server down", "email student", "reset password"]):
            return "BTI"
        if any(w in t for w in ["ukt", "spp", "biaya kuliah", "virtual account", "va bank", "cicilan", "dispensasi"]):
            return "BAK"
        if any(w in t for w in ["bem", "hima", "ukm", "ormawa", "dana kegiatan", "skp", "beasiswa", "dispensasi lomba"]):
            return "BIMA"
        return None

    def _smart_knowledge_fallback(self, query: str, session_id: str, latency_ms: int) -> ChatResponse:
        """
        Smart Local Knowledge Fallback:
        Jika API cloud LLM mengalami kendala jaringan atau timeout, fungsi ini mengekstraksi
        jawaban organik dan kontekstual dari basis pengetahuan UMB tanpa menampilkan pesan error kaku.
        """
        t = query.lower()

        # 1. Out-of-Scope (OOS) Refusal
        oos_keywords = [
            "resep", "masak", "goreng", "pacar", "gebetan", "jodoh", "cinta", "sayang",
            "kodingan python", "script python", "buat game", "bikin web", "politik",
            "presiden", "pemilu", "cuaca hari ini"
        ]
        if any(kw in t for kw in oos_keywords):
            return ChatResponse(
                reply=(
                    "Wahahaha, kalau urusan resep masakan, kodingan di luar kampus, atau curhat asmara itu di luar yurisdiksi radar aku nih hehe. 😅\n\n"
                    "Sebagai **KARMA AI Assistant**, fokus utamaku adalah mendampingi civitas akademika Universitas Mercu Buana (UMB) dalam menyelesaikan berbagai kendala perkuliahan dan operasional kampus—seperti fasilitas fisik kelas, pelayanan satpam gerbang, server SIA yang ngedrop, masalah kuota KRS, transparansi nilai dosen, hingga urusan UKT dan sistem KARMA.\n\n"
                    "Ada kendala atau aspirasi seputar kampus UMB yang lagi mau kamu selesaikan bareng aku?"
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Apa saja wewenang 7 biro di UMB?",
                    "Bagaimana cara membuat laporan anonim di KARMA?"
                ],
                quick_action=None,
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 2. Satpam & Petugas Keamanan Pos Gerbang (BSP)
        if any(kw in t for kw in ["satpam", "security", "sekuriti", "penjaga gerbang", "pos satpam", "pos gerbang", "pos keamanan"]):
            return ChatResponse(
                reply=(
                    "Kalau keluhanmu terkait **petugas keamanan kampus (satpam)**—seperti sikap yang kurang ramah, nada bicara membentak di pos gerbang, atau perlakuan arogan saat penertiban akses—biro penanggung jawab resminya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                    "Di lingkungan UMB, operasional fasilitas umum, tata kelola area parkir, serta ketertiban pos gerbang (termasuk vendor keamanan) berada langsung di bawah koordinasi operasional BSP.\n\n"
                    "**Biar aspirasimu cepat dan tepat sasaran ditindaklanjuti:**\n"
                    "1. Buka menu **Kirim Keluhan** dan pilih kategori Fasilitas (**BSP**).\n"
                    "2. Tuliskan kronologi singkat, lokasi pos gerbang (misal: *Gerbang Utama Meruya* atau *Pos Parkir Belakang*), serta perkiraan jam kejadian.\n"
                    "3. Jangan khawatir soal identitas: sistem KARMA **100% menyensor data pribadimu (anonim)**, sehingga kamu aman dari intimidasi pihak mana pun."
                ),
                detected_biro="BSP",
                user_tone="santai",
                suggested_followups=[
                    "Apakah satpam bisa tahu identitas yang melapor?",
                    "Berapa lama laporan pos keamanan ditindaklanjuti BSP?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Sampaikan Aspirasi ke BSP",
                    target_url="/kirim?biro=BSP",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 3. Parkir & Ketertiban Lahan (BSP)
        if any(kw in t for kw in ["parkir", "parkiran", "helm", "karcis", "motor hilang"]):
            return ChatResponse(
                reply=(
                    "Terkait permasalahan **area parkir kampus**—seperti penataan motor/mobil yang semrawut, jalanan parkir becek, kehilangan helm, atau kendala sistem karcis—unit penanggung jawabnya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                    "Kamu bisa langsung menyampaikan aspirasi melalui KARMA:\n"
                    "1. Masuk ke menu **Kirim Keluhan** pada kategori Fasilitas (**BSP**).\n"
                    "2. Sebutkan area parkir spesifik (misal: Parkir Motor Barat Kampus Meruya).\n"
                    "3. Laporanmu akan langsung didisposisikan ke tim penata fasilitas BSP untuk penertiban lapangan."
                ),
                detected_biro="BSP",
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana SOP ganti rugi helm hilang di parkiran UMB?",
                    "Berapa lama teknisi BSP merespons laporan fasilitas?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Lapor Masalah Parkir ke BSP",
                    target_url="/kirim?biro=BSP",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 4. Dosen & Mutu Perkuliahan (BPM)
        if any(kw in t for kw in ["dosen", "dosen killer", "nilai", "subjektif", "rps", "silabus", "tidak masuk", "kosong", "telat"]):
            return ChatResponse(
                reply=(
                    "Kekhawatiranmu sangat bisa dipahami. Masalah transparansi nilai dan kedisiplinan mengajar dosen memang isu sensitif yang bikin mahasiswa serba salah. 😟\n\n"
                    "Untuk evaluasi kinerja pengajaran, transparansi rubrik penilaian, dan etika dosen di kelas, unit penanggung jawab resminya adalah **BPM (Biro Penjaminan Mutu & Dekanat Fakultas)**.\n\n"
                    "BPM bertugas mengaudit kesesuaian perkuliahan dengan silabus/RPS serta menindaklanjuti anomali penilaian secara objektif.\n\n"
                    "**Jaminan Perlindungan di KARMA:**\n"
                    "- Nama dan NIM kamu **100% otomatis disensor** oleh masking engine sebelum laporan dibaca oleh tim BPM/Dekanat. Dosen tidak akan pernah mengetahui identitas pelapor.\n"
                    "- **Tips pelaporan**: Sebutkan nama mata kuliah, kelas paralel, dan fakta konkret (misal: riwayat tugas di e-learning atau bukti kehadiran di SIA) agar verifikasi mutu berjalan kuat."
                ),
                detected_biro="BPM",
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana cara membuktikan nilai tidak transparan ke BPM?",
                    "Apakah BPM bisa merevisi nilai yang janggal?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Laporkan Kendala Dosen ke BPM",
                    target_url="/kirim?biro=BPM",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 5. KRS & Administrasi Perkuliahan (BAP)
        if any(kw in t for kw in ["krs", "kuota", "matkul", "jadwal bentrok", "transkrip", "khs", "sidang", "skripsi", "yudisium", "wisuda"]):
            return ChatResponse(
                reply=(
                    "Untuk urusan **pengisian KRS online, kuota kelas paralel yang habis di portal SIA, jadwal kuliah bentrok, hingga transkrip nilai akademik**, unit penanggung jawab resminya adalah **BAP (Biro Administrasi Pembelajaran)** berkoordinasi dengan Program Studi.\n\n"
                    "**Solusi taktis yang bisa kamu lakukan:**\n"
                    "1. Ajukan permohonan pembukaan kuota kelas tambahan melalui menu **Kirim Keluhan** (pilih kategori Akademik / **BAP**).\n"
                    "2. Cantumkan kode mata kuliah, nama mata kuliah, dan kelas paralel yang diinginkan.\n"
                    "3. BAP biasanya akan berkoordinasi dengan Kaprodi untuk membuka kelas paralel baru jika peminatnya banyak."
                ),
                detected_biro="BAP",
                user_tone="santai",
                suggested_followups=[
                    "Kapan batas akhir perubahan jadwal KRS?",
                    "Berapa hari proses penambahan kuota kelas paralel?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Ajukan Permohonan ke BAP",
                    target_url="/kirim?biro=BAP",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 6. Server SIA & IT Campus (BTI)
        if any(kw in t for kw in ["server", "sia", "portal", "wifi", "eduroam", "hotspot", "sso", "password", "email student", "error 500", "down"]):
            return ChatResponse(
                reply=(
                    "Untuk kendala teknis infrastruktur digital kampus—seperti **server portal SIA down/error 500 saat pengisian KRS, koneksi WiFi @UMB-Hotspot/Eduroam yang lemot, atau akun SSO terkunci**—biro penanggung jawab resminya adalah **BTI (Biro Teknologi Informasi)**.\n\n"
                    "**Langkah cepat:**\n"
                    "1. Buat tiket laporan di menu **Kirim Keluhan** pada kategori IT (**BTI**) sebagai bukti resmi (*timestamp*) adanya kendala sistem.\n"
                    "2. Jika akun email student atau portal SIA terkunci, tim helpdesk BTI akan memverifikasi dan mereset kredensial akunmu."
                ),
                detected_biro="BTI",
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana prosedur reset akun SSO jika lupa password?",
                    "Apakah ada kompensasi waktu KRS jika server SIA down?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Lapor Kendala IT ke BTI",
                    target_url="/kirim?biro=BTI",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 7. Biaya Kuliah & UKT (BAK)
        if any(kw in t for kw in ["ukt", "spp", "biaya kuliah", "virtual account", "va bank", "cicilan", "dispensasi", "denda", "bayar"]):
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

        # 8. Ormawa, Beasiswa & SKP (BIMA)
        if any(kw in t for kw in ["bem", "hima", "ukm", "ormawa", "dana proposal", "lomba", "dispensasi lomba", "skp", "beasiswa", "kip"]):
            return ChatResponse(
                reply=(
                    "Untuk urusan kemahasiswaan—seperti **pencairan dana proposal ormawa (BEM/HIMA/UKM), penerbitan surat dispensasi lomba tingkat regional/nasional, verifikasi poin SKP, serta beasiswa prestasi/KIP-Kuliah**—biro penanggung jawab resminya adalah **BIMA (Biro Kemahasiswaan)** UMB.\n\n"
                    "Kamu bisa mengajukan laporan atau koordinasi berkas melalui menu **Kirim Keluhan** (kategori Kemahasiswaan / **BIMA**)."
                ),
                detected_biro="BIMA",
                user_tone="santai",
                suggested_followups=[
                    "Berapa hari proses verifikasi proposal dana kegiatan oleh BIMA?",
                    "Bagaimana cara klaim poin SKP untuk sertifikat lomba?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Lapor ke Kemahasiswaan (BIMA)",
                    target_url="/kirim?biro=BIMA",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 9. Kasus Sensitif & Perlindungan Korban (PPKS)
        if any(kw in t for kw in ["pelecehan", "kekerasan seksual", "ppks", "cabul", "intimidasi", "bullying", "ancaman fisik"]):
            return ChatResponse(
                reply=(
                    "Kami menegaskan bahwa **kamu berhak merasa aman di kampus UMB dan kamu tidak sendirian**. Kasus kekerasan seksual, pelecehan fisik/verbal, perundungan (*bullying*), dan intimidasi ditangani secara tertutup dan berkeadilan oleh **Satgas PPKS UMB (Pencegahan & Penanganan Kekerasan Seksual)**.\n\n"
                    "**SALURAN PENDAMPINGAN RESMI SATGAS PPKS UMB:**\n"
                    "- **Hotline WhatsApp Siaga 24 Jam**: **`0811-9870-7757`**\n"
                    "- **Email Resmi**: `satgas.ppks@mercubuana.ac.id`\n"
                    "- **Ruang Konseling & Advokasi**: Gedung Rektorat Kampus Meruya Lt. 1\n\n"
                    "Identitasmu dijamin 100% aman dan terlindungi."
                ),
                detected_biro="PPKS",
                user_tone="panik_marah",
                suggested_followups=[
                    "Apakah identitas saya benar-benar aman jika melapor ke PPKS?",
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

        # 10. AC, Toilet, Lift & Fasilitas Umum (BSP)
        if any(kw in t for kw in ["ac", "lift", "proyektor", "kursi", "meja", "toilet", "kotor", "bau", "rusak", "bocor", "menara", "gedung"]):
            return ChatResponse(
                reply=(
                    "Untuk keluhan fasilitas fisik kampus—seperti **AC ruangan mati/kurang dingin/bocor, lift Gedung Menara Tower macet, proyektor mati, meja-kursi rusak, hingga kebersihan toilet**—biro penanggung jawab resminya adalah **BSP (Biro Sarana dan Prasarana)** UMB.\n\n"
                    "**Langkah pelaporan cepat:**\n"
                    "1. Masuk ke menu **Kirim Keluhan** (kategori Fasilitas / **BSP**).\n"
                    "2. Cantumkan nama gedung dan nomor ruangan secara spesifik (misal: *Ruang D-201* atau *Menara Tower Lt. 4*).\n"
                    "3. Teknisi BSP akan langsung menerima tiket disposisi untuk perbaikan."
                ),
                detected_biro="BSP",
                user_tone="santai",
                suggested_followups=[
                    "Berapa lama teknisi BSP biasanya datang memperbaiki?",
                    "Gimana cara lacak status perbaikan fasilitas?"
                ],
                quick_action=ChatQuickAction(
                    type="create_complaint",
                    label="Lapor Fasilitas ke BSP",
                    target_url="/kirim?biro=BSP",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 11. Cek Status Tiket
        if any(kw in t for kw in ["status", "lacak", "tiket", "kode tiket", "cek tiket"]):
            return ChatResponse(
                reply=(
                    "Untuk memantau perkembangan penanganan keluhanmu secara *real-time*, kamu bisa langsung menggunakan fitur **Lacak Tiket** di KARMA.\n\n"
                    "Caranya sangat mudah:\n"
                    "1. Siapkan 8-karakter **Kode Tiket** resmi yang kamu peroleh saat mengirim keluhan (contoh format: `KRM-8A2F`).\n"
                    "2. Buka menu **Cek Status** (`/status`).\n"
                    "3. Masukkan kode tersebut untuk melihat riwayat disposisi biro dan membaca balasan resmi perbaikan."
                ),
                detected_biro=None,
                user_tone="santai",
                suggested_followups=[
                    "Bagaimana jika saya lupa atau kehilangan Kode Tiket?",
                    "Berapa lama batas pengerjaan untuk fasilitas prioritas sedang?"
                ],
                quick_action=ChatQuickAction(
                    type="track_ticket",
                    label="Buka Lembar Lacak Tiket",
                    target_url="/status",
                ),
                session_id=session_id,
                latency_ms=latency_ms,
            )

        # 12. Default Lively Conversational Response
        return ChatResponse(
            reply=(
                "Halo! Aku **KARMA AI Assistant**, sobat kampus virtual resmi Universitas Mercu Buana. Aku siap jadi partner diskusi atau bantuin kamu mendisposisikan aspirasi ke 7 biro kampus (BSP, BAP, BPM, BTI, BAK, BIMA, PPKS).\n\n"
                "Lagi ada kendala seputar fasilitas kelas, dosen, kuota KRS, server SIA, atau tagihan UKT di UMB yang mau kita bahas bareng?"
            ),
            detected_biro=None,
            user_tone="santai",
            suggested_followups=[
                "Apa saja wewenang 7 biro di UMB?",
                "Bagaimana cara membuat keluhan di KARMA?"
            ],
            quick_action=ChatQuickAction(
                type="create_complaint",
                label="Buka Formulir Keluhan",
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
        5. Ekstraksi respon terstruktur atau jalankan Smart Local Knowledge Fallback jika API terganggu.
        """
        start_time = time.perf_counter()

        # 1. PII Masking: pastikan privasi mahasiswa terlindungi dari kebocoran
        mask_result = mask_complaint(request.message)
        masked_user_message = mask_result.text_masked

        # 2. Susun System Instruction & Context
        system_instruction = self._build_system_instruction()
        formatted_prompt = self._format_conversation_context(
            current_message=masked_user_message,
            history=request.history,
            max_history=6,
        )

        # 3. Panggil LLM Provider
        try:
            llm_response: LLMResponse = await self.provider.generate(
                prompt=formatted_prompt,
                system_instruction=system_instruction,
                use_cache=False,  # Selalu hasilkan respon dinamis non-templated untuk percakapan interaktif
                prompt_version="chatbot_v1",
                text_masked=masked_user_message,
            )
            raw_content = llm_response.content
            latency_ms = llm_response.latency_ms or int((time.perf_counter() - start_time) * 1000)

            if llm_response.error:
                logger.warning(f"LLM Provider mengembalikan error ({llm_response.error}), mengaktifkan Smart Knowledge Fallback.")
                return self._smart_knowledge_fallback(
                    query=masked_user_message,
                    session_id=request.session_id,
                    latency_ms=latency_ms,
                )

        except Exception as exc:
            logger.error(f"Gagal memanggil LLM Provider: {exc}, mengaktifkan Smart Knowledge Fallback.")
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            return self._smart_knowledge_fallback(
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
