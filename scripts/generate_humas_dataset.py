import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO HUMAS & CUSTOMER CARE (HUMAS - LNN)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_humas_informasi.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS KANAL KOMUNIKASI & TOPIK INFORMASI PUBLIK UMB
# ==============================================================================

KANAL_LIST = [
    ("Instagram Resmi Universitas Mercu Buana (@univmercubuana)", "Instagram @univmercubuana"),
    ("Instagram Biro Humas UMB (@birohumas.umb)", "Instagram @birohumas.umb"),
    ("Portal osTicket Customer Care UMB", "osTicket Customer Care"),
    ("Email Resmi Humas (humas@mercubuana.ac.id)", "Email humas@mercubuana.ac.id"),
    ("Hotline WhatsApp Informasi Publik Kampus", "WhatsApp Humas"),
    ("Laman Berita dan Siaran Pers mercubuana.ac.id", "Website mercubuana.ac.id"),
    ("Media Sosial X / Twitter Resmi Kampus UMB", "Twitter/X @univmercubuana")
]

TOPIK_INFORMASI_LIST = [
    ("Kalender Libur Kampus dan Libur Nasional", "jadwal libur"),
    ("Informasi Kuota Undangan dan Gladi Resik Wisuda", "info wisuda"),
    ("Siaran Pers Resmi Kebijakan Rektorat UMB", "siaran pers rektorat"),
    ("Pengumuman Prosedur Penerimaan Mahasiswa Baru", "info PMB"),
    ("Akses Gerbang dan Fasilitas Publik Kampus Meruya", "fasilitas gerbang"),
    ("Penyaluran Saran dan Aspirasi Mahasiswa Kampus", "aspirasi mahasiswa"),
    ("Klarifikasi Berita dan Informasi Resmi Kampus", "klarifikasi berita")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Alumni"]
TANGGAL_LIST = ["25 Oktober", "1 November", "10 November", "15 November", "1 Desember", "20 Desember"]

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
    "", "Lapor min Humas, ", "Halo Biro Humas & Customer Care UMB, ", "Mau tanya sekaligus lapor soal informasi kampus, ",
    "Permisi admin customer care, ", "Selamat siang bagian informasi dan humas, ", "Pagi admin medsos UMB, ",
    "Sore min Humas kampus, ", "Malam admin portal informasi UMB, ", "Tolong dong min humas, ",
    "Min mau tanya seputar informasi resmi universitas, ", "Mohon bantuannya min customer care, ",
    "Punten admin humas Universitas Mercu Buana, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera diklarifikasi ya pihak Humas.", " Tlg bgt min responnya penting bgt buat mahasiswa.",
    " Makasih sebelumnya atas informasinya.", " Ditunggu update resminya di media sosial kampus.",
    " Tolong banget jangan sampai mahasiswa bingung.", " Semoga informasi kampus makin transparan.",
    " Thanks min.", " Trims admin Humas UMB.", " Mohon arahannya ya min.",
    " Tolong ditindaklanjuti jangan sampai viral di luar.", " Tolong dibantu ya min jangan lambat responnya."
]

