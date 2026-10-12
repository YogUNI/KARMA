import asyncio
import os
import sys
from pathlib import Path

# Setup encoding
if sys.platform.startswith("win"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

# Tambahkan backend ke path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import httpx
from app.db.session import SessionLocal
from app.schemas.complaint import ComplaintCreateRequest
from app.services.complaint_service import create_and_process_complaint
from app.db.models import Complaint, Analysis, Issue


async def test_live_supabase_submission():
    print("=" * 65)
    print("🚀 LIVE TEST STEP 9: SUBMIT COMPLAINT KE POSTGRESQL SUPABASE")
    print("=" * 65)

    complaint_text = (
        "Nama saya Siti Rahma NIM 41521010088 dari Fasilkom UMB. "
        "AC di laboratorium komputer B202 mati total sudah 2 minggu belum dibetulkan. "
        "Suhu ruangan panas sekali sampai beberapa PC overhead dan mati mendadak saat praktikum."
    )

    req = ComplaintCreateRequest(
        text=complaint_text,
        is_anonymous=False,
        contact="081234567890",
    )

    db = SessionLocal()
    try:
        print("\n1. 📡 Memproses pengiriman keluhan via complaint_service...")
        complaint = await create_and_process_complaint(req, db)

        print("\n2. ✅ Keluhan berhasil tersimpan di PostgreSQL Supabase!")
        print(f"   • ID Database: {complaint.id}")
        print(f"   • Kode Tiket (8-char unik): {complaint.ticket_code}")
        print(f"   • Teks Tersamar (text_masked): {complaint.text_masked}")
        print(f"   • Status: {complaint.status}")
        print(f"   • Prioritas Terhitung: {complaint.priority}")
        print(f"   • Kasus Sensitif: {complaint.sensitive}")
        print(f"   • Perlu Tinjauan Admin: {complaint.needs_human_review}")

        # Verifikasi record Analysis & Issues yang terhubung
        analyses = db.query(Analysis).filter(Analysis.complaint_id == complaint.id).all()
        print(f"\n3. 🧠 Record Analisis Tersimpan ({len(analyses)} record):")
        for an in analyses:
            print(f"   • Model: {an.model_name} (Provider: {an.provider})")
            print(f"   • Emosi: {an.emotion} | Sarcasm: {an.sarcasm} | Confidence: {an.confidence}")
            print(f"   • Ringkasan: {an.summary}")
            
            issues = db.query(Issue).filter(Issue.analysis_id == an.id).all()
            print(f"   • Isu Teridentifikasi ({len(issues)} isu):")
            for is_item in issues:
                print(f"     - [{is_item.category}] {is_item.detail} (Evidence OK: {is_item.evidence_ok})")
                print(f'       Kutipan: "{is_item.evidence_span}"')

        print("\n" + "=" * 65)
        print("🎉 INTEGRASI SUPABASE & ENDPOINT PIPELINE SUKSES 100%!")
        print("=" * 65)

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_live_supabase_submission())
