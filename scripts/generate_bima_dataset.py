import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bima_kemahasiswaan.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK KEMAHASISWAAN, ORMAWA & PRESTASI (BIMA)
# Kategori isu:
# 1. Pencairan dana anggaran proposal kegiatan BEM / HIMA / UKM macet padahal acara H-2
# 2. Surat permohonan dispensasi kehadiran kuliah kegiatan lomba nasional lambat diproses
# 3. Poin Satuan Kredit Partisipasi (SKP) / portofolio kemahasiswaan ditolak tanpa alasan
# 4. Informasi dan transparansi seleksi beasiswa internal kampus minim / diundur
# 5. Izin peminjaman fasilitas aula/lapangan untuk acara ormawa dipersulit
# 6. Legalitas SK kepengurusan organisasi mahasiswa baru mandek di birokrasi
# 7. Sertifikat pelatihan kepemimpinan (LKMM) / prestasi mahasiswa belum terbit

BASE_SCENARIOS = [
    # ISU 1: Pencairan Dana Proposal Ormawa Macet H-2 Acara
    {
        "issue_type": "pencairan_dana_ormawa_macet",
        "core_template": "Pencairan dana anggaran kegiatan {nama_acara} organisasi {nama_ormawa} belum cair dari Biro Kemahasiswaan padahal acara H-{hari_h}",
        "evidence_base": "Dana proposal kegiatan {nama_acara} {nama_ormawa} belum cair dari Biro Kemahasiswaan padahal acara H-{hari_h}",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "variations": [
            # Singkatan ekstrem / Typo
            ("min dana proposal {nama_acara_singkat} {nama_ormawa_singkat} blm cair d bima pdhl acara h-{hari_h} vendor udh nagih dp tlg cairin", "typo_singkatan"),
            ("anggaran kegiatan {nama_ormawa_singkat} nyangkut d kemahasiswaan udh {durasi_singkat} lpj sm proposal sdh acc tlg bima gercep", "typo_singkatan"),
            ("halo bima tlg bgt uang konsumsi seminar {nama_ormawa_singkat} blm trf tkt acara gagal tgl {tgl_acara} panitia panik", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("literally panik bgt dana sponsorship & anggaran {nama_acara} dari BIMA belum turun padahal H-{hari_h} execution, which is vendor panggung udah ngancam batal", "slang_jakarta"),
            ("jujurly birokrasi pencairan dana ormawa di BIMA ribet parah, proposal di-pingpong antar staf sampe H-{hari_h} belum ada kejelasan", "slang_jakarta"),
            ("stress bgt ngurus dana kegiatan {nama_ormawa}, BIMA please help ini tinggal H-{hari_h} masa panitia disuruh nalangin jutaan", "slang_jakarta"),
            # Formal santun
            ("Yth. Bagian Pengelolaan Kegiatan Mahasiswa Biro Kemahasiswaan (BIMA), kami panitia {nama_acara} dari {nama_ormawa} memohon percepatan realisasi pencairan dana anggaran kegiatan yang telah disetujui, mengingat pelaksanaan acara akan berlangsung pada H-{hari_h}.", "formal_santun"),
            ("Selamat siang pihak BIMA UMB, mohon informasi tindak lanjut disposisi pencairan dana proposal kegiatan kemahasiswaan nomor register kami demi kelancaran operasional acara.", "formal_santun"),
            # Sarkasme / Emosi
            ("Suruh mahasiswa aktif berprestasi bikin event, giliran dana proposal {nama_acara} diajukan dari sebulan lalu H-{hari_h} belum cair.", "sarkasme")
        ]
    },
    # ISU 2: Surat Dispensasi Lomba Nasional Lambat Diproses
    {
        "issue_type": "dispensasi_lomba_lambat",
        "core_template": "Penerbitan surat izin dispensasi akademik delegasi lomba {nama_lomba} lambat diproses oleh Biro Kemahasiswaan",
        "evidence_base": "surat permohonan dispensasi kehadiran kuliah buat lomba mewakili UMB tingkat nasional lambat bgt diprosesnya",
        "priority": "Sedang",
        "emotion": "cemas_kesal",
        "variations": [
            # Singkatan ekstrem
            ("surat dispensasi kuliah lomba {nama_lomba_singkat} blm d ttd kabiro bima tkt d anggap alpa sm dsn pengampu tlg bgt", "typo_singkatan"),
            ("min ajukan dispen lomba {nama_lomba_singkat} dr {durasi_singkat} blm kluar d bima pdhl bsk sdh mulai tanding mhon percepat", "typo_singkatan"),
            # Slang Jaksel
            ("literally surat dispensasi lomba {nama_lomba} mandek di BIMA udah {durasi}, padahal kita bawa nama harum kampus UMB di tingkat nasional", "slang_jakarta"),
            ("bingung bgt mau berangkat tanding {nama_lomba} tapi surat izin dispen dari kemahasiswaan belum beres, dosen udah warning absen", "slang_jakarta"),
            # Formal santun
            ("Kepada Yth. Kepala Biro Kemahasiswaan UMB, kami delegasi mahasiswa peserta {nama_lomba} memohon penerbitan surat tugas dan dispensasi perkuliahan resmi agar absensi perkuliahan kami terlindungi selama masa kompetisi.", "formal_santun")
        ]
    },
    # ISU 3: Poin SKP / Portofolio Ditolak Tanpa Alasan Jelas
    {
        "issue_type": "poin_skp_ditolak",
        "core_template": "Pengajuan verifikasi poin Satuan Kredit Partisipasi (SKP) sertifikat {jenis_sertifikat} ditolak sistem BIMA tanpa keterangan",
        "evidence_base": "Poin Satuan Kredit Partisipasi (SKP) sertifikat kepanitiaan saya tidak di-approve di sistem kemahasiswaan tanpa keterangan jelas",
        "priority": "Rendah",
        "emotion": "kecewa_bingung",
        "variations": [
            # Singkatan ekstrem
            ("upload sertif {jenis_sertifikat_singkat} d web skp bima d tolak status 'reject' tnp alasan pdhl sertif resmi ttd rektor", "typo_singkatan"),
            ("poin skp sy msh kurang {skp_kurang} bwt dftar sidang ttp sertif {jenis_sertifikat_singkat} d tolak admin bima tlg review ulang", "typo_singkatan"),
            # Slang Jaksel
            ("jujurly sertifikat kepanitiaan {jenis_sertifikat} gue di-reject di portal SKP tanpa feedback apapun, which is itu syarat wajib yudisium", "slang_jakarta"),
            ("admin SKP BIMA tolong dong kalo reject sertifikat dikasih note kekurangannya apa, jangan asal tolak sepihak", "slang_jakarta"),
            # Formal santun
            ("Yth. Tim Verifikator SKP Biro Kemahasiswaan, mohon klarifikasi terkait penolakan unggahan dokumen portofolio kegiatan {jenis_sertifikat} pada akun mahasiswa saya agar dapat saya lengkapi sesuai standar.", "formal_santun")
        ]
    },
    # ISU 4: Informasi & Seleksi Beasiswa Internal Tidak Transparan
    {
        "issue_type": "beasiswa_tidak_transparan",
        "core_template": "Informasi jadwal seleksi dan pengumuman beasiswa {nama_beasiswa} diundur tanpa transparansi kriteria",
        "evidence_base": "info beasiswa internal kampus penjelasannya minim bgt dan jadwal wawancara diundur-undur terus",
        "priority": "Rendah",
        "emotion": "kecewa_pesimis",
        "variations": [
            # Singkatan ekstrem
            ("info beasiswa {nama_beasiswa_singkat} minim bgt jdwl wawancara d undur trs tnp kbr tkt kuota hangus tlg bima transparan", "typo_singkatan"),
            ("pengumuman lolos berkas beasiswa {nama_beasiswa_singkat} ngaret dr tgl {tgl_acara} mhs d gantungin tnp kepastian", "typo_singkatan"),
            # Slang Jaksel
            ("literally timeline seleksi beasiswa {nama_beasiswa} di BIMA ga jelas bgt, diundur-undur mulu padahal mahasiswa butuh kepastian UKT", "slang_jakarta"),
            # Formal santun
            ("Selamat siang Bagian Kesejahteraan Mahasiswa dan Beasiswa BIMA, kami memohon keterbukaan informasi perihal jadwal tahapan seleksi wawancara beasiswa {nama_beasiswa} bagi mahasiswa yang telah lolos tahap administrasi.", "formal_santun")
        ]
    },
    # ISU 5: Izin Peminjaman Fasilitas / Ruang untuk Ormawa Dipersulit
    {
        "issue_type": "izin_ruangan_ormawa_dipersulit",
        "core_template": "Surat izin rekomendasi peminjaman {fasilitas_kampus} untuk kegiatan {nama_ormawa} dipersulit oleh staf kemahasiswaan",
        "evidence_base": "Surat permohonan izin pinjam fasilitas {fasilitas_kampus} untuk kegiatan ormawa dipersulit dan birokrasi berbelit",
        "priority": "Sedang",
        "emotion": "kesal_lelah",
        "variations": [
            # Singkatan ekstrem
            ("izin pinjem {fasilitas_kampus_singkat} bwt proker {nama_ormawa_singkat} d persulit bima d oper sana sini tkt ga dpt tempat tlg acc", "typo_singkatan"),
            ("surat rekomendasi bima bwt pinjem ruangan {fasilitas_kampus_singkat} lama bgt kluarnya pdhl sdh d ttd kaprodi", "typo_singkatan"),
            # Slang Jaksel
            ("capek bgt ngurus izin pinjam {fasilitas_kampus} buat acara ormawa, BIMA sama Sarpras saling lempar tanggung jawab", "slang_jakarta"),
            # Formal santun
            ("Yth. Sub Bagian Sarana Kemahasiswaan BIMA, kami mengajukan permohonan surat izin rekomendasi penggunaan {fasilitas_kampus} untuk penyelenggaraan agenda tahunan {nama_ormawa} yang akan diselenggarakan pekan depan.", "formal_santun")
        ]
    },
    # ISU 6: Legalitas SK Kepengurusan Ormawa Mandek
    {
        "issue_type": "sk_kepengurusan_mandek",
        "core_template": "Penerbitan Surat Keputusan (SK) legalitas pengurus baru {nama_ormawa} belum diterbitkan sudah {durasi}",
        "evidence_base": "SK kepengurusan organisasi mahasiswa {nama_ormawa} mandek di BIMA belum ditandatangani",
        "priority": "Sedang",
        "emotion": "bingung_menunggu",
        "variations": [
            # Singkatan ekstrem
            ("sk kepengurusan {nama_ormawa_singkat} baru blm kluar dr bima udh {durasi_singkat} ga bs bkin lpj sm ajuin dana kegiatan tlg", "typo_singkatan"),
            # Slang Jaksel
            ("organisasi kita udah jalan {durasi} tapi SK dari BIMA belum turun juga, jadinya ga bisa open sponsorship resmi kampus", "slang_jakarta"),
            # Formal santun
            ("Kepada Biro Kemahasiswaan UMB, kami menanyakan status penerbitan Surat Keputusan (SK) Rektorat terkait struktur kepengurusan {nama_ormawa} periode berjalan guna kelengkapan legalitas organisasi.", "formal_santun")
        ]
    },
    # ISU 7: Sertifikat Pelatihan LKMM & Prestasi Belum Terbit
    {
        "issue_type": "sertifikat_lkmm_prestasi_mandek",
        "core_template": "Penerbitan e-sertifikat kegiatan {nama_acara} dan penghargaan prestasi lomba mahasiswa belum dikirim oleh BIMA",
        "evidence_base": "e-sertifikat kegiatan {nama_acara} belum diterbitkan sudah {durasi} sejak acara selesai",
        "priority": "Rendah",
        "emotion": "menunggu",
        "variations": [
            # Singkatan ekstrem
            ("sertifikat lkmm {nama_acara_singkat} blm d kirim bima k email udh {durasi_singkat} pdhl d butuhin bwt skp kelulusan", "typo_singkatan"),
            # Slang Jaksel
            ("sertifikat juara lomba kita di BIMA belum dikasih udah {durasi}, padahal mau di-upload ke portofolio beasiswa", "slang_jakarta"),
            # Formal santun
            ("Yth. Bagian Prestasi Mahasiswa BIMA, mohon informasi perihal distribusi e-sertifikat dan apresiasi prestasi mahasiswa pada kegiatan {nama_acara} yang telah kami ikuti.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS REALISTIS KEMAHASISWAAN UMB
ORMAWA_LIST = [
    ("BEM Fakultas Ilmu Komputer", "bem fasilkom"),
    ("BEM Universitas Mercu Buana", "bem umb"),
    ("Himpunan Mahasiswa Teknik Informatika (HMTI)", "hmti"),
    ("Himpunan Mahasiswa Sistem Informasi (HMSI)", "hmsi"),
    ("Himpunan Mahasiswa Teknik Sipil", "hms"),
    ("UKM Musik UMB", "ukm musik"),
    ("UKM Robotika dan Otomasi", "ukm robotika"),
    ("UKM Futsal UMB", "ukm futsal"),
    ("KSR PMI Unit UMB", "ksr pmi")
]

ACARA_LIST = [
    ("Seminar Nasional Teknologi & AI", "semnas ai"),
    ("Informatics Championship 2026", "ic 2026"),
    ("Latihan Keterampilan Manajemen Mahasiswa (LKMM-TD)", "lkmm-td"),
    ("Dies Natalis Fakultas", "dies natalis"),
    ("Workshop Keamanan Siber Mahasiswa", "workshop security")
]

LOMBA_LIST = [
    ("Gemastik Divisi UX Design", "gemastik"),
    ("Kompetisi Debat Mahasiswa Indonesia (KDMI)", "kdmi"),
    ("Pekan Ilmiah Mahasiswa Nasional (PIMNAS)", "pimnas"),
    ("Lomba Inovasi Bisnis Mahasiswa Tingkat Nasional", "lomba bisnis")
]

SERTIFIKAT_LIST = [
    ("kepanitiaan event kampus", "kepanitiaan"),
    ("peserta seminar internasional", "peserta semnas"),
    ("juara kompetisi tingkat nasional", "juara lomba"),
    ("pengurus aktif ormawa", "pengurus hima")
]

BEASISWA_LIST = [
    ("Beasiswa Prestasi Akademik UMB", "beasiswa prestasi"),
    ("Beasiswa KIP Kuliah Kemendikbud", "kip kuliah"),
    ("Beasiswa Atlet & Seni Kampus", "beasiswa atlet")
]

FASILITAS_KAMPUS_LIST = [
    ("Aula Gedung Tower Menara Lantai 8", "aula menara lt 8"),
    ("Lapangan Basket Kampus Meruya", "lapangan meruya"),
    ("Ruang Serbaguna Gedung D", "serbaguna gd d"),
    ("Atrium Utama Kampus Meruya", "atrium meruya")
]

HARI_H_LIST = ["2", "3", "1", "4"]
DURASI_LIST = [
    ("2 minggu", "2mgg"), ("3 minggu", "3mgg"), ("sebulan", "1bln"), ("hampir 2 bulan", "hmpir 2bln")
]
TGL_ACARA_LIST = ["25 Oktober", "30 Oktober", "15 November", "10 Desember"]
SKP_KURANG_LIST = ["15 poin", "20 poin", "30 poin"]

STUDENT_NAMES = [
    "Rizky Ramadhan", "Syahrul Gunawan", "Aulia Nabila", "Bagas Saputra", "Devi Maharani",
    "Fikri Alamsyah", "Gita Gutawa", "Hendra Wijaya", "Indra Lesmana", "Jovanka Putri"
]

NIM_LIST = [
    "41521010055", "41522010088", "41820010099", "41619010011", "41523010077",
    "41121010022", "41220010044", "41421010066", "41522010133", "41821010055"
]


def generate_bima_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        ormawa, ormawa_s = random.choice(ORMAWA_LIST)
        acara, acara_s = random.choice(ACARA_LIST)
        lomba, lomba_s = random.choice(LOMBA_LIST)
        sertif, sertif_s = random.choice(SERTIFIKAT_LIST)
        beasiswa, beasiswa_s = random.choice(BEASISWA_LIST)
        fasilitas, fasilitas_s = random.choice(FASILITAS_KAMPUS_LIST)
        hari_h = random.choice(HARI_H_LIST)
        durasi, durasi_s = random.choice(DURASI_LIST)
        tgl_acara = random.choice(TGL_ACARA_LIST)
        skp_kurang = random.choice(SKP_KURANG_LIST)

        raw_text = tmpl_text.format(
            nama_ormawa=ormawa, nama_ormawa_singkat=ormawa_s,
            nama_acara=acara, nama_acara_singkat=acara_s,
            nama_lomba=lomba, nama_lomba_singkat=lomba_s,
            jenis_sertifikat=sertif, jenis_sertifikat_singkat=sertif_s,
            nama_beasiswa=beasiswa, nama_beasiswa_singkat=beasiswa_s,
            fasilitas_kampus=fasilitas, fasilitas_kampus_singkat=fasilitas_s,
            hari_h=hari_h, durasi=durasi, durasi_singkat=durasi_s,
            tgl_acara=tgl_acara, skp_kurang=skp_kurang
        )

        core_subject = scenario["core_template"].format(
            nama_ormawa=ormawa, nama_acara=acara, nama_lomba=lomba,
            jenis_sertifikat=sertif, nama_beasiswa=beasiswa,
            fasilitas_kampus=fasilitas, hari_h=hari_h, durasi=durasi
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
            "id": f"BIMA-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BIMA",
            "topic_category": "KMH",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BIMA",
                "kategori": "Kemahasiswaan & Prestasi",
                "kampus": "Universitas Mercu Buana",
                "ormawa": ormawa,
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
    generate_bima_massive_dataset(1050)
