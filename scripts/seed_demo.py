"""
Skrip Seed Demo Otomatis KARMA (scripts/seed_demo.py)
Mengisi database lokal PostgreSQL dengan data realistis 11 Unit Biro Resmi UMB + Satgas PPKS.
Menjamin:
1. Tiket preset halaman /status ('K7M3QX2P' status baru dan 'B4N8K19L' status selesai dengan balasan resmi) selalu tersedia.
2. Setiap biro UMB (BSP, BAP, ULT, BTI, BAK, BPM, DITMAWA, PPKS, HUMAS, PERPUS, BKP) memiliki data aduan realistis.
3. Mengisikan relasi Analysis, Issues, Embeddings, Clusters, dan Replies secara utuh.
4. Idempoten: aman dijalankan berulang kali tanpa membuat duplikasi tiket.
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Handle Windows cp1252 console encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Tambahkan direktori root proyek ke sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "backend"))

from app.db.session import SessionLocal
from app.db.models import Admin, Complaint, Analysis, Issue, Reply, Embedding, Cluster, ClusterMember
from app.services.embeddings import compute_text_embedding


def now_utc():
    return datetime.now(timezone.utc)


DEMO_TICKETS = [
    # 1. Preset Halaman /status: K7M3QX2P (Status Baru - BSP)
    {
        "ticket_code": "K7M3QX2P",
        "text_masked": "AC di Gedung D lantai 2 ruang D-202 Kampus Meruya sudah 2 hari mati total dan pengap banget. Mahasiswa keringetan gak fokus kuliah statistik tolong segera diperbaiki min.",
        "status": "baru",
        "priority": "Tinggi",
        "sensitive": False,
        "needs_human_review": True,
        "created_delta_hours": 3,
        "target_biro": "BSP",
        "category": "FAS",
        "summary": "AC ruang D-202 Kampus Meruya mati total selama 2 hari saat perkuliahan berlangsung.",
        "detail": "Kerusakan pendingin ruangan (AC) di Gedung D lantai 2 ruang D-202 menyebabkan ruang kelas pengap.",
        "evidence_span": "AC di Gedung D lantai 2 ruang D-202 Kampus Meruya sudah 2 hari mati total",
        "entities": {"lokasi": "Gedung D Lt. 2 Ruang D-202", "perangkat": "AC"},
        "emotion": "kecewa",
        "sarcasm": False,
        "has_reply": False,
    },
    # 2. Preset Halaman /status: B4N8K19L (Status Selesai - Ada Balasan Resmi - BSP)
    {
        "ticket_code": "B4N8K19L",
        "text_masked": "AC di ruang D-302 Kampus Meruya bocor air menetes ke meja mahasiswa dan suaranya berisik banget mengganggu konsentrasi belajar.",
        "status": "selesai",
        "priority": "Sedang",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 48,
        "target_biro": "BSP",
        "category": "FAS",
        "summary": "AC ruang D-302 bocor menetes ke meja kuliah dan mengeluarkan suara bising.",
        "detail": "Kebocoran air freon dan suara getaran bising kompresor AC ruang D-302 Gedung D.",
        "evidence_span": "AC di ruang D-302 Kampus Meruya bocor air menetes ke meja",
        "entities": {"lokasi": "Ruang D-302 Gedung D", "perangkat": "AC Split"},
        "emotion": "kecewa",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas laporan dan kepedulian yang Saudara sampaikan melalui portal KARMA mengenai kendala AC di ruang D-302. "
            "Sesuai Standar Operasional Prosedur Biro Sarana dan Prasarana (SOP BSP Bagian 4 SLA Fasilitas), tim teknisi piket sarpras kampus telah melakukan inspeksi visual, "
            "pembersihan filter indoor, serta perbaikan pipa pembuangan air AC pada hari Kamis pukul 11.00 WIB. "
            "Saat ini unit AC telah berfungsi normal dan suhu ruangan kembali sejuk. Terima kasih atas kerja sama Saudara dalam menjaga mutu fasilitas Universitas Mercu Buana."
        ),
        "approved_biro": "BSP",
    },
    # 3. Biro Administrasi Pembelajaran (BAP) - Akademik KRS
    {
        "ticket_code": "BAP20261",
        "text_masked": "Jadwal matkul Pemrograman Web dan Basis Data Lanjut bentrok di portal SIA. Mau revisi KRS tapi kuota kelas paralel penuh semua min tolong dibantu koordinasi kaprodi.",
        "status": "diproses",
        "priority": "Tinggi",
        "sensitive": False,
        "needs_human_review": True,
        "created_delta_hours": 12,
        "target_biro": "BAP",
        "category": "AKD",
        "summary": "Jadwal matkul bentrok di portal SIA dan kuota kelas paralel penuh saat periode revisi KRS.",
        "detail": "Benturan jadwal kuliah tatap muka dan keterbatasan kuota kelas paralel pada portal SIA akademik.",
        "evidence_span": "matkul Pemrograman Web dan Basis Data Lanjut bentrok di portal SIA",
        "entities": {"mata_kuliah": "Pemrograman Web & Basis Data Lanjut", "sistem": "Portal SIA"},
        "emotion": "cemas",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas laporan yang Saudara sampaikan. "
            "Sesuai Standar Operasional Prosedur BAP UMB Bagian 2 (Alur Registrasi & Revisi KRS), berkas permohonan Saudara telah diteruskan ke Program Studi Teknik Informatika "
            "untuk pembukaan kuota kelas paralel tambahan. Silakan cek pembaruan jadwal pada akun portal SIA Saudara atau konfirmasi melalui WhatsApp resmi BAP UMB (0851-8315-3369)."
        ),
        "approved_biro": "BAP",
    },
    # 4. Unit Layanan Terpadu (ULT) - Loket Gedung D
    {
        "ticket_code": "ULT30182",
        "text_masked": "Permohonan legalisir ijazah cap basah dan surat aktif kuliah di loket ULT Gedung D sudah lewat 4 hari belum selesai, padahal butuh buat berkas lamaran kerja mendesak.",
        "status": "baru",
        "priority": "Sedang",
        "sensitive": False,
        "needs_human_review": True,
        "created_delta_hours": 6,
        "target_biro": "ULT",
        "category": "ADM",
        "summary": "Permohonan legalisir ijazah dan surat aktif kuliah di loket ULT Gedung D belum selesai melebihi SLA.",
        "detail": "Keterlambatan verifikasi fisik cap basah berkas legalisir pada meja counter Unit Layanan Terpadu.",
        "evidence_span": "legalisir ijazah cap basah dan surat aktif kuliah di loket ULT Gedung D",
        "entities": {"lokasi": "Loket Gedung D Lt. Dasar", "dokumen": "Legalisir Ijazah & Surat Aktif Kuliah"},
        "emotion": "kecewa",
        "sarcasm": False,
        "has_reply": False,
    },
    # 5. Biro Teknologi Informasi (BTI) - WiFi & SIA
    {
        "ticket_code": "BTI40915",
        "text_masked": "Koneksi WiFi @umb-hotspot di Gedung B Lantai 3 sering putus dan error login portal SSO SIA muncul 502 Bad Gateway saat akses e-learning.",
        "status": "selesai",
        "priority": "Tinggi",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 36,
        "target_biro": "BTI",
        "category": "ADM",
        "summary": "Koneksi WiFi hotspot kampus putus dan portal SIA e-learning mengalami kendala 502 Bad Gateway.",
        "detail": "Gangguan perangkat access point WiFi Gedung B Lt. 3 dan lonjakan beban request autentikasi SSO SIA.",
        "evidence_span": "Koneksi WiFi @umb-hotspot di Gedung B Lantai 3 sering putus dan error login portal SSO SIA",
        "entities": {"jaringan": "@umb-hotspot", "lokasi": "Gedung B Lt. 3", "layanan": "Portal SIA / E-Learning"},
        "emotion": "marah",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas laporan kendala konektivitas yang Saudara sampaikan. "
            "Sesuai SOP Layanan Infrastruktur BTI UMB Bagian 3, tim jaringan telah melakukan restart serta konfigurasi ulang Access Point Gedung B Lantai 3 "
            "dan melakukan optimasi load balancer server portal SIA. Saat ini koneksi internet dan akses e-learning telah beroperasi stabil normal kembali."
        ),
        "approved_biro": "BTI",
    },
    # 6. Biro Administrasi Keuangan (BAK) - Tagihan UKT & VA
    {
        "ticket_code": "BAK50821",
        "text_masked": "Sudah bayar UKT semester ganjil via Virtual Account BCA sejak 3 hari lalu bukti transfer ada tapi status tagihan di SIA masih belum lunas tolong sinkronisasi min.",
        "status": "diproses",
        "priority": "Tinggi",
        "sensitive": False,
        "needs_human_review": True,
        "created_delta_hours": 18,
        "target_biro": "BAK",
        "category": "KEU",
        "summary": "Pembayaran UKT via Virtual Account BCA belum tersinkronisasi lunas pada portal SIA.",
        "detail": "Keterlambatan rekonsiliasi data mutasi bank mitra Virtual Account BCA dengan modul keuangan SIA.",
        "evidence_span": "bayar UKT semester ganjil via Virtual Account BCA sejak 3 hari lalu",
        "entities": {"metode": "Virtual Account BCA", "tagihan": "UKT Semester Ganjil"},
        "emotion": "cemas",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas konfirmasi pembayaran yang Saudara sampaikan. "
            "Sesuai ketentuan SOP Biro Administrasi Keuangan (BAK UMB), berkas bukti setor Saudara sedang dicocokkan dengan log mutasi perbankan pusat. "
            "Proses sinkronisasi data tagihan ke portal SIA membutuhkan waktu maksimal 1 hari kerja. Silakan periksa kembali akun SIA Saudara besok pagi."
        ),
        "approved_biro": "BAK",
    },
    # 7. Biro Penjaminan Mutu & Dekanat (BPM) - Mutu Kuliah & Dosen
    {
        "ticket_code": "BPM60734",
        "text_masked": "Dosen pengampu matkul Kalkulus II sudah 4 kali tidak hadir tanpa kelas pengganti dan tidak membagikan materi silabus RPS kepada mahasiswa.",
        "status": "baru",
        "priority": "Tinggi",
        "sensitive": False,
        "needs_human_review": True,
        "created_delta_hours": 8,
        "target_biro": "BPM",
        "category": "DSN",
        "summary": "Dosen pengampu tidak hadir perkuliahan sebanyak 4 kali tanpa kompensasi jam dan silabus RPS.",
        "detail": "Pelanggaran standar mutu kehadiran mengajar dosen dan keterbukaan silabus rancangan pembelajaran semester.",
        "evidence_span": "Dosen pengampu matkul Kalkulus II sudah 4 kali tidak hadir tanpa kelas pengganti",
        "entities": {"mata_kuliah": "Kalkulus II", "isu": "Ketidakhadiran Dosen & Ketiadaan RPS"},
        "emotion": "kecewa",
        "sarcasm": False,
        "has_reply": False,
    },
    # 8. Direktorat Kemahasiswaan (DITMAWA) - Beasiswa & Ormawa
    {
        "ticket_code": "DIT70642",
        "text_masked": "Pengajuan dana bantuan operasional delegasi lomba Pekan Ilmiah Mahasiswa Nasional (PIMNAS) UKM Riset belum diverifikasi oleh bidang kemahasiswaan.",
        "status": "diproses",
        "priority": "Sedang",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 24,
        "target_biro": "DITMAWA",
        "category": "KMH",
        "summary": "Pengajuan dana bantuan operasional delegasi kompetisi PIMNAS UKM Riset menunggu verifikasi.",
        "detail": "Pemeriksaan kelengkapan proposal pendanaan kejuaraan kompetisi mahasiswa tingkat nasional.",
        "evidence_span": "dana bantuan operasional delegasi lomba Pekan Ilmiah Mahasiswa Nasional",
        "entities": {"kegiatan": "Delegasi PIMNAS", "unit": "UKM Riset Mahasiswa"},
        "emotion": "netral",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas pengajuan aspirasi Saudara. "
            "Sesuai SOP Pelayanan Kemahasiswaan DITMAWA UMB, proposal delegasi Saudara saat ini sedang dalam tahap review kelayakan anggaran oleh tim penalaran. "
            "Hasil verifikasi dan konfirmasi pencairan akan diinformasikan ke email resmi ormawa pengusul."
        ),
        "approved_biro": "DITMAWA",
    },
    # 9. Satgas PPKS (Kasus Sensitif & Konseling) - KSJ
    {
        "ticket_code": "PPK80555",
        "text_masked": "Saya merasa tidak nyaman dan mengalami pelecehan verbal di area koridor tangga Gedung C, tolong pendampingan konseling tertutup dari satgas.",
        "status": "diproses",
        "priority": "Tinggi",
        "sensitive": True,
        "needs_human_review": True,
        "created_delta_hours": 5,
        "target_biro": "PPKS",
        "category": "KSJ",
        "summary": "Laporan dugaan pelecehan verbal di koridor kampus dan permohonan pendampingan konseling Satgas PPKS.",
        "detail": "Pengaduan keamanan personal mahasiswa dengan permintaan pendampingan psikologis tertutup.",
        "evidence_span": "mengalami pelecehan verbal di area koridor tangga Gedung C",
        "entities": {"lokasi": "Koridor Gedung C", "layanan": "Konseling Psikologis"},
        "emotion": "takut",
        "sarcasm": False,
        "has_reply": False,  # Dilarang balasan otomatis sesuai Aturan Wajib #5
    },
    # 10. Perpustakaan & Riset (PERPUS) - Turnitin & E-Journal
    {
        "ticket_code": "PER90466",
        "text_masked": "Akses download jurnal internasional ScienceDirect lewat akun perpus UMB error 'License Expired' dan antrean cek Turnitin skripsi lama banget min.",
        "status": "baru",
        "priority": "Sedang",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 15,
        "target_biro": "PERPUS",
        "category": "ADM",
        "summary": "Kendala lisensi unduh jurnal ScienceDirect perpustakaan dan durasi antrean cek Turnitin skripsi.",
        "detail": "Koneksi gateway repositori jurnal internasional dan proses validasi berkas uji similaritas tugas akhir.",
        "evidence_span": "jurnal internasional ScienceDirect lewat akun perpus UMB error dan antrean cek Turnitin",
        "entities": {"layanan": "ScienceDirect & Turnitin", "lokasi": "Perpustakaan Menara Lt. 3"},
        "emotion": "kecewa",
        "sarcasm": False,
        "has_reply": False,
    },
    # 11. Biro Humas & Customer Care (HUMAS) - Informasi Publik
    {
        "ticket_code": "HUM01377",
        "text_masked": "Mohon informasi resmi mengenai alur perpindahan jam kuliah dari kelas reguler ke kelas karyawan dan jadwal wisuda periode semester ini.",
        "status": "selesai",
        "priority": "Rendah",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 60,
        "target_biro": "HUMAS",
        "category": "LNN",
        "summary": "Permintaan informasi prosedur alur mutasi kelas perkuliahan karyawan dan jadwal wisuda universitas.",
        "detail": "Layanan informasi publik dan konsultasi prosedur akademik civitas melalui meja customer care.",
        "evidence_span": "informasi resmi mengenai alur perpindahan jam kuliah dari kelas reguler ke kelas karyawan",
        "entities": {"topik": "Mutasi Kelas Karyawan & Kalender Wisuda"},
        "emotion": "netral",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas pertanyaan yang Saudara sampaikan melalui portal KARMA. "
            "Sesuai panduan layanan Biro Hubungan Masyarakat (HUMAS UMB), informasi lengkap alur mutasi kelas perkuliahan dapat diunduh pada portal resmi mercubuana.ac.id "
            "atau dengan mengunjungi Helpdesk osTicket Customer Care. Salam hangat untuk kegiatan akademik Saudara."
        ),
        "approved_biro": "HUMAS",
    },
    # 12. Biro Kepuasan Pengguna / Rektorat (BKP) - Evaluasi Fasilitas Lintas Kampus
    {
        "ticket_code": "BKP12288",
        "text_masked": "Laporan rekapitulasi masukan mahasiswa mengenai fasilitas parkir motor Gedung Parkir Meruya yang sering penuh dan tidak teratur saat jam kuliah sore.",
        "status": "selesai",
        "priority": "Sedang",
        "sensitive": False,
        "needs_human_review": False,
        "created_delta_hours": 72,
        "target_biro": "BKP",
        "category": "LNN",
        "summary": "Masukan evaluasi tata kelola gedung parkir mahasiswa Kampus Meruya pada jam perkuliahan sore.",
        "detail": "Evaluasi kepuasan sarana umum civitas akademika terkait kapasitas dan ketertiban area parkir kampus.",
        "evidence_span": "fasilitas parkir motor Gedung Parkir Meruya yang sering penuh dan tidak teratur",
        "entities": {"lokasi": "Gedung Parkir Kampus Meruya", "fasilitas": "Parkir Kendaraan"},
        "emotion": "netral",
        "sarcasm": False,
        "has_reply": True,
        "reply_text": (
            "Terima kasih atas evaluasi dan masukan konstruktif yang disampaikan. "
            "Sekretariat Rektorat / Biro Kepuasan Pengguna (BKP UMB) telah mencatat laporan ini dalam agenda rapat koordinasi operasional kampus "
            "bersama Biro Sarana dan Prasarana serta pengelola keamanan untuk penataan zoning parkir kendaraan."
        ),
        "approved_biro": "BKP",
    },
]


def seed_demo_data():
    """Menyemai data demo ke database lokal PostgreSQL secara idempoten."""
    print("=" * 70)
    print("🚀 MEMULAI SEEDING DATA DEMO RESMI KARMA (11 BIRO KAMPUS UMB)")
    print("=" * 70)

    db = SessionLocal()
    try:
        # 1. Pastikan seluruh akun admin biro tersedia
        from scripts.create_admin import seed_all_umb_admins
        print("\n[1/4] Memastikan integritas akun admin 11 biro UMB...")
        seed_all_umb_admins()

        # Ambil map email admin ke ID admin
        admins = db.query(Admin).all()
        admin_map = {a.biro: a.id for a in admins}

        # 2. Iterasi dan suntikkan tiket demo
        print("\n[2/4] Menyuntikkan tiket keluhan realistis ke tabel complaints...")
        inserted_count = 0
        skipped_count = 0

        created_complaints = []

        for item in DEMO_TICKETS:
            code = item["ticket_code"]
            existing = db.query(Complaint).filter(Complaint.ticket_code == code).first()
            if existing:
                skipped_count += 1
                created_complaints.append(existing)
                continue

            created_time = now_utc() - timedelta(hours=item.get("created_delta_hours", 1))

            complaint = Complaint(
                ticket_code=code,
                text_masked=item["text_masked"],
                is_anonymous=True,
                status=item["status"],
                needs_human_review=item["needs_human_review"],
                priority=item["priority"],
                sensitive=item["sensitive"],
                created_at=created_time,
                updated_at=created_time,
            )
            db.add(complaint)
            db.flush()

            # Tambahkan Analysis
            result_json = {
                "target_biro": item["target_biro"],
                "summary": item["summary"],
                "issues": [
                    {
                        "category": item["category"],
                        "target_biro": item["target_biro"],
                        "detail": item["detail"],
                        "evidence_span": item["evidence_span"],
                        "evidence_ok": True,
                        "entities": item["entities"],
                    }
                ],
                "emotion": item["emotion"],
                "sarcasm": item["sarcasm"],
                "priority": item["priority"],
                "priority_reason": f"Disposisi otomatis ke unit {item['target_biro']}.",
                "confidence": 0.95,
                "needs_human_review": item["needs_human_review"],
                "sensitive": item["sensitive"],
            }

            analysis = Analysis(
                complaint_id=complaint.id,
                provider="gemini",
                model_name="gemini-3.8-flash",
                prompt_version="v2",
                result_json=result_json,
                valid=True,
                confidence=0.95,
                emotion=item["emotion"],
                sarcasm=item["sarcasm"],
                summary=item["summary"],
                priority_reason=f"Disposisi ke biro {item['target_biro']} berpedoman pada SOP kampus.",
                latency_ms=120,
                created_at=created_time,
            )
            db.add(analysis)
            db.flush()

            # Tambahkan Issue
            issue = Issue(
                analysis_id=analysis.id,
                category=item["category"],
                detail=item["detail"],
                entities_json=item["entities"],
                evidence_span=item["evidence_span"],
                evidence_ok=True,
            )
            db.add(issue)

            # Tambahkan Embedding Vektor
            vec = compute_text_embedding(item["text_masked"])
            embedding = Embedding(
                complaint_id=complaint.id,
                model_name="n-gram-feature-hash-128",
                dim=len(vec),
                vector=vec,
                created_at=created_time,
            )
            db.add(embedding)

            # Tambahkan Reply jika ada
            if item.get("has_reply") and item.get("reply_text"):
                approver_biro = item.get("approved_biro", "BSP")
                approver_id = admin_map.get(approver_biro, admin_map.get("ALL"))
                reply = Reply(
                    complaint_id=complaint.id,
                    draft_text=item["reply_text"],
                    final_text=item["reply_text"],
                    approved_by=approver_id,
                    approved_at=created_time + timedelta(hours=2),
                )
                db.add(reply)

            inserted_count += 1
            created_complaints.append(complaint)

        db.commit()
        print(f"   -> Berhasil menyuntikkan {inserted_count} tiket baru ({skipped_count} tiket sudah ada sebelumnya).")

        # 3. Bentuk Klaster Semantik Contoh untuk Fasilitas Sarana AC
        print("\n[3/4] Memeriksa klaster isu semantik (Cluster & ClusterMember)...")
        cluster_ac = db.query(Cluster).filter(Cluster.label.ilike("%Pendingin Ruangan (AC)%")).first()
        if not cluster_ac:
            cluster_ac = Cluster(
                label="Permasalahan Fasilitas Pendingin Ruangan (AC) Ruang Kuliah",
                category="FAS",
                created_at=now_utc(),
            )
            db.add(cluster_ac)
            db.flush()

            # Hubungkan tiket K7M3QX2P dan B4N8K19L ke klaster AC ini
            for c in created_complaints[:2]:
                cm = ClusterMember(
                    cluster_id=cluster_ac.id,
                    complaint_id=c.id,
                    similarity=0.91,
                )
                db.add(cm)
            db.commit()
            print("   -> Klaster semantik 'Pendingin Ruangan (AC)' berhasil dibuat dan dikaitkan.")
        else:
            print("   -> Klaster semantik sudah tersedia.")

        # 4. Ringkasan Akhir
        total_complaints = db.query(Complaint).count()
        total_replies = db.query(Reply).count()
        print("\n[4/4] Verifikasi Ringkasan Basis Data Kampus KARMA:")
        print(f"   • Total Keluhan Terdaftar : {total_complaints}")
        print(f"   • Total Balasan Disahkan   : {total_replies}")
        print(f"   • Status Sampel /status    : Tiket 'K7M3QX2P' & 'B4N8K19L' siap dites langsung.")
        print("=" * 70)
        print("✅ SEED DEMO BERHASIL DILAKSANAKAN 100% SECARA IDEMPOTEN!")
        print("=" * 70)

    except Exception as e:
        db.rollback()
        print(f"❌ Terjadi kesalahan saat seeding: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
