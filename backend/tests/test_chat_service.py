import asyncio
import json
import pytest
from app.schemas.chat import (
    ChatMessage,
    ChatQuickAction,
    ChatRequest,
    ChatResponse,
    ChatStartersResponse,
)
from app.services.chat_service import ChatService
from app.services.llm_provider import MockProvider, LLMResponse


class CustomMockProvider(MockProvider):
    """Mock Provider khusus untuk unit testing ChatService."""
    def __init__(self, mock_json_str: str):
        super().__init__()
        self.mock_json_str = mock_json_str
        self.last_prompt = None
        self.last_system_instruction = None
        self.last_kwargs = {}

    async def generate(self, prompt: str, system_instruction: str = None, **kwargs) -> LLMResponse:
        self.last_prompt = prompt
        self.last_system_instruction = system_instruction
        self.last_kwargs = kwargs
        return LLMResponse(
            content=self.mock_json_str,
            provider="mock",
            model_name="mock-model",
            latency_ms=25,
            tokens_in=50,
            tokens_out=60,
        )


@pytest.mark.asyncio
async def test_chat_schema_validation():
    """Menguji validasi skema Pydantic v2 untuk ChatRequest dan ChatResponse."""
    req = ChatRequest(
        session_id="test-session-123",
        message="AC di ruang D-201 mati min",
        history=[
            ChatMessage(role="user", content="Halo min"),
            ChatMessage(role="assistant", content="Halo! Ada yang bisa aku bantu?"),
        ]
    )
    assert req.session_id == "test-session-123"
    assert len(req.history) == 2

    # Uji serialization model dump
    dumped = req.model_dump()
    assert dumped["message"] == "AC di ruang D-201 mati min"


@pytest.mark.asyncio
async def test_chat_service_sliding_window():
    """Menguji bahwa history lebih dari 6 pesan dipotong otomatis menjadi 6 entri terbaru."""
    service = ChatService(provider=MockProvider())
    
    # 10 pesan riwayat dengan identifier unik
    long_history = [
        ChatMessage(role="user", content=f"Pesan_Nomor_{i}")
        for i in range(1, 11)
    ]
    
    formatted = service._format_conversation_context(
        current_message="Pesan terkini",
        history=long_history,
        max_history=6,
    )
    
    # Pesan 1 s/d 4 tidak boleh ada di context
    assert "Pesan_Nomor_1\n" not in formatted and "Pesan_Nomor_1:" not in formatted and "Pesan_Nomor_1 " not in formatted
    assert "Pesan_Nomor_2" not in formatted
    assert "Pesan_Nomor_3" not in formatted
    assert "Pesan_Nomor_4" not in formatted
    
    # Pesan 5 s/d 10 wajib ada di context
    assert "Pesan_Nomor_5" in formatted
    assert "Pesan_Nomor_10" in formatted
    assert "Pesan terkini" in formatted


@pytest.mark.asyncio
async def test_chat_service_pii_masking():
    """Menguji bahwa NIM dan No Telepon mahasiswa otomatis disensor sebelum dikirim."""
    service = ChatService(provider=MockProvider())
    
    raw_message = "NIM saya 41521010099 no wa 081234567890 mau nanya KRS"
    
    from app.services.masking import mask_complaint
    mask_res = mask_complaint(raw_message)
    
    assert "41521010099" not in mask_res.text_masked
    assert "081234567890" not in mask_res.text_masked
    assert "[NIM" in mask_res.text_masked
    assert "[TELP" in mask_res.text_masked


