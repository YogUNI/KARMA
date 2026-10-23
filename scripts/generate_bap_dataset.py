import csv
import json
import random
from pathlib import Path

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO ADMINISTRASI PEMBELAJARAN (BAP - AKD)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bap_akademik.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS AKADEMIK, MATA KULIAH & SISTEM PEMBELAJARAN UMB
# ==============================================================================

MATKUL_LIST = [
    # Fasilkom (Informatika & Sistem Informasi)
    ("Algoritma dan Pemrograman", "algo"),
    ("Struktur Data dan Algoritma", "strukdat"),
    ("Basis Data Lanjut", "basdat"),
    ("Kecerdasan Buatan", "AI"),
    ("Jaringan Komputer", "jarkom"),
    ("Keamanan Siber dan Kriptografi", "cyber security"),
    ("Cloud Computing", "cloud"),
    ("Pemrograman Web", "pemweb"),
    ("Metodologi Penelitian", "metpen"),
    ("Rekayasa Perangkat Lunak", "RPL"),
    ("Interaksi Manusia dan Komputer", "IMK"),
    ("Sistem Operasi", "sisop"),
    ("Pengolahan Citra Digital", "citra digital"),
    ("Data Warehouse dan Data Mining", "datamining"),
    # Teknik (Elektro, Sipil, Mesin, Industri)
    ("Kalkulus Diferensial dan Integral", "kalkulus"),
    ("Fisika Dasar", "fisdas"),
    ("Rangkaian Listrik", "rangkaian listrik"),
    ("Mekanika Rekayasa", "mekrek"),
    ("Manajemen Operasional Industri", "manop"),
    # FEB (Manajemen & Akuntansi)
    ("Pengantar Akuntansi", "akuntansi"),
    ("Manajemen Keuangan", "manajemen keuangan"),
    ("Ekonomi Makro", "ekonomi makro"),
    ("Perpajakan", "pajak"),
    # Fikom (Ilmu Komunikasi)
    ("Teori Komunikasi", "teori komunikasi"),
    ("Komunikasi Massa", "komunikasi massa"),
    ("Public Relations", "PR"),
    # Umum & Tugas Akhir
    ("Etika Profesi", "etprof"),
    ("Bahasa Indonesia Akademik", "b.indo"),
    ("Pancasila dan Kewarganegaraan", "PPKn"),
    ("Tugas Akhir dan Skripsi", "skripsi"),
    ("Kerja Praktik dan Magang", "magang")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Antara"]

DOSEN_ROLES = [
    ("Dosen Pembimbing Akademik", "dospa"),
    ("Dosen Wali", "doswal"),
    ("Dosen Pengampu Matkul", "dosen matkul"),
    ("Koordinator Skripsi", "koor skripsi"),
    ("Ketua Program Studi", "kaprodi"),
    ("Sekretaris Prodi", "sekprodi"),
    ("Bagian Evaluasi Nilai BAP", "bagian nilai BAP"),
    ("Loket Layanan Mahasiswa BAP", "loket BAP")
]

HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
JAM_LIST = ["07:30 WIB", "08:00 WIB", "10:15 WIB", "13:15 WIB", "15:45 WIB", "18:30 WIB"]

STUDENT_NAMES = [
    "Tiara Safitri", "Muhammad Ilham", "Rizky Ramadhan", "Dinda Ayu Lestari",
    "Fajar Prasetyo", "Nabila Putri", "Dimas Anggara", "Siti Nurhaliza",
    "Bagus Setiawan", "Alya Zahra", "Aldi Pratama", "Clarissa Amanda",
    "Rendy Kurniawan", "Farhan Maulana", "Annisa Rahmawati", "Kevin Sanjaya",
    "Vania Stephanie", "Bima Arya", "Syifa Nurul", "Fikri Ramadhani",
    "Aditya Nugraha", "Zahra Salsabila", "Reza Pratama", "Maya Anggraini",
    "Yoga Swadarma", "Haikal Al-Fatih", "Lukman Hakim", "Putri Maharani"
]

NIM_LIST = [
    "41522010045", "41619010012", "41821010088", "41520010099",
    "55121010034", "41122010023", "41220010067", "41421010011",
    "41523010156", "41822010044", "41620010089", "55221010078",
    "41521010002", "41120010055", "41823010112", "41622010071",
    "41522010001", "41522010002", "41522010003", "41822010005"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo admin BAP UMB, ", "Mau tanya sekaligus lapor kendala akademik, ",
    "Permisi admin BAP, ", "Selamat siang bagian akademik, ", "Pagi min, ", "Sore min BAP, ",
    "Malam admin portal, ", "Tolong dong min, ", "Min mau ngadu soal perkuliahan, ",
    "Mohon bantuannya min, ", "Punten admin, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera ditindaklanjuti ya min.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas bantuannya.", " Ditunggu solusinya ya BAP.",
    " Tolong banget ini urgen menyangkut kelulusan.", " Semoga segera diperbaiki sistemnya.",
    " Thanks min.", " Trims admin BAP.", " Mohon konfirmasinya ya min.",
    " Bikin was-was banget asli.", " Tolong gercep ya min mau war matkul."
]

# ==============================================================================
# 2. PEMETAAN 28 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "KRS tidak dapat diakses": {
        "issue_type": "krs_tidak_dapat_diakses",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Pengisian Kartu Rencana Studi (KRS) di portal SIA tidak dapat diakses dan mengalami kendala sistem"
    },
    "nilai belum keluar": {
        "issue_type": "nilai_belum_keluar",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Nilai akhir semester mata kuliah {matkul} belum diinput dosen ke KHS portal SIA"
    },
    "dokumen akademik lama diproses": {
        "issue_type": "dokumen_akademik_lambat",
        "priority": "Sedang",
        "emotion": "kecewa_frustrasi",
        "core_base": "Proses penerbitan dan pengesahan dokumen akademik di loket BAP memakan waktu terlalu lama"
    },
    "kesalahan data pada ijazah atau transkrip": {
        "issue_type": "kesalahan_data_ijazah_transkrip",
        "priority": "Tinggi",
        "emotion": "panik_kaget",
        "core_base": "Terjadi kekeliruan penulisan biodata atau konversi nilai pada dokumen ijazah/transkrip nilai BAP"
    },
    "pengunduran diri atau pindah program studi": {
        "issue_type": "pengunduran_diri_pindah_prodi",
        "priority": "Sedang",
        "emotion": "bingung_khawatir",
        "core_base": "Prosedur administrasi pengunduran diri kuliah atau perpindahan program studi di BAP belum ada kepastian"
    },
    "KRS belum disetujui dosen wali": {
        "issue_type": "krs_belum_disetujui_dospa",
        "priority": "Tinggi",
        "emotion": "cemas_panik",
        "core_base": "Persetujuan validasi (ACC) KRS oleh Dosen Pembimbing Akademik belum diproses mendekati batas akhir"
    },
    "mata kuliah tidak muncul di KRS": {
        "issue_type": "matkul_tidak_muncul_krs",
        "priority": "Tinggi",
        "emotion": "bingung_panik",
        "core_base": "Mata kuliah {matkul} kurikulum wajib tidak muncul dalam daftar pilihan kelas KRS di SIA"
    },
    "permohonan peninjauan nilai": {
        "issue_type": "peninjauan_nilai",
        "priority": "Sedang",
        "emotion": "khawatir_kecewa",
        "core_base": "Permohonan banding dan peninjauan kembali nilai mata kuliah {matkul} belum ditindaklanjuti BAP"
    },
    "surat keterangan aktif kuliah belum selesai": {
        "issue_type": "suket_aktif_belum_selesai",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Surat Keterangan Mahasiswa Aktif (SKMA) untuk keperluan dinas/beasiswa belum selesai diterbitkan BAP"
    },
    "permohonan surat keterangan": {
        "issue_type": "permohonan_surat_keterangan",
        "priority": "Rendah",
        "emotion": "berharap",
        "core_base": "Pengajuan permohonan surat keterangan akademik di loket BAP memerlukan kejelasan status verifikasi"
    },
    "ijazah belum diterima": {
        "issue_type": "ijazah_belum_diterima",
        "priority": "Sedang",
        "emotion": "kecewa_cemas",
        "core_base": "Dokumen fisik ijazah dan transkrip kelulusan wisuda belum dapat diambil di loket BAP"
    },
    "pendaftaran wisuda bermasalah": {
        "issue_type": "pendaftaran_wisuda_bermasalah",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Kendala sistem dan sinkronisasi berkas pendaftaran wisuda di portal BAP"
    },
    "status mahasiswa tidak sesuai": {
        "issue_type": "status_mahasiswa_tidak_sesuai",
        "priority": "Tinggi",
        "emotion": "panik_kaget",
        "core_base": "Status akademik mahasiswa di SIA tertera nonaktif atau cuti padahal sudah registrasi aktif"
    },
    "nilai tidak sesuai": {
        "issue_type": "nilai_tidak_sesuai",
        "priority": "Sedang",
        "emotion": "kecewa_kaget",
        "core_base": "Diskrepansi nilai akhir mata kuliah {matkul} antara pengumuman dosen dengan nilai tercetak di KHS"
    },
    "KRS belum dibuka": {
        "issue_type": "jadwal_krs_belum_buka",
        "priority": "Sedang",
        "emotion": "bingung",
        "core_base": "Informasi jadwal pembukaan periode pengisian KRS belum dibuka sesuai kalender akademik"
    },
    "KRS terkunci": {
        "issue_type": "krs_terkunci",
        "priority": "Tinggi",
        "emotion": "panik",
        "core_base": "Pengisian KRS mahasiswa terkunci oleh sistem SIA sehingga tidak bisa menambah/mengubah mata kuliah"
    },
    "jadwal kuliah bentrok": {
        "issue_type": "jadwal_kuliah_bentrok",
        "priority": "Tinggi",
        "emotion": "frustrasi",
        "core_base": "Jadwal perkuliahan mata kuliah {matkul} bentrok dengan jadwal mata kuliah lain di portal SIA"
    },
    "tidak kebagian kelas": {
        "issue_type": "tidak_kebagian_kelas",
        "priority": "Tinggi",
        "emotion": "kecewa_panik",
        "core_base": "Mahasiswa tidak kebagian alokasi kelas mata kuliah wajib {matkul} akibat kuota terbatas"
    },
    "kuota kelas penuh": {
        "issue_type": "kuota_kelas_penuh",
        "priority": "Tinggi",
        "emotion": "panik_kecewa",
        "core_base": "Kapasitas kuota kelas mata kuliah wajib {matkul} telah penuh dan membutuhkan kelas paralel tambahan"
    },
    "legalisir ijazah atau transkrip": {
        "issue_type": "legalisir_akademik",
        "priority": "Rendah",
        "emotion": "berharap",
        "core_base": "Permohonan legalisir dokumen ijazah dan transkrip nilai di loket BAP belum selesai diproses"
    },
    "transkrip belum selesai": {
        "issue_type": "transkrip_belum_selesai",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Pencetakan transkrip akademik sementara/akhir belum diselesaikan oleh bagian evaluasi BAP"
    },
    "informasi jadwal wisuda": {
        "issue_type": "info_jadwal_wisuda",
        "priority": "Rendah",
        "emotion": "penasaran",
        "core_base": "Kepastian tanggal pelaksanaan dan gladi resik periode wisuda belum diumumkan BAP"
    },
    "pengajuan cuti akademik": {
        "issue_type": "pengajuan_cuti_akademik",
        "priority": "Sedang",
        "emotion": "berharap",
        "core_base": "Permohonan pengajuan cuti akademik semester ini membutuhkan persetujuan dan verifikasi BAP"
    },
    "pengajuan cuti ditolak atau tertunda": {
        "issue_type": "cuti_ditolak_tertunda",
        "priority": "Sedang",
        "emotion": "kecewa_cemas",
        "core_base": "Pengajuan berkas cuti kuliah ditolak atau tidak ada kepastian tindak lanjut dari BAP"
    },
    "nilai digantung (tidak ada kepastian)": {
        "issue_type": "nilai_digantung",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "core_base": "Nilai mata kuliah {matkul} belum mendapat kepastian input dan masih tertahan di dosen/BAP"
    },
    "nilai tidak masuk ke sistem": {
        "issue_type": "nilai_tidak_masuk_sistem",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Nilai perbaikan atau nilai ujian susulan mata kuliah {matkul} belum terinput ke pangkalan data SIA"
    },
    "KHS belum tersedia": {
        "issue_type": "khs_belum_tersedia",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Kartu Hasil Studi (KHS) semester lalu belum dapat diunduh atau dilihat di portal akademik"
    },
    "IPK tidak sesuai": {
        "issue_type": "ipk_tidak_sesuai",
        "priority": "Tinggi",
        "emotion": "kaget_cemas",
        "core_base": "Perhitungan Indeks Prestasi Kumulatif (IPK) di portal SIA tidak sesuai dengan akumulasi bobot SKS"
    }
}


