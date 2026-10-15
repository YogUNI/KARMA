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
    Menangani injeksi prompt, sanitasi PII (masking), sliding-window buffer,
    pemanggilan LLM Gemini API, serta parsing JSON tangguh bergaransi anti-halusinasi.
    """

    def __init__(self, provider: Optional[LLMProvider] = None):
        self.provider = provider or get_llm_provider()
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
        """Menggabungkan instruksi persona, aturan anti-halusinasi, dan knowledge FAQ UMB."""
        base_prompt = self._load_prompt_template()
        faq_json = self._load_faq_knowledge()
        
        system_instruction = (
            f"{base_prompt}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"BASIS PENGETAHUAN RESMI KARMA & KAMPUS UMB (TRUTH GROUNDING):\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{faq_json}\n"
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
        # Potong riwayat hanya mengambil `max_history` entri terakhir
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
        # Hapus codeblock ```json atau ```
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
            # Fallback jika model mengembalikan teks Markdown biasa tanpa pembungkus JSON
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
        if any(w in t for w in ["ac ", "lift", "toilet", "proyektor", "kursi", "meja", "gedung d", "menara", "parkir"]):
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

    async def process_chat(self, request: ChatRequest) -> ChatResponse:
        """
        Alur Utama Pemrosesan Chat Mahasiswa:
        1. Sensor data sensitif (PII Masking) NIM, No HP, Nama pada pesan pengguna.
        2. Susun system instruction lengkap (persona, guardrail, grounding UMB).
        3. Format percakapan multi-turn sliding window (maksimal 6 riwayat).
        4. Panggil LLM Gemini API dengan temperature 0.25 (faktual & terarah).
        5. Ekstraksi respon terstruktur dan hitung latensi.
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

        # 3. Panggil LLM Provider (Gemini / Mock)
        try:
            llm_response: LLMResponse = await self.provider.generate(
                prompt=formatted_prompt,
                system_instruction=system_instruction,
                use_cache=True,
                prompt_version="chatbot_v1",
                text_masked=masked_user_message,
            )
            raw_content = llm_response.content
            latency_ms = llm_response.latency_ms or int((time.perf_counter() - start_time) * 1000)

            if llm_response.error:
                logger.error(f"LLM Error on chat: {llm_response.error}")
                raw_content = json.dumps({
                    "reply": "Maaf, sistem asisten AI KARMA sedang mengalami lonjakan trafik sementara. Kamu tetap bisa langsung menyampaikan aspirasi melalui menu **Kirim Keluhan** atau melacak tiket di menu **Cek Status**.",
                    "detected_biro": None,
                    "user_tone": "santai",
                    "suggested_followups": [
                        "Bagaimana cara membuat laporan baru di KARMA?",
                        "Apa saja biro penanggung jawab di UMB?"
                    ],
                    "quick_action": {
                        "type": "create_complaint",
                        "label": "Buka Formulir Pengaduan",
                        "target_url": "/kirim"
                    }
                })

        except Exception as exc:
            logger.error(f"Gagal memanggil LLM Provider: {exc}")
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            raw_content = json.dumps({
                "reply": "Halo! Terjadi kendala sambungan ke engine AI. Tim teknis KARMA sedang meninjau. Kamu dapat langsung mengisi formulir keluhan resmi di menu **Kirim Keluhan**.",
                "detected_biro": None,
                "user_tone": "santai",
                "suggested_followups": [
                    "Bagaimana cara membuat laporan baru?",
                    "Cek status tiket saya"
                ],
                "quick_action": {
                    "type": "create_complaint",
                    "label": "Kirim Keluhan Manual",
                    "target_url": "/kirim"
                }
            })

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
