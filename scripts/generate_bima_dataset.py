import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF DIREKTORAT KEMAHASISWAAN (BIMA / DITMAWA - KMH)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bima_kemahasiswaan.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS ORMAWA, KEGIATAN, BEASISWA, DAN FASILITAS KEMAHASISWAAN UMB
# ==============================================================================

ORMAWA_LIST = [
    ("BEM Universitas Mercu Buana", "BEM UMB"),
    ("BEM Fakultas Ilmu Komputer", "BEM Fasilkom"),
    ("BEM Fakultas Teknik", "BEM FT"),
    ("BEM Fakultas Ekonomi dan Bisnis", "BEM FEB"),
    ("BEM Fakultas Ilmu Komunikasi", "BEM Fikom"),
    ("BEM Fakultas Desain dan Seni Kreatif", "BEM FDSK"),
    ("BEM Fakultas Psikologi", "BEM FPsi"),
    ("Himpunan Mahasiswa Teknik Informatika (HMTI)", "HMTI"),
    ("Himpunan Mahasiswa Sistem Informasi (HMSI)", "HMSI"),
    ("Himpunan Mahasiswa Teknik Sipil (HMS)", "HMS"),
    ("Himpunan Mahasiswa Manajemen (HIMAMA)", "HIMAMA"),
    ("Himpunan Mahasiswa Akuntansi (HIMA AK)", "HIMA AK"),
    ("Himpunan Mahasiswa Ilmu Komunikasi (HIMAKOM)", "HIMAKOM"),
    ("Himpunan Mahasiswa Desain Produk (HIMADEP)", "HIMADEP"),
    ("UKM Robotika dan Otomasi", "UKM Robotika"),
    ("UKM Futsal UMB", "UKM Futsal"),
    ("UKM Musik UMB", "UKM Musik"),
    ("KSR PMI Unit UMB", "KSR PMI"),
    ("Resimen Mahasiswa (Menwa) UMB", "Menwa UMB"),
    ("UKM Fotografi (Focus) UMB", "UKM Focus"),
    ("UKM Taekwondo UMB", "UKM Taekwondo"),
    ("UKM Teater Merah Putih", "UKM Teater")
]

KEGIATAN_LIST = [
    "Informatics Championship 2026",
    "Seminar Nasional Teknologi & Kecerdasan Buatan (AI)",
    "Latihan Keterampilan Manajemen Mahasiswa (LKMM-TD)",
    "Pekan Olahraga dan Seni Mahasiswa (PORSENI UMB)",
    "Festival Musik dan Budaya Kampus Meruya",
    "Workshop Cyber Security dan Forensik Digital",
    "Kompetisi Inovasi Bisnis Mahasiswa Kreatif",
    "Bakti Sosial Pengabdian Masyarakat Ormawa UMB",
    "Dies Natalis Fakultas dan Temu Alumni Akbar",
    "Pelatihan Kepemimpinan Organisasi Mahasiswa"
]

LOMBA_DELEGASI_LIST = [
    "Pekan Ilmiah Mahasiswa Nasional (PIMNAS)",
    "Pagelaran Mahasiswa Nasional Bidang TIK (Gemastik)",
    "Kompetisi Debat Mahasiswa Indonesia (KDMI)",
    "National University Debating Championship (NUDC)",
    "Kontes Robot Indonesia (KRI)",
    "Kewirausahaan Mahasiswa Indonesia (KMI Expo)",
    "Lomba Karya Tulis Ilmiah Nasional (LKTIN)"
]

BEASISWA_LIST = [
    "Beasiswa KIP Kuliah Kemendikbudristek",
    "Beasiswa Prestasi Akademik Unggulan UMB",
    "Beasiswa Bakat Seni dan Olahraga Kampus",
    "Beasiswa Ikatan Keluarga Alumni Mercu Buana",
    "Beasiswa Bantuan UKT Mahasiswa Berprestasi"
]

