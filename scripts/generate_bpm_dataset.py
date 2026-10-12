import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bpm_mutudosen.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK PENJAMINAN MUTU & KINERJA DOSEN (BPM)
# Kategori isu:
# 1. Dosen sering telat masuk kelas (>45 menit) / kelas kosong tanpa kabar
# 2. Dosen tidak mengajar sesuai silabus RPS / cuma kasih tugas presentasi
# 3. Rubrik penilaian tidak transparan / nilai anjlok tanpa feedback
# 4. Penolakan ujian susulan mahasiswa sakit meski ada surat dokter resmi
# 5. Dosen tidak komunikatif / ghosting bimbingan skripsi & tugas
# 6. Sesi kuliah pengganti dadakan di hari libur tanpa kesepakatan kelas
# 7. Etika komunikasi dosen merendahkan mahasiswa di kelas

BASE_SCENARIOS = [
    # ISU 1: Dosen Sering Terlambat / Jam Kosong Tanpa Kabar
    {
        "issue_type": "dosen_terlambat_kosong",
        "core_template": "Dosen pengampu mata kuliah {matkul} sering terlambat masuk {durasi_telat} tanpa pemberitahuan",
        "evidence_base": "Dosen pengampu {matkul} sering bgt telat masuk kelas lebih dr {durasi_telat} tanpa kabar",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "variations": [
            # Singkatan ekstrem / Typo
            ("dsn pengampu {matkul_singkat} srg bgt telat {durasi_telat_singkat} tnp kbr materi kls jd kburu2 tlg bpm tegor", "typo_singkatan"),
            ("dosen {matkul_singkat} udh {kali_kosong} mnggu ksong ga msuk tnp kbr tbtb mnta kuliah ganti hr mnggu tlg mutudosen cek", "typo_singkatan"),
            ("min tlg bgt dsn {matkul_singkat} jam kuliah 10.15 br nongol 11.15 trs cmn ngasih absensi doang ga ngajar", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("jujurly dosen {matkul} sering bgt ngaret parah sampe {durasi_telat}, which is waktu belajar kita kepotong banyak bgt", "slang_jakarta"),
            ("literally tiap sesi {matkul} dosennya dateng telat mulu, pas dateng cuma ngomong 15 menit langsung bubar ga jelas", "slang_jakarta"),
            ("kebiasaan bgt dosen {matkul} ghosting kelas pas jam kuliah, mahasiswa udah pada nungguin di ruangan", "slang_jakarta"),
            # Formal santun
            ("Yth. Badan Penjaminan Mutu BPM UMB, kami mahasiswa ingin melaporkan ketidakhadiran dan keterlambatan rutin dosen pengampu {matkul} yang melebihi {durasi_telat} tanpa adanya konfirmasi sebelumnya.", "formal_santun"),
            ("Selamat siang tim audit mutu akademik, mohon evaluasi kehadiran dosen pada mata kuliah {matkul} karena sering membatalkan kelas secara sepihak menjelang jam perkuliahan.", "formal_santun"),
            # Sarkasme / Emosi
            ("Mahasiswa telat 15 menit ga boleh absen, giliran dosen {matkul} telat {durasi_telat} kita disuruh maklum.", "sarkasme")
        ]
    },
    # ISU 2: Tidak Mengajar Sesuai Silabus RPS (Cuma Presentasi / Lepas Tangan)
    {
        "issue_type": "tidak_sesuai_rps",
        "core_template": "Dosen mata kuliah {matkul} tidak menyampaikan materi sesuai silabus RPS dan hanya memberi tugas kelompok",
        "evidence_base": "Dosen matkul {matkul} cuma ngasih tugas presentasi tanpa pernah nerangin materi silabus RPS sama sekali",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "variations": [
            # Singkatan ekstrem
            ("dsn {matkul_singkat} dr awal smstr ga prnh ngajar cmn suruh mhs presen kmpok tiap mnggu tnp feedback rps ga jalan", "typo_singkatan"),
            ("materi {matkul_singkat} ga ssuai rps silabus dosen cmn bca ppt kusam ga d jelasin sm skali tlg bpm evaluasi", "typo_singkatan"),
            ("kuliah {matkul_singkat} cmn d kasih tugas doang d elearning dsn nya ga prnh ksh pnjlasan materi tlg bgt", "typo_singkatan"),
            # Slang Jaksel
            ("literally selama satu semester dosen {matkul} ga pernah ngajar sama sekali, kerjanya cuma nyuruh anak-anak presentasi kelompok terus beliau main hp", "slang_jakarta"),
            ("jujurly rugi bgt bayar sks {matkul} tapi transfer knowledge nya nol besar gegara dosen ga pernah ngejelasin silabus RPS", "slang_jakarta"),
            # Formal santun
            ("Kepada Lembaga Penjaminan Mutu, kami mengajukan evaluasi proses belajar mengajar mata kuliah {matkul} dikarenakan penyampaian materi tidak selaras dengan capaian pembelajaran RPS yang dijanjikan di awal perkuliahan.", "formal_santun"),
            # Sarkasme
            ("Dosen {matkul} enak banget digaji buta, mahasiswa disuruh ngajar mahasiswa lewat presentasi tiap minggu tanpa ada materi tambahan.", "sarkasme")
        ]
    },
    # ISU 3: Penilaian Tidak Transparan & Nilai Anjlok Tanpa Feedback
    {
        "issue_type": "penilaian_tidak_transparan",
        "core_template": "Rubrik penilaian tugas akhir mata kuliah {matkul} tidak transparan dan tidak memberikan umpan balik",
        "evidence_base": "rubrik penilaian tugas akhir semester {matkul} gak transparan, nilai satu kelompok tiba-tiba anjlok",
        "priority": "Tinggi",
        "emotion": "marah_kecewa",
        "variations": [
            # Singkatan ekstrem
            ("nilai tugas uas {matkul_singkat} anjlok smua sekelas ga transparan dsn ga ksh rincian rubrik nilai tlg kordinasi bpm", "typo_singkatan"),
            ("dosen {matkul_singkat} pelit nilai bgt masa 1 kls ga ada yg dpt A pdhl smua tugas kumpul lkp tnp cacat", "typo_singkatan"),
            ("komplain nilai {matkul_singkat} d tolak mentah2 sm dosen tnp bukti koreksi tlg audit mutu dosen bantu mediasi", "typo_singkatan"),
            # Slang Jaksel
            ("parah bgt penilaian dosen {matkul} bener2 subjektif, temen yg jarang masuk dapet nilai bagus sedangkan yg rajin malah anjlok tanpa transparansi", "slang_jakarta"),
            ("literally sekelas syok liat nilai KHS {matkul} anjlok massal, pas diminta transparansi rincian nilai dosen malah marah", "slang_jakarta"),
            # Formal santun
            ("Yth. Tim Penjaminan Mutu Fakultas dan BPM, kami memohon audit objektivitas pemberian nilai akhir mata kuliah {matkul} karena tidak adanya transparansi komponen nilai dan bobot persentase yang jelas.", "formal_santun")
        ]
    },
    # ISU 4: Penolakan Ujian Susulan Padahal Sakit Rawat Inap Resmi
    {
        "issue_type": "penolakan_ujian_susulan",
        "core_template": "Dosen pengampu {matkul} menolak pelaksanaan ujian susulan mahasiswa sakit rawat inap",
        "evidence_base": "dosen {matkul} menolak mahasiswa ujian susulan pdhl udh ada surat izin opname dr rumah sakit",
        "priority": "Tinggi",
        "emotion": "marah_putusasa",
        "variations": [
            # Singkatan ekstrem
            ("dosen {matkul_singkat} ttp nolak ujian susulan uts pdhl udh ksh surat rawat inap rs resmi tlg bpm bantu hak mhs", "typo_singkatan"),
            ("sy sakit tipes smpe opname d rs tp dsn {matkul_singkat} ttp ga bolehin susulan uas nilai lgsg d ksh E tlg bgt", "typo_singkatan"),
            # Slang Jaksel
            ("literally zalim bgt dosen {matkul}, ada surat sakit resmi dari RSUD tapi tetep ga dikasih ikut ujian susulan dan nilainya di-drop", "slang_jakarta"),
            # Formal santun
            ("Dengan hormat Badan Penjaminan Mutu UMB, saya ingin mengadukan penolakan hak ujian susulan mata kuliah {matkul} oleh dosen pengampu, padahal saya telah melampirkan bukti surat keterangan medis rawat inap rumah sakit.", "formal_santun")
        ]
    },
    # ISU 5: Ghosting Bimbingan Skripsi & Tugas Akhir
    {
        "issue_type": "ghosting_bimbingan_dospem",
        "core_template": "Dosen pembimbing skripsi mata kuliah {matkul_ta} tidak merespons bimbingan draft selama {durasi_ghosting}",
        "evidence_base": "dosen pembimbing skripsi saya tidak merespons bimbingan draft selama {durasi_ghosting}",
        "priority": "Tinggi",
        "emotion": "cemas_stres",
        "variations": [
            # Singkatan ekstrem
            ("dospem skripsi sy ga respon chat wa sm email udh {durasi_ghosting_singkat} bab 4 ga d review tkt bgt molor smstr dpan", "typo_singkatan"),
            ("dosen pembimbing ta {matkul_ta_singkat} susah bgt d temuin d kmpus d wa cmn d read doang tlg kaprodi/bpm tgr", "typo_singkatan"),
            # Slang Jaksel
            ("stress bgt dospem gue nge-ghosting dari {durasi_ghosting}, revisi bab 3 ga disentuh sama sekali padahal batas pendaftaran sidang udah mepet", "slang_jakarta"),
            ("literally dospem susah bgt diajak janjian bimbingan, tiap ke kampus selalu ga ada di ruang dosen tanpa kabar", "slang_jakarta"),
            # Formal santun
            ("Yth. Unit Pengawasan Mutu Akademik BPM, mohon pendampingan terkait kendala komunikasi dengan dosen pembimbing tugas akhir yang belum memberikan tanggapan telaah berkas selama {durasi_ghosting}.", "formal_santun")
        ]
    },
    # ISU 6: Kuliah Pengganti Sepihak di Hari Libur / Jam Malam Dadakan
    {
        "issue_type": "kuliah_pengganti_sepihak",
        "core_template": "Dosen mengadakan kuliah pengganti mata kuliah {matkul} secara mendadak di hari Minggu malam tanpa persetujuan kelas",
        "evidence_base": "kuliah pengganti {matkul} diadakan secara sepihak dan mendadak tanpa kesepakatan mahasiswa",
        "priority": "Sedang",
        "emotion": "kesal",
        "variations": [
            # Singkatan ekstrem
            ("dsn {matkul_singkat} ngadain kls ganti tbtb hr mnggu jam 8 mlm tnp kspakatan kls yg ga hadir d anggap alpa tlg bpm", "typo_singkatan"),
            ("kls ganti {matkul_singkat} d adain dadakan 1 jam sblm mulai byk tmn kls yg krja jd ga bs ikut tlg d tertibkan", "typo_singkatan"),
            # Slang Jaksel
            ("seenaknya bgt dosen {matkul} bikin kelas pengganti pas hari Minggu pagi tanpa voting, yg ga join langsung diancam nilai absen nol", "slang_jakarta"),
            # Formal santun
            ("Mohon perhatian Biro Mutu Akademik, pelaksanaan perkuliahan pengganti mata kuliah {matkul} dijadwalkan secara sepihak di luar ketentuan kalender akademik tanpa musyawarah bersama mahasiswa.", "formal_santun")
        ]
    },
    # ISU 7: Etika Komunikasi Dosen Merendahkan Mahasiswa
    {
        "issue_type": "etika_komunikasi_dosen",
        "core_template": "Pelanggaran etika komunikasi dosen pengampu {matkul} yang merendahkan martabat mahasiswa di hadapan kelas",
        "evidence_base": "ucapan dan sikap dosen pengampu {matkul} merendahkan mahasiswa di hadapan kelas",
        "priority": "Tinggi",
        "emotion": "trauma_marah",
        "variations": [
            # Singkatan ekstrem
            ("dsn {matkul_singkat} srg ngomong kasar sm ngerendahin mhs d dpan kls bkin kserang mental ga kondusif bljr tlg tindak bpm", "typo_singkatan"),
            ("sikap dosen {matkul_singkat} arogan bgt mhs nanya materi mlh d maki2 dibilang bodoh d dpan tmn sekls", "typo_singkatan"),
            # Slang Jaksel
            ("toxic bgt dosen {matkul}, kritik tugas mahasiswa tapi bawa-bawa hal personal dan mempermalukan di forum kelas", "slang_jakarta"),
            # Formal santun
            ("Kepada Badan Penjaminan Mutu dan Dewan Etik UMB, kami mengadukan tindakan oknum dosen pengampu {matkul} yang melontarkan kata-kata bernada merendahkan kepada mahasiswa saat sesi perkuliahan berlangsung.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS REALISTIS
MATKUL_LIST = [
    ("Rekayasa Perangkat Lunak", "rpl"),
    ("Aljabar Linier dan Geometri", "aljabar"),
    ("Metodologi Penelitian", "metpen"),
    ("Jaringan Komputer", "jarkom"),
    ("Sistem Operasi", "sisop"),
    ("Kecerdasan Buatan", "ai"),
    ("Pemrograman Berorientasi Objek", "pbo"),
    ("Basis Data Lanjut", "basdat"),
    ("Etika Profesi", "etika profesi"),
    ("Interaksi Manusia dan Komputer", "imk"),
    ("Manajemen Proyek TI", "manpro"),
    ("Keamanan Siber", "cyber security")
]

MATKUL_TA_LIST = [
    ("Tugas Akhir / Skripsi Informatika", "skripsi"),
    ("Proyek Akhir Sistem Informasi", "proyek akhir"),
    ("Skripsi Teknik Elektro", "skripsi elektro")
]

DURASI_TELAT_LIST = [
    ("45 menit", "45mnt"), ("1 jam", "1jam"), ("50 menit", "50mnt"), ("lebih dari 1 jam", ">1jam")
]

KALI_KOSONG_LIST = ["2", "3", "4"]

DURASI_GHOSTING_LIST = [
    ("3 minggu", "3mgg"), ("sebulan", "1bln"), ("hampir 2 bulan", "hmpir 2bln"), ("3 minggu berturut-turut", "3mggu")
]

STUDENT_NAMES = [
    "Haikal Ramadhan", "Aditya Nugroho", "Salsa Bela", "Rendi Saputra", "Nadya Khairunisa",
    "Genta Buana", "Farhan Maulana", "Clara Shinta", "Irfan Hakim", "Maya Safitri"
]

NIM_LIST = [
    "41521010077", "41522010012", "41820010044", "41619010098", "41523010056",
    "41121010089", "41220010071", "41421010033", "41522010199", "41821010022"
]


def generate_bpm_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        matkul, matkul_s = random.choice(MATKUL_LIST)
        matkul_ta, matkul_ta_s = random.choice(MATKUL_TA_LIST)
        durasi_telat, durasi_telat_s = random.choice(DURASI_TELAT_LIST)
        kali_kosong = random.choice(KALI_KOSONG_LIST)
        durasi_ghosting, durasi_ghosting_s = random.choice(DURASI_GHOSTING_LIST)

        raw_text = tmpl_text.format(
            matkul=matkul, matkul_singkat=matkul_s,
            matkul_ta=matkul_ta, matkul_ta_singkat=matkul_ta_s,
            durasi_telat=durasi_telat, durasi_telat_singkat=durasi_telat_s,
            kali_kosong=kali_kosong,
            durasi_ghosting=durasi_ghosting, durasi_ghosting_singkat=durasi_ghosting_s
        )

        core_subject = scenario["core_template"].format(
            matkul=matkul, matkul_ta=matkul_ta,
            durasi_telat=durasi_telat,
            durasi_ghosting=durasi_ghosting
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
            "id": f"BPM-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BPM",
            "topic_category": "DSN",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BPM",
                "kategori": "Penjaminan Mutu & Kinerja Dosen",
                "kampus": "Universitas Mercu Buana",
                "mata_kuliah": matkul,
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
    generate_bpm_massive_dataset(1050)
