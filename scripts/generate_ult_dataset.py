import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF UNIT LAYANAN TERPADU (ULT - ADM)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_ult_layanan.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS LOKASI LOKET, KELAS, DAN JENIS LAYANAN BERKAS FISIK UMB
# ==============================================================================

LOKASI_LIST = [
    ("Loket Fisik ULT Gedung D Lantai Dasar Meruya", "loket ult gd d"),
    ("Loket 1 Pelayanan Legalisir dan Surat Keterangan Gedung D", "loket 1 gd d"),
    ("Loket 2 Verifikasi Pendaftaran Sidang dan Yudisium Gedung D", "loket 2 gd d"),
    ("Loket 3 Layanan Kartu Ujian dan Ujian Susulan Gedung D", "loket 3 gd d"),
    ("Ruang Kelas B-301 Gedung B Kampus Meruya", "ruang b-301"),
    ("Ruang Kelas B-302 Gedung B Kampus Meruya", "ruang b-302"),
    ("Ruang Kelas C-204 Gedung C Fasilkom", "ruang c-204"),
    ("Ruang Teater Gedung Menara Tower Lantai 3", "teater menara lt 3"),
    ("Ruang Sidang Skripsi Gedung D Lantai 2", "ruang sidang gd d"),
    ("Gedung Tower Menara Lantai 8", "menara lt 8")
]

