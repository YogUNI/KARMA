import json
import httpx
import pytest
import shutil
import tempfile
from pathlib import Path

from app.services.llm_provider import (
    DiskCache,
    LLMResponse,
    MockProvider,
    GeminiProvider,
    get_llm_provider,
)


@pytest.fixture
def temp_cache_dir():
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.mark.asyncio
async def test_mock_provider_returns_valid_json(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    provider = MockProvider(cache=cache)

    prompt = "Tolong klasifikasikan keluhan mahasiswa ini."
    text_masked = "AC di ruang kelas B301 rusak dan panas banget."

    response = await provider.generate(
        prompt=prompt,
        text_masked=text_masked,
        prompt_version="v1",
        use_cache=False,
    )

    assert response.error is None
    assert response.cached is False
    assert response.provider == "mock"
    assert response.latency_ms >= 0

    # Pastikan isi respons berupa JSON yang dapat diparse
    data = json.loads(response.content)
    assert "issues" in data
    assert data["issues"][0]["category"] == "FAS"
    assert data["emotion"] == "kecewa"
    assert data["priority"] == "Sedang"


@pytest.mark.asyncio
async def test_disk_cache_hit_and_miss(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    provider = MockProvider(cache=cache)

    prompt = "Prompt uji coba caching"
    text_masked = "Dosen [DOSEN_1] sering telat masuk kelas."

    # 1. Panggilan Pertama: Cache Miss
    resp1 = await provider.generate(
        prompt=prompt,
        text_masked=text_masked,
        prompt_version="v1",
        use_cache=True,
    )
    assert resp1.cached is False

    # 2. Panggilan Kedua dengan parameter identik: Cache Hit
    resp2 = await provider.generate(
        prompt=prompt,
        text_masked=text_masked,
        prompt_version="v1",
        use_cache=True,
    )
    assert resp2.cached is True
    assert resp2.content == resp1.content
    assert resp2.provider == resp1.provider

    # 3. Panggilan dengan prompt_version berbeda: Cache Miss (kunci berbeda)
    resp3 = await provider.generate(
        prompt=prompt,
        text_masked=text_masked,
        prompt_version="v2",
        use_cache=True,
    )
    assert resp3.cached is False


@pytest.mark.asyncio
async def test_disk_cache_bypass_flag(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    provider = MockProvider(cache=cache)

    prompt = "Prompt uji coba flag bypass"
    text_masked = "Portal akademik tidak bisa dibuka saat KRS."

    # Generate dengan simpan ke cache
    await provider.generate(prompt=prompt, text_masked=text_masked, use_cache=True)

    # Generate dengan use_cache=False harus menghasilkan cached=False
    resp_bypass = await provider.generate(prompt=prompt, text_masked=text_masked, use_cache=False)
    assert resp_bypass.cached is False


@pytest.mark.asyncio
async def test_mock_provider_failure_handling(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    # Buat MockProvider yang disimulasikan gagal
    failing_provider = MockProvider(cache=cache, should_fail=True)

    resp = await failing_provider.generate(
        prompt="Test error",
        text_masked="Keluhan error",
        max_retries=1,
    )

    assert resp.error is not None
    assert "Mock network failure" in resp.error
    assert resp.content == ""


@pytest.mark.asyncio
async def test_gemini_provider_requires_api_key(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    # GeminiProvider tanpa API key harus menghasilkan error terstruktur yang informatif
    gemini = GeminiProvider(api_key="", cache=cache)

    resp = await gemini.generate(
        prompt="Uji coba key kosong",
        text_masked="Keluhan coba",
        use_cache=False,
    )

    assert resp.error is not None
    assert "GEMINI_API_KEY belum disetel" in resp.error


def test_factory_get_llm_provider():
    mock_p = get_llm_provider("mock")
    assert isinstance(mock_p, MockProvider)
    assert mock_p.provider_name == "mock"

    gemini_p = get_llm_provider("gemini")
    assert isinstance(gemini_p, GeminiProvider)
    assert gemini_p.provider_name == "gemini"

    unknown_p = get_llm_provider("non_existent_provider")
    assert isinstance(unknown_p, MockProvider)


def test_gemini_provider_multi_key_parsing(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    gemini = GeminiProvider(api_key="key1, key2 , key3", cache=cache)
    assert gemini.api_keys == ["key1", "key2", "key3"]
    assert gemini.api_key == "key1"


def test_gemini_provider_multi_model_cascade_candidates(temp_cache_dir):
    cache = DiskCache(cache_dir=temp_cache_dir)
    gemini = GeminiProvider(api_key="fake-key", model_name="gemini-3.5-flash", cache=cache)
    assert "gemini-3.5-flash" in gemini.candidate_models
    assert "gemini-flash-lite-latest" in gemini.candidate_models


@pytest.mark.asyncio
async def test_gemini_provider_auto_failover_on_503(monkeypatch, temp_cache_dir):
    from unittest.mock import MagicMock
    cache = DiskCache(cache_dir=temp_cache_dir)
    gemini = GeminiProvider(api_key="fake-key", model_name="gemini-3.5-flash", cache=cache)

    calls = []

    class MockResponse:
        def __init__(self, status_code, json_data, text=""):
            self.status_code = status_code
            self._json_data = json_data
            self.text = text
            self.request = MagicMock()

        def json(self):
            return self._json_data

        def raise_for_status(self):
            if self.status_code >= 400:
                raise httpx.HTTPStatusError("Error", request=self.request, response=self)

    async def mock_post(client, url, *args, **kwargs):
        calls.append(url)
        if "gemini-3.5-flash" in str(url):
            return MockResponse(503, {}, "This model is currently experiencing high demand")
        else:
            return MockResponse(200, {
                "candidates": [{"content": {"parts": [{"text": "Hasil failover sukses"}]}}],
                "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 15}
            })

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    resp = await gemini.generate(prompt="uji failover", text_masked="uji", use_cache=False)
    assert resp.error is None
    assert resp.content == "Hasil failover sukses"
    assert resp.model_name == "gemini-flash-lite-latest"
    assert len(calls) >= 2