# ==============================================================================
# 2. PEMETAAN KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    # 7 Klaster frasa_humas
    "ancaman menyebarkan di media sosial": {
        "issue_type": "eskalasi_keluhan_medsos_viral",
        "priority": "Tinggi",
        "emotion": "marah_frustrasi",
        "core_base": "Eskalasi keluhan mahasiswa yang belum ditanggapi dengan ancaman publikasi ke media sosial"
    },
    "sudah melapor berulang tanpa hasil": {
        "issue_type": "aduan_berulang_tanpa_hasil",
        "priority": "Tinggi",
        "emotion": "kesal_lelah",
        "core_base": "Mahasiswa telah menyampaikan laporan berulang kali melalui berbagai kanal namun belum ada penyelesaian"
    },
    "keluhan tidak ditindaklanjuti": {
        "issue_type": "keluhan_belum_ditindaklanjuti",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Aspirasi dan keluhan yang disampaikan mahasiswa ke unit kampus belum mendapatkan tindak lanjut nyata"
    },
    "informasi kampus tidak jelas atau tidak konsisten": {
        "issue_type": "informasi_kampus_inkonsisten",
        "priority": "Sedang",
        "emotion": "bingung_kecewa",
        "core_base": "Informasi resmi terkait agenda kampus atau kebijakan universitas dinilai membingungkan dan tidak konsisten"
    },
    "kanal informasi tidak diperbarui": {
        "issue_type": "kanal_informasi_usang",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Kanal media sosial resmi atau laman pengumuman universitas tidak diperbarui dengan jadwal terkini"
    },
    "ingin menyampaikan keluhan atau saran": {
        "issue_type": "penyampaian_saran_aspirasi",
        "priority": "Rendah",
        "emotion": "berharap_positif",
        "core_base": "Penyampaian saran, masukan perbaikan fasilitas, dan aspirasi konstruktif civitas akademika ke universitas"
    },
    "menanyakan kanal pengaduan": {
        "issue_type": "informasi_kanal_pengaduan",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi prosedur resmi dan saluran pengaduan keluhan mahasiswa ke pihak kampus"
    },
    # Klaster frasa_keluhan
    "tidak dibalas": {
        "issue_type": "kanal_komunikasi_tidak_responsif",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Pesan pertanyaan mahasiswa pada kanal customer care kampus tidak kunjung dibalas oleh petugas"
    },
    "tidak bisa dihubungi": {
        "issue_type": "kanal_hotline_tidak_aktif",
        "priority": "Sedang",
        "emotion": "kesal_kecewa",
        "core_base": "Nomor kontak resmi atau saluran hotline informasi kampus tidak dapat dihubungi saat jam kerja"
    },
    "tidak direspons": {
        "issue_type": "aduan_tidak_direspons",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Pengaduan yang diajukan mahasiswa diabaikan tanpa adanya respons awal dari petugas layanan"
    },
    "tidak ada kepastian": {
        "issue_type": "ketidakpastian_informasi_layanan",
        "priority": "Sedang",
        "emotion": "bingung_cemas",
        "core_base": "Mahasiswa tidak memperoleh kepastian tenggat waktu tindak lanjut atas permohonan yang diajukan"
    },
    "dilempar antarunit": {
        "issue_type": "birokrasi_saling_lempar",
        "priority": "Tinggi",
        "emotion": "kesal_lelah",
        "core_base": "Pengaduan mahasiswa dipingpong dan dilempar antarunit kampus tanpa ada yang bertanggung jawab"
    },
    "hanya dibaca tanpa dibalas": {
        "issue_type": "pesan_hanya_dibaca",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Pesan keluhan pada kontak customer care hanya berstatus terbaca tanpa adanya tanggapan solutif"
    },
    "dipersulit": {
        "issue_type": "pelayanan_dipersulit",
        "priority": "Sedang",
        "emotion": "kesal_marah",
        "core_base": "Mahasiswa merasa proses penyampaian aspirasi dan pengurusan informasi kampus dipersulit"
    },
    "respons lambat": {
        "issue_type": "respons_layanan_lambat",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Waktu tanggap petugas layanan informasi kampus dinilai sangat lambat melebihi standar operasional"
    },
    "tidak ada kabar": {
        "issue_type": "status_laporan_tanpa_kabar",
        "priority": "Sedang",
        "emotion": "bingung_menunggu",
        "core_base": "Tidak ada pembaruan status atau kabar perkembangan tindak lanjut atas pengaduan yang telah dikirim"
    },
    "diabaikan": {
        "issue_type": "laporan_diabaikan",
        "priority": "Sedang",
        "emotion": "kecewa_marah",
        "core_base": "Aspirasi dan masukan mahasiswa terkesan diabaikan oleh unit pengelola layanan kampus"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_humas_complaint_text(raw_phrase, style, kanal, topik, smt, tgl):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "formal_santun":
        templates = [
            f"Kepada Yth. Biro Humas & Customer Care Universitas Mercu Buana, sehubungan dengan {topik}, kami ingin menyampaikan bahwa {raw_phrase}. Mohon klarifikasi resmi.{suffix}",
            f"Selamat siang pihak Humas UMB, perkenankan kami menanyakan tindak lanjut melalui {kanal} terkait kendala {raw_phrase}.{suffix}",
            f"Dengan hormat, kami mahasiswa UMB memohon keterbukaan informasi publik perihal {topik} karena {raw_phrase}.{suffix}",
            f"Yth. Tim Pengelola Layanan Informasi Kampus Meruya, mohon kiranya dapat memberikan kejelasan mengenai {raw_phrase} demi kenyamanan civitas akademika.{suffix}",
            f"Kepada Yth. Bagian Hubungan Masyarakat UMB, kami mengapresiasi saluran komunikasi kampus, namun {raw_phrase} perlu menjadi perhatian bersama.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}min tlg {raw_phrase} d {kanal} ga ad kbr sma skali pdhl tny {topik} tlg bgt respon gercep ya humas{suffix}",
            f"{prefix}lapor min humas, sy mw tny {topik} tp kok {raw_phrase} mhon d bntu min kbrnya gmn{suffix}",
            f"{prefix}halo customer care tlg bgt {raw_phrase} dm ig ga d bls wa centang 1 tlg info resminya min{suffix}",
            f"{prefix}min {raw_phrase} gmn solusinya y udh berminggu2 ga ad kbr ttg {topik} mhon konfirmasi{suffix}",
            f"{prefix}sy mhs smstr {smt} mw ngadu {raw_phrase} tlg d perbaiki pelayanan informasi kmpus makasi min{suffix}"
        ]
        text = random.choice(templates)

    elif style == "slang_jakarta":
        templates = [
            f"{prefix}literally capek bgt ngehubungin customer care kampus, masa {raw_phrase} padahal gue cuma nanya {topik}{suffix}",
            f"{prefix}jujurly birokrasi komunikasi di kampus ribet bgt, mana {raw_phrase} bikin overthinking sekampus{suffix}",
            f"{prefix}gokil sih {raw_phrase} di {kanal}, giliran upload konten reels gercep tapi pas mahasiswa nanya di-skip{suffix}",
            f"{prefix}asli bad mood seharian gara-gara {raw_phrase}, tolong dong admin Humas lebih transparan soal {topik}{suffix}",
            f"{prefix}parah bgt {raw_phrase} sampe sekarang ga ada kejelasan, which is besok udah masuk timeline kegiatan{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Saya dan rekan-rekan mahasiswa sudah mencoba menanyakan informasi mengenai {topik} melalui berbagai saluran resmi, namun kenyataannya {raw_phrase}. Kami merasa pihak kampus kurang tanggap dalam memberikan pengumuman resmi yang transparan kepada mahasiswa, padahal informasi tersebut sangat kami butuhkan untuk merencanakan kegiatan akademik dan keluarga. Kami sangat berharap Biro Humas bisa lebih proaktif dalam memperbarui informasi di {kanal}.{suffix}",
            f"{prefix}Sebagai mahasiswa aktif, saya merasa perlu menyampaikan evaluasi terbuka terhadap layanan customer care di mana {raw_phrase}. Sudah berkali-kali kami menyampaikan kendala di lapangan tetapi penanganannya sangat berbelit dan tidak memberikan solusi konkret. Tolong tingkatkan profesionalitas saluran pengaduan agar aspirasi kami tidak menguap begitu saja.{suffix}",
            f"{prefix}Mohon perhatian pimpinan universitas dan jajaran biro humas, situasi ini menimbulkan banyak spekulasi di kalangan mahasiswa karena {raw_phrase}. Kami membutuhkan pernyataan resmi dari institusi agar tidak ada kesimpangsiuran informasi mengenai {topik}. Tolong jangan abaikan hak mahasiswa untuk mendapatkan informasi yang jelas dan akurat.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Hebat banget akun resmi kampus kita tercinta, konten reels promosi gercep tayang tiap hari tapi pas {raw_phrase} mendadak hilang tanpa jejak.{suffix}",
            f"{prefix}Terima kasih banyak atas suguhan informasi kampus yang luar biasa, ternyata {raw_phrase} di {kanal} adalah strategi melatih kesabaran mahasiswa.{suffix}",
            f"{prefix}Keren ya slogan kampus unggul dan berdaya saing global, tapi giliran {raw_phrase} soal {topik} adminnya pura-pura tidak tahu.{suffix}",
            f"{prefix}Suruh mahasiswa pantau informasi resmi kampus, giliran dipantau ternyata {raw_phrase}. Mantap sekali birokrasi kita.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Excuse me Humas & Customer Care team, we are wondering why {raw_phrase} on {kanal}. Could you please provide official announcement regarding {topik}?{suffix}",
            f"{prefix}Good afternoon public relations team, regarding {topik}, our community encountered that {raw_phrase}. Please give us verified information as soon as possible.{suffix}",
            f"{prefix}Hello admin Humas UMB, we would like to report that {raw_phrase}. Any quick updates or feedback on {kanal} would be highly appreciated, thank you.{suffix}",
            f"{prefix}Dear Customer Care Desk, our students really need clear clarification because {raw_phrase}. Please handle this inquiry promptly.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}{raw_phrase}{suffix}"

    return text.strip()


# ==============================================================================
# 4. ENGINE GENERASI UTAMA (4.050 BARIS & PENYERAPAN KAMUS 100%)
# ==============================================================================

def generate_humas_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF BIRO HUMAS & CUSTOMER CARE (HUMAS - LNN)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Load Kamus Lukman (frasa_humas & frasa_keluhan)
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan di {DICT_FILE}")

    dict_df = pd.read_csv(DICT_FILE)
    humas_df = dict_df[dict_df["kategori"].isin(["frasa_humas", "frasa_keluhan"])].copy()
    print(f"-> Membaca kamus Lukman: Ditemukan {len(humas_df)} entri 'frasa_humas' & 'frasa_keluhan'")

    phrases = humas_df.to_dict(orient="records")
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
        phrase_id = phrase_entry.get("id", "L-HUMAS")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "layanan_informasi_humas",
            "priority": "Sedang",
            "emotion": "kecewa_menunggu",
            "core_base": f"Permasalahan keterbukaan informasi dan layanan customer care terkait {baku_label}"
        })

        # Slot Context Randomization
        kanal_full, kanal_short = random.choice(KANAL_LIST)
        topik_full, topik_short = random.choice(TOPIK_INFORMASI_LIST)
        smt = random.choice(SEMESTER_LIST)
        tgl = random.choice(TANGGAL_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_humas_complaint_text(
            raw_phrase=raw_phrase,
            style=style,
            kanal=kanal_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else kanal_short,
            topik=topik_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else topik_short,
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
            "biro": "HUMAS",
            "kategori": "Humas & Customer Care",
            "kampus": "Universitas Mercu Buana",
            "kanal_komunikasi": kanal_full,
            "topik_informasi": topik_full,
            "jenis_isu": config["issue_type"],
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"HUMAS-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "HUMAS",
            "topic_category": "LNN",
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
    print("[SUCCESS] HASIL GENERASI DATASET BIRO HUMAS & CUSTOMER CARE (HUMAS)")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_phrases)}/{len(phrases)} entri frasa_humas & frasa_keluhan terserap ({len(used_phrases)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_humas_massive_dataset(4050)
