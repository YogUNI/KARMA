import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bap_akademik.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK AKADEMIK & KURIKULUM (BAP)
# Kategori isu:
# 1. Kuota KRS habis / war KRS gagal
# 2. Jadwal kuliah bentrok di SIA
# 3. KHS / Nilai akhir belum keluar / tertunda
# 4. Verifikasi berkas sidang skripsi / TA terhambat
# 5. Kesalahan cetak transkrip nilai akademik
# 6. KPRS / Pembatalan mata kuliah macet
# 7. Surat Keterangan Mahasiswa Aktif (SKMA) belum terbit

BASE_SCENARIOS = [
    # ISU 1: Kuota KRS Habis untuk Matkul Wajib
    {
        "issue_type": "kuota_krs_habis",
        "core_template": "Kuota kelas mata kuliah wajib {matkul} habis dan butuh kelas paralel baru",
        "evidence_base": "kuota kelas {matkul} abis cepet bgt padahal matkul wajib",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "variations": [
            # Singkatan ekstrem / Typo
            ("min tlg bgt kuota krs {matkul_singkat} abis d portal sia pdhl matkul wjb smstr {semester} tkt bgt molor lulusnya", "typo_singkatan"),
            ("kuota kls {matkul_singkat} cmn 30 org rebutan war 2 mnt lgsg full tlg bap buka kls paralel lg", "typo_singkatan"),
            ("halo admin bap tlg kuota {matkul_singkat} dtambahin dong byk ank kls {semester} blm dpt kls sm skali", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("jujurly kuota kelas {matkul} abis cepet bgt padahal baru semenit portal dibuka, which is itu matkul prasyarat skripsi", "slang_jakarta"),
            ("literally war krs semester ini ampas bgt, kuota {matkul} zonk ga kebagian sama sekali tolong dong BAP", "slang_jakarta"),
            ("stress bgt ga dapet kuota {matkul}, masa kudu nunggu tahun depan please open class baru min", "slang_jakarta"),
            # Formal santun
            ("Yth. Bagian Akademik BAP, sehubungan dengan habisnya kuota kelas mata kuliah wajib {matkul} pada semester {semester}, kami memohon pertimbangan pembukaan kelas paralel tambahan.", "formal_santun"),
            ("Selamat siang Biro Administrasi Pembelajaran, kuota mata kuliah {matkul} sudah penuh terisi sementara masih banyak mahasiswa aktif yang belum dapat mengisi KRS. Mohon arahannya.", "formal_santun"),
            # Sarkasme / Emosi
            ("Bayar biaya kuliah tepat waktu tapi dapet kelas {matkul} aja kayak rebutan sembako, kuota seuprit ga mikirin jumlah mahasiswa.", "sarkasme"),
            ("KRS battle {matkul} bikin kena mental, kuota habis dalam hitungan detik sistem ga adil.", "campur_kode")
        ]
    },
    # ISU 2: Jadwal Kuliah Bentrok di Portal SIA
    {
        "issue_type": "jadwal_bentrok",
        "core_template": "Jadwal perkuliahan mata kuliah {matkul} bentrok dengan {matkul_2} di portal SIA",
        "evidence_base": "jadwal perkuliahan {matkul} bentrok parah sama matkul {matkul_2}",
        "priority": "Tinggi",
        "emotion": "frustrasi",
        "variations": [
            # Singkatan ekstrem
            ("min jadwal {matkul_singkat} bntrok sm {matkul_2_singkat} d sia hr {hari} jam {jam} jd ga bs klik simpan krs tlg d ubah", "typo_singkatan"),
            ("bap tlg dong jadwal kls {matkul_singkat} sm {matkul_2_singkat} tabrakan di jam yg sm gmn ngaturnya", "typo_singkatan"),
            ("krs sy eror trs gra2 matkul {matkul_singkat} bentrok jadwal sm {matkul_2_singkat} tlg bgt solusinya", "typo_singkatan"),
            # Slang Jaksel
            ("literally jadwal {matkul} bentrok parah sama {matkul_2} di hari {hari}, which is dua-duanya matkul inti prodi", "slang_jakarta"),
            ("bingung bgt mau ambil {matkul} malah crash jamnya sama {matkul_2}, BAP tolong reschedule jadwal salah satunya", "slang_jakarta"),
            # Formal santun
            ("Dengan hormat pihak BAP, terdapat jadwal bentrok antara mata kuliah {matkul} dengan {matkul_2} pada hari {hari} pukul {jam} di sistem portal akademik. Mohon penyesuaian jadwal.", "formal_santun"),
            ("Yth. Pengelola Jadwal Kuliah BAP, mohon perbaikan jadwal bentrok {matkul} dan {matkul_2} agar mahasiswa dapat memprogramkan kedua mata kuliah tersebut di semester ini.", "formal_santun"),
            # Sarkasme
            ("Plotting jadwal BAP hebat banget, matkul wajib satu angkatan {matkul} sama {matkul_2} dibikin barengan di jam {jam}.", "sarkasme")
        ]
    },
    # ISU 3: Nilai KHS Belum Terbit / Tertunda
    {
        "issue_type": "nilai_khs_tertunda",
        "core_template": "Nilai akhir mata kuliah {matkul} di portal KHS belum keluar dan masih tertulis kosong",
        "evidence_base": "Nilai akhir matkul {matkul} di portal KHS saya masih kosong strip",
        "priority": "Sedang",
        "emotion": "cemas",
        "variations": [
            # Singkatan ekstrem
            ("min tlg cek nilai khs {matkul_singkat} sy msh strip kosong pdhl tmn sekls udh pd kluar dr {durasi_singkat}", "typo_singkatan"),
            ("nilai uas {matkul_singkat} smstr kmrn blm d upload d portal sia bap pdhl udh masuk masa krs", "typo_singkatan"),
            ("knp nilai matkul {matkul_singkat} blm kluar jg ya min pdhl tugas uas sdh kumpul smua tkt ipk turun", "typo_singkatan"),
            # Slang Jaksel
            ("jujurly nilai KHS gue buat {matkul} masih kosong melompong, which is bikin was-was ga bisa ambil sks maksimal", "slang_jakarta"),
            ("literally temen-temen sekelas udah dapet nilai {matkul} dari seminggu lalu tapi di akun portal gue doang yg belum update", "slang_jakarta"),
            # Formal santun
            ("Yth. Sub Bagian Evaluasi dan Nilai BAP, mohon konfirmasi terkait nilai akhir mata kuliah {matkul} yang belum tertera pada KHS semester lalu atas nama saya. Terima kasih.", "formal_santun"),
            ("Selamat pagi admin BAP, saya ingin menanyakan proses sinkronisasi nilai mata kuliah {matkul} di portal akademik karena saat ini masih berstatus kosong.", "formal_santun")
        ]
    },
    # ISU 4: Verifikasi Berkas Sidang Skripsi / Tugas Akhir Terhambat
    {
        "issue_type": "sidang_skripsi_tertunda",
        "core_template": "Verifikasi berkas pendaftaran sidang skripsi tertunda di BAP sudah {durasi}",
        "evidence_base": "daftar berkas verifikasi sidang skripsi di BAP tp udh {durasi} statusnya blm diverifikasi",
        "priority": "Tinggi",
        "emotion": "cemas_panik",
        "variations": [
            # Singkatan ekstrem
            ("sy sdh upload berkas dftar sidang skripsi d bap tp udh {durasi_singkat} blm d verif sm admin tkt ga kburu yudisium", "typo_singkatan"),
            ("tlg min pndftaran sidang ta sy statusnya msh pending trs d bap pdhl deadline tutup tgl {tgl_deadline}", "typo_singkatan"),
            ("berkas sidang skripsi sy blm d acc bap admin ga respon wa tkt bgt bayar ukt smstr dpan lg", "typo_singkatan"),
            # Slang Jaksel
            ("literally berkas sidang skripsi gue udah submit dari {durasi} tapi di BAP statusnya masih pending review mulu, takut kelewat periode wisuda", "slang_jakarta"),
            ("plis BAP gercep dong verifikasi berkas tugas akhir, deadlinenya mepet bgt tinggal beberapa hari lagi", "slang_jakarta"),
            # Formal santun
            ("Kepada Yth. Bagian Pelayanan Skripsi dan Kelulusan BAP, saya telah mengunggah seluruh kelengkapan dokumen persyaratan sidang skripsi sejak {durasi}. Mohon bantuan verifikasi agar dapat dijadwalkan sidang.", "formal_santun"),
            ("Mohon informasi tindak lanjut verifikasi berkas pendaftaran tugas akhir saya di loket layanan BAP UMB. Terima kasih banyak.", "formal_santun")
        ]
    },
    # ISU 5: Kesalahan Cetak Transkrip Nilai Akademik
    {
        "issue_type": "transkrip_salah_cetak",
        "core_template": "Kesalahan cetak transkrip nilai akademik pada mata kuliah {matkul} tidak sesuai KHS",
        "evidence_base": "kekeliruan cetak transkrip nilai akademik, nilai mata kuliah {matkul} tertulis C padahal di sistem KHS saya dapet B+",
        "priority": "Tinggi",
        "emotion": "panik_kaget",
        "variations": [
            # Singkatan ekstrem
            ("min transkrip nilai sy slh cetak d bap matkul {matkul_singkat} krtulis {nilai_salah} pdhl d khs dpt {nilai_benar} tlg revisi", "typo_singkatan"),
            ("cetak transkrip akademik d loket bap ada kkeliruan nilai {matkul_singkat} turun jd {nilai_salah} bwt lamar krja gawat", "typo_singkatan"),
            ("bap tlg bgt revisi transkrip nilai sy ada data matkul {matkul_singkat} yg ga ssuai sm portal sia", "typo_singkatan"),
            # Slang Jaksel
            ("kaget bgt pas ambil transkrip nilai di BAP, mata kuliah {matkul} nilainya ditulis {nilai_salah} padahal di KHS jelas dapet {nilai_benar}", "slang_jakarta"),
            ("literally transkrip gue salah ketik nilai {matkul}, masa nilai aslinya {nilai_benar} jadi {nilai_salah} tolong diperbaiki segera min", "slang_jakarta"),
            # Formal santun
            ("Yth. Kepala Biro Administrasi Pembelajaran, terdapat diskrepansi antara nilai transkrip fisik dengan portal KHS pada mata kuliah {matkul}. Di transkrip tertulis {nilai_salah} sedangkan di KHS {nilai_benar}. Mohon pencetakan ulang.", "formal_santun")
        ]
    },
    # ISU 6: KPRS / Perubahan Rencana Studi Terkunci
    {
        "issue_type": "kprs_terkunci",
        "core_template": "Pengajuan KPRS dan pembatalan mata kuliah {matkul} terkunci di portal akademik",
        "evidence_base": "Pengajuan KPRS dan pembatalan mata kuliah {matkul} terkunci",
        "priority": "Sedang",
        "emotion": "bingung_cemas",
        "variations": [
            # Singkatan ekstrem
            ("min masa kprs portal krs sy ke lock ga bs drop matkul {matkul_singkat} tlg d bntu buka kuncinya bap", "typo_singkatan"),
            ("mau ganti kls {matkul_singkat} pas kprs tp tombol edit krs ga bs d klik status sdh d validasi dospem tlg reset", "typo_singkatan"),
            # Slang Jaksel
            ("literally menu KPRS gue di SIA ga bisa diedit padahal mau lepas matkul {matkul} biar ga bentrok magang", "slang_jakarta"),
            ("tombol drop matkul {matkul} ilang di portal KPRS, BAP tolong unlock akun KRS saya dong", "slang_jakarta"),
            # Formal santun
            ("Selamat siang admin BAP, mohon bantuan pembukaan kunci sistem KPRS untuk akun saya guna membatalkan mata kuliah {matkul} sebelum batas akhir pengisian.", "formal_santun")
        ]
    },
    # ISU 7: Surat Keterangan Mahasiswa Aktif (SKMA) Tertunda
    {
        "issue_type": "surat_aktif_kuliah",
        "core_template": "Penerbitan Surat Keterangan Mahasiswa Aktif (SKMA) di BAP belum selesai sudah {durasi}",
        "evidence_base": "Surat Keterangan Mahasiswa Aktif belum selesai sudah {durasi}",
        "priority": "Sedang",
        "emotion": "cemas",
        "variations": [
            # Singkatan ekstrem
            ("ajukan skma surat aktif kuliah d bap dr {durasi_singkat} blm d ttd dekan/bap bwt perpanjang bpjs tkt hangus", "typo_singkatan"),
            ("surat ket aktif kuliah sy blm slsai d cetak bap pdhl bwt urus beasiswa tgl {tgl_deadline} mhon bntuan", "typo_singkatan"),
            # Slang Jaksel
            ("surat mahasiswa aktif gue di BAP lama bgt jadinya udah {durasi}, padahal urgent bgt buat berkas tunjangan orang tua", "slang_jakarta"),
            # Formal santun
            ("Yth. Layanan Administrasi BAP, permohonan surat keterangan aktif kuliah nomor register saya belum diterbitkan sejak {durasi}. Mohon percepatannya karena dibutuhkan untuk keperluan instansi luar kampus.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS AKADEMIK REALISTIS KAMPUS UNIVERSITAS MERCU BUANA (UMB)
MATKUL_LIST = [
    ("Pemrograman Web", "pemweb"),
    ("Struktur Data dan Algoritma", "strukdat"),
    ("Kecerdasan Buatan", "ai"),
    ("Basis Data Lanjut", "basdat lnjt"),
    ("Rekayasa Perangkat Lunak", "rpl"),
    ("Jaringan Komputer", "jarkom"),
    ("Etika Profesi Informatika", "etika profesi"),
    ("Statistika dan Probabilitas", "statistika"),
    ("Metodologi Penelitian", "metpen"),
    ("Sistem Informasi Manajemen", "sim"),
    ("Aljabar Linier", "aljabar"),
    ("Keamanan Siber dan Kriptografi", "cyber security"),
    ("Pengolahan Citra Digital", "citra digital"),
    ("Cloud Computing", "cloud"),
    ("Interaksi Manusia dan Komputer", "imk")
]

SEMESTER_LIST = ["3", "4", "5", "6", "7"]
HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
JAM_LIST = ["08:00 WIB", "10:15 WIB", "13:15 WIB", "15:45 WIB", "19:00 WIB"]

DURASI_LIST = [
    ("4 hari", "4hr"), ("1 minggu", "1mggu"), ("2 minggu", "2mgg"), ("dari 3 hari lalu", "dr 3hr lalu"),
    ("hampir 2 minggu", "hmpir 2mgg")
]

TGL_DEADLINE_LIST = ["15 Oktober", "20 Oktober", "25 Oktober", "30 November", "5 Desember"]
NILAI_SALAH_LIST = ["C", "D", "E", "C-"]
NILAI_BENAR_LIST = ["A", "A-", "B+", "B"]

STUDENT_NAMES = [
    "Yoga Pratama", "Nurul Hidayati", "Bayu Wicaksono", "Rizky Ramadhan", "Dian Sastro",
    "Fauzan Rahman", "Melati Anggraini", "Bagas Saputra", "Tirta Kencana", "Putri Utami"
]

NIM_LIST = [
    "41521010023", "41522010078", "41820010011", "41619010055", "41523010099",
    "41121010034", "41220010019", "41421010043", "41522010188", "41821010067"
]


def generate_bap_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        # Pilih 2 matkul berbeda
        m1, m1_s = random.choice(MATKUL_LIST)
        m2, m2_s = random.choice(MATKUL_LIST)
        while m2 == m1:
            m2, m2_s = random.choice(MATKUL_LIST)

        durasi, durasi_s = random.choice(DURASI_LIST)
        semester = random.choice(SEMESTER_LIST)
        hari = random.choice(HARI_LIST)
        jam = random.choice(JAM_LIST)
        tgl_deadline = random.choice(TGL_DEADLINE_LIST)
        nilai_salah = random.choice(NILAI_SALAH_LIST)
        nilai_benar = random.choice(NILAI_BENAR_LIST)

        raw_text = tmpl_text.format(
            matkul=m1, matkul_singkat=m1_s,
            matkul_2=m2, matkul_2_singkat=m2_s,
            durasi=durasi, durasi_singkat=durasi_s,
            semester=semester,
            hari=hari, jam=jam,
            tgl_deadline=tgl_deadline,
            nilai_salah=nilai_salah, nilai_benar=nilai_benar
        )

        core_subject = scenario["core_template"].format(
            matkul=m1, matkul_2=m2, durasi=durasi,
            semester=semester, hari=hari, jam=jam
        )

        words = raw_text.split()
        if len(words) <= 7:
            evidence_span = raw_text
        else:
            evidence_span = " ".join(words[:min(8, len(words))])

        # PII injection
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
            "id": f"BAP-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BAP",
            "topic_category": "AKD",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BAP",
                "kategori": "Akademik & Pembelajaran",
                "kampus": "Universitas Mercu Buana",
                "mata_kuliah": m1,
                "semester": semester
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
    generate_bap_massive_dataset(1050)
