import csv
import json
import random
from pathlib import Path

# Direktori target
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "biro"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE GENERATOR PER BIRO DENGAN VARIASI GAYA BAHASA LENGKAP:
# Styles: slang_jakarta, typo_singkatan, campur_kode, formal_santun, implisit

BIRO_DATA_CONFIG = {
    "BSP": {
        "filename": "dataset_bsp_sarpras.csv",
        "category": "FAS",
        "templates": [
            ("AC di ruang {ruang} mati total udah {lama}, hawa kelas panas banget bikin gak konsen kuliah.", "Pendingin ruangan (AC) di {ruang} mati total", "AC di ruang {ruang} mati total udah {lama}", "Sedang", "kecewa", "slang_jakarta"),
            ("min tolong dong proyektor di {ruang} kabel hdmi nya kendor jd layar kedap kedip merah trs pas dosen nerangin materi.", "Kabel display proyektor di {ruang} kendur", "proyektor di {ruang} kabel hdmi nya kendor jd layar kedap kedip merah", "Sedang", "frustrasi", "typo_singkatan"),
            ("Literally lift di Gedung D macet pas jam sibuk pergantian kuliah, which is antreannya parah bgt sampe ke lobi.", "Operasional lift Gedung D macet di jam sibuk", "lift di Gedung D macet pas jam sibuk pergantian kuliah", "Tinggi", "kesal", "campur_kode"),
            ("Mohon perhatian pihak sarpras, toilet pria di lantai 3 Gedung Menara airnya sering mati dan kran bocor sehingga menimbulkan bau tidak sedap.", "Kran bocor dan ketiadaan air di toilet lantai 3 Gedung Menara", "toilet pria di lantai 3 Gedung Menara airnya sering mati dan kran bocor", "Tinggi", "kecewa", "formal_santun"),
            ("kursi lipat kuliah di {ruang} banyak bautnya yg copot dan sandaran miring, bahaya kalo didudukin.", "Kursi kuliah di {ruang} patah dan tidak layak pakai", "kursi lipat kuliah di {ruang} banyak bautnya yg copot", "Sedang", "khawatir", "slang_jakarta"),
            ("parkiran motor kampus meruya semrawut bgt, helm temen gue ada yg baret2 gegara dipaksain desek2an sm juru parkir.", "Pengelolaan penataan parkir motor kampus semrawut", "parkiran motor kampus meruya semrawut bgt", "Rendah", "kesal", "slang_jakarta"),
            ("lampu lorong tangga darurat Gedung D mati gelap gulita tiap malem kelas karyawan, rawan bgt bikin kepeleset.", "Lampu penerangan tangga darurat Gedung D padam total", "lampu lorong tangga darurat Gedung D mati gelap gulita", "Tinggi", "cemas", "typo_singkatan")
        ],
        "ruang_list": ["D-201", "D-302", "B-101", "C-204", "Menara Lt 5", "Lab Komputer B202", "D-401"],
        "lama_list": ["3 hari", "1 minggu", "2 minggu", "kemarin"]
    },
    "BAP": {
        "filename": "dataset_bap_akademik.csv",
        "category": "AKD",
        "templates": [
            ("halo min krs semester ini kuota kelas {matkul} abis cepet bgt, padahal itu matkul wajib semester 5 buat lulus tepat waktu.", "Kuota kelas matkul wajib {matkul} habis", "kuota kelas {matkul} abis cepet bgt", "Tinggi", "cemas", "slang_jakarta"),
            ("Jadwal perkuliahan {matkul} bentrok parah sama matkul lain di SIA, tolong dong BAP buka kelas paralel baru.", "Jadwal kuliah {matkul} bentrok pada sistem SIA", "Jadwal perkuliahan {matkul} bentrok parah sama matkul lain", "Tinggi", "frustrasi", "campur_kode"),
            ("Nilai akhir matkul {matkul} di portal KHS saya masih kosong strip, padahal temen satu kelas udah pada keluar semua dari seminggu lalu.", "Nilai KHS matkul {matkul} belum terbit di portal", "Nilai akhir matkul {matkul} di portal KHS saya masih kosong", "Sedang", "cemas", "formal_santun"),
            ("sy sdh daftar berkas verifikasi sidang skripsi di BAP tp udh {lama} statusnya blm diverifikasi sm admin akademik.", "Verifikasi berkas sidang skripsi tertunda di BAP", "daftar berkas verifikasi sidang skripsi di BAP tp udh {lama} statusnya blm diverifikasi", "Tinggi", "cemas", "typo_singkatan"),
            ("ada kekeliruan cetak transkrip nilai akademik, nilai mata kuliah {matkul} tertulis C padahal di sistem KHS saya dapet B+.", "Diskrepansi cetak transkrip nilai akademik", "kekeliruan cetak transkrip nilai akademik, nilai mata kuliah {matkul} tertulis C padahal di sistem KHS saya dapet B+", "Tinggi", "panik", "formal_santun")
        ],
        "matkul_list": ["Pemrograman Web", "Struktur Data", "Kecerdasan Buatan", "Basis Data Lanjut", "Etika Profesi", "Statistika"],
        "lama_list": ["5 hari", "2 minggu", "sebulan"]
    },
    "BPM": {
        "filename": "dataset_bpm_mutudosen.csv",
        "category": "DSN",
        "templates": [
            ("Dosen pengampu {matkul} sering bgt telat masuk kelas lebih dr 45 menit tanpa kabar, materi kuliah jd terburu-buru dijelasinnya.", "Dosen pengampu matkul {matkul} sering terlambat hadir", "Dosen pengampu {matkul} sering bgt telat masuk kelas lebih dr 45 menit tanpa kabar", "Sedang", "kecewa", "slang_jakarta"),
            ("Dosen matkul {matkul} selama setengah semester cuma ngasih tugas presentasi tanpa pernah nerangin materi silabus RPS sama sekali.", "Dosen tidak menyampaikan materi sesuai silabus RPS", "cuma ngasih tugas presentasi tanpa pernah nerangin materi silabus RPS sama sekali", "Sedang", "frustrasi", "formal_santun"),
            ("rubrik penilaian tugas akhir semester {matkul} gak transparan, nilai satu kelompok tiba-tiba anjlok tanpa ada feedback atau catatan perbaikan.", "Penilaian tugas matkul {matkul} tidak transparan dan tanpa umpan balik", "rubrik penilaian tugas akhir semester {matkul} gak transparan, nilai satu kelompok tiba-tiba anjlok", "Tinggi", "marah", "campur_kode"),
            ("dosen {matkul} menolak mahasiswa ujian susulan pdhl udh ada surat izin opname dr rumah sakit resmi.", "Penolakan ujian susulan mahasiswa sakit tanpa alasan sah", "menolak mahasiswa ujian susulan pdhl udh ada surat izin opname dr rumah sakit", "Tinggi", "marah", "typo_singkatan")
        ],
        "matkul_list": ["Aljabar Linier", "Rekayasa Perangkat Lunak", "Metodologi Penelitian", "Jaringan Komputer", "Sistem Operasi"]
    },
    "BTI": {
        "filename": "dataset_bti_teknologi.csv",
        "category": "ADM",
        "templates": [
            ("Portal SIA UMB error 504 gateway time-out terus pas jadwal pemilihan KRS serentak, mahasiswa gak bisa klik simpan sama sekali.", "Server portal SIA UMB down (error 504) saat pengisian KRS", "Portal SIA UMB error 504 gateway time-out terus pas jadwal pemilihan KRS", "Tinggi", "panik", "slang_jakarta"),
            ("Koneksi WiFi @UMB-Hotspot di Gedung D sinyalnya full bar tapi no internet access dr pagi smp sore.", "Koneksi WiFi kampus @UMB-Hotspot tidak ada akses internet", "WiFi @UMB-Hotspot di Gedung D sinyalnya full bar tapi no internet access", "Sedang", "kesal", "campur_kode"),
            ("Akun SSO kampus saya terkunci statusnya padahal password gak salah, mau login Kuliah Online jd terhambat deadline tugas.", "Akun Single Sign-On (SSO) terkunci otomatis", "Akun SSO kampus saya terkunci statusnya padahal password gak salah", "Tinggi", "cemas", "typo_singkatan"),
            ("email student @student.mercubuana.ac.id saya tidak bisa nerima email aktivasi software Microsoft 365 kampus.", "Akun email student UMB tidak dapat menerima email verifikasi", "email student @student.mercubuana.ac.id saya tidak bisa nerima email aktivasi", "Rendah", "kecewa", "formal_santun")
        ]
    },
    "BAK": {
        "filename": "dataset_bak_keuangan.csv",
        "category": "KEU",
        "templates": [
            ("Saya sudah bayar UKT via Virtual Account Bank BCA dari 2 hari lalu tapi di status portal SIA belum terverifikasi lunas.", "Status pembayaran UKT via VA Bank BCA belum tersinkronisasi lunas", "bayar UKT via Virtual Account Bank BCA dari 2 hari lalu tapi di status portal SIA belum terverifikasi lunas", "Tinggi", "cemas", "formal_santun"),
            ("muncul tagihan ganda biaya praktikum lab di rincian tagihan semester ini, padahal cuma ambil 1 mata kuliah lab.", "Tagihan ganda biaya praktikum laboratorium", "muncul tagihan ganda biaya praktikum lab di rincian tagihan semester ini", "Tinggi", "kaget", "typo_singkatan"),
            ("mohon bantuan dispensasi pembayaran cicilan uang kuliah tahap 2 karena orang tua sedang sakit, surat permohonan ke BAK belum direspons.", "Permohonan dispensasi cicilan uang kuliah belum diproses BAK", "dispensasi pembayaran cicilan uang kuliah tahap 2 karena orang tua sedang sakit", "Tinggi", "berharap", "formal_santun"),
            ("Denda keterlambatan pembayaran spp langsung membengkak tanpa ada surat pemberitahuan reminder sebelumnya dari biro keuangan.", "Pemberlakuan denda keterlambatan SPP tanpa pemberitahuan resmi", "Denda keterlambatan pembayaran spp langsung membengkak tanpa ada surat pemberitahuan", "Sedang", "kecewa", "slang_jakarta")
        ]
    },
    "BIMA": {
        "filename": "dataset_bima_kemahasiswaan.csv",
        "category": "KMH",
        "templates": [
            ("Dana proposal kegiatan seminar nasional BEM Fakultas belum cair dari Biro Kemahasiswaan padahal acara H-2 pelaksanaan.", "Pencairan dana anggaran kegiatan seminar BEM belum cair H-2", "Dana proposal kegiatan seminar nasional BEM Fakultas belum cair dari Biro Kemahasiswaan padahal acara H-2", "Tinggi", "panik", "slang_jakarta"),
            ("surat permohonan dispensasi kehadiran kuliah buat lomba mewakili UMB tingkat nasional lambat bgt diprosesnya.", "Penerbitan surat dispensasi akademik lomba nasional terlambat", "surat permohonan dispensasi kehadiran kuliah buat lomba mewakili UMB tingkat nasional lambat bgt", "Sedang", "kesal", "typo_singkatan"),
            ("Poin Satuan Kredit Partisipasi (SKP) sertifikat kepanitiaan saya tidak di-approve di sistem kemahasiswaan tanpa keterangan jelas.", "Verifikasi sertifikat poin SKP ditolak tanpa alasan", "Poin Satuan Kredit Partisipasi (SKP) sertifikat kepanitiaan saya tidak di-approve", "Rendah", "kecewa", "formal_santun"),
            ("info beasiswa internal kampus penjelasannya minim bgt dan jadwal wawancara diundur-undur terus.", "Transparansi dan jadwal seleksi beasiswa internal tidak pasti", "info beasiswa internal kampus penjelasannya minim bgt dan jadwal wawancara diundur-undur", "Rendah", "kecewa", "slang_jakarta")
        ]
    },
    "PPKS": {
        "filename": "dataset_ppks_satgas.csv",
        "category": "KSJ",
        "templates": [
            ("Saya merasa sangat tidak aman karena sering menerima pesan pelecehan verbal bernada seksual lewat WhatsApp dari senior organisasi kampus.", "Pelecehan seksual verbal melalui pesan singkat oleh oknum senior kampus", "menerima pesan pelecehan verbal bernada seksual lewat WhatsApp dari senior organisasi kampus", "Tinggi", "trauma", "formal_santun"),
            ("Ada tindakan tidak senonoh dan pelecehan fisik saat kegiatan malam di area lorong kampus sepi, saya takut dan butuh pendampingan Satgas PPKS.", "Pelecehan fisik di lingkungan kampus dan kebutuhan pendampingan satgas", "tindakan tidak senonoh dan pelecehan fisik saat kegiatan malam di area lorong kampus sepi", "Tinggi", "takut", "formal_santun"),
            ("Teman saya diancam nilainya digagalkan jika menolak ajakan tidak wajar di luar jam kampus oleh oknum, tolong privasi pelapor dilindungi penuh.", "Intimidasi pemerasan nilai dengan motif pelecehan seksual", "diancam nilainya digagalkan jika menolak ajakan tidak wajar di luar jam kampus", "Tinggi", "terancam", "formal_santun"),
            ("Perundungan dan intimidasi fisik terus dialami mahasiswa baru di kosan sekitar kampus, korban depresi dan takut melapor.", "Perundungan (bullying) dan intimidasi terhadap mahasiswa", "Perundungan dan intimidasi fisik terus dialami mahasiswa baru di kosan sekitar kampus, korban depresi", "Tinggi", "depresi", "formal_santun")
        ]
    }
}


