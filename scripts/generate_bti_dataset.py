import csv
import json
import random
from pathlib import Path

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO OPERASIONAL TEKNOLOGI INFORMASI (BTI - ADM)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bti_teknologi.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS TEKNOLOGI INFORMASI, SISTEM & LAB KOMPUTER UMB
# ==============================================================================

LOKASI_LIST = [
    # Lab Komputer & Jaringan
    ("Lab Komputer B-201", "lab b201"),
    ("Lab Jaringan Komputer B-204", "lab jarkom b204"),
    ("Lab Multimedia C-103", "lab c103"),
    ("Lab Hardware C-202", "lab hardware"),
    ("Lab Pemrograman D-301", "lab d301"),
    # Ruang Kelas
    ("Ruang Kuliah D-102", "d102"),
    ("Ruang Kuliah D-201", "d201"),
    ("Ruang Kuliah D-302", "d302"),
    ("Ruang Kuliah B-202", "b202"),
    ("Ruang Kuliah C-202", "c202"),
    ("Ruang Kuliah E-301", "e301"),
    ("Ruang Seminar Tower Lt. 7", "tower lt7"),
    # Area Publik Kampus
    ("Perpustakaan Tower Lt. 3", "perpus lt3"),
    ("Gedung Menara Meruya Lt. 5", "menara lt5"),
    ("Lobi Utama Gedung D", "lobi gd d"),
    ("Kantin Meruya Belakang", "kantin"),
    ("Area Gazebo Kampus", "gazebo"),
    ("Kampus Warung Buncit Jakarta Selatan", "kampus buncit"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng")
]

MATKUL_LIST = [
    ("Praktikum Jaringan Komputer", "jarkom"),
    ("Praktikum Pemrograman Web", "pemweb"),
    ("Praktikum Basis Data Lanjut", "basdat"),
    ("Praktikum Struktur Data", "strukdat"),
    ("Praktikum Kecerdasan Buatan", "AI"),
    ("Praktikum Keamanan Siber", "cyber security"),
    ("Praktikum Sistem Operasi", "sisop"),
    ("Praktikum Cloud Computing", "cloud"),
    ("Praktikum Rekayasa Perangkat Lunak", "RPL"),
    ("Praktikum Pengolahan Citra Digital", "citra digital")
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
    "", "Lapor min, ", "Halo BTI UMB, ", "Mau tanya sekaligus lapor kendala IT, ",
    "Permisi tim IT helpdesk, ", "Selamat siang bagian teknologi informasi, ", "Pagi admin, ", "Sore min BTI, ",
    "Malam admin server, ", "Tolong dong min, ", "Min mau ngadu soal portal kampus, ",
    "Mohon bantuannya min, ", "Punten admin IT, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera diperbaiki ya pihak BTI.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas perhatiannya.", " Ditunggu perbaikannya ya tim IT.",
    " Tolong banget ini urgen mau submit kuis.", " Semoga servernya segera normal.",
    " Thanks min.", " Trims admin BTI.", " Mohon konfirmasinya ya min.",
    " Bikin panik banget asli mau ujian.", " Tolong gercep ya min mau akses SIA."
]


# ==============================================================================
# 2. RESOLVER KONFIGURASI KLASTER UNTUK 75 KLASTER BENTUK BAKU LUKMAN
# ==============================================================================

def resolve_bti_cluster_config(baku):
    """Memetakan 75 klaster baku BTI ke issue_type, priority, emotion, dan core_base."""
    if "proyektor" in baku or "penghubung" in baku:
        if "tidak menyala" in baku:
            return {"issue_type": "proyektor_mati", "priority": "Tinggi", "emotion": "panik_kesal", "core": "Perangkat proyektor LCD di {lokasi} mati tidak menyala saat perkuliahan"}
        elif "gambar" in baku:
            return {"issue_type": "proyektor_gambar_rusak", "priority": "Sedang", "emotion": "terganggu", "core": "Tampilan layar proyektor LCD di {lokasi} buram bergaris dan kedap-kedip"}
        else:
            return {"issue_type": "kabel_proyektor_hilang", "priority": "Sedang", "emotion": "terganggu", "core": "Kabel adapter penghubung HDMI/VGA proyektor di {lokasi} tidak tersedia"}
    elif "PC kelas" in baku:
        return {"issue_type": "pc_lab_rusak", "priority": "Tinggi", "emotion": "kesal_frustrasi", "core": "Komputer PC di {lokasi} mengalami gangguan sistem dan tidak dapat digunakan"}
    elif "sandi" in baku or "password" in baku:
        if "tidak berhasil" in baku or "gagal" in baku:
            return {"issue_type": "reset_password_gagal", "priority": "Tinggi", "emotion": "panik_cemas", "core": "Proses reset kata sandi akun SSO mahasiswa gagal dan link verifikasi tidak terkirim"}
        elif "permohonan" in baku:
            return {"issue_type": "permohonan_reset_password", "priority": "Sedang", "emotion": "berharap", "core": "Permohonan bantuan reset kata sandi akun portal akademik ke helpdesk BTI"}
        else:
            return {"issue_type": "lupa_password", "priority": "Sedang", "emotion": "cemas", "core": "Mahasiswa lupa kata sandi akun portal kampus dan membutuhkan panduan pemulihan"}
    elif "tiket" in baku:
        if "ditutup" in baku:
            return {"issue_type": "tiket_ditutup_sepihak", "priority": "Tinggi", "emotion": "marah_kecewa", "core": "Tiket laporan pengaduan IT ditutup sepihak oleh sistem helpdesk sebelum masalah terselesaikan"}
        else:
            return {"issue_type": "tiket_support_lambat", "priority": "Sedang", "emotion": "kecewa_kesal", "core": "Tiket keluhan kendala teknis sistem di portal helpdesk BTI belum ditanggapi admin"}
    elif "hotline" in baku:
        return {"issue_type": "hotline_helpdesk_tidak_aktif", "priority": "Sedang", "emotion": "kesal", "core": "Nomor layanan hotline customer care BTI tidak dapat dihubungi dan tidak diangkat"}
    elif "akun email kampus" in baku:
        return {"issue_type": "email_student_error", "priority": "Sedang", "emotion": "kecewa_cemas", "core": "Akun email resmi mahasiswa domain @student.mercubuana.ac.id mengalami gangguan sinkronisasi"}

    # Resolusi berbasis nama sistem resmi
    system = "Sistem IT Kampus"
    system_code = "it"
    if "SIA" in baku:
        system = "Portal SIA UMB"
        system_code = "sia"
    elif "FastLearning" in baku:
        system = "Portal FastLearning E-Learning UMB"
        system_code = "fastlearning"
    elif "SSO" in baku:
        system = "Single Sign-On (SSO) UMB"
        system_code = "sso"
    elif "POST" in baku:
        system = "Sistem POST UMB"
        system_code = "post"
    elif "email" in baku:
        system = "Email Student @student.mercubuana.ac.id"
        system_code = "email"
    elif "website" in baku:
        system = "Website Resmi UMB"
        system_code = "web"
    elif "Wi-Fi" in baku:
        system = "Jaringan Wi-Fi Kampus @UMB-Hotspot"
        system_code = "wifi"
    elif "aplikasi" in baku:
        system = "Aplikasi Mobile Kampus UMB"
        system_code = "app"

    if "down" in baku or "tidak dapat diakses" in baku:
        return {"issue_type": f"{system_code}_down", "priority": "Tinggi", "emotion": "panik_marah", "core": f"Server {system} tidak dapat diakses (down/tumbang) saat digunakan"}
    elif "login" in baku or "masuk" in baku:
        return {"issue_type": f"{system_code}_gagal_login", "priority": "Tinggi", "emotion": "panik_cemas", "core": f"Mahasiswa gagal melakukan login masuk ke akun {system}"}
    elif "tidak dapat dibuka" in baku:
        return {"issue_type": f"{system_code}_tidak_bisa_dibuka", "priority": "Tinggi", "emotion": "panik_kesal", "core": f"Layanan {system} mengalami kegagalan akses dan tidak dapat dibuka"}
    elif "kesalahan" in baku or "error" in baku:
        return {"issue_type": f"{system_code}_error", "priority": "Tinggi", "emotion": "frustrasi", "core": f"Terjadi kesalahan sistem (error code/bug) saat mengakses {system}"}
    elif "lambat" in baku:
        return {"issue_type": f"{system_code}_lambat", "priority": "Sedang", "emotion": "kesal", "core": f"Koneksi dan waktu muat (loading) pada {system} sangat lambat"}
    elif "macet" in baku or "merespons" in baku:
        return {"issue_type": f"{system_code}_macet", "priority": "Sedang", "emotion": "kesal_frustrasi", "core": f"Aplikasi {system} mengalami freeze macet dan tidak merespons input mahasiswa"}
    elif "pemeliharaan" in baku or "maintenance" in baku:
        return {"issue_type": f"{system_code}_maintenance", "priority": "Sedang", "emotion": "kecewa", "core": f"Layanan {system} sedang dalam pemeliharaan (maintenance) tanpa estimasi selesai"}

    return {"issue_type": "kendala_it_umum", "priority": "Sedang", "emotion": "kecewa", "core": f"Gangguan operasional teknologi informasi {baku} di kampus UMB"}


def load_lukman_bti_dictionary():
    """Membaca 931 entri frasa_bti otentik karya Lukman dari data/dictionaries/."""
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan: {DICT_FILE}")

    with open(DICT_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        bti_entries = [row for row in reader if row.get("kategori") == "frasa_bti"]

    print(f"[INFO] Berhasil memuat {len(bti_entries)} frasa otentik BTI karya Lukman dari {DICT_FILE.name}")
    return bti_entries


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN INTEGRASI KAMUS LUKMAN & 6 GAYA BAHASA
# ==============================================================================

def generate_bti_massive_dataset(target_count=4050):
    lukman_bti_phrases = load_lukman_bti_dictionary()
    random.seed(42)

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    records = []
    seen_texts = set()

    # Template per gaya bahasa yang menyematkan {frasa} otentik Lukman
    STYLE_TEMPLATES = {
        "slang_jakarta": [
            "literally {frasa} pas lagi urgent bgt, which is bikin panik sekelas ga bisa lanjut aktivitas",
            "jujurly di {lokasi} tuh {frasa}, vibesnya jadi ga kondusif tolong BTI gercep dong",
            "asli {frasa} di sistem kampus bikin bad mood bgt padahal udah mau deadline submit tugas",
            "which is kok bisa {frasa}, tolong tim IT helpdesk ditindaklanjuti please urgent",
            "plis pihak BTI gercep benerin, ada kendala {frasa} bikin heboh satu angkatan",
            "stress bgt {frasa} dari tadi pagi, masa kudu nunggu lama please help BTI",
            "gue udah mantau laptop dari tadi tapi {frasa}, tolong admin server tanggap dong"
        ],
        "typo_singkatan": [
            "min tlg bgt {frasa} d {lokasi_s} dr kmrn tkt ga bs kumpul tgs tlg bti bnerin",
            "lapor bti {frasa} d portal dr kmrn tkt knp2 tlg bgt responnya ya min",
            "udh lama {frasa} kok blm d benerin jg y min capek bgt nunggu server normal",
            "min cek sistem dong kyaknya {frasa} nih loading muter trs ga bres2",
            "tlg min {frasa} bkn ribet bgt ganggu aktivitas krs sm kuliah",
            "sy mhs ngeluh {frasa} d {lokasi_s} tlg d bntu solusinya gercep ya tim it",
            "min gmn ini {frasa} tkt ktinggalan kuis tlg d respon dan d fix servernya"
        ],
        "formal_santun": [
            "Selamat siang Biro Operasional Teknologi Informasi (BTI) UMB, kami ingin menginformasikan bahwa terjadi kendala {frasa}. Mohon tindak lanjutnya.",
            "Yth. Tim Helpdesk BTI UMB, sehubungan dengan adanya permasalahan {frasa} di area {lokasi}, kami memohon perbaikan teknis secepatnya.",
            "Dengan hormat, kami mahasiswa melaporkan perihal {frasa} pada sistem kampus demi kelancaran kegiatan akademik. Terima kasih.",
            "Kepada pengelola infrastruktur IT dan jaringan kampus, kami memohon perhatian atas {frasa} agar segera dilakukan pemeliharaan berkala.",
            "Permisi bapak/ibu tim BTI, kami mendapati kendala {frasa}. Mohon konfirmasi mengenai estimasi waktu normalisasi sistem.",
            "Yth. Kepala Biro Teknologi Informasi, sehubungan dengan akses perkuliahan digital, kami memohon pengecekan menyeluruh terkait {frasa}."
        ],
        "curhat_panjang": [
            "Dari tadi pagi saya dan teman-teman sekelas sudah mencoba bolak-balik menghubungkan perangkat karena ada jadwal kuliah di {lokasi}, tapi ternyata {frasa}. Kami semua jadi bingung dan panik karena ada tugas yang harus segera diselesaikan hari ini.",
            "Waktu mau menyelesaikan praktikum di {lokasi}, proses belajarnya terhambat banget gara-gara {frasa}. Padahal mahasiswa sudah standby tepat waktu tapi sistemnya sama sekali tidak bisa dipakai.",
            "Saya mau menyampaikan keluhan perihal infrastruktur digital kampus, masalahnya {frasa} ini sudah berlangsung cukup lama dan sangat mengganggu kenyamanan mahasiswa.",
            "Tadi pas dosen mau mulai presentasi di {lokasi}, kami mendapati kendala {frasa}, mohon sekali pihak BTI mengirimkan teknisi ke ruangan.",
            "Sudah coba restart perangkat dan ganti jaringan tapi tetap saja {frasa}, tolong diprioritaskan penanganannya agar perkuliahan berjalan lancar."
        ],
        "sarkasme": [
            "Luar biasa teknologi kampus modern kita, pas giliran mahasiswa butuh akses cepat malah {frasa}.",
            "Mantap fasilitas digital BTI semester ini, bonus {frasa} serasa lagi diajak uji kesabaran tiap depan layar.",
            "Terima kasih BTI atas suguhan {frasa}, bikin mahasiswa makin terbiasa belajar tanpa teknologi canggih.",
            "Katanya universitas berbasis IT dan teknologi terdepan tapi giliran mau dipakai malah {frasa}, tolong kinerjanya dibuktikan.",
            "Hebat banget servernya, bayar biaya kuliah lancar tapi giliran sistem digunakan malah {frasa}."
        ],
        "campur_kode": [
            "Excuse me BTI helpdesk, while working at {lokasi} we encountered {frasa}, really confused how to proceed.",
            "Please fix {frasa} ASAP, it makes all students super frustrated during critical academic session.",
            "Honestly there is a severe technical problem {frasa}, need immediate troubleshooting from BTI engineering team.",
            "We found {frasa} around {lokasi}, please kindly dispatch on-duty technician to check the issue.",
            "Why is {frasa} happening again? This issue totally disrupts our computer laboratory activity."
        ]
    }

    used_lukman_phrases = set()
    phrase_index = 0
    total_phrases = len(lukman_bti_phrases)

    max_attempts = target_count * 30
    attempts = 0

    while len(records) < target_count and attempts < max_attempts:
        attempts += 1

        # Utamakan frasa yang belum terserap agar 100% terserap tuntas
        unabsorbed = [e for e in lukman_bti_phrases if e["bentuk_tidak_baku"].strip() not in used_lukman_phrases]
        if unabsorbed:
            entry = unabsorbed[0]
        else:
            entry = lukman_bti_phrases[phrase_index % total_phrases]
            phrase_index += 1

        bentuk_tidak_baku = entry["bentuk_tidak_baku"].strip()
        bentuk_baku = entry["bentuk_baku"].strip()

        cfg = resolve_bti_cluster_config(bentuk_baku)

        # Pilih gaya bahasa secara seimbang
        style = random.choice(list(STYLE_TEMPLATES.keys()))
        tmpl = random.choice(STYLE_TEMPLATES[style])

        lokasi, lokasi_s = random.choice(LOKASI_LIST)
        matkul, matkul_s = random.choice(MATKUL_LIST)

        # Bangun kalimat keluhan dasar yang memuat persis bentuk_tidak_baku Lukman
        base_body = tmpl.format(
            frasa=bentuk_tidak_baku,
            lokasi=lokasi,
            lokasi_s=lokasi_s,
            matkul=matkul,
            matkul_s=matkul_s
        )

        prefix = random.choice(TEXT_PREFIXES) if style != "formal_santun" else ""
        suffix = random.choice(TEXT_SUFFIXES) if style != "formal_santun" else ""
        body_text = f"{prefix}{base_body}{suffix}".strip()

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

        core_subject = cfg["core"].format(lokasi=lokasi, matkul=matkul)

        entities_data = {
            "biro": "BTI",
            "kategori": "Teknologi Informasi & Sistem",
            "kampus": "Universitas Mercu Buana",
            "lokasi_spesifik": lokasi if "lokasi" in cfg["core"] else None,
            "jenis_isu": cfg["issue_type"],
            "referensi_lukman_id": entry.get("id", "")
        }

        row = {
            "id": f"BTI-{len(records) + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BTI",
            "topic_category": "ADM",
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

    unique_phrases_count = len(set(e["bentuk_tidak_baku"].strip() for e in lukman_bti_phrases))
    print(f"\n[SUKSES] Dataset masif BTI berhasil dibuat dengan integrasi kamus Lukman!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")
    print(f"Total frasa otentik Lukman yang terserap: {len(used_lukman_phrases)} / {unique_phrases_count} unik ({len(used_lukman_phrases)/unique_phrases_count*100:.1f}%)")


if __name__ == "__main__":
    generate_bti_massive_dataset(4050)
