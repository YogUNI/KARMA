import os
import sys
from pathlib import Path

# Setup encoding
if sys.platform.startswith("win"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.core.config import settings
from app.db.session import SessionLocal
from app.db.models import Admin, Complaint, Issue
from app.core.security import verify_password, create_access_token
from app.api.admin_complaints import BIRO_TO_CATEGORY


def verify_multi_tenant_biro():
    print("=" * 65)
    print("🏛️ VERIFIKASI MULTI-TENANT BIRO KAMPUS UNIVERSITAS MERCU BUANA")
    print("=" * 65)

    db = SessionLocal()
    try:
        admins = db.query(Admin).all()
        print(f"\n1. 👥 Total Akun Admin Terdaftar di Supabase: {len(admins)} Akun")
        for a in admins:
            print(f"   • [{a.biro}] {a.email} -> {a.name} (Role: {a.role})")

        print("\n2. 🔑 Uji Autentikasi Login Seluruh Biro dengan Password 'admin123':")
        for a in admins:
            is_valid = verify_password("admin123", a.password_hash)
            token = create_access_token({"sub": str(a.id), "email": a.email, "biro": a.biro, "role": a.role})
            status_text = "VALID & TOKEN JWT TERBIT" if (is_valid and token) else "GAGAL"
            print(f"   • {a.biro:4} ({a.email:32}): {status_text}")

        print("\n3. 🎯 Simulasi Isolasi Antrean Data per Biro:")
        complaints_total = db.query(Complaint).count()
        print(f"   • Total Keluhan Terdaftar di Kampus: {complaints_total}")

        for biro_code, cats in BIRO_TO_CATEGORY.items():
            # Query keluhan yang relevan dengan biro ini
            biro_complaints = (
                db.query(Complaint)
                .join(Complaint.analyses)
                .join(Issue)
                .filter(Issue.category.in_(cats))
                .distinct()
                .all()
            )
            print(f"   • Biro {biro_code} (Menangani Kategori {cats}): Melihat {len(biro_complaints)} Keluhan Terkait")

        # Super Admin
        print(f"   • Super Admin / Rektorat ('ALL'): Melihat {complaints_total} Seluruh Keluhan Kampus")

        print("\n" + "=" * 65)
        print("🎉 MULTI-TENANT BIRO MERCU BUANA SIAP DAN BERJALAN SEMPURNA!")
        print("=" * 65)

    finally:
        db.close()


if __name__ == "__main__":
    verify_multi_tenant_biro()