def load_lukman_bap_dictionary():
    """Membaca 645 entri frasa_bap otentik karya Lukman dari data/dictionaries/."""
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan: {DICT_FILE}")

    with open(DICT_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        bap_entries = [row for row in reader if row.get("kategori") == "frasa_bap"]

    print(f"[INFO] Berhasil memuat {len(bap_entries)} frasa otentik BAP karya Lukman dari {DICT_FILE.name}")
    return bap_entries


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN INTEGRASI KAMUS LUKMAN & 6 GAYA BAHASA
# ==============================================================================

def generate_bap_massive_dataset(target_count=4050):
    lukman_bap_phrases = load_lukman_bap_dictionary()
    random.seed(42)

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    records = []
    seen_texts = set()

    # Siapkan template per gaya bahasa yang menyematkan {frasa} otentik Lukman
    STYLE_TEMPLATES = {
        "slang_jakarta": [
            "literally {frasa} pas lagi mau susun KRS, which is bikin panik bgt ga sih",
            "jujurly di portal pas cek {frasa}, vibesnya jadi ga kondusif tolong BAP gercep dong",
            "asli {frasa} di matkul {matkul} bikin bad mood bgt padahal udah mau deadline",
            "which is di BAP kok bisa {frasa}, tolong admin ditindaklanjuti please",
            "plis pihak akademik gercep benerin, di sistem ada kendala {frasa} bikin heboh satu angkatan",
            "stress bgt {frasa} pas semester {semester}, masa kudu nunggu lama please help BAP",
            "gue udah nungguin dari pagi tapi {frasa}, tolong dospa sama BAP tanggap dong"
        ],
        "typo_singkatan": [
            "min tlg bgt {frasa} d portal sia pdhl bsk trakhir tkt bgt molor lulusnya",
            "lapor bap {frasa} dr kmrn tkt knp2 tlg bgt responnya ya min",
            "udh lama {frasa} kok blm d benerin jg y min capek bgt nunggunya",
            "min cek portal dong kyaknya {frasa} matkul {matkul_s} nih",
            "tlg min {frasa} bkn ribet bgt ganggu aktivitas krs smstr {semester}",
            "sy mhs smstr {semester} {frasa} tlg d bntu solusinya gercep ya bap",
            "min gmn ini {frasa} tkt ga dpt sks smstr ini tlg d respon"
        ],
        "formal_santun": [
            "Selamat siang Biro Administrasi Pembelajaran, kami ingin menginformasikan bahwa terjadi kendala {frasa}. Mohon arahannya.",
            "Yth. Bagian Akademik BAP UMB, sehubungan dengan adanya permasalahan {frasa} pada semester {semester}, kami memohon verifikasi lebih lanjut.",
            "Dengan hormat, kami mahasiswa melaporkan perihal {frasa} terkait perkuliahan {matkul} demi kelancaran administrasi akademik. Terima kasih.",
            "Kepada pengelola layanan akademik BAP, kami memohon perhatian atas {frasa} agar segera dilakukan sinkronisasi data pada portal.",
            "Permisi bapak/ibu petugas BAP, kami mendapati kendala {frasa}. Mohon konfirmasi mengenai tindak lanjut proses tersebut.",
            "Yth. Kepala Biro Administrasi Pembelajaran, sehubungan dengan batas waktu pengisian akademik, kami mohon bantuan perihal {frasa}."
        ],
        "curhat_panjang": [
            "Dari kemarin saya sudah coba bolak-balik cek portal akademik karena khawatir, tapi ternyata {frasa}. Teman-teman sekelas juga pada bingung mau konfirmasi ke siapa karena admin belum ada jawaban pasti.",
            "Waktu mau menyelesaikan administrasi semester {semester}, prosesnya terhambat banget gara-gara {frasa}. Padahal semua persyaratan sudah dilengkapi sejak awal tapi statusnya belum ada kepastian sama sekali.",
            "Saya mau menyampaikan keluhan perihal kendala di bagian akademik, masalahnya {frasa} ini sudah berlangsung berhari-hari dan takutnya berimbas ke masa perkuliahan saya.",
            "Tadi pas mau koordinasi perihal mata kuliah {matkul}, kami mendapati kendala {frasa}, mohon sekali pihak BAP memberikan penjelasan dan solusi yang jelas.",
            "Sudah coba menghubungi pihak terkait tapi responnya lambat, sementara di sistem {frasa}, tolong diprioritaskan penyelesaiannya agar mahasiswa tidak dirugikan."
        ],
        "sarkasme": [
            "Luar biasa layanan akademik kampus kita, pas giliran mahasiswa butuh kepastian malah {frasa}.",
            "Mantap sistem BAP semester ini, bonus {frasa} serasa lagi diajak uji kesabaran tiap login portal.",
            "Terima kasih BAP atas suguhan {frasa}, bikin mahasiswa makin betah begadang mantau layar monitor.",
            "Katanya universitas berbasis digital dan modern tapi giliran urusan penting malah {frasa}, tolong kinerjanya dibuktikan.",
            "Hebat banget plotting dan pelayanannya, sudah bayar tepat waktu tapi fasilitasnya {frasa}."
        ],
        "campur_kode": [
            "Excuse me admin BAP, in my academic portal I found {frasa}, really confused how to proceed.",
            "Please fix {frasa} at portal ASAP, it makes all students super frustrated during enrollment period.",
            "Honestly regarding course {matkul} there is an issue {frasa}, seriously need immediate assistance from BAP team.",
            "We encountered {frasa} for semester {semester}, please kindly double check and update the record.",
            "Why is {frasa} still happening? This issue really blocks our study plan progress."
        ]
    }

    used_lukman_phrases = set()
    phrase_index = 0
    total_phrases = len(lukman_bap_phrases)

    max_attempts = target_count * 30
    attempts = 0

    while len(records) < target_count and attempts < max_attempts:
        attempts += 1

        # Putar seluruh 645 frasa Lukman secara berurutan agar 100% terserap
        entry = lukman_bap_phrases[phrase_index % total_phrases]
        phrase_index += 1

        bentuk_tidak_baku = entry["bentuk_tidak_baku"].strip()
        bentuk_baku = entry["bentuk_baku"].strip()

        # Ambil konfigurasi klaster
        cfg = CLUSTER_CONFIG.get(bentuk_baku, {
            "issue_type": "kendala_akademik_umum",
            "priority": "Sedang",
            "emotion": "cemas",
            "core_base": f"Permasalahan administrasi akademik {bentuk_baku} di portal BAP"
        })

        # Pilih gaya bahasa secara seimbang
        style = random.choice(list(STYLE_TEMPLATES.keys()))
        tmpl = random.choice(STYLE_TEMPLATES[style])

        matkul, matkul_s = random.choice(MATKUL_LIST)
        semester = random.choice(SEMESTER_LIST)
        dosen_role, dosen_role_s = random.choice(DOSEN_ROLES)
        hari = random.choice(HARI_LIST)
        jam = random.choice(JAM_LIST)

        # Bangun kalimat keluhan dasar yang memuat persis bentuk_tidak_baku Lukman
        base_body = tmpl.format(
            frasa=bentuk_tidak_baku,
            matkul=matkul,
            matkul_s=matkul_s,
            semester=semester,
            dosen=dosen_role,
            dosen_s=dosen_role_s,
            hari=hari,
            jam=jam
        )

        prefix = random.choice(TEXT_PREFIXES) if style != "formal_santun" else ""
        suffix = random.choice(TEXT_SUFFIXES) if style != "formal_santun" else ""
        body_text = f"{prefix}{base_body}{suffix}".strip()

        # Evidence span adalah persis bentuk_tidak_baku Lukman
        evidence_span = bentuk_tidak_baku

        # Tambahkan PII pada 30% baris untuk uji modul masking
        has_pii = random.random() < 0.30
        if has_pii:
            name = random.choice(STUDENT_NAMES)
            nim = random.choice(NIM_LIST)
            pii_templates = [
                (f"Saya {name} NIM {nim}. ", "Saya [NAMA] NIM [NIM]. "),
                (f"Nama saya {name} ({nim}). ", "Nama saya [NAMA] ([NIM]). "),
                (f"Laporan dari {name} NIM {nim}: ", "Laporan dari [NAMA] NIM [NIM]: "),
                (f"Saya mahasiswa UMB {name} ({nim}), ", "Saya mahasiswa UMB [NAMA] ([NIM]), ")
            ]
            raw_p, masked_p = random.choice(pii_templates)
            text_raw = raw_p + body_text
            text_masked = masked_p + body_text
        else:
            text_raw = body_text
            text_masked = body_text

        # Deduplikasi ketat
        text_norm = text_raw.strip().lower()
        if text_norm in seen_texts:
            continue
        seen_texts.add(text_norm)

        # Validasi integritas evidence_span
        assert evidence_span.lower() in text_raw.lower(), f"Evidence '{evidence_span}' tidak cocok pada '{text_raw}'"
        assert evidence_span.lower() in text_masked.lower(), f"Evidence '{evidence_span}' tidak cocok pada '{text_masked}'"

        core_subject = cfg["core_base"].format(matkul=matkul, semester=semester)

        entities_data = {
            "biro": "BAP",
            "kategori": "Akademik & Pembelajaran",
            "kampus": "Universitas Mercu Buana",
            "mata_kuliah": matkul if ("matkul" in cfg["core_base"] or "nilai" in cfg["issue_type"] or "krs" in cfg["issue_type"]) else None,
            "semester": semester,
            "jenis_isu": cfg["issue_type"],
            "referensi_lukman_id": entry.get("id", "")
        }

        row = {
            "id": f"BAP-{len(records) + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BAP",
            "topic_category": "AKD",
            "core_subject": core_subject,
            "entities_json": json.dumps(entities_data, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": cfg["priority"],
            "emotion": cfg["emotion"],
            "linguistic_style": style
        }
        records.append(row)
        used_lukman_phrases.add(bentuk_tidak_baku)

    if len(records) < target_count:
        raise RuntimeError(f"Gagal mencapai target {target_count}. Hanya berhasil membuat {len(records)} baris unik.")

    # Tulis ke file CSV
    with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print(f"\n[SUKSES] Dataset masif BAP berhasil dibuat dengan integrasi kamus Lukman!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")
    print(f"Total frasa otentik Lukman yang terserap: {len(used_lukman_phrases)} / {total_phrases} ({len(used_lukman_phrases)/total_phrases*100:.1f}%)")


if __name__ == "__main__":
    generate_bap_massive_dataset(4050)
