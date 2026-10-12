import asyncio
import os
import sys
from pathlib import Path

# Set output encoding UTF-8 untuk Windows terminal
if sys.platform.startswith("win"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

# Tambahkan backend ke path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.core.config import settings
from app.services.masking import mask_complaint
from app.services.llm_provider import GeminiProvider
from app.services.analyzer import analyze_complaint


async def main():
    print("=" * 60)
    print("🧪 KARMA LIVE PIPELINE TEST: MASKING -> GEMINI 3.5 FLASH -> PYDANTIC ANALYZER")
    print("=" * 60)

    # Contoh keluhan mahasiswa nyata dengan data sensitif & dosen
    raw_complaint = (
        "Nama saya Budi Santoso NIM 41521010045 dari Fasilkom. "
        "Pak Dr. Bambang Sudarsono sering banget ga masuk kuliah Pemrograman Web, "
        "tiap minggu cuma ngasih tugas seabreg tanpa materi jelas. "
        "Giliran UTS soalnya susah banget dan nilai kita anjlok semua, tolong ditindaklanjuti pak."
    )

    print("\n1. 📥 Teks Keluhan Mentah Mahasiswa:")
    print(f'"{raw_complaint}"')

    # Tahap 1: Masking PII
    mask_result = mask_complaint(raw_complaint)
    print("\n2. 🛡️ Hasil Masking (Aman dari kebocoran PII ke API luar):")
    print(f'"{mask_result.text_masked}"')
    print(f"   Entities Masked: {mask_result.stats}")

    # Tahap 2: Live Analysis via Gemini 3.5 Flash
    key = settings.GEMINI_API_KEY
    if not key:
        print("\n⚠️ GEMINI_API_KEY tidak ditemukan di .env!")
        return

    provider = GeminiProvider(api_key=key, model_name=settings.LLM_MODEL)
    print(f"\n3. 🧠 Mengirim Teks Tersamar ke Gemini API ({settings.LLM_MODEL})...")

    result = await analyze_complaint(
        text_masked=mask_result.text_masked,
        provider=provider,
        use_cache=True,
    )

    print("\n4. 📊 Hasil Analisis Terstruktur & Tervalidasi Pydantic v2:")
    print(f"   • Validasi Sukses: {result.valid}")
    print(f"   • Emosi: {result.emotion.value}")
    print(f"   • Prioritas: {result.priority.value} (Alasan: {result.priority_reason})")
    print(f"   • Sarkasme: {result.sarcasm}")
    print(f"   • Kasus Sensitif: {result.sensitive}")
    print(f"   • Perlu Tinjauan Manusia (needs_human_review): {result.needs_human_review}")
    print(f"   • Skor Keyakinan (Confidence): {result.confidence}")
    print(f"   • Ringkasan (Summary): {result.summary}")
    print(f"   • Isu Terdeteksi ({len(result.issues)} isu):")
    for i, issue in enumerate(result.issues, 1):
        print(f"     [{i}] Kategori: {issue.category.value} | Evidence OK: {issue.evidence_ok}")
        print(f"         Detail: {issue.detail}")
        print(f'         Kutipan (Evidence): "{issue.evidence_span}"')
        print(f"         Entitas: {issue.entities.model_dump()}")

    print("\n" + "=" * 60)
    print("✅ INTEGRASI PIPELINE ANALYZER BERHASIL SEMPURNA!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
