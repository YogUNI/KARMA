import csv
import json
import random
from pathlib import Path

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO SARANA & PRASARANA (BSP - FAS)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bsp_sarpras.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS LOKASI & SISTEM FISIK KAMPUS UNIVERSITAS MERCU BUANA
# ==============================================================================

RUANG_LIST = [
    ("D-102", "d102"), ("D-201", "d201"), ("D-302", "d302"), ("D-405", "d405"),
    ("B-101", "b101"), ("B-202", "b202"), ("B-303", "b303"),
    ("Lab Komputer B-201", "lab b201"), ("Lab Multimedia C-103", "lab c103"),
    ("Lab Jaringan B-204", "lab b204"), ("Lab Hardware C-202", "lab c202"),
    ("Aula Rektorat Lt. 2", "aula rektorat"), ("Ruang Seminar Tower Lt. 7", "r seminar lt7"),
    ("Gedung Kuliah E-301", "e301"), ("Gedung Kuliah E-402", "e402"),
    ("Auditorium Harun Zain", "auditorium"), ("Perpustakaan Tower Lt. 3", "perpus lt3")
]

GEDUNG_LIST = [
    ("Gedung D Meruya", "gd d"),
    ("Menara Tower Meruya", "menara tower"),
    ("Gedung B Meruya", "gd b"),
    ("Gedung C Meruya", "gd c"),
    ("Gedung E Kuliah", "gd e"),
    ("Kampus Warung Buncit Jakarta Selatan", "kampus buncit"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng"),
    ("Gedung Aula Utama", "aula utama")
]

LANTAI_LIST = ["1", "2", "3", "4", "5", "6", "7"]

LOKASI_PARKIR_LIST = [
    ("Parkiran Motor Belakang Gedung D", "parkir blkg gd d"),
    ("Parkiran Basement Menara Tower", "basement tower"),
    ("Area Parkir Mobil Barat", "parkir mbl barat"),
    ("Parkiran Selatan Dekat Kantin", "parkir dkt kantin"),
    ("Gedung Parkir Terpadu", "parkir terpadu")
]

STUDENT_NAMES = [
    "Tiara Safitri", "Muhammad Ilham", "Rizky Ramadhan", "Dinda Ayu Lestari",
    "Fajar Prasetyo", "Nabila Putri", "Dimas Anggara", "Siti Nurhaliza",
    "Bagus Setiawan", "Alya Zahra", "Aldi Pratama", "Clarissa Amanda",
    "Rendy Kurniawan", "Farhan Maulana", "Annisa Rahmawati", "Kevin Sanjaya",
    "Vania Stephanie", "Bima Arya", "Syifa Nurul", "Fikri Ramadhani"
]

NIM_LIST = [
    "41522010045", "41619010012", "41821010088", "41520010099",
    "55121010034", "41122010023", "41220010067", "41421010011",
    "41523010156", "41822010044", "41620010089", "55221010078",
    "41521010002", "41120010055", "41823010112", "41622010071"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo sarpras UMB, ", "Mau tanya sekaligus lapor, ",
    "Permisi min, ", "Selamat siang min, ", "Pagi min, ", "Sore min sarpras, ",
    "Malam admin, ", "Tolong dong min, ", "Min mau ngadu, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera ditindaklanjuti ya.", " Tlg bgt min responnya.",
    " Makasih sebelumnya.", " Ditunggu solusinya min.", " Tolong banget ini urgen.",
    " Semoga segera diperbaiki.", " Thanks min.", " Trims.", " Mohon konfirmasinya ya min.",
    " Bikin ga nyaman bgt asli.", " Tolong gercep ya min."
]

# ==============================================================================
# 2. PEMETAAN 27 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "AC rusak atau tidak dingin": {
        "issue_type": "ac_rusak",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Pendingin ruangan (AC) di {lokasi} rusak tidak dingin dan ruangan pengap"
    },
    "ruangan panas atau pengap": {
        "issue_type": "ruangan_pengap",
        "priority": "Sedang",
        "emotion": "gerah_kecewa",
        "core_base": "Sirkulasi udara dan ventilasi di {lokasi} pengap dan terasa sangat panas"
    },
    "toilet kotor atau bau": {
        "issue_type": "toilet_kotor",
        "priority": "Tinggi",
        "emotion": "jijik_kecewa",
        "core_base": "Kondisi toilet dan sanitasi di {lokasi} kotor berbau serta tidak terawat"
    },
    "toilet tersumbat": {
        "issue_type": "toilet_tersumbat",
        "priority": "Tinggi",
        "emotion": "kesal",
        "core_base": "Saluran pembuangan kloset toilet di {lokasi} mampet dan air meluap"
    },
    "air tidak tersedia": {
        "issue_type": "air_mati",
        "priority": "Tinggi",
        "emotion": "panik_kesal",
        "core_base": "Pasokan air bersih di toilet {lokasi} mati total dan kran tidak mengalir"
    },
    "pintu atau kunci toilet rusak": {
        "issue_type": "kunci_toilet_rusak",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Kunci slot dan engsel pintu kamar mandi di {lokasi} rusak tidak bisa dikunci"
    },
    "perlengkapan toilet habis": {
        "issue_type": "perlengkapan_toilet_habis",
        "priority": "Rendah",
        "emotion": "kecewa",
        "core_base": "Ketersediaan sabun cuci tangan dan tisu toilet di {lokasi} habis kosong"
    },
    "lift rusak": {
        "issue_type": "lift_macet",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "core_base": "Operasional lift di {lokasi} mengalami kerusakan macet dan mati total"
    },
    "antrean lift panjang": {
        "issue_type": "antrean_lift_panjang",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Waktu tunggu dan antrean penumpang lift di {lokasi} mengular sangat lama"
    },
    "colokan listrik rusak": {
        "issue_type": "colokan_rusak",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "core_base": "Stop kontak dan colokan listrik di {lokasi} rusak kendor dan korsleting"
    },
    "colokan listrik tidak tersedia": {
        "issue_type": "colokan_kurang",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Jumlah colokan terminal listrik di {lokasi} sangat minim dan tidak memadai"
    },
    "lampu atau listrik padam": {
        "issue_type": "lampu_padam",
        "priority": "Sedang",
        "emotion": "terganggu",
        "core_base": "Pencahayaan lampu ruangan di {lokasi} padam dan redup kedap-kedip"
    },
    "kursi atau meja rusak": {
        "issue_type": "kursi_meja_rusak",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Fasilitas kursi kuliah dan meja belajar di {lokasi} patah serta baut copot"
    },
    "papan tulis atau perlengkapan kelas bermasalah": {
        "issue_type": "papan_tulis_rusak",
        "priority": "Rendah",
        "emotion": "terganggu",
        "core_base": "Papan tulis whiteboard dan perlengkapan spidol di {lokasi} rusak buram"
    },
    "suara kelas bermasalah": {
        "issue_type": "sound_system_rusak",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "core_base": "Perangkat sound system speaker dan mikrofon di {lokasi} bising berdengung"
    },
    "kebersihan kampus kurang": {
        "issue_type": "kebersihan_kurang",
        "priority": "Sedang",
        "emotion": "tidak_nyaman",
        "core_base": "Tingkat kebersihan dan sanitasi ruangan di {lokasi} berdebu kotor"
    },
    "sampah menumpuk": {
        "issue_type": "sampah_menumpuk",
        "priority": "Sedang",
        "emotion": "jijik",
        "core_base": "Tempat sampah di sekitar {lokasi} penuh meluber dan menimbulkan bau busuk"
    },
    "hama di kampus": {
        "issue_type": "hama_kampus",
        "priority": "Sedang",
        "emotion": "jijik_cemas",
        "core_base": "Munculnya hama serangga dan tikus di area {lokasi} mengganggu kenyamanan"
    },
    "lantai atau jalan licin atau rusak": {
        "issue_type": "lantai_licin_rusak",
        "priority": "Tinggi",
        "emotion": "khawatir",
        "core_base": "Kondisi lantai keramik di {lokasi} licin retak membahayakan pejalan kaki"
    },
    "parkir penuh atau sempit": {
        "issue_type": "parkir_penuh",
        "priority": "Sedang",
        "emotion": "kesal",
        "core_base": "Kapasitas lahan parkir kendaraan di {lokasi} sangat padat dan sempit"
    },
    "keamanan parkir kurang": {
        "issue_type": "keamanan_parkir_kurang",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Pengawasan pos satpam dan kamera CCTV di area parkir {lokasi} tidak memadai"
    },
    "tarif parkir bermasalah": {
        "issue_type": "tarif_parkir_masalah",
        "priority": "Rendah",
        "emotion": "kesal",
        "core_base": "Sistem pembayaran karcis dan tarif parkir di {lokasi} tidak jelas kuitansinya"
    },
    "petugas meminta uang tidak resmi": {
        "issue_type": "pungli_parkir",
        "priority": "Tinggi",
        "emotion": "marah",
        "core_base": "Laporan dugaan pungutan liar tidak resmi oleh oknum juru parkir di {lokasi}"
    },
    "petugas parkir atau keamanan bersikap kurang baik": {
        "issue_type": "sikap_petugas_parkir",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Pelayanan dan sikap komunikasi oknum petugas keamanan parkir di {lokasi} tidak ramah"
    },
    "kantin bermasalah": {
        "issue_type": "kantin_bermasalah",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Kondisi kebersihan tempat makan dan sanitasi tenant kantin di {lokasi} kurang layak"
    },
    "fasilitas ibadah kurang layak": {
        "issue_type": "musholla_kurang_layak",
        "priority": "Sedang",
        "emotion": "kecewa",
        "core_base": "Kenyamanan karpet dan sarana wudhu fasilitas musholla di {lokasi} perlu perbaikan"
    },
    "kehilangan barang di kampus": {
        "issue_type": "kehilangan_barang",
        "priority": "Sedang",
        "emotion": "panik_cemas",
        "core_base": "Laporan kehilangan barang berharga mahasiswa di lingkungan {lokasi}"
    }
}


