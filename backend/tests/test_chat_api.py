import json
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.chat import _ip_request_timestamps
from app.services.chat_service import chat_service
from app.services.llm_provider import MockProvider, LLMResponse


class CustomMockChatProvider(MockProvider):
    def __init__(self, reply_data: dict):
        super().__init__()
        self.reply_data = reply_data

    async def generate(self, prompt: str, system_instruction: str = None, **kwargs) -> LLMResponse:
        return LLMResponse(
            content=json.dumps(self.reply_data),
            provider="mock",
            model_name="mock-model",
            latency_ms=20,
        )


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Reset rate limiter state before each test."""
    _ip_request_timestamps.clear()
    yield
    _ip_request_timestamps.clear()


@pytest.fixture
def client():
    # Gunakan mock provider pada chat_service untuk pengujian API
    original_provider = chat_service.provider
    chat_service.provider = CustomMockChatProvider({
        "reply": "Untuk keluhan fasilitas AC, penanggung jawab resminya adalah **BSP**.",
        "detected_biro": "BSP",
        "user_tone": "santai",
        "suggested_followups": [
            "Berapa lama perbaikan oleh BSP?",
            "Cara melacak tiket keluhan?"
        ],
        "quick_action": {
            "type": "create_complaint",
            "label": "Lapor ke BSP Sekarang",
            "target_url": "/kirim?biro=BSP"
        }
    })
    with TestClient(app) as test_client:
        yield test_client
    chat_service.provider = original_provider


def test_get_chat_starters(client):
    """Menguji endpoint GET /api/chat/starters."""
    res = client.get("/api/chat/starters")
    assert res.status_code == 200
    data = res.json()
    assert "starters" in data
    assert len(data["starters"]) == 4
    first = data["starters"][0]
    assert "id" in first
    assert "label" in first
    assert "query" in first
    assert "category" in first


def test_send_chat_message_success(client):
    """Menguji pengiriman pesan chat normal POST /api/chat."""
    payload = {
        "session_id": "test-session-uuid-1",
        "message": "AC ruang kelas D201 bocor dan gerah bgt min",
        "history": []
    }
    res = client.post("/api/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["session_id"] == "test-session-uuid-1"
    assert data["detected_biro"] == "BSP"
    assert "BSP" in data["reply"]
    assert data["user_tone"] == "santai"
    assert len(data["suggested_followups"]) == 2
    assert data["quick_action"]["label"] == "Lapor ke BSP Sekarang"
    
    # Periksa header rate limit
    assert res.headers.get("X-RateLimit-Limit") == "15"
    assert int(res.headers.get("X-RateLimit-Remaining")) >= 0


def test_send_chat_message_validation_errors(client):
    """Menguji validasi payload Pydantic pada endpoint chat."""
    # 1. Pesan kosong
    res = client.post("/api/chat", json={"session_id": "s1", "message": ""})
    assert res.status_code == 422

    # 2. Session ID hilang
    res = client.post("/api/chat", json={"message": "Halo min"})
    assert res.status_code == 422

    # 3. Pesan terlalu panjang (> 1000 karakter)
    res = client.post("/api/chat", json={"session_id": "s1", "message": "A" * 1001})
    assert res.status_code == 422


def test_chat_feedback_endpoint(client):
    """Menguji endpoint POST /api/chat/feedback."""
    payload = {
        "session_id": "test-session-uuid-1",
        "message_index": 0,
        "rating": 1,
        "comment": "Sangat membantu dan solusinya cepat!"
    }
    res = client.post("/api/chat/feedback", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"

    # Rating tidak valid (harus antara -1 dan 1)
    invalid_res = client.post("/api/chat/feedback", json={
        "session_id": "s1",
        "message_index": 0,
        "rating": 5
    })
    assert invalid_res.status_code == 422


def test_chat_rate_limiting_exceeded(client):
    """Menguji bahwa rate limiter memblokir dengan status 429 saat request melebihi 15 per menit."""
    payload = {
        "session_id": "test-rate-limit-session",
        "message": "Halo min",
        "history": []
    }

    # Kirim 15 request pertama (harus berhasil 200 OK)
    for _ in range(15):
        res = client.post("/api/chat", json=payload)
        assert res.status_code == 200

    # Request ke-16 harus diblokir (429 Too Many Requests)
    res_16 = client.post("/api/chat", json=payload)
    assert res_16.status_code == 429
    assert "Terlalu banyak pesan" in res_16.json()["detail"]
    assert "Retry-After" in res_16.headers
