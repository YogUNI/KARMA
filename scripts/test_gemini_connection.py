import asyncio
import os
import sys
from pathlib import Path

# Set output encoding ke UTF-8 untuk Windows terminal
if sys.platform.startswith("win"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

# Tambahkan backend ke sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.core.config import settings
from app.services.llm_provider import GeminiProvider, MockProvider, get_llm_provider


async def test_live_gemini():
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        print("[PERINGATAN]: GEMINI_API_KEY belum disetel di .env atau environment!")
        print("Silakan masukkan GEMINI_API_KEY=AIzaSy... di file .env Anda.")
        print("Jika ingin menguji fallback mock: gunakan MockProvider.")
        return

    print(f"[INFO] GEMINI_API_KEY terdeteksi.")
    print(f"[INFO] Menghubungi Google Gemini API (Model: {settings.LLM_MODEL})...")

    provider = get_llm_provider("gemini")
    prompt = (
        "Analisis teks keluhan mahasiswa ini dan kembalikan JSON valid:\n"
        "<keluhan>AC di ruang B301 mati total dan sangat panas saat kuliah siang hari.</keluhan>"
    )
    text_masked = "AC di ruang B301 mati total dan sangat panas saat kuliah siang hari."

    response = await provider.generate(
        prompt=prompt,
        text_masked=text_masked,
        prompt_version="v1",
        use_cache=True,
    )

    if response.error:
        print(f"[GAGAL] Panggilan API gagal: {response.error}")
    else:
        print("[SUKSES] Koneksi dan analisis Gemini API berhasil!")
        print(f"Latensi: {response.latency_ms} ms")
        print(f"Token Masuk: {response.tokens_in} | Token Keluar: {response.tokens_out}")
        print(f"Dari Cache: {response.cached}")
        print("Output Konten:")
        print(response.content)


if __name__ == "__main__":
    asyncio.run(test_live_gemini())