def generate_biro_datasets():
    total_generated = 0
    headers = [
        "id",
        "text_raw",
        "text_masked",
        "target_biro",
        "topic_category",
        "core_subject",
        "entities_json",
        "evidence_span",
        "priority",
        "emotion",
        "linguistic_style"
    ]

    for biro_code, config in BIRO_DATA_CONFIG.items():
        filepath = OUTPUT_DIR / config["filename"]
        records = []
        count = 0
        templates = config["templates"]

        # Bangun variasi setidaknya 30-50 contoh berkualitas per biro
        for idx in range(1, 36):
            tmpl = templates[(idx - 1) % len(templates)]
            raw_t = tmpl[0]
            core_subj = tmpl[1]
            evidence = tmpl[2]
            priority = tmpl[3]
            emotion = tmpl[4]
            style = tmpl[5]

            # Injeksi slot jika ada
            if "{ruang}" in raw_t and "ruang_list" in config:
                ruang = config["ruang_list"][(idx) % len(config["ruang_list"])]
                raw_t = raw_t.replace("{ruang}", ruang)
                core_subj = core_subj.replace("{ruang}", ruang)
                evidence = evidence.replace("{ruang}", ruang)

            if "{matkul}" in raw_t and "matkul_list" in config:
                matkul = config["matkul_list"][(idx) % len(config["matkul_list"])]
                raw_t = raw_t.replace("{matkul}", matkul)
                core_subj = core_subj.replace("{matkul}", matkul)
                evidence = evidence.replace("{matkul}", matkul)

            if "{lama}" in raw_t and "lama_list" in config:
                lama = config["lama_list"][(idx) % len(config["lama_list"])]
                raw_t = raw_t.replace("{lama}", lama)
                core_subj = core_subj.replace("{lama}", lama)
                evidence = evidence.replace("{lama}", lama)

            # Tambahkan nama/NIM mock untuk disimulasikan masking
            if idx % 3 == 0:
                text_with_pii = f"Nama saya Budi Santoso NIM 41521010099. {raw_t}"
                text_masked = f"Nama saya [NAMA] NIM [NIM]. {raw_t}"
            else:
                text_with_pii = raw_t
                text_masked = raw_t

            row = {
                "id": f"{biro_code}-{idx:04d}",
                "text_raw": text_with_pii,
                "text_masked": text_masked,
                "target_biro": biro_code,
                "topic_category": config["category"],
                "core_subject": core_subj,
                "entities_json": json.dumps({
                    "biro": biro_code,
                    "fakultas": "Ilmu Komputer / Teknik",
                    "kampus": "Meruya"
                }),
                "evidence_span": evidence,
                "priority": priority,
                "emotion": emotion,
                "linguistic_style": style
            }
            records.append(row)
            count += 1

        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(records)

        print(f"[OK] Berhasil membuat {config['filename']} ({count} data baris terstandarisasi)")
        total_generated += count

    print(f"\n[SUKSES] Total Data Dihasilkan: {total_generated} baris untuk 7 Biro Resmi Universitas Mercu Buana!")


if __name__ == "__main__":
    generate_biro_datasets()
