import os
import sys

# Tambahkan direktori root backend ke sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.session import SessionLocal
from app.db.models import Admin
from app.core.security import hash_password

# Kata sandi default untuk seluruh akun biro demo UMB
DEMO_PASSWORD = "admin123"
DEMO_HASH = hash_password(DEMO_PASSWORD)

# Daftar Resmi 10 Biro Universitas Mercu Buana + Satgas PPKS (Total 11 Unit)
UMB_ADMIN_ACCOUNTS = [
    {
        "email": "admin@karma.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Sekretariat Rektorat / BKP Kampus UMB",
        "role": "super_admin",
        "biro": "ALL",
    },
    {
        "email": "biro.akademik@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Administrasi Pembelajaran (BAP UMB)",
        "role": "biro_officer",
        "biro": "BAP",  # AKD (Nilai, KRS, Wisuda, Kurikulum)
    },
    {
        "email": "biro.mutu@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Penjaminan Mutu & Dekanat (BPM UMB)",
        "role": "biro_officer",
        "biro": "BPM",  # DSN (Dosen, RPS, EDOM)
    },
    {
        "email": "biro.sarana@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Sarana dan Prasarana (BSP UMB)",
        "role": "biro_officer",
        "biro": "BSP",  # FAS (AC, Toilet, Lift, Parkir, Ruang Kuliah)
    },
    {
        "email": "layanan.terpadu@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Unit Layanan Terpadu Loket Gd. D (ULT UMB)",
        "role": "biro_officer",
        "biro": "ULT",  # ADM (Legalisir ijazah, surat aktif fisik, surat riset tatap muka)
    },
    {
        "email": "biro.ti@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Operasional Teknologi Informasi (BTI UMB)",
        "role": "biro_officer",
        "biro": "BTI",  # ADM (SIAKAD, WiFi, Server, PC Lab, Proyektor)
    },
    {
        "email": "biro.keuangan@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Administrasi Keuangan (BAK UMB)",
        "role": "biro_officer",
        "biro": "BAK",  # KEU (UKT, Tagihan, Cicilan, Virtual Account)
    },
    {
        "email": "biro.kemahasiswaan@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Direktorat Kemahasiswaan & Ormawa (DITMAWA UMB)",
        "role": "biro_officer",
        "biro": "DITMAWA",  # KMH (BEM, HIMA, Beasiswa KIP, SKP, Dispensasi Lomba)
    },
    {
        "email": "satgas.ppks@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Satgas PPKS & Konseling Kampus UMB",
        "role": "biro_officer",
        "biro": "PPKS",  # KSJ (Sensitif, Bullying, Pelecehan, Hotline 24 Jam)
    },
    {
        "email": "humas@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Biro Humas & Customer Care (HUMAS UMB)",
        "role": "biro_officer",
        "biro": "HUMAS",  # LNN (Informasi Umum, Siaran Pers, osTicket Support)
    },
    {
        "email": "perpustakaan@mercubuana.ac.id",
        "password_hash": DEMO_HASH,
        "name": "Perpustakaan UMB & Literasi Riset (PERPUS UMB)",
        "role": "biro_officer",
        "biro": "PERPUS",  # ADM (Menara Tower, Cek Turnitin, E-Journal, Bebas Pustaka)
    },
]


def seed_all_umb_admins():
    """
    Menyemai seluruh akun biro resmi Universitas Mercu Buana ke basis data PostgreSQL.
    Bersifat idempoten (tidak menduplikasi akun jika sudah ada).
    """
    db = SessionLocal()
    created_count = 0
    updated_count = 0

    print("=" * 65)
    print("🏛️ SEEDING AKUN BIRO RESMI UNIVERSITAS MERCU BUANA (UMB)")
    print("=" * 65)

    try:
        for acc in UMB_ADMIN_ACCOUNTS:
            admin = db.query(Admin).filter(Admin.email == acc["email"]).first()
            if not admin:
                new_admin = Admin(**acc)
                db.add(new_admin)
                created_count += 1
                print(f"[BARU] ✅ {acc['email']} -> {acc['name']} (Biro: {acc['biro']})")
            else:
                admin.name = acc["name"]
                admin.biro = acc["biro"]
                admin.role = acc["role"]
                admin.password_hash = acc["password_hash"]
                updated_count += 1
                print(f"[UPDATE] 🔄 {acc['email']} -> Kredensial & biro diperbarui ({acc['biro']})")

        db.commit()
        print("-" * 65)
        print(f"🎉 SELESAI: {created_count} akun baru dibuat, {updated_count} akun diperbarui.")
        print(f"🔑 Password Default Seluruh Akun Biro: '{DEMO_PASSWORD}'")
        print("=" * 65)

    except Exception as exc:
        db.rollback()
        print(f"❌ [GAGAL] Terjadi kesalahan: {exc}")
    finally:
        db.close()


if __name__ == "__main__":
    if sys.platform.startswith("win"):
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    seed_all_umb_admins()

