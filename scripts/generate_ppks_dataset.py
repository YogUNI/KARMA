import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF SATGAS PPKS (PPKS - KSJ)
# Terintegrasi Penuh dengan Kamus Leksikon Sensitif Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_ppks_satgas.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_leksikon_sensitif.csv"

# ==============================================================================
# 1. ENTITAS LOKASI KAMPUS UMB & KATEGORI TERLAPOR
# ==============================================================================

LOKASI_KAMPUS_LIST = [
    ("lorong lantai 4 Gedung D yang sepi", "lorong lt 4 gd d"),
    ("tangga darurat Gedung Menara Tower", "tangga darurat menara"),
    ("area parkir belakang kampus Meruya saat malam", "parkir blkg meruya mlm"),
    ("ruang sekretariat bersama UKM lantai dasar Gedung C", "sekre ukm lt dasar gd c"),
    ("koridor belakang Gedung C Fasilkom", "koridor blkg gd c"),
    ("ruang belakang kantin utama kampus Meruya", "blkg kantin utama"),
    ("laboratorium komputer Gedung B saat jam malam", "lab kom gd b mlm"),
    ("area gazebo dan taman belakang kampus Meruya", "gazebo taman blkg"),
    ("warung tongkrongan luar gerbang kampus Meruya", "tongkrongan luar gerbang"),
    ("media sosial dan grup pesan daring mahasiswa", "grup chat daring mhs")
]

TERLAPOR_LIST = [
    ("oknum senior organisasi kampus", "senior ormawa"),
    ("oknum asisten laboratorium", "oknum aslab"),
    ("oknum pembina kegiatan mahasiswa", "oknum pembina"),
    ("oknum mahasiswa satu angkatan", "oknum mhs"),
    ("oknum pengurus himpunan", "oknum pengurus"),
    ("oknum tidak dikenal di area kampus", "oknum tak dikenal")
]

TEXT_PREFIXES = [
    "", "Lapor Satgas PPKS, ", "Halo Satgas PPKS UMB, ", "Mau lapor kasus mendesak dan butuh perlindungan, ",
    "Permisi admin PPKS, ", "Selamat siang tim Satgas PPKS, ", "Pagi admin satgas kampus, ", "Sore min Satgas PPKS, ",
    "Malam bagian penanganan kekerasan kampus, ", "Tolong dong min satgas, ", "Min tolong privasi saya dijaga penuh, ",
    "Mohon bantuan perlindungan min, ", "Kepada pihak berwenang Satgas PPKS UMB, "
]

TEXT_SUFFIXES = [
    "", " Mohon kerahasiaan identitas saya dijaga penuh.", " Tlg bgt min responnya darurat bgt.",
    " Makasih sebelumnya atas perlindungan dan bantuannya.", " Ditunggu respon cepat dari tim Satgas PPKS.",
    " Tolong banget ini urgen menyangkut keselamatan mahasiswa.", " Semoga segera ditindaklanjuti secara tegas.",
    " Thanks min.", " Trims admin Satgas PPKS UMB.", " Mohon arahannya ya min, kami butuh safe space.",
    " Kami sangat trauma dan butuh pendampingan.", " Tolong dibantu ya min jangan dipersulit dan jangan diabaikan."
]