def load_lukman_bsp_dictionary():
    """Membaca 740 entri frasa_bsp otentik karya Lukman dari data/dictionaries/."""
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan: {DICT_FILE}")

    with open(DICT_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        bsp_entries = [row for row in reader if row.get("kategori") == "frasa_bsp"]

    print(f"[INFO] Berhasil memuat {len(bsp_entries)} frasa otentik BSP karya Lukman dari {DICT_FILE.name}")
    return bsp_entries


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN INTEGRASI KAMUS LUKMAN & 6 GAYA BAHASA
# ==============================================================================

def generate_bsp_massive_dataset(target_count=4050):
    lukman_bsp_phrases = load_lukman_bsp_dictionary()
    random.seed(42)

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    records = []
    seen_texts = set()

    # Siapkan template kalimat per gaya bahasa yang menyematkan {frasa} otentik Lukman
    STYLE_TEMPLATES = {
        "slang_jakarta": [
            "literally {frasa} di {lokasi} which is bikin ga nyaman bgt parah sih",
            "jujurly di {lokasi} tuh {frasa}, vibesnya jadi ga kondusif tolong sarpras gercep dong",
            "asli {frasa} di {lokasi} bikin bad mood bgt padahal lagi padat agenda kampus",
            "which is di {lokasi} parah bgt karena {frasa}, tolong maintenance ditindaklanjuti",
            "plis pihak sarpras gercep benerin, di {lokasi} ada kendala {frasa} bikin heboh satu kelas"
        ],
        "typo_singkatan": [
            "min tlg bgt d {lokasi_s} trnyata {frasa} tlg d benerin ya gercep",
            "lapor min sarpras {frasa} d {lokasi_s} dr kmrn tkt knp2 tlg bgt responnya",
            "udh lama {frasa} di {lokasi_s} kok blm d benerin jg y min capek bgt",
            "min cek {lokasi_s} dong kyaknya {frasa} ga bs dipake nih",
            "tlg min {frasa} d {lokasi_s} bkn ribet bgt ganggu aktivitas"
        ],
        "formal_santun": [
            "Selamat siang Biro Sarana dan Prasarana, kami ingin menginformasikan bahwa terjadi {frasa} di area {lokasi}. Mohon bantuannya.",
            "Yth. Bagian Sarpras UMB, sehubungan dengan adanya kendala {frasa} di {lokasi}, kami memohon perbaikan teknis dari petugas terkait.",
            "Dengan hormat, kami mahasiswa melaporkan perihal {frasa} pada fasilitas {lokasi} demi kenyamanan kegiatan bersama. Terima kasih.",
            "Kepada pengelola fasilitas kampus, kami memohon perhatian atas {frasa} di {lokasi} agar segera dilakukan pemeliharaan berkala.",
            "Permisi bapak/ibu sarpras, kami mendapati kendala {frasa} di lingkungan {lokasi}. Mohon konfirmasi tindak lanjut perbaikannya."
        ],
        "curhat_panjang": [
            "Dari tadi pas masuk ke {lokasi} udah kerasa ga enak banget situasinya, pas dicek ternyata {frasa}. Mahasiswa yang lagi ada kegiatan pada bingung dan terganggu banget sampe ga bisa fokus.",
            "Kemarin waktu kami ada jadwal di {lokasi}, situasinya bener-bener repot karena {frasa}. Banyak yang ngeluh dan akhirnya aktivitas terpaksa ditunda sambil nunggu bantuan teknisi yang ga kunjung dateng.",
            "Saya mau menyampaikan keluhan terkait kondisi di {lokasi}, masalahnya {frasa} udah berlangsung cukup lama dan belum ada tanda-tanda perbaikan dari petugas gedung.",
            "Tadi pas jam istirahat banyak yang kaget pas lewat {lokasi} karena ada kendala {frasa}, tolong banget segera ditangani supaya ga menimbulkan bahaya buat civitas kampus."
        ],
        "sarkasme": [
            "Luar biasa sarpras kampus elite, di {lokasi} ada fasilitas {frasa} yang tiada tandingannya.",
            "Mantap fasilitas UMB di {lokasi}, bonus {frasa} serasa lagi diajak uji kesabaran tiap hari.",
            "Terima kasih sarpras atas suguhan {frasa} di ruang {lokasi}, bikin mahasiswa makin betah berlama-lama.",
            "Kampus megah fasilitas mewah tapi di {lokasi} malah {frasa}, tolong maintenance kerjanya dibuktikan."
        ],
        "campur_kode": [
            "Excuse me min sarpras, di {lokasi} condition is totally bad because {frasa}, really uncomfortable.",
            "Please fix {frasa} at {lokasi} ASAP, it makes all students super frustrated during daily activity.",
            "Honestly di {lokasi} ada problem {frasa}, seriously need immediate maintenance check from UMB team.",
            "We found {frasa} around {lokasi}, please send maintenance staff right away."
        ]
    }

    used_lukman_phrases = set()
    phrase_index = 0
    total_phrases = len(lukman_bsp_phrases)

    max_attempts = target_count * 25
    attempts = 0

    while len(records) < target_count and attempts < max_attempts:
        attempts += 1

        # Putar seluruh 740 frasa Lukman secara berurutan agar 100% terserap
        entry = lukman_bsp_phrases[phrase_index % total_phrases]
        phrase_index += 1

        bentuk_tidak_baku = entry["bentuk_tidak_baku"].strip()
        bentuk_baku = entry["bentuk_baku"].strip()

        # Ambil konfigurasi klaster
        cfg = CLUSTER_CONFIG.get(bentuk_baku, {
            "issue_type": "fasilitas_umum_rusak",
            "priority": "Sedang",
            "emotion": "kecewa",
            "core_base": f"Kerusakan sarana dan prasarana {bentuk_baku} di {{lokasi}}"
        })

        # Pilih gaya bahasa secara seimbang
        style = random.choice(list(STYLE_TEMPLATES.keys()))
        tmpl = random.choice(STYLE_TEMPLATES[style])

        # Pilih lokasi yang relevan berdasarkan jenis isu
        if "parkir" in bentuk_baku or "parkir" in cfg["issue_type"]:
            lokasi, lokasi_s = random.choice(LOKASI_PARKIR_LIST)
        elif "lift" in bentuk_baku or "lift" in cfg["issue_type"] or "lantai" in bentuk_baku:
            gedung, gedung_s = random.choice(GEDUNG_LIST)
            lantai = random.choice(LANTAI_LIST)
            lokasi = f"{gedung} Lantai {lantai}"
            lokasi_s = f"{gedung_s} lt {lantai}"
        else:
            ruang, ruang_s = random.choice(RUANG_LIST)
            lokasi = ruang
            lokasi_s = ruang_s

        # Bangun kalimat keluhan dasar yang memuat persis bentuk_tidak_baku Lukman
        base_body = tmpl.format(
            frasa=bentuk_tidak_baku,
            lokasi=lokasi,
            lokasi_s=lokasi_s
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

        core_subject = cfg["core_base"].format(lokasi=lokasi)

        entities_data = {
            "biro": "BSP",
            "kategori": "Fasilitas & Sarpras",
            "kampus": "Universitas Mercu Buana",
            "lokasi_spesifik": lokasi,
            "jenis_isu": cfg["issue_type"],
            "referensi_lukman_id": entry.get("id", "")
        }

        row = {
            "id": f"BSP-{len(records) + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BSP",
            "topic_category": "FAS",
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

    print(f"\n[SUKSES] Dataset masif BSP berhasil dibuat dengan integrasi kamus Lukman!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")
    print(f"Total frasa otentik Lukman yang terserap: {len(used_lukman_phrases)} / {total_phrases} ({len(used_lukman_phrases)/total_phrases*100:.1f}%)")


if __name__ == "__main__":
    generate_bsp_massive_dataset(4050)
