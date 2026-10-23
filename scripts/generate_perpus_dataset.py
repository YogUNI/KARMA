import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF PERPUSTAKAAN & LITERASI RISET (PERPUS - ADM)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_perpustakaan_riset.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS LAYANAN PERPUSTAKAAN, LOKASI, DAN FASILITAS RISET UMB
# ==============================================================================

LOKASI_LIST = [
    ("Perpustakaan Gedung Menara Tower Lantai 3 (Layanan Sirkulasi & Bebas Pustaka)", "perpus menara lt 3"),
    ("Perpustakaan Gedung Menara Tower Lantai 4 (Ruang Referensi & Jurnal)", "perpus menara lt 4"),
    ("Ruang Komputer Cek Turnitin Lantai 4 Menara", "lab turnitin perpus"),
    ("Bilik Baca Mandiri dan Area Skripsi Lantai 3", "bilik baca perpus"),
    ("Dropbox Pengembalian Buku Otomatis Lobi Menara", "dropbox buku lobi menara"),
    ("Portal Digital Perpustakaan perpustakaan.mercubuana.ac.id", "portal perpus web"),
    ("Portal Repositori Karya Ilmiah repository.mercubuana.ac.id", "portal repo web")
]

LAYANAN_LIST = [
    ("pengecekan similaritas plagiarisme Turnitin skripsi", "cek turnitin"),
    ("penerbitan Surat Bebas Pustaka untuk yudisium dan wisuda", "surat bebas pustaka"),
    ("peminjaman dan perpanjangan buku teks fisik", "peminjaman buku"),
    ("akses pangkalan data e-journal ScienceDirect dan IEEE", "akses e-journal"),
    ("unggah mandiri naskah tugas akhir ke e-repository UMB", "upload repositori"),
    ("rekonsiliasi denda keterlambatan pengembalian buku", "denda keterlambatan")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Akhir"]
TANGGAL_LIST = ["26 Oktober", "30 Oktober", "5 November", "12 November", "20 November", "15 Desember"]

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
    "", "Lapor min Perpustakaan, ", "Halo Perpustakaan UMB Menara Tower, ", "Mau tanya sekaligus lapor kendala layanan perpus, ",
    "Permisi admin Turnitin perpus, ", "Selamat siang staf sirkulasi perpustakaan, ", "Pagi admin repositori UMB, ",
    "Sore min staf perpus Menara, ", "Malam bagian administrasi perpustakaan, ", "Tolong dong min staf perpus, ",
    "Min mau ngadu urusan bebas pustaka dan skripsi, ", "Mohon bantuannya min perpustakaan, ",
    "Punten admin perpustakaan Universitas Mercu Buana, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera dicek ya pihak perpustakaan Menara.", " Tlg bgt min responnya penting bgt buat daftar sidang.",
    " Makasih sebelumnya atas bantuannya.", " Ditunggu perbaikan pelayanannya ya tim perpus.",
    " Tolong banget ini urgen untuk kelulusan dan yudisium.", " Semoga sistem Turnitin segera normal.",
    " Thanks min.", " Trims admin Perpustakaan UMB.", " Mohon arahannya ya min.",
    " Jangan sampai mahasiswa gagal wisuda gara-gara ini.", " Tolong dibantu ya min jangan dipersulit prosesnya."
]

