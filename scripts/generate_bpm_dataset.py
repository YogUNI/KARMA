import csv
import json
import random
from pathlib import Path

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO PENJAMINAN MUTU & KINERJA DOSEN (BPM - DSN)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bpm_mutudosen.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS AKADEMIK, MATA KULIAH & DOSEN UMB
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
    ("Pemrograman Berorientasi Objek", "PBO"),
    ("Metodologi Penelitian", "metpen"),
    ("Rekayasa Perangkat Lunak", "RPL"),
    ("Interaksi Manusia dan Komputer", "IMK"),
    ("Sistem Operasi", "sisop"),
    ("Pengolahan Citra Digital", "citra digital"),
    ("Manajemen Proyek TI", "manpro"),
    # Teknik (Elektro, Sipil, Mesin, Industri)
    ("Kalkulus Diferensial dan Integral", "kalkulus"),
    ("Fisika Dasar", "fisdas"),
    ("Rangkaian Listrik", "rangkaian listrik"),
    ("Mekanika Rekayasa", "mekrek"),
    ("Termodinamika", "termo"),
    # FEB (Manajemen & Akuntansi)
    ("Pengantar Akuntansi", "akuntansi"),
    ("Manajemen Keuangan", "manajemen keuangan"),
    ("Ekonomi Makro", "ekonomi makro"),
    ("Perpajakan", "pajak"),
    # Fikom & Desain & Psikologi
    ("Teori Komunikasi", "teori komunikasi"),
    ("Komunikasi Massa", "komunikasi massa"),
    ("Public Relations", "PR"),
    ("Psikologi Perkembangan", "psikologi"),
    # Umum & Tugas Akhir
    ("Etika Profesi", "etprof"),
    ("Bahasa Indonesia Akademik", "b.indo"),
    ("Tugas Akhir dan Skripsi", "skripsi"),
    ("Kerja Praktik dan Magang", "magang")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Antara"]

DOSEN_ROLES = [
    ("Dosen Pengampu Mata Kuliah", "dosen pengampu"),
    ("Dosen Pembimbing Skripsi", "dospem"),
    ("Dosen Pembimbing Akademik", "dospa"),
    ("Dosen Koordinator Matkul", "koordinator matkul"),
    ("Tim Teaching Perkuliahan", "tim dosen"),
    ("Dosen Pembimbing Praktikum Lab", "dosen praktikum")
]

STUDENT_NAMES = [
    "Tiara Safitri", "Muhammad Ilham", "Rizky Ramadhan", "Dinda Ayu Lestari",
    "Fajar Prasetyo", "Nabila Putri", "Dimas Anggara", "Siti Nurhaliza",
    "Bagus Setiawan", "Alya Zahra", "Aldi Pratama", "Clarissa Amanda",
    "Rendy Kurniawan", "Farhan Maulana", "Annisa Rahmawati", "Kevin Sanjaya",
    "Vania Stephanie", "Bima Arya", "Syifa Nurul", "Fikri Ramadhani",
    "Aditya Nugraha", "Zahra Salsabila", "Reza Pratama", "Maya Anggraini",
    "Haikal Ramadhan", "Nadya Khairunisa", "Genta Buana", "Putri Maharani"
]

NIM_LIST = [
    "41522010045", "41619010012", "41821010088", "41520010099",
    "55121010034", "41122010023", "41220010067", "41421010011",
    "41523010156", "41822010044", "41620010089", "55221010078",
    "41521010002", "41120010055", "41823010112", "41622010071",
    "41521010077", "41522010012", "41820010044", "41522010199"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo BPM UMB, ", "Mau tanya sekaligus lapor mutu perkuliahan, ",
    "Permisi tim penjaminan mutu, ", "Selamat siang bagian mutu dosen, ", "Pagi admin, ", "Sore min BPM, ",
    "Malam admin evaluasi, ", "Tolong dong min, ", "Min mau ngadu soal kinerja pengajar, ",
    "Mohon bantuannya min, ", "Punten admin BPM, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera dievaluasi ya pihak BPM.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas perhatiannya.", " Ditunggu tindak lanjutnya ya BPM UMB.",
    " Tolong banget ini urgen menyangkut hak belajar mahasiswa.", " Semoga ada pembenahan mutu pengajaran.",
    " Thanks min.", " Trims admin penjaminan mutu.", " Mohon konfirmasinya ya min.",
    " Bikin ga kondusif banget asli kuliahnya.", " Tolong ditindak ya min demi mutu kampus."
]

