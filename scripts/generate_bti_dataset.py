import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bti_teknologi.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK TEKNOLOGI INFORMASI & SISTEM (BTI)
# Kategori isu:
# 1. Portal SIA / SIAKAD server down (504 gateway timeout / 500 internal server error)
# 2. Koneksi WiFi kampus (@UMB-Hotspot / Eduroam) no internet / lemot parah
# 3. Akun Single Sign-On (SSO) terkunci otomatis / gagal login
# 4. Email student (@student.mercubuana.ac.id) gagal aktivasi / mailbox error
# 5. E-Learning / Kuliah Online error saat submit tugas & kuis
# 6. Lisensi software kampus (Microsoft 365 / MATLAB / Canva Edu) expired / tidak aktif
# 7. Bug sistem presensi barcode / absensi fingerprint kampus

BASE_SCENARIOS = [
    # ISU 1: Server Portal SIA Down Saat War KRS
    {
        "issue_type": "portal_sia_down",
        "core_template": "Server portal SIA UMB down mengalami {error_code} saat pemilihan jadwal KRS",
        "evidence_base": "Portal SIA UMB error {error_code} terus pas jadwal pemilihan KRS serentak",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "variations": [
            # Singkatan ekstrem / Typo
            ("min sia down parah {error_code_singkat} ga bs login war krs smpe skrg loading muter trs tlg bti upgrade server", "typo_singkatan"),
            ("web portal sia kmpus crash {error_code_singkat} pas klik smpan krs tbtb kluar sndiri tkt ga kbagian kls bti tlg", "typo_singkatan"),
            ("knp tiap musim krs server sia sllu tumbang {error_code_singkat} pdhl byr bpp trs tnp tlat mhon perbaikan tim ti", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("literally portal SIA UMB error {error_code} gateway timeout terus dari pagi, which is bikin war KRS jadi berantakan parah", "slang_jakarta"),
            ("jujurly lelah bgt sama server SIA tiap semester pasti down pas traffic rame, BTI ga ada persiapan load balancing apa ya", "slang_jakarta"),
            ("server SIA ngedrop parah, mau submit krs malah mental ke halaman login tolong BTI gercep dong", "slang_jakarta"),
            # Formal santun
            ("Yth. Tim Operasional Biro Teknologi Informasi (BTI) UMB, kami menginfokan bahwa server Portal SIA mengalami kendala akses ({error_code}) sehingga mahasiswa terkendala dalam proses pengisian KRS. Mohon penanganan darurat.", "formal_santun"),
            ("Selamat siang admin BTI, sistem informasi akademik SIAKAD tidak dapat diakses sejak pukul {jam} dengan notifikasi {error_code}. Mohon segera ditindaklanjuti.", "formal_santun"),
            # Sarkasme / Emosi
            ("Website kampus sekelas universitas besar tapi server SIA dibuka serentak langsung keok {error_code}, kalah sama web olshop.", "sarkasme")
        ]
    },
    # ISU 2: WiFi Kampus (@UMB-Hotspot / Eduroam) Bermasalah
    {
        "issue_type": "wifi_kampus_gangguan",
        "core_template": "Koneksi jaringan WiFi kampus {nama_wifi} di {lokasi_wifi} sinyal penuh tetapi tidak ada akses internet",
        "evidence_base": "Koneksi WiFi {nama_wifi} di {lokasi_wifi} sinyalnya full bar tapi no internet access",
        "priority": "Sedang",
        "emotion": "kesal_frustrasi",
        "variations": [
            # Singkatan ekstrem
            ("wifi {nama_wifi_singkat} d {lokasi_wifi_singkat} sinyal full tp no internet access dr {durasi_singkat} lemot bgt ga bs bka jurnal", "typo_singkatan"),
            ("min login wifi kmpus {nama_wifi_singkat} landing page nya ga kluar2 muter trs ga bs konek d {lokasi_wifi_singkat}", "typo_singkatan"),
            ("jaringan internet wifi d {lokasi_wifi_singkat} lemot parah ping tnggi bgt buat ngerjain tugas d perpus tlg bti bnerin", "typo_singkatan"),
            # Slang Jaksel
            ("literally WiFi {nama_wifi} di {lokasi_wifi} ampas bgt speednya cuma nol koma sekian kbps, which is ga bisa buat download modul kuliah", "slang_jakarta"),
            ("kesel bgt WiFi kampus di {lokasi_wifi} ghosting mulu, nyambung sebentar terus disconnected lagi tolong router nya diganti", "slang_jakarta"),
            # Formal santun
            ("Mohon perhatian Biro Teknologi Informasi, akses internet nirkabel {nama_wifi} pada area {lokasi_wifi} mengalami gangguan koneksi (connected without internet). Hal ini menghambat praktikum mahasiswa.", "formal_santun"),
            # Sarkasme
            ("WiFi {nama_wifi} di {lokasi_wifi} pajangan doang, sinyal lima bar tapi buka Google aja loading sepuluh menit.", "sarkasme")
        ]
    },
    # ISU 3: Akun Single Sign-On (SSO) Terkunci / Gagal Login
    {
        "issue_type": "akun_sso_terkunci",
        "core_template": "Akun Single Sign-On (SSO) mahasiswa terkunci otomatis dan tidak dapat mengakses portal kuliah",
        "evidence_base": "Akun SSO kampus saya terkunci statusnya padahal password gak salah",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "variations": [
            # Singkatan ekstrem
            ("min akun sso kmpus sy ke lock tbtb pdhl sandi bnr mau login kulon deadline tgs tgl {tgl_deadline} tlg reset bti", "typo_singkatan"),
            ("lupa sandi sso email verif reset pw ga msuk k inbox/spam tlg bti bantu unlock akun nim sy", "typo_singkatan"),
            ("akun sso sia sy muncul notif 'account locked by administrator' pdhl ga prnh aneh2 tlg d buka min", "typo_singkatan"),
            # Slang Jaksel
            ("literally akun SSO gue ke-lock tiba-tiba pas mau submit kuis, panik bgt please BTI unlock akun gue secepatnya", "slang_jakarta"),
            ("jujurly ribet bgt reset password SSO kampus, link verifikasinya ga pernah nyampe ke email pemulihan", "slang_jakarta"),
            # Formal santun
            ("Yth. Helpdesk BTI UMB, akun Single Sign-On (SSO) saya atas nama mahasiswa mengalami status locked. Mohon bantuan reset kata sandi atau pembukaan blokir akun.", "formal_santun")
        ]
    },
    # ISU 4: Email Student UMB Bermasalah
    {
        "issue_type": "email_student_error",
        "core_template": "Akun email resmi mahasiswa @student.mercubuana.ac.id tidak dapat menerima pesan verifikasi",
        "evidence_base": "email student @student.mercubuana.ac.id saya tidak bisa nerima email aktivasi",
        "priority": "Rendah",
        "emotion": "kecewa",
        "variations": [
            # Singkatan ekstrem
            ("email student kmpus @student.mercubuana.ac.id sy ga bs nerima email masuk bwt aktivasi lisensi software tlg bti", "typo_singkatan"),
            ("kapasitas inbox email student sy tbtb penuh kuota limit pdhl isinya dkit tlg bti storage nya di expand", "typo_singkatan"),
            # Slang Jaksel
            ("literally email student gue error ga bisa nerima verification code dari luar, padahal urgent buat daftar magang Kampus Merdeka", "slang_jakarta"),
            # Formal santun
            ("Selamat pagi Biro TI, akun surel akademik mahasiswa domain @student.mercubuana.ac.id milik saya tidak dapat menerima pesan eksternal. Mohon bantuan pengecekan MX record atau status akun.", "formal_santun")
        ]
    },
    # ISU 5: E-Learning / Kuliah Online Crash Saat Submit Tugas
    {
        "issue_type": "elearning_kulon_crash",
        "core_template": "Platform E-Learning / Kuliah Online UMB error dan gagal mengunggah berkas tugas mata kuliah {matkul}",
        "evidence_base": "E-Learning Kuliah Online error gagal upload file tugas matkul {matkul}",
        "priority": "Tinggi",
        "emotion": "panik_stres",
        "variations": [
            # Singkatan ekstrem
            ("web kulon e-learning crash pas upload tugas {matkul_singkat} muncul tulisan max file size pdhl cmn 2mb deadline jam {jam} tlg", "typo_singkatan"),
            ("server elearning lemot parah pas kuis online {matkul_singkat} timer trs jalan tp soal ga kluar tlg bti reset attempt", "typo_singkatan"),
            # Slang Jaksel
            ("stress bgt Kuliah Online ngelag parah, pas mau klik turn in tugas {matkul} malah internal server error", "slang_jakarta"),
            # Formal santun
            ("Yth. Pengelola E-Learning BTI, sistem Kuliah Online mengalami kendala unggah berkas tugas pada mata kuliah {matkul} dengan batas waktu hari ini. Mohon bantuan pengecekan server Moodle.", "formal_santun")
        ]
    },
    # ISU 6: Lisensi Software Kampus (Office 365 / MATLAB) Kadaluarsa
    {
        "issue_type": "lisensi_software_kampus",
        "core_template": "Lisensi perangkat lunak akademik {software_name} mahasiswa berstatus kadaluarsa (unlicensed)",
        "evidence_base": "Lisensi software {software_name} kampus statusnya expired dan butuh aktivasi",
        "priority": "Rendah",
        "emotion": "kecewa_bingung",
        "variations": [
            # Singkatan ekstrem
            ("lisensi microsoft 365 student sy tbtb expired unlicensed product ga bs edit word/ppt bwt skripsi tlg bti aktivasi", "typo_singkatan"),
            ("akun matlab kmpus sy ga bs login tulisannya license expired pdhl msh mhs aktif tlg perpanjang bti", "typo_singkatan"),
            # Slang Jaksel
            ("Office 365 dari kampus gue tiba-tiba unlicensed, mau ngerjain tugas laporan praktikum jadi ketunda tolong BTI update subscription", "slang_jakarta"),
            # Formal santun
            ("Dengan hormat pihak BTI, lisensi perangkat lunak {software_name} yang terhubung ke email student saya mengalami kendala masa aktif (subscription expired). Mohon bantuan perpanjangan lisensi edukasi.", "formal_santun")
        ]
    },
    # ISU 7: Presensi Barcode / Mesin Fingerprint Eror
    {
        "issue_type": "presensi_barcode_error",
        "core_template": "Scanner QR Code presensi digital di portal mahasiswa sering gagal memvalidasi absensi kuliah",
        "evidence_base": "Scanner QR Code presensi digital di portal mahasiswa sering gagal memvalidasi absensi",
        "priority": "Sedang",
        "emotion": "kesal",
        "variations": [
            # Singkatan ekstrem
            ("scan barcode presensi d sia srg bgt 'lokasi di luar jangkauan' pdhl udh d dlem kls tlg bti gps radius diperbaiki", "typo_singkatan"),
            ("qr code absen kuliah srg eror server time out jd terhitung alpa tlg bti sinkronin waktu server absen", "typo_singkatan"),
            # Slang Jaksel
            ("literally sistem presensi QR Code di aplikasi kampus ampas bgt, tiap scan dibilang invalid token padahal dosen baru buka layarnya", "slang_jakarta"),
            # Formal santun
            ("Mohon perhatian Biro TI, fitur pemindaian presensi QR Code pada portal mahasiswa sering mengalami kegagalan validasi koordinat lokasi. Mohon kalibrasi radius GPS presensi kelas.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS REALISTIS BTI UMB
ERROR_CODE_LIST = [
    ("504 Gateway Time-out", "504 gateway"),
    ("500 Internal Server Error", "500 error"),
    ("502 Bad Gateway", "502"),
    ("Database Connection Refused", "db error")
]

WIFI_LIST = [
    ("@UMB-Hotspot", "@umb-hotspot"),
    ("Eduroam UMB", "eduroam"),
    ("UMB-Mahasiswa-WiFi", "wifi kmpus")
]

LOKASI_WIFI_LIST = [
    ("Gedung D Lantai 3", "gd d lt 3"),
    ("Perpustakaan Gedung Menara Lantai 2", "perpus menara lt 2"),
    ("Area Kantin Utama Kampus Meruya", "kantin meruya"),
    ("Lab Komputer B202", "lab b202"),
    ("Gedung C Fakultas Ilmu Komputer", "gd c"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng")
]

DURASI_LIST = [
    ("pagi tadi", "pgi tdi"), ("3 hari lalu", "3hr lalu"), ("dari kemarin", "dr kmrn"), ("seminggu terakhir", "1mggu")
]

JAM_LIST = ["08:30 WIB", "10:00 WIB", "13:30 WIB", "16:00 WIB", "19:15 WIB"]
TGL_DEADLINE_LIST = ["malam ini", "besok pagi", "tanggal 20 Oktober", "tanggal 25 Oktober"]

MATKUL_LIST = [
    ("Pemrograman Web", "pemweb"),
    ("Struktur Data", "strukdat"),
    ("Basis Data Lanjut", "basdat"),
    ("Kecerdasan Buatan", "ai"),
    ("Jaringan Komputer", "jarkom"),
    ("Sistem Informasi Manajemen", "sim")
]

SOFTWARE_LIST = ["Microsoft 365 Apps", "MATLAB Academic Suite", "Autodesk Campus License"]

STUDENT_NAMES = [
    "Lukman Prasetyo", "Bagas Saputra", "Rina Oktaviani", "Fajar Hidayat", "Tiara Andini",
    "Gilang Permana", "Siti Aisyah", "Dian Sastro", "Reza Rahardian", "Indah Permata"
]

NIM_LIST = [
    "41521010066", "41522010033", "41820010077", "41619010022", "41523010088",
    "41121010011", "41220010055", "41421010044", "41522010166", "41821010033"
]


def generate_bti_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        err_code, err_code_s = random.choice(ERROR_CODE_LIST)
        wifi, wifi_s = random.choice(WIFI_LIST)
        lokasi_wifi, lokasi_wifi_s = random.choice(LOKASI_WIFI_LIST)
        durasi, durasi_s = random.choice(DURASI_LIST)
        matkul, matkul_s = random.choice(MATKUL_LIST)
        jam = random.choice(JAM_LIST)
        tgl_deadline = random.choice(TGL_DEADLINE_LIST)
        software = random.choice(SOFTWARE_LIST)

        raw_text = tmpl_text.format(
            error_code=err_code, error_code_singkat=err_code_s,
            nama_wifi=wifi, nama_wifi_singkat=wifi_s,
            lokasi_wifi=lokasi_wifi, lokasi_wifi_singkat=lokasi_wifi_s,
            durasi=durasi, durasi_singkat=durasi_s,
            matkul=matkul, matkul_singkat=matkul_s,
            jam=jam, tgl_deadline=tgl_deadline,
            software_name=software
        )

        core_subject = scenario["core_template"].format(
            error_code=err_code,
            nama_wifi=wifi,
            lokasi_wifi=lokasi_wifi,
            matkul=matkul,
            software_name=software
        )

        words = raw_text.split()
        if len(words) <= 7:
            evidence_span = raw_text
        else:
            evidence_span = " ".join(words[:min(8, len(words))])

        if random.random() < 0.30:
            name = random.choice(STUDENT_NAMES)
            nim = random.choice(NIM_LIST)
            prefix_raw = f"Saya {name} NIM {nim}. "
            prefix_masked = "Saya [NAMA] NIM [NIM]. "
            text_raw = prefix_raw + raw_text
            text_masked = prefix_masked + raw_text
        else:
            text_raw = raw_text
            text_masked = raw_text

        assert evidence_span.lower() in text_raw.lower(), f"Evidence span '{evidence_span}' mismatch in '{text_raw}'"

        row = {
            "id": f"BTI-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BTI",
            "topic_category": "ADM",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BTI",
                "kategori": "Teknologi Informasi & Infrastruktur",
                "kampus": "Universitas Mercu Buana",
                "sistem": "Portal SIA / Jaringan / SSO",
                "isu": scenario["issue_type"]
            }, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": scenario["priority"],
            "emotion": scenario["emotion"],
            "linguistic_style": style
        }
        records.append(row)
        count += 1

    with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print(f"[OK] Berhasil menghasilkan {len(records)} baris data di {OUTPUT_FILE.name}")


if __name__ == "__main__":
    generate_bti_massive_dataset(1050)