# ==============================================================================
# 2. PEMETAAN 39 KLASTER BENTUK BAKU LUKMAN KE ISSUE_TYPE, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "dugaan penyalahgunaan dana": {
        "issue_type": "penyalahgunaan_dana_etik",
        "emotion": "marah_kecewa",
        "core_base": "Laporan dugaan penyalahgunaan dana kegiatan atau anggaran kemahasiswaan oleh oknum"
    },
    "dugaan permintaan uang atau imbalan tidak resmi": {
        "issue_type": "pungutan_liar_etik",
        "emotion": "marah_tertekan",
        "core_base": "Laporan dugaan pungutan liar atau permintaan imbalan dana tidak resmi di lingkungan kampus"
    },
    "dugaan jual beli nilai atau layanan": {
        "issue_type": "jual_beli_nilai_etik",
        "emotion": "marah_tertekan",
        "core_base": "Laporan dugaan gratifikasi atau jual beli nilai perkuliahan yang melibatkan oknum akademisi"
    },
    "dugaan ancaman atau kekerasan fisik": {
        "issue_type": "ancaman_kekerasan_fisik",
        "emotion": "trauma_takut",
        "core_base": "Laporan intimidasi dan ancaman kekerasan fisik terhadap mahasiswa serta permohonan perlindungan darurat"
    },
    "dugaan diskriminasi": {
        "issue_type": "diskriminasi_kampus",
        "emotion": "kecewa_tertekan",
        "core_base": "Laporan perlakuan diskriminatif yang merugikan hak mahasiswa di lingkungan kampus UMB"
    },
    "mengalami gangguan atau tekanan psikologis": {
        "issue_type": "gangguan_psikologis_konseling",
        "emotion": "depresi_tertekan",
        "core_base": "Permohonan pendampingan kesehatan mental dan konseling psikologis darurat bagi mahasiswa"
    },
    "pernyataan keinginan mengakhiri hidup (ideasi)": {
        "issue_type": "intervensi_krisis_mental",
        "emotion": "depresi_putus_asa",
        "core_base": "Laporan sinyal krisis depresi berat dan permohonan intervensi pendampingan psikologis darurat"
    },
    "dugaan nepotisme atau perlakuan tidak adil": {
        "issue_type": "nepotisme_ketidakadilan_etik",
        "emotion": "kecewa_marah",
        "core_base": "Laporan dugaan nepotisme dan perlakuan tidak adil yang mencederai etika akademik kampus"
    },
    "dugaan retaliasi jika menolak atau melapor": {
        "issue_type": "retaliasi_whistleblower",
        "emotion": "terancam_takut",
        "core_base": "Laporan ancaman retaliasi atau balasan terhadap mahasiswa pelapor serta permohonan perlindungan saksi"
    },
    "dugaan pelecehan oleh pihak berkuasa atau senior": {
        "issue_type": "pelecehan_relasi_kuasa",
        "emotion": "trauma_takut",
        "core_base": "Laporan dugaan pelecehan seksual dengan memanfaatkan relasi kuasa senioritas atau jabatan kampus"
    },
    "mengalami perundungan atau pengucilan": {
        "issue_type": "perundungan_pengucilan",
        "emotion": "depresi_tertekan",
        "core_base": "Laporan tindakan perundungan sosial dan pengucilan terstruktur terhadap mahasiswa di lingkungan kampus"
    },
    "dugaan perundungan atau perlakuan merendahkan oleh dosen atau senior": {
        "issue_type": "perundungan_merendahkan_martabat",
        "emotion": "marah_tertekan",
        "core_base": "Laporan tindakan merendahkan martabat dan perundungan verbal oleh oknum di lingkungan akademik"
    },
    "ungkapan keputusasaan atau tekanan psikologis berat": {
        "issue_type": "konseling_tekanan_psikologis",
        "emotion": "depresi_tertekan",
        "core_base": "Permohonan konseling pendampingan menghadapi tekanan psikologis berat dan stres perkuliahan"
    },
    "tekanan akademik berat (potensi kesehatan mental)": {
        "issue_type": "konseling_stres_akademik",
        "emotion": "depresi_tertekan",
        "core_base": "Permohonan pendampingan psikologis atas beban tekanan akademik berlebih yang berdampak pada kesehatan mental"
    },
    "penyebaran atau ancaman konten pribadi tanpa persetujuan": {
        "issue_type": "kbgo_penyebaran_konten_pribadi",
        "emotion": "panik_histeris",
        "core_base": "Laporan kejahatan berbasis gender online (KBGO) berupa ancaman penyebaran konten pribadi tanpa persetujuan"
    },
    "dugaan ancaman akademik (retaliasi)": {
        "issue_type": "ancaman_nilai_akademik",
        "emotion": "terancam_takut",
        "core_base": "Laporan intimidasi penahanan nilai atau ancaman penggagalan skripsi jika menolak permintaan oknum"
    },
    "dugaan dokumen palsu atau dimanipulasi": {
        "issue_type": "pemalsuan_dokumen_etik",
        "emotion": "marah_kecewa",
        "core_base": "Laporan dugaan pemalsuan atau manipulasi dokumen resmi kemahasiswaan dan etika akademik"
    },
    "korban atau saksi melaporkan dugaan pelecehan seksual": {
        "issue_type": "laporan_pelecehan_seksual",
        "emotion": "trauma_takut",
        "core_base": "Laporan resmi tindakan pelecehan seksual di area kampus dan permohonan pendampingan Satgas PPKS"
    },
    "dugaan penguntitan atau teror": {
        "issue_type": "penguntitan_teror_stalking",
        "emotion": "takut_trauma",
        "core_base": "Laporan tindakan penguntitan (stalking) dan teror berkelanjutan yang mengancam keselamatan mahasiswa"
    },
    "dugaan pengambilan karya mahasiswa oleh pihak lain": {
        "issue_type": "plagiarisme_pencurian_karya",
        "emotion": "kecewa_marah",
        "core_base": "Laporan pelanggaran etika berupa klaim sepihak atau pencurian karya ilmiah mahasiswa oleh pihak lain"
    },
    "permintaan layanan konseling": {
        "issue_type": "layanan_konseling_psikologis",
        "emotion": "berharap_butuh_bantuan",
        "core_base": "Permohonan sesi konseling psikologis dan pendampingan trauma ke konselor profesional kampus"
    },
    "menerima pesan atau konten tidak senonoh": {
        "issue_type": "pelecehan_verbal_daring",
        "emotion": "marah_takut",
        "core_base": "Laporan penerimaan pesan tidak senonoh atau konten pelecehan digital melalui aplikasi percakapan"
    },
    "dugaan kecurangan akademik (joki)": {
        "issue_type": "kecurangan_akademik_joki",
        "emotion": "kecewa_marah",
        "core_base": "Laporan pelanggaran integritas akademik berupa praktik perjokian tugas atau ujian"
    },
    "dugaan kekerasan seksual berat": {
        "issue_type": "kekerasan_seksual_pendampingan_hukum",
        "emotion": "trauma_takut",
        "core_base": "Permohonan pendampingan hukum dan psikologis darurat atas tindak kekerasan seksual di lingkungan kampus"
    },
    "istilah terkait bunuh diri atau melukai diri": {
        "issue_type": "intervensi_krisis_depresi",
        "emotion": "depresi_putus_asa",
        "core_base": "Laporan deteksi krisis depresi akut dan permohonan pendampingan pencegahan tindakan melukai diri"
    },
    "perundungan": {
        "issue_type": "perundungan_kampus",
        "emotion": "tertekan_takut",
        "core_base": "Laporan tindakan perundungan berulang yang merugikan kondisi fisik dan mental mahasiswa"
    },
    "melukai diri": {
        "issue_type": "intervensi_krisis_depresi",
        "emotion": "depresi_putus_asa",
        "core_base": "Laporan deteksi krisis depresi akut dan permohonan pendampingan pencegahan tindakan melukai diri"
    },
    "kelelahan mental": {
        "issue_type": "kesehatan_mental_konseling",
        "emotion": "cemas_tertekan",
        "core_base": "Permohonan konsultasi kesehatan mental atas gejala kecemasan dan kelelahan psikologis berat"
    },
    "bunuh diri": {
        "issue_type": "intervensi_krisis_depresi",
        "emotion": "depresi_putus_asa",
        "core_base": "Laporan deteksi krisis depresi akut dan permohonan pendampingan pencegahan tindakan melukai diri"
    },
    "pelecehan verbal di jalan": {
        "issue_type": "catcalling_pelecehan_koridor",
        "emotion": "marah_takut",
        "core_base": "Laporan catcalling dan pelecehan verbal di lorong atau koridor kampus pada jam malam"
    },
    "mengancam": {
        "issue_type": "ancaman_keamanan_kampus",
        "emotion": "takut_terancam",
        "core_base": "Laporan situasi tidak aman dan ancaman rasa takut di lingkungan fasilitas kampus"
    },
    "stres": {
        "issue_type": "kesehatan_mental_konseling",
        "emotion": "cemas_tertekan",
        "core_base": "Permohonan konsultasi kesehatan mental atas gejala kecemasan dan kelelahan psikologis berat"
    },
    "tidak aman": {
        "issue_type": "ancaman_keamanan_kampus",
        "emotion": "takut_terancam",
        "core_base": "Laporan situasi tidak aman dan ancaman rasa takut di lingkungan fasilitas kampus"
    },
    "kekerasan seksual": {
        "issue_type": "laporan_satgas_ppks",
        "emotion": "trauma_takut",
        "core_base": "Laporan dugaan kekerasan seksual dan permohonan tindak lanjut Satgas PPKS UMB"
    },
    "cemas": {
        "issue_type": "kesehatan_mental_konseling",
        "emotion": "cemas_tertekan",
        "core_base": "Permohonan konsultasi kesehatan mental atas gejala kecemasan dan kelelahan psikologis berat"
    },
    "depresi": {
        "issue_type": "kesehatan_mental_konseling",
        "emotion": "cemas_tertekan",
        "core_base": "Permohonan konsultasi kesehatan mental atas gejala kecemasan dan kelelahan psikologis berat"
    },
    "pelecehan seksual": {
        "issue_type": "laporan_satgas_ppks",
        "emotion": "trauma_takut",
        "core_base": "Laporan dugaan kekerasan seksual dan permohonan tindak lanjut Satgas PPKS UMB"
    },
    "seksual": {
        "issue_type": "laporan_satgas_ppks",
        "emotion": "trauma_takut",
        "core_base": "Laporan dugaan kekerasan seksual dan permohonan tindak lanjut Satgas PPKS UMB"
    },
    "kesehatan mental": {
        "issue_type": "kesehatan_mental_konseling",
        "emotion": "cemas_tertekan",
        "core_base": "Permohonan konsultasi kesehatan mental atas gejala kecemasan dan kelelahan psikologis berat"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_ppks_complaint_text(raw_phrase, style, lokasi, pelaku):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "formal_santun":
        templates = [
            f"Kepada Yth. Satuan Tugas PPKS Universitas Mercu Buana, sehubungan dengan insiden di {lokasi}, saya memohon perlindungan dan tindak lanjut terkait {raw_phrase}. Kerahasiaan identitas mohon dijaga.{suffix}",
            f"Dengan hormat Tim Satgas PPKS UMB, saya melaporkan dugaan pelanggaran di lingkungan kampus perihal {raw_phrase}. Kami memohon pendampingan dan penegakan etik.{suffix}",
            f"Yth. Ketua Satgas Pencegahan dan Penanganan Kekerasan Seksual (PPKS) UMB, kami memohon perlindungan saksi atas peristiwa {raw_phrase} yang terjadi di {lokasi}.{suffix}",
            f"Selamat siang Satgas PPKS UMB, saya ingin berkonsultasi secara tertutup mengenai {raw_phrase} dan memohon ruang aman (safe space) untuk pendampingan konseling.{suffix}",
            f"Kepada Satgas PPKS UMB, kami memohon agar protokol perlindungan korban diterapkan secara ketat sehubungan dengan {raw_phrase}.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}tlg bgt satgas ppks sy mhs d {lokasi} ngadu {raw_phrase} tkt bgt k kmpus mhon privasi sy d jaga ya tim ppks{suffix}",
            f"{prefix}min satgas ppks tlg bntu dampingi sy {raw_phrase} sm oknum, tkt bgt bwt speak up tlg tindak lanjuti{suffix}",
            f"{prefix}lapor min ppks tlg rahasiain identitas sy, sy ngalamin {raw_phrase} d {lokasi} tlg gercep cek cctv{suffix}",
            f"{prefix}halo satgas ppks tolong tmn sy {raw_phrase} smpe depresi tkt kuliah tlg pendampingan psikologis{suffix}",
            f"{prefix}min tlg bgt respon hotline {raw_phrase} bnr2 butuh safe space bwt crita tnp d judge tlg{suffix}"
        ]
        text = random.choice(templates)

    elif style == "slang_jakarta":
        templates = [
            f"{prefix}literally takut dan gemeteran bgt ngalamin {raw_phrase} di {lokasi}, tolong Satgas PPKS bertindak tegas jangan ditutup-tutupi{suffix}",
            f"{prefix}jujurly mental gue drop parah karena {raw_phrase}, which is korban butuh pendampingan psikologis dan jaminan aman{suffix}",
            f"{prefix}gila sih ada oknum yang berani {raw_phrase}, tolong satgas kampus usut tuntas dan lindungi korban{suffix}",
            f"{prefix}asli overthinking dan takut banget ke kampus gara-gara {raw_phrase}, mohon bantuan hotline Satgas PPKS{suffix}",
            f"{prefix}parah bgt korban diintimidasi setelah {raw_phrase}, Satgas PPKS please help sediakan pendampingan saksi{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Saya memberanikan diri melapor ke Satgas PPKS karena sudah tidak sanggup menahan tekanan mental setelah {raw_phrase} di {lokasi}. Kejadian ini membuat saya trauma, tidak bisa tidur, dan takut bertemu dengan oknum yang bersangkutan di kampus. Saya sangat memohon pendampingan psikologis dan kerahasiaan identitas saya dijamin penuh sesuai protokol perlindungan korban.{suffix}",
            f"{prefix}Mohon bantuan dan perlindungan dari Satgas PPKS UMB, rekan kami mengalami {raw_phrase} yang berdampak sangat berat pada kondisi akademiknya. Kami khawatir jika tidak segera ditangani secara profesional, korban akan mengalami depresi yang semakin parah. Kami membutuhkan ruang aman untuk berbicara tanpa rasa takut akan retaliasi.{suffix}",
            f"{prefix}Dengan ini saya menyampaikan aduan terkait peristiwa di mana {raw_phrase}. Selama ini korban merasa terisolasi dan takut melapor karena adanya ancaman serta relasi kuasa yang menekan. Kami percaya Satgas PPKS dapat memproses masalah ini secara objektif, adil, dan memberikan rasa aman bagi korban.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Hebat banget lingkungan kampus kita, slogan bebas kekerasan tapi pas ada mahasiswa ngalamin {raw_phrase} penanganannya lambat dan seolah diabaikan.{suffix}",
            f"{prefix}Keren ya kampanye anti perundungan di mana-mana, giliran korban kena {raw_phrase} di {lokasi} malah disuruh sabar dan damai kekeluargaan.{suffix}",
            f"{prefix}Terima kasih atas birokrasi kampus, sampai mahasiswa harus ketakutan gara-gara {raw_phrase} baru ada perhatian.{suffix}",
            f"{prefix}Katanya kampus aman dan nyaman, tapi {raw_phrase} masih aja terjadi tanpa ada sanksi yang jelas.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Dear Satgas PPKS team, I urgently need confidential consultation regarding {raw_phrase} that happened at {lokasi}. Please ensure the victim protection protocol is strictly applied.{suffix}",
            f"{prefix}Good afternoon Satgas PPKS UMB, our friend is experiencing severe trauma due to {raw_phrase}. We desperately need safe space and psychological counseling support, thank you.{suffix}",
            f"{prefix}Hello Satgas PPKS, I want to report an incident regarding {raw_phrase}. Please kindly keep my personal identity strictly anonymous.{suffix}",
            f"{prefix}Excuse me PPKS counselors, we need urgent intervention on {raw_phrase} issue. The victim is in urgent need of safe assistance.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}{raw_phrase}{suffix}"

    return text.strip()


# ==============================================================================
# 4. ENGINE GENERASI UTAMA (4.050 BARIS & PENYERAPAN KAMUS 100%)
# ==============================================================================

def generate_ppks_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF SATGAS PPKS (PPKS - KSJ)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Load Kamus Sensitif Lukman
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus sensitif Lukman tidak ditemukan di {DICT_FILE}")

    dict_df = pd.read_csv(DICT_FILE)
    print(f"-> Membaca kamus Lukman: Ditemukan {len(dict_df)} entri leksikon sensitif")

    phrases = dict_df.to_dict(orient="records")
    used_ids = set()

    styles = ["slang_jakarta", "typo_singkatan", "formal_santun", "curhat_panjang", "sarkasme", "campur_kode"]

    records = []
    seen_texts = set()

    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        # Prioritaskan entri kamus yang belum terserap agar 100% ID terserap tuntas
        unabsorbed = [e for e in phrases if e["id"] not in used_ids]
        if unabsorbed:
            phrase_entry = random.choice(unabsorbed)
        else:
            phrase_entry = random.choice(phrases)

        raw_phrase = phrase_entry["bentuk_tidak_baku"].strip()
        baku_label = phrase_entry["bentuk_baku"].strip()
        phrase_id = phrase_entry.get("id", "S-PPKS")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "aduan_sensitif_satgas",
            "emotion": "trauma_takut",
            "core_base": f"Laporan dugaan pelanggaran sensitif perihal {baku_label} dan permohonan pendampingan Satgas PPKS"
        })

        # Slot Context Randomization
        lokasi_full, lokasi_short = random.choice(LOKASI_KAMPUS_LIST)
        terlapor_full, terlapor_short = random.choice(TERLAPOR_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_ppks_complaint_text(
            raw_phrase=raw_phrase,
            style=style,
            lokasi=lokasi_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else lokasi_short,
            pelaku=terlapor_full if style in ("formal_santun", "curhat_panjang", "campur_kode") else terlapor_short
        )

        # Evidence Span EXACT verbatim match
        evidence_span = raw_phrase

        # 30% synthetic PII injection (dengan format anonim/perlindungan pelapor)
        if random.random() < 0.30:
            mock_id = f"PELAPOR-{count + 1:04d}"
            mock_nim = f"4152{random.randint(10, 23)}010{random.randint(100, 999)}"
            pii_patterns = [
                (f"Saya Mahasiswa Terlindungi NIM {mock_nim}. ", "Saya [NAMA] NIM [NIM]. "),
                (f"Nama pelapor Saksi Kejadian ({mock_nim}). ", "Nama pelapor [NAMA] ([NIM]). "),
                (f"Saya rekan korban dari prodi terkait ({mock_nim}), ", "Saya rekan korban dari prodi terkait ([NIM]), "),
                (f"Laporan dari Mahasiswi Anonim NIM {mock_nim}: ", "Laporan dari [NAMA] NIM [NIM]: ")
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
        used_ids.add(phrase_entry["id"])

        # Construct Core Subject
        core_subject = config["core_base"]

        # Entities JSON
        entities = {
            "biro": "PPKS",
            "kategori": "Kasus Sensitif & Satgas PPKS",
            "kampus": "Universitas Mercu Buana",
            "lokasi_kejadian": lokasi_full,
            "jenis_isu": config["issue_type"],
            "terlapor": terlapor_full,
            "perlindungan": "Kerahasiaan Saksi & Korban Dijamin Penuh",
            "hotline": "0897-6982-663",
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"PPKS-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "PPKS",
            "topic_category": "KSJ",
            "core_subject": core_subject,
            "entities_json": json.dumps(entities, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": "Tinggi",  # Sesuai Aturan Wajib #5, semua aduan PPKS berkategori Prioritas Tinggi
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
    print("[SUCCESS] HASIL GENERASI DATASET PPKS SATGAS")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_ids)}/{len(phrases)} entri leksikon sensitif terserap ({len(used_ids)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_ppks_massive_dataset(4050)