# ==============================================================================
# 2. PEMETAAN 27 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "dosen tidak hadir": {
        "issue_type": "dosen_tidak_hadir",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Dosen pengampu mata kuliah {matkul} tidak hadir mengajar tanpa adanya pemberitahuan resmi"
    },
    "kelas kosong (dosen tidak hadir)": {
        "issue_type": "kelas_kosong",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Ruang kelas perkuliahan mata kuliah {matkul} kosong karena dosen tidak datang mengajar"
    },
    "dosen terlambat": {
        "issue_type": "dosen_terlambat",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Keterlambatan rutin dosen pengampu mata kuliah {matkul} melebihi batas toleransi perkuliahan"
    },
    "perkuliahan tidak sesuai rencana pembelajaran": {
        "issue_type": "tidak_sesuai_rps",
        "priority": "Tinggi",
        "emotion": "frustrasi",
        "core_base": "Penyampaian materi perkuliahan {matkul} tidak sesuai dengan silabus RPS dan hanya memberi tugas kelompok"
    },
    "jadwal kuliah berubah tanpa pemberitahuan": {
        "issue_type": "jadwal_berubah_sepihak",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Perubahan jam dan jadwal perkuliahan mata kuliah {matkul} dilakukan sepihak tanpa kesepakatan kelas"
    },
    "pindah ruang kelas mendadak": {
        "issue_type": "pindah_ruang_mendadak",
        "priority": "Rendah",
        "emotion": "bingung",
        "core_base": "Pemindahan ruang kelas perkuliahan {matkul} diinformasikan mendadak menjelang sesi kuliah dimulai"
    },
    "jadwal tidak sesuai antar sistem": {
        "issue_type": "sinkronisasi_jadwal_kuliah",
        "priority": "Sedang",
        "emotion": "bingung",
        "core_base": "Terdapat ketidaksesuaian jadwal mengajar dosen mata kuliah {matkul} antara portal SIA dan sistem perkuliahan"
    },
    "dosen tidak merespons pesan": {
        "issue_type": "dosen_ghosting_pesan",
        "priority": "Sedang",
        "emotion": "cemas_kesal",
        "core_base": "Dosen pembimbing/pengampu mata kuliah {matkul} tidak merespons pesan konsultasi akademik mahasiswa"
    },
    "dosen hanya membaca pesan tanpa membalas": {
        "issue_type": "dosen_read_pesan",
        "priority": "Sedang",
        "emotion": "kesal_kecewa",
        "core_base": "Pesan konfirmasi materi dan bimbingan tugas {matkul} hanya dibaca tanpa dibalas oleh dosen pengampu"
    },
    "dosen sulit dihubungi atau ditemui": {
        "issue_type": "dosen_sulit_ditemui",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Dosen pengampu mata kuliah {matkul} sangat sulit ditemui di ruang dosen untuk bimbingan tugas"
    },
    "dosen sulit dihubungi": {
        "issue_type": "dosen_sulit_dihubungi",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Saluran komunikasi dosen pengampu {matkul} tidak aktif saat mahasiswa membutuhkan asistensi"
    },
    "dosen tidak memberikan respons": {
        "issue_type": "dosen_tanpa_respons",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "core_base": "Tidak adanya tanggapan dari dosen pengampu {matkul} perihal kendala proses belajar mengajar"
    },
    "dosen mengabaikan atau tidak peduli": {
        "issue_type": "dosen_mengabaikan",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Dosen pengampu mata kuliah {matkul} bersikap acuh tak acuh terhadap kesulitan materi mahasiswa"
    },
    "respons dosen lambat": {
        "issue_type": "respons_dosen_lambat",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Lambatnya respon dosen pembimbing dalam mereview naskah bimbingan mata kuliah {matkul}"
    },
    "dosen bersikap tidak ramah atau kasar": {
        "issue_type": "etika_komunikasi_dosen",
        "priority": "Tinggi",
        "emotion": "trauma_marah",
        "core_base": "Pelanggaran etika komunikasi oknum dosen mata kuliah {matkul} yang merendahkan martabat mahasiswa di kelas"
    },
    "dosen saling melempar ke unit lain": {
        "issue_type": "dosen_lempar_tanggung_jawab",
        "priority": "Sedang",
        "emotion": "kesal_bingung",
        "core_base": "Dosen pengampu saling melempar tanggung jawab penilaian mata kuliah {matkul} ke pihak lain"
    },
    "permohonan ujian susulan": {
        "issue_type": "permohonan_ujian_susulan",
        "priority": "Tinggi",
        "emotion": "marah_putusasa",
        "core_base": "Dosen pengampu mata kuliah {matkul} menolak pelaksanaan ujian susulan mahasiswa sakit rawat inap"
    },
    "survei kepuasan tidak dapat diakses": {
        "issue_type": "survei_edom_error",
        "priority": "Sedang",
        "emotion": "bingung_kesal",
        "core_base": "Kuesioner Evaluasi Dosen Oleh Mahasiswa (EDOM) di portal penjaminan mutu tidak dapat diakses"
    },
    "pengisian survei dijadikan syarat akses": {
        "issue_type": "edom_syarat_akses",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Kewajiban pengisian kuesioner EDOM dijadikan syarat pemblokiran akses cetak KHS dan pengisian KRS"
    },
    "survei dirasa memberatkan atau berlebihan": {
        "issue_type": "kuisioner_edom_berlebihan",
        "priority": "Rendah",
        "emotion": "lelah",
        "core_base": "Instrumen kuesioner evaluasi dosen EDOM dinilai terlalu bertele-tele dan berulang untuk tiap mata kuliah"
    },
    "takut jujur dalam survei karena khawatir dampak": {
        "issue_type": "takut_isi_edom",
        "priority": "Sedang",
        "emotion": "takut_cemas",
        "core_base": "Kekhawatiran mahasiswa memberikan penilaian jujur pada kuesioner EDOM mutu dosen karena takut nilai anjlok"
    },
    "takut pembalasan setelah memberi penilaian jujur": {
        "issue_type": "takut_pembalasan_dosen",
        "priority": "Tinggi",
        "emotion": "takut_cemas",
        "core_base": "Kekhawatiran pembalasan akademis dari oknum dosen setelah mahasiswa mengisi evaluasi kinerja di EDOM"
    },
    "survei dianggap hanya formalitas": {
        "issue_type": "edom_formalitas",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Hasil evaluasi mutu dosen EDOM dianggap hanya formalitas tanpa tindak lanjut evaluasi nyata dari BPM"
    },
    "hasil survei tidak transparan": {
        "issue_type": "transparansi_edom_kurang",
        "priority": "Rendah",
        "emotion": "penasaran",
        "core_base": "Hasil agregat evaluasi mutu pembelajaran dan indeks kepuasan dosen tidak pernah diumumkan transparan"
    },
    "keraguan atas anonimitas survei": {
        "issue_type": "anonimitas_edom_diragukan",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Keraguan mahasiswa terhadap jaminan anonimitas dan kerahasiaan identitas dalam sistem EDOM BPM"
    },
    "survei dianggap percuma": {
        "issue_type": "efektivitas_edom_rendah",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Kritik mahasiswa terhadap kinerja dosen di EDOM tidak membawa perubahan pada mutu pengajaran di kelas"
    },
    "dialihkan ke unit lain berulang kali": {
        "issue_type": "birokrasi_mutu_dilempar",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Pengaduan kendala pengajaran mata kuliah {matkul} dialihkan berulang kali tanpa kepastian penyelesaian"
    }
}


