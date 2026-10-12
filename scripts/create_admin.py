import os
import sys

# Tambahkan direktori root backend ke sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.session import SessionLocal
from app.db.models import Admin

DEFAULT_ADMINS = [
    {
        "email": "admin@karma.ac.id",
        # Hash sementara/mock bcrypt untuk admin123
        "password_hash": "$2b$12$e80yq9tXy9jWw8/N2Qj0/uPq8xM1VqVjS.e1M01/y3d.QoZp7yJ6e",
        "name": "Sekretariat Triase Kampus",
        "role": "super_admin",
        "biro": "ALL"
    },
    {
        "email": "biro.umb@mercubuana.ac.id",
        "password_hash": "$2b$12$e80yq9tXy9jWw8/N2Qj0/uPq8xM1VqVjS.e1M01/y3d.QoZp7yJ6e",
        "name": "Dr. Ir. Suharyanto, M.T. (Biro Terpadu UMB)",
        "role": "biro_officer",
        "biro": "BSP"
    }
]


def create_initial_admins():
    """
    Skrip idempoten pembuatan akun admin default (T-17).
    Tidak menduplikasi akun jika email sudah ada.
    """
    db = SessionLocal()
    created_count = 0
    try:
        for admin_data in DEFAULT_ADMINS:
            existing = db.query(Admin).filter(Admin.email == admin_data["email"]).first()
            if not existing:
                admin = Admin(**admin_data)
                db.add(admin)
                created_count += 1
                print(f"[OK] Admin dibuat: {admin_data['email']} ({admin_data['name']})")
            else:
                print(f"[SKIP] Admin sudah ada: {admin_data['email']}")
        db.commit()
        print(f"\nSelesai: {created_count} akun baru ditambahkan ke database.")
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Gagal membuat admin: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    create_initial_admins()