LAYANAN_BERKAS_LIST = [
    ("surat keterangan mahasiswa aktif cetak basah", "surat aktif"),
    ("legalisir cap basah ijazah dan transkrip nilai", "legalisir basah"),
    ("surat pengantar izin magang kerja dan riset", "surat pengantar magang"),
    ("pengambilan kartu peserta ujian fisik", "kartu ujian"),
    ("pendaftaran verifikasi berkas ujian sidang skripsi", "berkas sidang"),
    ("formulir permohonan ujian susulan UTS dan UAS", "ujian susulan"),
    ("permohonan peminjaman ruang kelas perkuliahan", "pinjam kelas")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Akhir"]
TANGGAL_LIST = ["24 Oktober", "28 Oktober", "5 November", "12 November", "20 November", "10 Desember"]

STUDENT_NAMES = [
    "Aditya Pratama", "Rizky Ramadhan", "Syahrul Gunawan", "Aulia Nabila",
    "Bagas Saputra", "Devi Maharani", "Fikri Alamsyah", "Tiara Safitri",
    "Muhammad Ilham", "Dinda Ayu Lestari", "Fajar Prasetyo", "Nabila Putri",
    "Dimas Anggara", "Siti Nurhaliza", "Bagus Setiawan", "Alya Zahra",
    "Aldi Pratama", "Clarissa Amanda", "Rendy Kurniawan", "Farhan Maulana",
    "Annisa Rahmawati", "Kevin Sanjaya", "Vania Stephanie", "Bima Arya", "Syifa Nurul"
]

NIM_LIST = [
    "41521010045", "41522010088", "41820010099", "41619010011",
    "41523010077", "41121010022", "41220010044", "41421010066",
    "41522010133", "41821010055", "55121010034", "41122010023",
    "41220010067", "41421010011", "41523010156", "41822010044",
    "41620010089", "55221010078", "41521010002", "41120010055"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo Unit Layanan Terpadu UMB, ", "Mau tanya sekaligus lapor kendala antrean loket, ",
    "Permisi admin ULT Gedung D, ", "Selamat siang bagian pelayanan loket ULT, ", "Pagi admin operasional kampus, ",
    "Sore min staf loket ULT, ", "Malam bagian administrasi perkuliahan, ", "Tolong dong min staf ULT, ",
    "Min mau ngadu soal pelayanan di Gedung D, ", "Mohon bantuannya min, ", "Punten admin loket ULT kampus Meruya, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera dicek ya pihak ULT Gedung D.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas bantuannya.", " Ditunggu perbaikan pelayanannya ya tim loket.",
    " Tolong banget ini urgen untuk kelancaran administrasi.", " Semoga loket segera kembali tertib.",
    " Thanks min.", " Trims admin ULT UMB.", " Mohon infonya ya min.",
    " Jangan sampai mahasiswa bolak-balik tanpa hasil.", " Tolong dibantu ya min jangan dipersulit antreannya."
]

# ==============================================================================
# 2. PEMETAAN 27 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "antrean ULT panjang": {
        "issue_type": "antrean_loket_ult_padat",
        "priority": "Sedang",
        "emotion": "kesal_lelah",
        "core_base": "Antrean pelayanan loket fisik Unit Layanan Terpadu Gedung D sangat panjang dan nomor antrean cepat habis"
    },
    "jam operasional ULT": {
        "issue_type": "jam_operasional_ult",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi kepastian jam operasional loket layanan berkas fisik Unit Layanan Terpadu Gedung D"
    },
    "ULT tutup lebih awal": {
        "issue_type": "loket_ult_tutup_awal",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Loket pelayanan fisik ULT Gedung D sudah tutup atau menolak antrean lebih awal dari jam operasional resmi"
    },
    "ULT tidak merespons kanal daring": {
        "issue_type": "kanal_daring_ult_tidak_responsif",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Keluhan terhadap lambatnya respons layanan ULT pada kanal formulir pengaduan daring atau email resmi"
    },
    "permohonan surat pengantar": {
        "issue_type": "surat_pengantar_cetak_basah",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan penerbitan dan legalisir cetak basah surat pengantar magang atau aktif kuliah di loket ULT"
    },
    "permohonan peminjaman ruang kelas": {
        "issue_type": "peminjaman_ruang_kelas_bop",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan pengurusan izin penggunaan dan peminjaman ruang kelas atau aula ke bagian operasional"
    },
    "pendaftaran bimbingan atau sidang": {
        "issue_type": "pendaftaran_sidang_fisik",
        "priority": "Sedang",
        "emotion": "cemas_menunggu",
        "core_base": "Kendala verifikasi berkas fisik pendaftaran seminar proposal atau sidang skripsi di counter ULT Gedung D"
    },
    "permohonan ujian susulan": {
        "issue_type": "pengajuan_ujian_susulan",
        "priority": "Sedang",
        "emotion": "cemas_berharap",
        "core_base": "Permohonan pendaftaran dan jadwal pelaksanaan ujian susulan UTS atau UAS karena kendala darurat"
    },
    "ruang kelas bentrok": {
        "issue_type": "ruang_kelas_bentrok",
        "priority": "Sedang",
        "emotion": "bingung_kesal",
        "core_base": "Terjadi bentrok penggunaan ruang perkuliahan antara dua mata kuliah yang dijadwalkan pada ruangan yang sama"
    },
    "ruang kelas tidak tersedia": {
        "issue_type": "ruang_kelas_terkunci",
        "priority": "Sedang",
        "emotion": "kesal_menunggu",
        "core_base": "Ruang perkuliahan terkunci atau belum disiapkan oleh staf operasional saat jam perkuliahan telah dimulai"
    },
    "pindah ruang kelas mendadak": {
        "issue_type": "perubahan_ruang_kelas_mendadak",
        "priority": "Sedang",
        "emotion": "bingung_lelah",
        "core_base": "Pemindahan ruang perkuliahan dilakukan secara mendadak tanpa pemberitahuan resmi di papan pengumuman atau sistem"
    },
    "jadwal kuliah berubah tanpa pemberitahuan": {
        "issue_type": "jadwal_kuliah_berubah",
        "priority": "Sedang",
        "emotion": "kecewa_bingung",
        "core_base": "Perubahan hari atau jam pelaksanaan perkuliahan dilakukan tanpa konfirmasi resmi terlebih dahulu kepada mahasiswa"
    },
    "jadwal tidak sesuai antar sistem": {
        "issue_type": "inkonsistensi_jadwal_sistem",
        "priority": "Tinggi",
        "emotion": "bingung_panik",
        "core_base": "Terjadi perbedaan jadwal kuliah atau ujian antara portal SIA, FastLearning, dan pengumuman operasional ruangan"
    },
    "ruang atau nomor ujian tidak jelas": {
        "issue_type": "ruang_nomor_kursi_ujian",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Nomor kursi, denah ruang ujian, atau lokasi ruang pelaksanaan UTS atau UAS tidak tercantum jelas menjelang ujian"
    },
    "jadwal ujian belum diumumkan": {
        "issue_type": "jadwal_ujian_tertunda",
        "priority": "Sedang",
        "emotion": "cemas_menunggu",
        "core_base": "Jadwal dan tata tertib pelaksanaan ujian akhir semester belum diterbitkan mendekati batas waktu ujian"
    },
    "jadwal ujian bentrok": {
        "issue_type": "jadwal_ujian_bentrok",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Dua mata kuliah yang diambil mahasiswa memiliki jadwal pelaksanaan ujian pada hari dan jam yang bersamaan"
    },
    "terlambat atau tertinggal ujian": {
        "issue_type": "tertinggal_sesi_ujian",
        "priority": "Tinggi",
        "emotion": "panik_berharap",
        "core_base": "Mahasiswa mengalami kendala keterlambatan masuk ruang ujian dan memohon dispensasi penanganan di posko operasional"
    },
    "tidak dapat mengikuti ujian": {
        "issue_type": "kendala_kehadiran_ujian",
        "priority": "Tinggi",
        "emotion": "cemas_berharap",
        "core_base": "Mahasiswa berhalangan hadir saat jadwal ujian karena rawat inap dan mengurus administrasi ujian susulan ke ULT"
    },
    "jadwal sidang belum keluar": {
        "issue_type": "jadwal_sidang_tertunda",
        "priority": "Sedang",
        "emotion": "cemas_menunggu",
        "core_base": "Penetapan jadwal sidang skripsi atau seminar proposal belum diterbitkan oleh bagian operasional sidang"
    },
    "sidang diundur atau ditunda": {
        "issue_type": "penundaan_jadwal_sidang",
        "priority": "Tinggi",
        "emotion": "kecewa_panik",
        "core_base": "Pelaksanaan sidang skripsi mahasiswa dibatalkan atau diundur secara sepihak menjelang batas akhir yudisium"
    },
    "dosen tidak hadir": {
        "issue_type": "absensi_kehadiran_dosen",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Dosen pengampu tidak hadir mengajar di ruang kelas tanpa memberikan informasi kuliah pengganti ke operasional"
    },
    "kelas kosong (dosen tidak hadir)": {
        "issue_type": "kelas_perkuliahan_kosong",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Mahasiswa telah menunggu di ruang kelas namun perkuliahan kosong tanpa adanya dosen pengampu atau materi tugas"
    },
    "dosen terlambat": {
        "issue_type": "keterlambatan_dosen_mengajar",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Keterlambatan kehadiran dosen pengampu lebih dari toleransi 30 menit yang mengurangi alokasi waktu perkuliahan"
    },
    "dosen tidak merespons pesan": {
        "issue_type": "komunikasi_dosen_terhambat",
        "priority": "Sedang",
        "emotion": "bingung_menunggu",
        "core_base": "Dosen pembimbing atau pengampu tidak merespons pesan mahasiswa mengenai kepastian bimbingan dan perkuliahan"
    },
    "dosen hanya membaca pesan tanpa membalas": {
        "issue_type": "komunikasi_dosen_terhambat",
        "priority": "Sedang",
        "emotion": "kecewa_bingung",
        "core_base": "Pesan mahasiswa terkait bimbingan skripsi atau tugas hanya dibaca oleh dosen tanpa diberikan tindak lanjut"
    },
    "dosen sulit dihubungi atau ditemui": {
        "issue_type": "dosen_sulit_ditemui",
        "priority": "Sedang",
        "emotion": "kesal_lelah",
        "core_base": "Mahasiswa kesulitan menemui dosen di ruang dosen atau menghubungi kontak resmi untuk pengesahan berkas akademik"
    },
    "perkuliahan tidak sesuai rencana pembelajaran": {
        "issue_type": "kesesuaian_rencana_pembelajaran",
        "priority": "Sedang",
        "emotion": "kecewa_bingung",
        "core_base": "Pelaksanaan materi kuliah atau jumlah tatap muka di kelas tidak sesuai dengan Rencana Pembelajaran Semester (RPS)"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_ult_complaint_text(raw_phrase, style, lokasi, layanan, smt, tgl):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "formal_santun":
        templates = [
            f"Yth. Petugas Unit Layanan Terpadu (ULT) Gedung D UMB, perkenankan kami menanyakan perihal {raw_phrase} untuk keperluan berkas {layanan}.{suffix}",
            f"Kepada Yth. Bagian Operasional Pembelajaran Kampus Meruya, kami mahasiswa memohon bantuan dan arahan terkait kendala {raw_phrase} di {lokasi}.{suffix}",
            f"Selamat siang staf loket pelayanan ULT UMB, kami bermaksud mengurus dokumen administrasi sehubungan dengan {raw_phrase}.{suffix}",
            f"Dengan hormat, kami mengajukan permohonan tindak lanjut atas {raw_phrase} demi kelancaran administrasi akademik semester ini.{suffix}",
            f"Yth. Koordinator Layanan Mahasiswa Gedung D Lantai Dasar, mohon informasi resmi mengenai {raw_phrase}.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}min tlg antrean loket gd d {raw_phrase} antri bgt dr jam 8 pagi tlg bntu gercep ya staf ult{suffix}",
            f"{prefix}lapor min ult, sy mw ngurus {layanan} tp {raw_phrase} d {lokasi} tlg d bntu min mau k kantor magang{suffix}",
            f"{prefix}halo bop tlg bgt ruangan kls ksong {raw_phrase} mhs sdh nunggu 45 mnt ga ad kbr tlg konfirmasi{suffix}",
            f"{prefix}min {raw_phrase} gmn solusinya y bsk sdh hri h ujian tkt ga dpt nomor kursi tlg respon{suffix}",
            f"{prefix}sy mhs smstr {smt} mw ngadu {raw_phrase} loket tutup pdhl msh jam layanan tlg tertibkan{suffix}"
        ]
        text = random.choice(templates)

    elif style == "slang_jakarta":
        templates = [
            f"{prefix}literally capek bgt ngantre di loket Gedung D, masa {raw_phrase} padahal gue cuma mau ambil {layanan}{suffix}",
            f"{prefix}jujurly birokrasi loket ULT ribet parah, mana {raw_phrase} bikin jadwal berantakan semua{suffix}",
            f"{prefix}gokil sih {raw_phrase} di {lokasi}, udah nunggu berjam-jam tapi ga ada kepastian dari staf operasional{suffix}",
            f"{prefix}asli bad mood seharian gara-gara {raw_phrase}, tolong dong staf ULT pelayanannya diperbaiki{suffix}",
            f"{prefix}parah bgt {raw_phrase} belum ada solusi, which is besok udah deadline pengumpulan berkas fisik{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Dari pagi jam 07.30 saya sudah datang ke loket Unit Layanan Terpadu Gedung D untuk mengurus berkas administrasi, namun ternyata {raw_phrase}. Mahasiswa sudah mengantre panjang sampai keluar pintu lobi tetapi nomor antrean dibatasi dan staf di loket melayani sangat lambat. Kami yang juga harus mengejar jadwal magang dan perkuliahan merasa sangat dirugikan waktu dan tenaganya.{suffix}",
            f"{prefix}Saya ingin menyampaikan keluhan terkait operasional perkuliahan di mana {raw_phrase} di {lokasi}. Seluruh mahasiswa satu kelas sudah berada di ruangan sesuai jadwal yang tertera di portal, namun perkuliahan tidak berjalan sebagaimana mestinya dan tidak ada petugas yang bisa dimintai konfirmasi. Mohon pihak ULT dan operasional kampus lebih tertib dalam mengelola jadwal dan ruangan.{suffix}",
            f"{prefix}Mohon perhatian pimpinan operasional kampus, kami sangat membutuhkan kepastian mengenai {raw_phrase}. Kami sudah bolak-balik menanyakan ke bagian informasi tetapi jawabannya selalu saling lempar antara loket ULT dan fakultas. Tolong berikan alur pelayanan yang jelas agar mahasiswa tidak bingung mengurus persyaratan akademik.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Hebat banget layanan loket kampus kita tercinta, jam 10 pagi nomor antrean udah abis pas giliran {raw_phrase}.{suffix}",
            f"{prefix}Terima kasih banyak atas suguhan birokrasi loket Gedung D, ternyata {raw_phrase} jadi latihan kesabaran mental terbaik mahasiswa sebelum lulus.{suffix}",
            f"{prefix}Keren ya slogan kampus unggul dan modern, tapi pas ngadepin {raw_phrase} di {lokasi} malah disuruh nunggu tanpa batas waktu.{suffix}",
            f"{prefix}Suruh mahasiswa tertib administrasi tepat waktu, giliran loket pelayanan {raw_phrase} malah tutup lebih awal.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Excuse me ULT service desk team, we are encountering trouble regarding {raw_phrase} at {lokasi}. Could you please kindly assist us to verify this matter?{suffix}",
            f"{prefix}Good afternoon frontline staff, I need urgent assistance regarding {raw_phrase} for my document verification. The deadline is approaching today.{suffix}",
            f"{prefix}Hello team operasional ULT UMB, our class reported {raw_phrase}. Any quick updates or solution would be highly appreciated, thank you.{suffix}",
            f"{prefix}Dear Unit Layanan Terpadu, we would like to follow up on {raw_phrase}. Please help us resolve this issue promptly.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}{raw_phrase}{suffix}"

    return text.strip()


# ==============================================================================
# 4. ENGINE GENERASI UTAMA (4.050 BARIS & PENYERAPAN KAMUS 100%)
# ==============================================================================

def generate_ult_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF UNIT LAYANAN TERPADU (ULT - ADM)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Load Kamus Lukman
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan di {DICT_FILE}")

    dict_df = pd.read_csv(DICT_FILE)
    ult_df = dict_df[dict_df["kategori"].isin(["frasa_bop_ult", "frasa_ult"])].copy()
    print(f"-> Membaca kamus Lukman: Ditemukan {len(ult_df)} entri 'frasa_bop_ult' & 'frasa_ult'")

    phrases = ult_df.to_dict(orient="records")
    used_phrases = set()

    styles = ["slang_jakarta", "typo_singkatan", "formal_santun", "curhat_panjang", "sarkasme", "campur_kode"]

    records = []
    seen_texts = set()

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        # Prioritaskan entri kamus yang belum terserap agar 100% terserap tuntas
        unabsorbed = [e for e in phrases if e["bentuk_tidak_baku"].strip() not in used_phrases]
        if unabsorbed:
            phrase_entry = random.choice(unabsorbed)
        else:
            phrase_entry = random.choice(phrases)

        raw_phrase = phrase_entry["bentuk_tidak_baku"].strip()
        baku_label = phrase_entry["bentuk_baku"].strip()
        phrase_id = phrase_entry.get("id", "L-ULT")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "layanan_operasional_ult",
            "priority": "Sedang",
            "emotion": "kesal_lelah",
            "core_base": f"Permasalahan administrasi loket Unit Layanan Terpadu terkait {baku_label}"
        })

        # Slot Context Randomization
        lokasi_full, lokasi_short = random.choice(LOKASI_LIST)
        layanan_full, layanan_short = random.choice(LAYANAN_BERKAS_LIST)
        smt = random.choice(SEMESTER_LIST)
        tgl = random.choice(TANGGAL_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_ult_complaint_text(
            raw_phrase=raw_phrase,
            style=style,
            lokasi=lokasi_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else lokasi_short,
            layanan=layanan_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else layanan_short,
            smt=smt,
            tgl=tgl
        )

        # Evidence Span EXACT verbatim match
        evidence_span = raw_phrase

        # 30% synthetic PII injection
        if random.random() < 0.30:
            name = random.choice(STUDENT_NAMES)
            nim = random.choice(NIM_LIST)
            pii_patterns = [
                (f"Saya {name} NIM {nim}. ", "Saya [NAMA] NIM [NIM]. "),
                (f"Nama saya {name} ({nim}). ", "Nama saya [NAMA] ([NIM]). "),
                (f"Saya mahasiswa UMB {name} ({nim}), ", "Saya mahasiswa UMB [NAMA] ([NIM]), "),
                (f"Laporan dari {name} NIM {nim}: ", "Laporan dari [NAMA] NIM [NIM]: ")
            ]
            raw_prefix, masked_prefix = random.choice(pii_patterns)
            text_raw = raw_prefix + complaint_body
            text_masked = masked_prefix + complaint_body
        else:
            text_raw = complaint_body
            text_masked = complaint_body

        # Deduplication check
        if text_raw in seen_texts:
            continue

        # Strict verbatim validation
        assert evidence_span in text_raw, f"Evidence span mismatch in raw: '{evidence_span}' vs '{text_raw}'"
        assert evidence_span in text_masked, f"Evidence span mismatch in masked: '{evidence_span}' vs '{text_masked}'"

        seen_texts.add(text_raw)
        used_phrases.add(raw_phrase)

        # Construct Contextual Core Subject
        core_subject = config["core_base"]

        # Entities JSON
        entities = {
            "biro": "ULT",
            "kategori": "Administrasi & Layanan Terpadu",
            "kampus": "Universitas Mercu Buana",
            "lokasi": lokasi_full,
            "layanan": layanan_full,
            "jenis_isu": config["issue_type"],
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"ULT-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "ULT",
            "topic_category": "ADM",
            "core_subject": core_subject,
            "entities_json": json.dumps(entities, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": config["priority"],
            "emotion": config["emotion"],
            "linguistic_style": style
        }

        records.append(row)
        count += 1

        if count % 500 == 0 or count == target_count:
            print(f" -> Terproses: {count}/{target_count} baris data...")

    # Write to CSV
    with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print("\n" + "=" * 70)
    print("[SUCCESS] HASIL GENERASI DATASET UNIT LAYANAN TERPADU (ULT)")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_phrases)}/{len(phrases)} entri frasa_bop_ult & frasa_ult terserap ({len(used_phrases)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_ult_massive_dataset(4050)