def load_lukman_bpm_dictionary():
    """Membaca 600 entri leksikon otentik BPM/Dosen/EDOM karya Lukman dari data/dictionaries/."""
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan: {DICT_FILE}")

    dosen_bop_clusters = {
        "dosen tidak hadir",
        "jadwal kuliah berubah tanpa pemberitahuan",
        "perkuliahan tidak sesuai rencana pembelajaran",
        "kelas kosong (dosen tidak hadir)",
        "dosen terlambat",
        "dosen hanya membaca pesan tanpa membalas",
        "dosen sulit dihubungi atau ditemui",
        "dosen tidak merespons pesan",
        "permohonan ujian susulan",
        "pindah ruang kelas mendadak",
        "jadwal tidak sesuai antar sistem"
    }

    bpm_entries = []
    with open(DICT_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row.get("kategori", "")
            baku = row.get("bentuk_baku", "")
            tidak_baku = row.get("bentuk_tidak_baku", "")

            # 1. Frasa BOP/ULT spesifik perkuliahan & dosen
            if cat == "frasa_bop_ult" and baku in dosen_bop_clusters:
                bpm_entries.append(row)
            # 2. Frasa Lintas terkait dosen
            elif cat == "frasa_lintas" and ("dosen" in baku or "dosen" in tidak_baku):
                bpm_entries.append(row)
            # 3. Frasa Kepuasan & EDOM (Evaluasi Dosen Oleh Mahasiswa)
            elif cat == "frasa_kepuasan":
                bpm_entries.append(row)

    print(f"[INFO] Berhasil memuat {len(bpm_entries)} frasa otentik mutu dosen/EDOM karya Lukman dari {DICT_FILE.name}")
    return bpm_entries


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN INTEGRASI KAMUS LUKMAN & 6 GAYA BAHASA
# ==============================================================================

def generate_bpm_massive_dataset(target_count=4050):
    lukman_bpm_phrases = load_lukman_bpm_dictionary()
    random.seed(42)

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    records = []
    seen_texts = set()

    # Template kalimat per gaya bahasa yang menyematkan {frasa} otentik Lukman
    STYLE_TEMPLATES = {
        "slang_jakarta": [
            "literally {frasa} di matkul {matkul}, which is bikin waktu belajar kita kepotong banyak bgt",
            "jujurly pas kuliah {matkul} tuh {frasa}, vibesnya jadi ga kondusif tolong BPM gercep dong",
            "asli {frasa} di sesi perkuliahan semester {semester} bikin bad mood bgt padahal udah bayar sks",
            "which is di kelas kok bisa {frasa}, tolong tim penjaminan mutu ditindaklanjuti please",
            "plis pihak BPM gercep evaluasi, di kelas ada kendala {frasa} bikin heboh satu angkatan",
            "stress bgt {frasa} pas matkul {matkul}, masa kudu nahan kecewa terus please help BPM",
            "gue udah nungguin di ruangan dari tadi tapi {frasa}, tolong dosen dan BPM perhatiin mutu pengajaran"
        ],
        "typo_singkatan": [
            "min tlg bgt {frasa} matkul {matkul_s} smstr {semester} materi jd kburu2 tlg bpm tegor",
            "lapor bpm {frasa} d kelas dr kmrn tkt ga paham materi tlg bgt responnya ya min",
            "udh lama {frasa} kok blm d evaluasi jg y min capek bgt nunggu kepastian kelas",
            "min cek perkuliahan {matkul_s} dong kyaknya {frasa} nih ga sesuai aturan",
            "tlg min {frasa} bkn ribet bgt ganggu proses belajar smstr {semester}",
            "sy mhs smstr {semester} ngeluh {frasa} tlg d bntu solusinya gercep ya tim mutu",
            "min gmn ini {frasa} tkt nilai anjlok tlg d respon dan d evaluasi dosennya"
        ],
        "formal_santun": [
            "Selamat siang Badan Penjaminan Mutu BPM UMB, kami ingin menginformasikan bahwa terjadi kendala {frasa}. Mohon tindak lanjutnya.",
            "Yth. Tim Audit Mutu Akademik BPM, sehubungan dengan adanya permasalahan {frasa} pada mata kuliah {matkul}, kami memohon evaluasi pengajaran.",
            "Dengan hormat, kami mahasiswa melaporkan perihal {frasa} terkait perkuliahan {matkul} demi menjaga standar mutu pembelajaran. Terima kasih.",
            "Kepada pengelola penjaminan mutu perkuliahan, kami memohon perhatian atas {frasa} agar proses belajar mengajar berjalan sesuai ketentuan.",
            "Permisi bapak/ibu tim BPM, kami mendapati kendala {frasa} pada semester {semester}. Mohon konfirmasi mengenai mediasi dan solusinya.",
            "Yth. Kepala Biro Penjaminan Mutu, sehubungan dengan ketercapaian RPS, kami memohon evaluasi komprehensif perihal {frasa}."
        ],
        "curhat_panjang": [
            "Dari kemarin saya dan teman-teman sekelas sudah menunggu kepastian di kelas karena khawatir ketinggalan materi, tapi ternyata {frasa}. Mahasiswa jadi bingung mau mengadu ke mana karena belum ada tanggapan jelas dari pihak terkait.",
            "Waktu mau menyelesaikan target perkuliahan semester {semester}, prosesnya terhambat banget gara-gara {frasa}. Padahal mahasiswa sudah berusaha tertib hadir tepat waktu tapi kondisinya sangat merugikan pihak kami.",
            "Saya mau menyampaikan keluhan perihal proses belajar mengajar di kampus, masalahnya {frasa} ini sudah berlangsung berulang kali pada mata kuliah {matkul} dan belum ada perbaikan.",
            "Tadi pas mau koordinasi perihal materi mata kuliah {matkul}, kami mendapati kendala {frasa}, mohon sekali pihak BPM memberikan pendampingan dan solusi nyata.",
            "Sudah coba menyampaikan masukan dengan baik tapi belum ada respon, sementara di kelas {frasa}, tolong diprioritaskan penanganannya agar hak belajar kami terlindungi."
        ],
        "sarkasme": [
            "Luar biasa mutu pengajaran kampus kita, pas giliran mahasiswa butuh materi berkualitas malah {frasa}.",
            "Mantap pelayanan perkuliahan semester ini, bonus {frasa} serasa lagi diajak uji kesabaran tiap jam kuliah.",
            "Terima kasih atas suguhan {frasa} di mata kuliah {matkul}, bikin mahasiswa makin terbiasa belajar mandiri tanpa bimbingan.",
            "Katanya universitas unggul dan berstandar mutu tinggi tapi di kelas malah {frasa}, tolong BPM kinerjanya dibuktikan.",
            "Hebat banget perkuliahannya, giliran mahasiswa telat dikasih sanksi tapi giliran dosen malah {frasa}."
        ],
        "campur_kode": [
            "Excuse me BPM team, during lecture in {matkul} we found {frasa}, really confused how to get proper learning.",
            "Please evaluate {frasa} ASAP, it makes all students super frustrated during this academic term.",
            "Honestly regarding course {matkul} there is a serious issue {frasa}, need immediate quality audit from BPM UMB.",
            "We encountered {frasa} for semester {semester}, please kindly review and provide transparent feedback.",
            "Why is {frasa} still tolerated? This issue really degrades our academic learning experience."
        ]
    }

    used_lukman_phrases = set()
    phrase_index = 0
    total_phrases = len(lukman_bpm_phrases)

    max_attempts = target_count * 30
    attempts = 0

    while len(records) < target_count and attempts < max_attempts:
        attempts += 1

        # Utamakan frasa yang belum terserap agar 100% terserap tuntas
        unabsorbed = [e for e in lukman_bpm_phrases if e["bentuk_tidak_baku"].strip() not in used_lukman_phrases]
        if unabsorbed:
            entry = unabsorbed[0]
        else:
            entry = lukman_bpm_phrases[phrase_index % total_phrases]
            phrase_index += 1

        bentuk_tidak_baku = entry["bentuk_tidak_baku"].strip()
        bentuk_baku = entry["bentuk_baku"].strip()

        # Ambil konfigurasi klaster
        cfg = CLUSTER_CONFIG.get(bentuk_baku, {
            "issue_type": "kendala_mutu_dosen_umum",
            "priority": "Sedang",
            "emotion": "kecewa",
            "core_base": f"Permasalahan mutu pembelajaran {bentuk_baku} di mata kuliah {{matkul}}"
        })

        # Pilih gaya bahasa secara seimbang
        style = random.choice(list(STYLE_TEMPLATES.keys()))
        tmpl = random.choice(STYLE_TEMPLATES[style])

        matkul, matkul_s = random.choice(MATKUL_LIST)
        semester = random.choice(SEMESTER_LIST)
        dosen_role, dosen_role_s = random.choice(DOSEN_ROLES)

        # Bangun kalimat keluhan dasar yang memuat persis bentuk_tidak_baku Lukman
        base_body = tmpl.format(
            frasa=bentuk_tidak_baku,
            matkul=matkul,
            matkul_s=matkul_s,
            semester=semester,
            dosen=dosen_role,
            dosen_s=dosen_role_s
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
            "biro": "BPM",
            "kategori": "Penjaminan Mutu & Kinerja Dosen",
            "kampus": "Universitas Mercu Buana",
            "mata_kuliah": matkul if "matkul" in cfg["core_base"] else None,
            "semester": semester,
            "jenis_isu": cfg["issue_type"],
            "referensi_lukman_id": entry.get("id", "")
        }

        row = {
            "id": f"BPM-{len(records) + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BPM",
            "topic_category": "DSN",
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

    unique_phrases_count = len(set(e["bentuk_tidak_baku"].strip() for e in lukman_bpm_phrases))
    print(f"\n[SUKSES] Dataset masif BPM berhasil dibuat dengan integrasi kamus Lukman!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")
    print(f"Total frasa otentik Lukman yang terserap: {len(used_lukman_phrases)} / {unique_phrases_count} unik ({len(used_lukman_phrases)/unique_phrases_count*100:.1f}%)")


if __name__ == "__main__":
    generate_bpm_massive_dataset(4050)