FASILITAS_KAMPUS_LIST = [
    "Loket Biro Kemahasiswaan Gedung D Lt. 1",
    "Aula Tower Menara Lantai 8 Kampus Meruya",
    "Ruang Serbaguna Gedung D",
    "Atrium Utama Kampus Meruya",
    "Lapangan Olahraga dan Basket Kampus Meruya",
    "Klinik Kesehatan Mahasiswa Gedung D",
    "Ruang Sekretariat Bersama Ormawa Gedung C"
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Akhir"]
TANGGAL_LIST = ["25 Oktober", "30 Oktober", "10 November", "15 November", "1 Desember", "15 Desember"]

STUDENT_NAMES = [
    "Rizky Ramadhan", "Syahrul Gunawan", "Aulia Nabila", "Bagas Saputra",
    "Devi Maharani", "Fikri Alamsyah", "Gita Gutawa", "Hendra Wijaya",
    "Indra Lesmana", "Jovanka Putri", "Tiara Safitri", "Muhammad Ilham",
    "Dinda Ayu Lestari", "Fajar Prasetyo", "Nabila Putri", "Dimas Anggara",
    "Siti Nurhaliza", "Bagus Setiawan", "Alya Zahra", "Aldi Pratama",
    "Clarissa Amanda", "Rendy Kurniawan", "Farhan Maulana", "Annisa Rahmawati",
    "Kevin Sanjaya", "Vania Stephanie", "Bima Arya", "Syifa Nurul"
]

NIM_LIST = [
    "41521010055", "41522010088", "41820010099", "41619010011",
    "41523010077", "41121010022", "41220010044", "41421010066",
    "41522010133", "41821010055", "41522010045", "41619010012",
    "41821010088", "41520010099", "55121010034", "41122010023",
    "41220010067", "41421010011", "41523010156", "41822010044"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo Biro Kemahasiswaan UMB, ", "Mau tanya sekaligus lapor kendala kegiatan, ",
    "Permisi admin BIMA, ", "Selamat siang bagian kemahasiswaan, ", "Pagi admin ditmawa, ", "Sore min BIMA, ",
    "Malam bagian pelayanan kemahasiswaan, ", "Tolong dong min, ", "Min mau ngadu urusan ormawa dan kemahasiswaan, ",
    "Mohon bantuannya min, ", "Punten admin kemahasiswaan UMB, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera dicek ya pihak kemahasiswaan.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas bantuannya.", " Ditunggu konfirmasi dan solusinya ya tim BIMA.",
    " Tolong banget ini urgen untuk kelancaran kegiatan.", " Semoga segera ditindaklanjuti.",
    " Thanks min.", " Trims admin BIMA UMB.", " Mohon arahannya ya min.",
    " Jangan sampai agenda mahasiswa jadi berantakan.", " Tolong dibantu ya min jangan dipersulit."
]

# ==============================================================================
# 2. PEMETAAN 19 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "layanan klinik kampus bermasalah": {
        "issue_type": "layanan_klinik_bermasalah",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Keluhan terkait pelayanan, antrean, atau ketersediaan tenaga medis di Klinik Kesehatan Mahasiswa UMB"
    },
    "menanyakan informasi layanan klinik": {
        "issue_type": "info_klinik_kesehatan",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi jadwal operasional, fasilitas, dan dokter jaga Klinik Kesehatan Mahasiswa UMB"
    },
    "perizinan kegiatan ormawa lambat atau bermasalah": {
        "issue_type": "izin_kegiatan_ormawa_lambat",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "core_base": "Proses disposisi dan perizinan proposal kegiatan organisasi mahasiswa terlambat diproses oleh Biro Kemahasiswaan mendekati hari H"
    },
    "pengajuan perizinan atau dokumen kegiatan ormawa": {
        "issue_type": "pengajuan_dokumen_ormawa",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan pengesahan proposal kegiatan, izin sekretariat, atau rekomendasi kegiatan organisasi mahasiswa ke Ditmawa"
    },
    "informasi beasiswa": {
        "issue_type": "informasi_program_beasiswa",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi persyaratan, pembukaan pendaftaran, dan mekanisme beasiswa KIP-Kuliah serta beasiswa internal UMB"
    },
    "beasiswa tidak jelas atau belum cair": {
        "issue_type": "pencairan_beasiswa_tertunda",
        "priority": "Tinggi",
        "emotion": "cemas_panik",
        "core_base": "Keterlambatan pencairan dana beasiswa KIP-Kuliah atau beasiswa prestasi mahasiswa yang belum disalurkan ke rekening mahasiswa"
    },
    "seleksi beasiswa tidak transparan": {
        "issue_type": "transparansi_seleksi_beasiswa",
        "priority": "Sedang",
        "emotion": "kecewa_pesimis",
        "core_base": "Keluhan terkait ketidakjelasan kriteria penilaian dan penundaan pengumuman seleksi beasiswa mahasiswa UMB"
    },
    "dugaan ketidakadilan penerima beasiswa": {
        "issue_type": "dugaan_ketidakadilan_beasiswa",
        "priority": "Sedang",
        "emotion": "marah_kecewa",
        "core_base": "Laporan dugaan ketidaktepatan sasaran dan ketidakadilan dalam penetapan daftar penerima beasiswa kampus"
    },
    "SKP tidak tercatat": {
        "issue_type": "skp_tidak_tercatat",
        "priority": "Sedang",
        "emotion": "bingung_khawatir",
        "core_base": "Poin Satuan Kredit Partisipasi (SKP) kegiatan mahasiswa belum tercatat atau belum terverifikasi di portal kemahasiswaan"
    },
    "verifikasi atau pengajuan SKP": {
        "issue_type": "verifikasi_berkas_skp",
        "priority": "Sedang",
        "emotion": "menunggu_berharap",
        "core_base": "Permohonan percepatan verifikasi sertifikat kegiatan kemahasiswaan untuk pemenuhan poin SKP kelulusan"
    },
    "SKP kurang": {
        "issue_type": "pemenuhan_poin_skp",
        "priority": "Sedang",
        "emotion": "khawatir_bingung",
        "core_base": "Konsultasi pemenuhan kekurangan poin SKP menjelang pendaftaran sidang skripsi dan yudisium mahasiswa"
    },
    "SKP menghambat kelulusan": {
        "issue_type": "skp_menghambat_kelulusan",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Verifikasi poin SKP yang tertunda menyebabkan mahasiswa terancam tidak dapat mendaftar sidang sarjana atau wisuda"
    },
    "jas almamater belum tersedia": {
        "issue_type": "jas_almamater_belum_tersedia",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "core_base": "Keterlambatan distribusi dan ketersediaan paket jas almamater bagi mahasiswa di biro kemahasiswaan"
    },
    "permohonan atau pengambilan jas almamater": {
        "issue_type": "pengambilan_jas_almamater",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi jadwal, alur, dan lokasi pengambilan jas almamater mahasiswa UMB di loket kemahasiswaan"
    },
    "jas almamater bermasalah": {
        "issue_type": "jas_almamater_cacat_ukuran",
        "priority": "Sedang",
        "emotion": "kecewa_berharap",
        "core_base": "Permohonan penukaran jas almamater yang mengalami cacat produksi, robek, atau ketidaksesuaian ukuran"
    },
    "permintaan layanan konseling": {
        "issue_type": "layanan_konseling_mahasiswa",
        "priority": "Sedang",
        "emotion": "berharap_butuh_bantuan",
        "core_base": "Permohonan jadwal dan sesi bimbingan konseling psikologis atau pendampingan masalah kemahasiswaan ke konselor kampus"
    },
    "menanyakan kontak atau lokasi Biro Kemahasiswaan": {
        "issue_type": "informasi_loket_kemahasiswaan",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi alamat, lantai, jam operasional, dan narahubung loket Biro Kemahasiswaan UMB"
    },
    "menanyakan prosedur pelaporan ke Satgas PPK": {
        "issue_type": "alur_rujukan_satgas_ppks",
        "priority": "Sedang",
        "emotion": "bertanya_butuh_bantuan",
        "core_base": "Permohonan informasi mekanisme rujukan dan narahubung resmi pelaporan penanganan kekerasan ke Satgas PPKS melalui Kemahasiswaan"
    },
    "ingin melaporkan kekerasan atau pelecehan": {
        "issue_type": "pelaporan_awal_disposisi_ppks",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Permohonan pelindungan dan pendampingan advokasi kemahasiswaan untuk disposisi formal ke Satgas PPKS UMB"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_complaint_text(raw_phrase, style, ormawa, kegiatan, beasiswa, fasilitas, smt, tgl):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "slang_jakarta":
        templates = [
            f"{prefix}literally {raw_phrase} bikin overthinking parah, which is proker {ormawa} udah mau jalan minggu depan{suffix}",
            f"{prefix}jujurly {raw_phrase} di kemahasiswaan ribet bgt, mana kita udah follow up berkali-kali ga ada hilalnya{suffix}",
            f"{prefix}gokil sih {raw_phrase} masih aja kejadian, padahal kita panitia udah begadang nyiapin semuanya{suffix}",
            f"{prefix}asli {raw_phrase} bikin bad mood seharian, tolong dong BIMA gercep dikit{suffix}",
            f"{prefix}parah bgt {raw_phrase} belum kelar juga, which is ini urgent bgt buat anak-anak {ormawa}{suffix}",
            f"{prefix}capek bgt ngadepin birokrasi, masa {raw_phrase} sampe sekarang ga jelas juntrungannya{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}min tlg {raw_phrase} d bima blm d respon jg pdhl sdh h-2 bwt {kegiatan} tlg bgt ya min{suffix}",
            f"{prefix}lapor min bima, sy mw tny {raw_phrase} kok msh nyangkut y tlg d percepat admin gercep{suffix}",
            f"{prefix}halo kemahasiswaan tlg bgt {raw_phrase} tkt kna sanksi sm dosen / panitia, tlong acc skrg{suffix}",
            f"{prefix}min {raw_phrase} gmn kelanjutannya y udh seminggu lbh ga ad kbr tlg konfirmasi{suffix}",
            f"{prefix}sy mhs smstr {smt} mw ngadu {raw_phrase} tlg d tindaklanjuti sblm tgl {tgl} makasi min{suffix}"
        ]
        text = random.choice(templates)

    elif style == "formal_santun":
        templates = [
            f"Yth. Kepala Biro Kemahasiswaan (BIMA) UMB, sehubungan dengan agenda {kegiatan} dari {ormawa}, kami memohon tindak lanjut terkait {raw_phrase}.{suffix}",
            f"Kepada Yth. Bagian Kemahasiswaan dan Prestasi UMB, perkenankan kami mengajukan permohonan solusi atas kendala {raw_phrase}.{suffix}",
            f"Selamat siang pihak Biro Kemahasiswaan UMB, kami dari perwakilan {ormawa} bermaksud menanyakan proses {raw_phrase} demi kelancaran kegiatan mahasiswa.{suffix}",
            f"Dengan hormat, kami mahasiswa aktif Universitas Mercu Buana memohon kebijaksanaan dan bantuan pihak BIMA perihal {raw_phrase}.{suffix}",
            f"Yth. Tim Pelayanan Kemahasiswaan UMB Kampus Meruya, mohon kiranya dapat dibantu verifikasi dan percepatan terkait {raw_phrase}.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Dari kemarin saya dan teman-teman di {ormawa} sudah bolak-balik ke loket Gedung D Lt. 1 karena {raw_phrase}. Padahal waktu pelaksanaan agenda {kegiatan} sudah semakin dekat dan kami panitia sudah sangat tertekan dengan tuntutan vendor serta peserta. Kami sangat berharap biro kemahasiswaan bisa memberikan kepastian dan solusi nyata.{suffix}",
            f"{prefix}Saya perwakilan mahasiswa ingin menyampaikan keluhan mendalam, kami merasa dipersulit saat mengurus administrasi di mana {raw_phrase}. Kami sudah melengkapi semua berkas persyaratan sejak sebulan lalu dan mengikuti seluruh prosedur resmi kampus UMB, namun respon yang kami terima sangat lambat sehingga mengorbankan waktu kuliah dan persiapan lomba.{suffix}",
            f"{prefix}Mohon perhatian pimpinan kemahasiswaan, situasi ini sudah sangat mendesak terkait {raw_phrase}. Mahasiswa sudah berusaha kooperatif dan sabar menunggu antrean, namun tanpa kejelasan informasi kami tidak tahu harus melapor ke mana lagi demi kelancaran akademik dan organisasi kami.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Luar biasa pelayanan biro kemahasiswaan kampus tercinta, giliran nuntut mahasiswa bawa prestasi gercep banget, tapi pas {raw_phrase} mendadak hilang tanpa kabar.{suffix}",
            f"{prefix}Terima kasih banyak BIMA atas suguhan birokrasinya, ternyata {raw_phrase} jadi tantangan mental tersendiri buat mahasiswa sebelum lulus.{suffix}",
            f"{prefix}Keren banget sistem pelayanan kemahasiswaan kita, slogan kampus unggul tapi {raw_phrase} dibiarin berlarut-larut tanpa kejelasan.{suffix}",
            f"{prefix}Suruh mahasiswa aktif organisasi dan ikut kompetisi, giliran {raw_phrase} malah saling lempar tanggung jawab antar loket.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Excuse me BIMA team, we are facing serious issue regarding {raw_phrase} on our activity portal. Please kindly expedite this matter because the event deadline is approaching.{suffix}",
            f"{prefix}Good afternoon team Kemahasiswaan UMB, regarding our submission about {raw_phrase}, could you please give us clear updates? It is really blocking our organizational timeline.{suffix}",
            f"{prefix}Hello admin BIMA, we encountered trouble with {raw_phrase} for {ormawa}. Any urgent support would be highly appreciated, thank you.{suffix}",
            f"{prefix}Dear Biro Kemahasiswaan, our team really needs quick response for {raw_phrase}. We have followed all standard operating procedures accordingly.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}{raw_phrase}{suffix}"

    return text.strip()


# ==============================================================================
# 4. ENGINE GENERASI UTAMA (4.050 BARIS & PENYERAPAN KAMUS 100%)
# ==============================================================================

def generate_bima_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF BIMA (DIREKTORAT KEMAHASISWAAN - KMH)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Load Kamus Lukman
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan di {DICT_FILE}")

    dict_df = pd.read_csv(DICT_FILE)
    kmh_df = dict_df[dict_df["kategori"] == "frasa_kmh"].copy()
    print(f"-> Membaca kamus Lukman: Ditemukan {len(kmh_df)} entri 'frasa_kmh'")

    phrases = kmh_df.to_dict(orient="records")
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
        phrase_id = phrase_entry.get("id", "L-KMH")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "kemahasiswaan_umum",
            "priority": "Sedang",
            "emotion": "cemas_kesal",
            "core_base": f"Permasalahan administrasi kemahasiswaan terkait {baku_label}"
        })

        # Slot Context Randomization
        ormawa_full, ormawa_short = random.choice(ORMAWA_LIST)
        kegiatan = random.choice(KEGIATAN_LIST)
        lomba = random.choice(LOMBA_DELEGASI_LIST)
        beasiswa = random.choice(BEASISWA_LIST)
        fasilitas = random.choice(FASILITAS_KAMPUS_LIST)
        smt = random.choice(SEMESTER_LIST)
        tgl = random.choice(TANGGAL_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_complaint_text(
            raw_phrase=raw_phrase,
            style=style,
            ormawa=ormawa_short,
            kegiatan=kegiatan,
            beasiswa=beasiswa,
            fasilitas=fasilitas,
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
            "biro": "BIMA",
            "kategori": "Kemahasiswaan & Prestasi",
            "kampus": "Universitas Mercu Buana",
            "ormawa": ormawa_full,
            "kegiatan_atau_beasiswa": beasiswa if "beasiswa" in baku_label.lower() else (kegiatan if "kegiatan" in baku_label.lower() or "ormawa" in baku_label.lower() else lomba),
            "jenis_isu": config["issue_type"],
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"BIMA-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BIMA",
            "topic_category": "KMH",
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
    print("[SUCCESS] HASIL GENERASI DATASET BIMA KEMAHASISWAAN")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_phrases)}/{len(phrases)} entri frasa_kmh terserap ({len(used_phrases)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_bima_massive_dataset(4050)