# ==============================================================================
# 2. PEMETAAN 19 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "antrean atau hasil similarity lama": {
        "issue_type": "antrean_hasil_turnitin_lambat",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Antrean pemeriksaan kesamaan naskah Turnitin sangat panjang dan hasil pengecekan belum diterbitkan"
    },
    "bebas pustaka bermasalah atau lama": {
        "issue_type": "surat_bebas_pustaka_tertunda",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Proses penerbitan Surat Bebas Pustaka untuk yudisium skripsi atau wisuda terhambat oleh verifikasi sistem"
    },
    "buku tidak tersedia": {
        "issue_type": "ketersediaan_buku_teks",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Buku referensi perkuliahan atau literatur tugas akhir tidak tersedia di rak koleksi perpustakaan"
    },
    "denda perpustakaan": {
        "issue_type": "tunggakan_denda_buku",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Konfirmasi nominal denda keterlambatan pengembalian buku pinjaman perpustakaan"
    },
    "denda perpustakaan tidak sesuai": {
        "issue_type": "denda_buku_tidak_sesuai",
        "priority": "Sedang",
        "emotion": "kesal_marah",
        "core_base": "Terjadi perbedaan atau ketidaksesuaian nominal denda peminjaman buku antara sistem dan bukti fisik pengembalian"
    },
    "hasil similarity belum keluar": {
        "issue_type": "hasil_turnitin_belum_terbit",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Hasil pengecekan similarity Turnitin skripsi belum dikirimkan padahal batas akhir pendaftaran sidang semakin dekat"
    },
    "koleksi perpustakaan kurang": {
        "issue_type": "kelengkapan_koleksi_pustaka",
        "priority": "Rendah",
        "emotion": "kecewa_berharap",
        "core_base": "Koleksi buku teks fisik, edisi terbitan jurnal, dan pangkalan data referensi riset dinilai kurang memadai"
    },
    "menanyakan batas similarity": {
        "issue_type": "ketentuan_ambang_similarity",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi batas toleransi persentase kemiripan Turnitin untuk naskah skripsi, tesis, dan jurnal"
    },
    "mengunggah dokumen ke repositori": {
        "issue_type": "unggah_repositori_mandiri",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan panduan dan verifikasi alur unggah mandiri berkas naskah tugas akhir ke sistem e-repository UMB"
    },
    "permohonan bebas pustaka": {
        "issue_type": "pengajuan_bebas_pustaka",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan pengesahan dan penerbitan Surat Bebas Pustaka sebagai syarat berkas kelulusan sarjana"
    },
    "permohonan cek similarity atau plagiarisme": {
        "issue_type": "pengajuan_cek_turnitin",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan pengecekan tingkat kemiripan naskah skripsi menggunakan akun Turnitin resmi perpustakaan"
    },
    "perpanjangan peminjaman": {
        "issue_type": "perpanjangan_masa_pinjam",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan perpanjangan batas waktu peminjaman buku referensi fisik secara daring maupun di loket"
    },
    "perpanjangan peminjaman bermasalah": {
        "issue_type": "kendala_perpanjang_buku",
        "priority": "Sedang",
        "emotion": "kesal_bingung",
        "core_base": "Sistem portal perpustakaan mengalami eror saat mahasiswa mengajukan perpanjangan masa pinjam buku"
    },
    "repositori bermasalah": {
        "issue_type": "sistem_repositori_eror",
        "priority": "Sedang",
        "emotion": "bingung_kesal",
        "core_base": "Laman e-repository karya ilmiah kampus tidak dapat diakses atau gagal saat proses pengunggahan naskah skripsi"
    },
    "similarity melebihi batas": {
        "issue_type": "similarity_melebihi_ambang",
        "priority": "Sedang",
        "emotion": "cemas_bingung",
        "core_base": "Hasil pengecekan Turnitin melebihi ambang batas maksimal yang diizinkan dan memerlukan konsultasi revisi"
    },
    "tanggungan perpustakaan salah catat": {
        "issue_type": "salah_catat_tanggungan_buku",
        "priority": "Tinggi",
        "emotion": "marah_panik",
        "core_base": "Mahasiswa masih tercatat memiliki tunggakan buku pinjaman di portal padahal buku fisik sudah dikembalikan"
    },
    "turnitin bermasalah atau akun belum ada": {
        "issue_type": "akun_turnitin_bermasalah",
        "priority": "Sedang",
        "emotion": "bingung_menunggu",
        "core_base": "Kendala aktivasi akun Turnitin atau kuota submission pengecekan naskah tugas akhir mahasiswa belum dibuka"
    },
    "turnitin tidak dapat diakses": {
        "issue_type": "turnitin_tidak_dapat_diakses",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Portal pengecekan Turnitin atau server repositori perpustakaan tidak dapat diakses saat mendekati batas akhir naskah"
    },
    "ukuran berkas terlalu besar": {
        "issue_type": "ukuran_file_unggah_berlebih",
        "priority": "Sedang",
        "emotion": "bingung_kesal",
        "core_base": "Berkas naskah skripsi atau lampiran tugas akhir ditolak oleh sistem repositori karena melebihi batas kapasitas megabyte"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_perpus_complaint_text(raw_phrase, style, lokasi, layanan, smt, tgl):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "formal_santun":
        templates = [
            f"Kepada Yth. Kepala Perpustakaan Universitas Mercu Buana, sehubungan dengan pengurusan {layanan}, kami memohon bantuan tindak lanjut terkait kendala {raw_phrase}.{suffix}",
            f"Selamat siang staf bagian literasi dan repositori UMB, perkenankan kami menanyakan perihal {raw_phrase} di {lokasi}.{suffix}",
            f"Dengan hormat, kami mahasiswa tingkat akhir mengajukan permohonan solusi atas kendala {raw_phrase} demi kelancaran pendaftaran sidang.{suffix}",
            f"Yth. Tim Layanan Cek Plagiarisme Menara Tower Lantai 4, mohon kiranya dapat dibantu verifikasi naskah kami terkait {raw_phrase}.{suffix}",
            f"Kepada Yth. Petugas Sirkulasi Perpustakaan Kampus Meruya, kami bermaksud mengklarifikasi catatan peminjaman terkait {raw_phrase}.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}min tlg {raw_phrase} d {lokasi} blm d respon jg pdhl bsk sdh h-1 dftar sidang bwt {layanan} tlg bgt ya min{suffix}",
            f"{prefix}lapor min perpus, sy mw ngurus {layanan} tp {raw_phrase} mhon d bntu gercep tkt tlat yudisium{suffix}",
            f"{prefix}halo admin turnitin tlg bgt {raw_phrase} file skripsi sdh krm dr tgl {tgl} ttp blm ad hasil tlg kroscek{suffix}",
            f"{prefix}min {raw_phrase} gmn solusinya y buku sdh sy balikin k dropbox tp d sia msh d tagih tlg hpus denda{suffix}",
            f"{prefix}sy mhs smstr {smt} mw ngadu {raw_phrase} web repo ga bs d buka tlg perbaiki admin perpus{suffix}"
        ]
        text = random.choice(templates)

    elif style == "slang_jakarta":
        templates = [
            f"{prefix}literally panik dan overthinking parah gara-gara {raw_phrase}, which is besok udah deadline pendaftaran sidang skripsi{suffix}",
            f"{prefix}jujurly birokrasi perpus di Menara ribet bgt, mana {raw_phrase} bikin jadwal yudisium gue terancam mundur{suffix}",
            f"{prefix}gokil sih {raw_phrase} di {lokasi}, udah nunggu berhari-hari tapi belum ada hasil resminya dari admin{suffix}",
            f"{prefix}asli bad mood seharian ngurus {layanan}, tolong dong staf perpus jangan lambat pas {raw_phrase}{suffix}",
            f"{prefix}parah bgt {raw_phrase} belum kelar juga, padahal buku udah lama dibalikin ke perpus tapi masih kena denda{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Saya mahasiswa tingkat akhir yang sedang berjuang menyelesaikan administrasi skripsi merasa sangat tertekan karena {raw_phrase}. Naskah sudah saya serahkan ke bagian Turnitin di {lokasi} sejak beberapa hari lalu sesuai instruksi, namun sampai saat ini statusnya belum ada kejelasan. Padahal pendaftaran sidang skripsi fakultas akan ditutup dalam waktu dekat dan surat bebas plagiat adalah syarat mutlak. Kami sangat memohon petugas perpustakaan dapat memprioritaskan penyelesaian berkas ini.{suffix}",
            f"{prefix}Mohon perhatian pimpinan perpustakaan UMB, saya ingin mengadukan ketidaksesuaian sistem pencatatan peminjaman di mana {raw_phrase}. Saya yakin sekali sudah mengembalikan buku tersebut sebelum masa pinjam habis, tetapi di portal akun mahasiswa saya mendadak muncul denda dan status penahanan bebas pustaka. Hal ini sangat merugikan mahasiswa yang ingin segera mengurus berkas kelulusan.{suffix}",
            f"{prefix}Saya ingin menyampaikan kendala teknis terkait pengunggahan berkas karya ilmiah pada {lokasi} di mana {raw_phrase}. Seluruh revisi dari dosen penguji sudah selesai, namun sistem repositori terus-menerus gagal memproses dokumen kami. Tolong berikan solusi alternatif atau panduan agar kami bisa menuntaskan proses unggah mandiri tepat waktu.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Hebat banget layanan perpustakaan kampus tercinta, giliran narik denda cepet banget sistemnya, tapi pas {raw_phrase} mendadak lemot.{suffix}",
            f"{prefix}Terima kasih banyak atas suguhan birokrasi Turnitin perpus, ternyata {raw_phrase} jadi ujian mental penutup sebelum mahasiswa bisa lulus.{suffix}",
            f"{prefix}Keren ya gedung menara megah lantai 3 dan 4, tapi giliran mahasiswa butuh {layanan} malah terhambat gara-gara {raw_phrase}.{suffix}",
            f"{prefix}Suruh mahasiswa bebas plagiasi dan taat tenggat waktu, giliran naskah disubmit ternyata {raw_phrase}. Mantap sekali layanannya.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Excuse me Perpustakaan & E-Resources team, we are facing serious issue regarding {raw_phrase} on our thesis verification. Could you please kindly expedite this process?{suffix}",
            f"{prefix}Good afternoon library staff at Menara Tower, regarding {layanan}, I would like to report that {raw_phrase}. The submission deadline is approaching tomorrow.{suffix}",
            f"{prefix}Hello admin Turnitin UMB, our students reported trouble where {raw_phrase} at {lokasi}. Any urgent support or verification would be highly appreciated, thank you.{suffix}",
            f"{prefix}Dear Library Service Desk, please kindly check our clearance letter because {raw_phrase}. We have fulfilled all required procedures accordingly.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}{raw_phrase}{suffix}"

    return text.strip()


# ==============================================================================
# 4. ENGINE GENERASI UTAMA (4.050 BARIS & PENYERAPAN KAMUS 100%)
# ==============================================================================

def generate_perpus_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF PERPUSTAKAAN & RISET (PERPUS - ADM)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Load Kamus Lukman (frasa_perpus)
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan di {DICT_FILE}")

    dict_df = pd.read_csv(DICT_FILE)
    perpus_df = dict_df[dict_df["kategori"] == "frasa_perpus"].copy()
    print(f"-> Membaca kamus Lukman: Ditemukan {len(perpus_df)} entri 'frasa_perpus'")

    phrases = perpus_df.to_dict(orient="records")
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
        phrase_id = phrase_entry.get("id", "L-PERPUS")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "layanan_perpustakaan_umum",
            "priority": "Sedang",
            "emotion": "kecewa_menunggu",
            "core_base": f"Permasalahan administrasi perpustakaan terkait {baku_label}"
        })

        # Slot Context Randomization
        lokasi_full, lokasi_short = random.choice(LOKASI_LIST)
        layanan_full, layanan_short = random.choice(LAYANAN_LIST)
        smt = random.choice(SEMESTER_LIST)
        tgl = random.choice(TANGGAL_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_perpus_complaint_text(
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
            "biro": "PERPUS",
            "kategori": "Perpustakaan & Literasi Riset",
            "kampus": "Universitas Mercu Buana",
            "layanan": layanan_full,
            "lokasi": lokasi_full,
            "jenis_isu": config["issue_type"],
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"PERPUS-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "PERPUS",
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
    print("[SUCCESS] HASIL GENERASI DATASET PERPUSTAKAAN & RISET (PERPUS)")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_phrases)}/{len(phrases)} entri frasa_perpus terserap ({len(used_phrases)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_perpus_massive_dataset(4050)
