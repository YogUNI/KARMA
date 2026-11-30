import abc
import asyncio
import hashlib
import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    content: str
    provider: str
    model_name: str
    latency_ms: int
    tokens_in: int = 0
    tokens_out: int = 0
    cached: bool = False
    cost_estimate: float = 0.0
    error: Optional[str] = None
    raw: Optional[Dict[str, Any]] = field(default=None, repr=False)


class DiskCache:
    """
    Disk-based cache untuk panggilan LLM berbasis SHA-256 hash.
    Kunci = sha256(provider | model | prompt_version | fewshot_flag | temperature | max_tokens | text_masked)
    Sesuai docs/06 §2.4.
    """

    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = Path(cache_dir or settings.LLM_CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _generate_key(
        self,
        provider: str,
        model: str,
        prompt_version: str,
        fewshot_flag: bool,
        temperature: float,
        max_tokens: int,
        text_masked: str,
        prompt_fingerprint: str = "",
    ) -> str:
        raw_key = (
            f"{provider}|{model}|{prompt_version}|{fewshot_flag}|"
            f"{temperature:.2f}|{max_tokens}|{prompt_fingerprint}|{text_masked}"
        )
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def get(
        self,
        provider: str,
        model: str,
        prompt_version: str,
        fewshot_flag: bool,
        temperature: float,
        max_tokens: int,
        text_masked: str,
        prompt_fingerprint: str = "",
    ) -> Optional[LLMResponse]:
        key = self._generate_key(
            provider,
            model,
            prompt_version,
            fewshot_flag,
            temperature,
            max_tokens,
            text_masked,
            prompt_fingerprint,
        )
        file_path = self.cache_dir / f"{key}.json"
        if not file_path.exists():
            return None

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return LLMResponse(
                content=data["content"],
                provider=data.get("provider", provider),
                model_name=data.get("model_name", model),
                latency_ms=data.get("latency_ms", 0),
                tokens_in=data.get("tokens_in", 0),
                tokens_out=data.get("tokens_out", 0),
                cached=True,
                cost_estimate=data.get("cost_estimate", 0.0),
                error=data.get("error"),
                raw=data.get("raw"),
            )
        except Exception as e:
            logger.warning(f"Gagal membaca cache dari {file_path}: {e}")
            return None

    def set(
        self,
        provider: str,
        model: str,
        prompt_version: str,
        fewshot_flag: bool,
        temperature: float,
        max_tokens: int,
        text_masked: str,
        response: LLMResponse,
        prompt_fingerprint: str = "",
    ) -> None:
        key = self._generate_key(
            provider,
            model,
            prompt_version,
            fewshot_flag,
            temperature,
            max_tokens,
            text_masked,
            prompt_fingerprint,
        )
        file_path = self.cache_dir / f"{key}.json"
        try:
            data = {
                "content": response.content,
                "provider": response.provider,
                "model_name": response.model_name,
                "latency_ms": response.latency_ms,
                "tokens_in": response.tokens_in,
                "tokens_out": response.tokens_out,
                "cost_estimate": response.cost_estimate,
                "error": response.error,
                "cached_at": time.time(),
            }
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Gagal menulis cache ke {file_path}: {e}")


class LLMProvider(abc.ABC):
    """
    Kelas abstrak untuk seluruh penyedia LLM di KARMA.
    Mendukung retry eksponensial untuk kode status 429 dan 5xx.
    """

    def __init__(
        self,
        model_name: str,
        temperature: float = 0.1,
        max_tokens: int = 1024,
        timeout_seconds: int = 30,
        cache: Optional[DiskCache] = None,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout_seconds = timeout_seconds
        self.cache = cache or DiskCache()

    @property
    @abc.abstractmethod
    def provider_name(self) -> str:
        """Nama unik penyedia: 'mock', 'gemini', 'openai', dll."""
        pass

    @abc.abstractmethod
    async def _call_api(self, prompt: str, system_instruction: Optional[str] = None) -> LLMResponse:
        """Implementasi spesifik panggilan API ke penyedia."""
        pass

    async def generate(
        self,
        prompt: str,
        text_masked: str,
        system_instruction: Optional[str] = None,
        prompt_version: str = "v1",
        fewshot_flag: bool = True,
        use_cache: bool = True,
        max_retries: int = 2,
    ) -> LLMResponse:
        """
        Pintu gerbang terpadu pemanggilan LLM dengan Disk Cache dan Retry Backoff.
        """
        # 1. Cek Disk Cache
        # Sidik jari isi prompt ikut masuk kunci cache: mengubah teks prompt/few-shot
        # otomatis membatalkan entri lama (sebelumnya hanya `prompt_version` yang dihitung,
        # sehingga hasil prompt lama bisa diputar ulang setelah prompt diperbaiki).
        prompt_fingerprint = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]
        if use_cache and self.cache:
            cached_resp = self.cache.get(
                provider=self.provider_name,
                model=self.model_name,
                prompt_version=prompt_version,
                fewshot_flag=fewshot_flag,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                text_masked=text_masked,
                prompt_fingerprint=prompt_fingerprint,
            )
            if cached_resp is not None:
                return cached_resp

        # 2. Periksa Batas Harian Pemanggilan LLM (LLM_DAILY_LIMIT - T-43.1)
        if self.provider_name != "mock":
            from app.core.rate_limiter import llm_budget_tracker
            if not llm_budget_tracker.can_call():
                logger.warning(
                    f"[LLM_DAILY_LIMIT] Batas kuota harian panggilan AI ({llm_budget_tracker.limit}) tercapai. "
                    "Menghentikan panggilan eksternal untuk mencegah lonjakan biaya."
                )
                return LLMResponse(
                    content="",
                    provider=self.provider_name,
                    model_name=self.model_name,
                    latency_ms=0,
                    error="LLM_DAILY_LIMIT_EXCEEDED: Batas harian panggilan AI telah tercapai.",
                )

        # 3. Panggilan API dengan Exponential Backoff untuk 429/5xx
        attempt = 0
        backoff_delay = 1.0  # detik
        last_error = None

        while attempt <= max_retries:
            try:
                start_time = time.perf_counter()
                response = await self._call_api(prompt, system_instruction)
                latency_ms = int((time.perf_counter() - start_time) * 1000)
                response.latency_ms = latency_ms

                # Catat kuota harian bila sukses
                if self.provider_name != "mock" and not response.error:
                    from app.core.rate_limiter import llm_budget_tracker
                    llm_budget_tracker.record_call()

                # Simpan ke cache bila sukses
                if use_cache and self.cache and not response.error:
                    self.cache.set(
                        provider=self.provider_name,
                        model=self.model_name,
                        prompt_version=prompt_version,
                        fewshot_flag=fewshot_flag,
                        temperature=self.temperature,
                        max_tokens=self.max_tokens,
                        text_masked=text_masked,
                        response=response,
                        prompt_fingerprint=prompt_fingerprint,
                    )

                return response

            except httpx.HTTPStatusError as exc:
                last_error = f"HTTP {exc.response.status_code}: {exc.response.text}"
                # Jika kuota harian habis total (RESOURCE_EXHAUSTED), jangan buang waktu me-retry
                if exc.response.status_code == 429 and ("RESOURCE_EXHAUSTED" in exc.response.text or "exceeded your current quota" in exc.response.text):
                    logger.warning(f"Kuata harian {self.provider_name} habis, beralih langsung ke grounding engine tanpa jeda retry.")
                    break

                # Retry hanya untuk rate limit per-detik (RPM) atau server errors (5xx)
                if exc.response.status_code in (429, 500, 502, 503, 504) and attempt < max_retries:
                    logger.warning(
                        f"Retry {attempt + 1}/{max_retries} for {self.provider_name} "
                        f"after HTTP {exc.response.status_code}. Waiting {backoff_delay}s."
                    )
                    await asyncio.sleep(backoff_delay)
                    backoff_delay *= 2.0
                    attempt += 1
                    continue
                break

            except (httpx.TimeoutException, httpx.RequestError) as exc:
                last_error = f"Network/Timeout error: {str(exc)}"
                if attempt < max_retries:
                    logger.warning(
                        f"Retry {attempt + 1}/{max_retries} for {self.provider_name} "
                        f"after network/timeout exception ({str(exc)[:100]}). Waiting {backoff_delay}s."
                    )
                    await asyncio.sleep(backoff_delay)
                    backoff_delay *= 2.0
                    attempt += 1
                    continue
                break

            except Exception as exc:
                last_error = f"Unexpected error: {str(exc)}"
                break

        # Bila seluruh percobaan gagal
        return LLMResponse(
            content="",
            provider=self.provider_name,
            model_name=self.model_name,
            latency_ms=0,
            error=last_error or "Unknown failure",
        )


class MockProvider(LLMProvider):
    """
    MockProvider untuk pengujian otomatis, CI/CD, dan walking skeleton tanpa biaya.
    Mengembalikan format JSON analisis atau draf balasan yang realistis dan valid.
    """

    def __init__(
        self,
        model_name: str = "mock-triase-v1",
        temperature: float = 0.0,
        max_tokens: int = 512,
        cache: Optional[DiskCache] = None,
        mock_response_content: Optional[str] = None,
        should_fail: bool = False,
    ):
        super().__init__(
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            cache=cache,
        )
        self.mock_response_content = mock_response_content
        self.should_fail = should_fail

    @property
    def provider_name(self) -> str:
        return "mock"

    async def _call_api(self, prompt: str, system_instruction: Optional[str] = None) -> LLMResponse:
        if self.should_fail:
            raise httpx.RequestError("Mock network failure triggered for testing")

        # Jika ada mock konten kustom yang ditentukan
        if self.mock_response_content:
            content = self.mock_response_content
        else:
            # Default respons JSON terstruktur triase KARMA yang valid
            mock_data = {
                "issues": [
                    {
                        "category": "FAS",
                        "detail": "Fasilitas AC di ruang kelas tidak berfungsi dengan baik",
                        "entities": {
                            "dosen": None,
                            "mata_kuliah": None,
                            "unit": "Fasilitas Kampus",
                            "waktu": "Semester ini",
                        },
                        "evidence_span": "AC rusak",
                    }
                ],
                "emotion": "kecewa",
                "sarcasm": False,
                "priority": "Sedang",
                "priority_reason": "Mengganggu kenyamanan kegiatan belajar mengajar",
                "sensitive": False,
                "summary": "Mahasiswa mengeluhkan fasilitas pendingin ruangan yang rusak di ruang kelas.",
                "missing_info": [],
                "confidence": 0.95,
                "needs_human_review": False,
            }
            content = json.dumps(mock_data, ensure_ascii=False)

        return LLMResponse(
            content=content,
            provider=self.provider_name,
            model_name=self.model_name,
            latency_ms=15,
            tokens_in=120,
            tokens_out=85,
        )


class GeminiProvider(LLMProvider):
    """
    Implementasi Google Gemini API via official HTTP REST API (v1beta).
    Endpoint: https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
    Mendukung Structured Output JSON (response_mime_type="application/json").
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        timeout_seconds: Optional[int] = None,
        cache: Optional[DiskCache] = None,
    ):
        raw_model = model_name or settings.LLM_MODEL or "gemini-3.1-flash-lite"
        # Normalisasi model lama/deprecated ke model aktif yang stabil & responsif
        deprecated_models = {
            "gemini-1.5-flash": "gemini-3.1-flash-lite",
            "gemini-1.5-pro": "gemini-3.1-flash-lite",
            "gemini-2.0-flash": "gemini-3.1-flash-lite",
            "gemini-2.5-flash": "gemini-3.1-flash-lite",
            "gemini-3.7-flash": "gemini-3.1-flash-lite",
            "gemini-3.8-flash": "gemini-3.1-flash-lite",
        }
        model = deprecated_models.get(raw_model, raw_model)
        if model != raw_model:
            logger.info(f"Model '{raw_model}' dialihkan otomatis ke '{model}' (model aktif dan stabil).")

        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        max_tok = max_tokens if max_tokens is not None else settings.LLM_MAX_TOKENS
        timeout = timeout_seconds if timeout_seconds is not None else settings.LLM_TIMEOUT_SECONDS

        super().__init__(
            model_name=model,
            temperature=temp,
            max_tokens=max_tok,
            timeout_seconds=timeout,
            cache=cache,
        )

        # Multi-Model Failover Cascade (Zero 503 & Zero Timeout Architecture):
        # Model primer diprioritaskan. Jika terjadi demand spike, 503, 429 quota exhaustion,
        # atau network timeout, sistem secara otomatis mencoba model sekunder tanpa jeda waktu.
        candidates = [model]
        for backup_m in [
            "gemini-flash-lite-latest",
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash-lite",
            "gemini-3.5-flash",
            "gemini-3.8-flash",
        ]:
            if backup_m not in candidates:
                candidates.append(backup_m)
        self.candidate_models = candidates

        # Inisialisasi pool API key (mendukung single key, comma-separated keys, dan GEMINI_API_KEY_2)
        raw_keys: list[str] = []
        if api_key is not None:
            raw_keys.extend([k.strip() for k in api_key.split(",") if k.strip()])
        else:
            if settings.GEMINI_API_KEY:
                raw_keys.extend([k.strip() for k in settings.GEMINI_API_KEY.split(",") if k.strip()])
            if getattr(settings, "GEMINI_API_KEY_2", None):
                raw_keys.extend([k.strip() for k in settings.GEMINI_API_KEY_2.split(",") if k.strip()])

        self.api_keys = raw_keys
        self.active_key_index = 0
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    @property
    def api_key(self) -> str | None:
        """Mengembalikan API key aktif saat ini untuk kompatibilitas."""
        if self.api_keys and 0 <= self.active_key_index < len(self.api_keys):
            return self.api_keys[self.active_key_index]
        return None

    @property
    def provider_name(self) -> str:
        return "gemini"

    async def _call_api(self, prompt: str, system_instruction: Optional[str] = None) -> LLMResponse:
        if not self.api_keys:
            raise ValueError(
                "GEMINI_API_KEY belum disetel. Isi GEMINI_API_KEY di file .env lokal Anda."
            )

        # Format request payload sesuai Google Gemini REST API v1beta
        contents = [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]

        # responseMimeType: "application/json" hanya jika prompt memang meminta format JSON
        # Jika prompt meminta teks biasa (seperti draf balasan RAG), jangan batasi grammar ke JSON
        is_json_requested = "json" in prompt.lower() or (
            system_instruction and "json" in system_instruction.lower()
        )

        generation_config: Dict[str, Any] = {
            "temperature": self.temperature,
            "maxOutputTokens": self.max_tokens,
        }
        if is_json_requested:
            generation_config["responseMimeType"] = "application/json"

        payload: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": generation_config,
        }

        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        total_keys = len(self.api_keys)
        data = None
        used_model = self.model_name
        last_exception = None

        # Failover Cascade antar-model: jika model mengalami 503/demand spike atau timeout,
        # sistem secara otomatis langsung mencoba model kandidat berikutnya.
        for model_candidate in self.candidate_models:
            url = f"{self.base_url}/models/{model_candidate}:generateContent"
            model_succeeded = False

            for offset in range(total_keys):
                current_idx = (self.active_key_index + offset) % total_keys
                current_key = self.api_keys[current_idx]
                params = {"key": current_key}

                try:
                    async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                        response = await client.post(url, params=params, json=payload)

                        # Jika 429 kuota habis (RESOURCE_EXHAUSTED), coba rotasi key atau failover model
                        if response.status_code == 429 and ("RESOURCE_EXHAUSTED" in response.text or "exceeded your current quota" in response.text):
                            if total_keys > 1 and offset < total_keys - 1:
                                next_idx = (current_idx + 1) % total_keys
                                logger.warning(
                                    f"Gemini API key #{current_idx + 1} kuota habis (429). "
                                    f"Beralih ke key #{next_idx + 1}..."
                                )
                                self.active_key_index = next_idx
                                continue
                            else:
                                # Kuota model ini habis di seluruh key, failover ke model berikutnya di candidate_models!
                                logger.warning(
                                    f"Model '{model_candidate}' mencapai batas kuota (HTTP 429). "
                                    "Melakukan auto-failover ke model kandidat berikutnya..."
                                )
                                last_exception = httpx.HTTPStatusError(
                                    f"HTTP 429 Quota Exhausted: {response.text}",
                                    request=response.request,
                                    response=response,
                                )
                                break  # Coba model berikutnya di candidate_models

                        # Jika Google mengembalikan 503 (demand spike) atau 404 (deprecated) atau 500/502/504
                        if response.status_code in (503, 502, 504, 404):
                            logger.warning(
                                f"Model '{model_candidate}' mengalami HTTP {response.status_code} di Google. "
                                f"Melakukan auto-failover ke model kandidat berikutnya..."
                            )
                            last_exception = httpx.HTTPStatusError(
                                f"HTTP {response.status_code}: {response.text}",
                                request=response.request,
                                response=response,
                            )
                            break  # Coba model berikutnya di candidate_models

                        response.raise_for_status()
                        data = response.json()
                        self.active_key_index = current_idx
                        used_model = model_candidate
                        model_succeeded = True
                        break

                except (httpx.TimeoutException, httpx.RequestError) as net_err:
                    logger.warning(
                        f"Panggilan ke model '{model_candidate}' timeout/network error: {net_err}. "
                        "Mencoba model backup berikutnya..."
                    )
                    last_exception = net_err
                    break

            if model_succeeded:
                break

        if not data:
            if last_exception:
                raise last_exception
            raise RuntimeError("Seluruh model dan API key dalam failover cascade gagal.")

        # Ekstraksi respons teks dari struktur candidates Gemini
        content_text = ""
        tokens_in = 0
        tokens_out = 0

        try:
            candidates = data.get("candidates", [])
            if candidates and "content" in candidates[0]:
                parts = candidates[0]["content"].get("parts", [])
                if parts:
                    content_text = parts[0].get("text", "")

            usage = data.get("usageMetadata", {})
            tokens_in = usage.get("promptTokenCount", 0)
            tokens_out = usage.get("candidatesTokenCount", 0)

        except Exception as e:
            logger.error(f"Gagal mem-parsing payload respons Gemini: {e}")
            raise ValueError(f"Malformed Gemini API response: {e}")

        return LLMResponse(
            content=content_text,
            provider=self.provider_name,
            model_name=used_model,
            latency_ms=0,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            raw=data,
        )


def get_llm_provider(
    provider_name: Optional[str] = None,
    cache: Optional[DiskCache] = None,
    **kwargs: Any,
) -> LLMProvider:
    """
    Factory function untuk mendapatkan instans LLMProvider sesuai konfigurasi.
    """
    selected = (provider_name or settings.LLM_PROVIDER or "mock").lower()

    if selected == "gemini":
        return GeminiProvider(cache=cache, **kwargs)
    elif selected == "mock":
        return MockProvider(cache=cache, **kwargs)
    else:
        logger.warning(
            f"Provider '{selected}' belum didukung penuh atau belum dikonfigurasi. Menggunakan MockProvider."
        )
        return MockProvider(cache=cache, **kwargs)
