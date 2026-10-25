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
from app.services.chat_service import ChatService, BIRO_PROFILES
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


class ErrorMockProvider(MockProvider):
    """Mock Provider yang mensimulasikan kegagalan jaringan atau rate limit LLM API."""
    async def generate(self, prompt: str, system_instruction: str = None, **kwargs) -> LLMResponse:
        raise RuntimeError("Simulated LLM Provider Outage / 503 Service Unavailable")


@pytest.mark.asyncio
async def test_chat_service_semantic_fallback_all_bureaus():
    """
    Sub-Step C-4 Verification:
    Menguji Semantic Fallback Engine (Cosine Similarity RAG) saat LLM provider offline.
    Memastikan keluhan diarahkan dengan tepat ke 11 Biro Resmi UMB.
    """
    service = ChatService(provider=ErrorMockProvider())

    test_cases = [
        ("AC di gedung C lantai 2 mati dan lift menara macet", "BSP", "Gedung C Lantai 1"),
        ("KRS bentrok di portal SIA kuota kelas penuh", "BAP", "Gedung B Lantai 2"),
        ("butuh surat aktif kuliah cap basah untuk magang riset", "ULT", "Gedung D Lantai Dasar"),
        ("dosen sering tidak masuk mengajar dan evaluasi EDOM", "BPM", "Gedung Rektorat Lantai 3"),
        ("wifi kampus lemot dan lupa password akun portal SIA", "BTI", "Gedung Rektorat Lantai 2"),
        ("dispensasi cicilan pembayaran tagihan SPP UKT kuliah", "BAK", "Gedung Rektorat Lantai 2"),
        ("pengajuan proposal dana kegiatan UKM himpunan mahasiswa", "DITMAWA", "Gedung D Lantai 1"),
        ("layanan customer care helpdesk osticket dan informasi publik universitas", "HUMAS", "Gedung Rektorat Lantai 2 Ruang 213"),
        ("cek turnitin skripsi dan surat bebas perpustakaan skbp", "PERPUS", "Gedung Menara Tower Lantai 5 & 6"),
        ("layanan bimbingan karir dan konseling psikologis stres kuliah", "BKP", "Gedung Doktoral Lantai 1"),
    ]

    for query, expected_biro, expected_loc in test_cases:
        req = ChatRequest(session_id=f"fallback-test-{expected_biro.lower()}", message=query)
        resp = await service.process_chat(req)

        assert resp.detected_biro == expected_biro, f"Query '{query}' harus terdeteksi {expected_biro}, got {resp.detected_biro}"
        assert BIRO_PROFILES[expected_biro]["location"] in resp.reply, f"Respon harus mencantumkan lokasi {BIRO_PROFILES[expected_biro]['location']}"
        assert resp.quick_action is not None
        assert f"biro={expected_biro}" in resp.quick_action.target_url or resp.quick_action.target_url == "/kirim"
        assert len(resp.suggested_followups) >= 2


@pytest.mark.asyncio
async def test_chat_service_fallback_ppks_emergency():
    """
    Sub-Step C-4 Verification:
    Menguji bahwa kasus pelecehan atau perundungan darurat langsung memicu respon PPKS
    dengan nomor Hotline WA 24 Jam dan jaminan kerahasiaan whistleblower.
    """
    service = ChatService(provider=ErrorMockProvider())

    req = ChatRequest(
        session_id="fallback-test-ppks",
        message="tolong min aku dilecehkan catcalling di dekat parkiran belakang",
    )
    resp = await service.process_chat(req)

    assert resp.detected_biro == "PPKS"
    assert resp.user_tone == "panik_marah"
    assert "0811-9870-7757" in resp.reply
    assert "Satgas PPKS" in resp.reply
    assert resp.quick_action is not None
    assert "wa.me/6281198707757" in resp.quick_action.target_url


@pytest.mark.asyncio
async def test_chat_service_fallback_tone_mirroring():
    """
    Sub-Step C-4 Verification:
    Menguji Dynamic Tone Mirroring pada Semantic Fallback:
    - panik_marah -> pembuka penuh empati dan menenangkan
    - sarkas -> pembuka playful empati memahami kekecewaan
    - formal -> pembuka sopan dan berstruktur
    """
    service = ChatService(provider=ErrorMockProvider())

    # 1. Nada Panik / Marah
    req_panik = ChatRequest(
        session_id="tone-panik",
        message="tolong woi parah banget ac mati panas gila mau pingsan di kelas",
    )
    resp_panik = await service.process_chat(req_panik)
    assert resp_panik.user_tone == "panik_marah"
    assert "Tenang dulu ya" in resp_panik.reply

    # 2. Nada Sarkas
    req_sarkas = ChatRequest(
        session_id="tone-sarkas",
        message="wah hebat sekali ya kampus bayar mahal ukt tapi lift menara mati mulu jalan kaki sehat kardio ya",
    )
    resp_sarkas = await service.process_chat(req_sarkas)
    assert resp_sarkas.user_tone == "sarkas"
    assert "Aduh, kebayang banget capek dan geregetannya" in resp_sarkas.reply

    # 3. Nada Formal
    req_formal = ChatRequest(
        session_id="tone-formal",
        message="Selamat siang bapak/ibu admin, mohon informasi mengenai ketentuan pengurusan surat aktif kuliah",
    )
    resp_formal = await service.process_chat(req_formal)
    assert resp_formal.user_tone == "formal"
    assert "Selamat datang" in resp_formal.reply or "Anda" in resp_formal.reply