@pytest.mark.asyncio
async def test_chat_service_valid_json_response():
    """Menguji parsing respon JSON yang valid dari model LLM."""
    mock_payload = {
        "reply": "Untuk keluhan AC mati di Gedung D, biro penanggung jawabnya adalah **BSP**.",
        "detected_biro": "BSP",
        "user_tone": "santai",
        "suggested_followups": [
            "Berapa lama teknisi BSP datang?",
            "Gimana cara lacak tiketnya?"
        ],
        "quick_action": {
            "type": "create_complaint",
            "label": "Lapor ke BSP Sekarang",
            "target_url": "/kirim?biro=BSP"
        }
    }
    
    mock_provider = CustomMockProvider(json.dumps(mock_payload))
    service = ChatService(provider=mock_provider)
    
    req = ChatRequest(
        session_id="session-test-bsp",
        message="AC gedung D mati min tolong",
    )
    
    resp: ChatResponse = await service.process_chat(req)
    assert resp.detected_biro == "BSP"
    assert resp.user_tone == "santai"
    assert "BSP" in resp.reply
    assert len(resp.suggested_followups) == 2
    assert resp.quick_action is not None
    assert resp.quick_action.label == "Lapor ke BSP Sekarang"
    assert resp.session_id == "session-test-bsp"


@pytest.mark.asyncio
async def test_chat_service_fallback_markdown():
    """Menguji fallback tangguh jika LLM mengembalikan teks Markdown biasa tanpa JSON."""
    plain_text = "Halo! Terkait keluhan proyektor dan lift mati, silakan lapor ke biro sarana prasarana (BSP) ya."
    mock_provider = CustomMockProvider(plain_text)
    service = ChatService(provider=mock_provider)
    
    req = ChatRequest(
        session_id="session-fallback",
        message="proyektor mati",
    )
    
    resp: ChatResponse = await service.process_chat(req)
    assert resp.detected_biro == "BSP"
    assert "proyektor" in resp.reply
    assert resp.quick_action is not None
    assert resp.quick_action.target_url == "/kirim?biro=BSP"


def test_chat_service_starters():
    """Menguji ketersediaan starter question chips untuk landing page."""
    service = ChatService()
    starters_resp = service.get_starters()
    assert isinstance(starters_resp, ChatStartersResponse)
    assert len(starters_resp.starters) == 4
    ids = [s.id for s in starters_resp.starters]
    assert "intro" in ids
    assert "fasilitas" in ids
    assert "akademik" in ids
    assert "privasi" in ids


@pytest.mark.asyncio
async def test_chat_service_dynamic_rag_grounding_injection():
    """
    Sub-Step C-3 Verification:
    Menguji bahwa Dynamic RAG SOP Grounding otomatis menarik pasal regulasi UMB
    dan menyuntikkannya ke system_instruction dengan prompt_version='chatbot_v2'.
    """
    mock_payload = {
        "reply": "Layanan Turnitin dan Bebas Pustaka dilayani oleh Perpustakaan Menara Tower Lt. 5-6.",
        "detected_biro": "PERPUS",
        "user_tone": "santai",
        "suggested_followups": ["Berapa batas Turnitin?", "Syarat SKBP apa saja?"],
        "quick_action": {
            "type": "create_complaint",
            "label": "Tanya Perpustakaan",
            "target_url": "/kirim?biro=PERPUS"
        }
    }
    mock_provider = CustomMockProvider(json.dumps(mock_payload))
    service = ChatService(provider=mock_provider)

    req = ChatRequest(
        session_id="rag-test-perpus",
        message="kak mau tanya cek turnitin skripsi dan surat bebas perpustakaan di mana ya?",
    )

    resp = await service.process_chat(req)

    # 1. Pastikan respon sukses
    assert resp.detected_biro == "PERPUS"
    assert resp.session_id == "rag-test-perpus"

    # 2. Verifikasi RAG context disuntikkan ke system_instruction
    assert mock_provider.last_system_instruction is not None
    assert "FAKTA RESMI SOP KAMPUS UMB" in mock_provider.last_system_instruction
    assert "Perpustakaan" in mock_provider.last_system_instruction or "PERPUS" in mock_provider.last_system_instruction

    # 3. Verifikasi prompt_version yang dikirim adalah chatbot_v2
    assert mock_provider.last_kwargs.get("prompt_version") == "chatbot_v2"

