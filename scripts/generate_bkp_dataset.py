import csv
import json
import random
from pathlib import Path
import pandas as pd

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO KEPUASAN PENGGUNA & REKTORAT (BKP - LNN)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bkp_evaluasi.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS LAYANAN BKP, UMBCAN, REKTORAT, DAN FASILITAS EVALUASI UMB
# ==============================================================================

LOKASI_LIST = [
    ("Gedung Menara Tower Lantai 2 (Pusat Karier UMBCAN & Tracer Study)", "pusat karier menara lt 2"),
    ("Ruang Rektorat Gedung Rektorat Kampus Meruya", "gedung rektorat meruya"),
    ("Portal Digital UMBCAN umbcan.mercubuana.ac.id", "portal umbcan web"),
    ("Portal Kuesioner Survei Kepuasan Mahasiswa survei.mercubuana.ac.id", "portal survei web"),
    ("Portal Pelacakan Lulusan tracer.mercubuana.ac.id", "portal tracer study web"),
    ("Lobi Gedung Menara Tower (Area Job Fair & Info Karier)", "lobi job fair menara"),
    ("Ruang Konseling Karier dan Persiapan Kerja Menara Lantai 2", "ruang konseling karier lt 2")
]

LAYANAN_LIST = [
    ("pengisian kuesioner Survei Kepuasan Mahasiswa (SKM) semesteran", "survei kepuasan mahasiswa"),
    ("pelaporan evaluasi mutu layanan dan birokrasi kampus ke Rektorat", "evaluasi layanan rektorat"),
    ("pengisian formulir pelacakan alumni Tracer Study untuk wisuda", "kuesioner tracer study"),
    ("pendaftaran program magang bersertifikat dan bursa kerja UMBCAN", "lowongan magang umbcan"),
    ("konsultasi karier, review curriculum vitae (CV), dan simulasi interview", "konsultasi karier"),
    ("verifikasi bukti tuntas pengisian EDOM dan survei kepuasan", "verifikasi pengisian edom")
]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Akhir", "Alumni"]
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
    "", "Lapor min Biro Kepuasan Pengguna & Rektorat, ", "Halo admin UMBCAN dan Pusat Karier UMB, ",
    "Mau tanya sekaligus menyampaikan evaluasi layanan kampus, ", "Permisi admin survei kepuasan mahasiswa, ",
    "Selamat siang staf Tracer Study Gedung Menara Lantai 2, ", "Pagi admin kemitraan karier dan magang UMBCAN, ",
    "Sore pimpinan Rektorat Universitas Mercu Buana, ", "Malam admin pengelola portal kuesioner evaluasi, ",
    "Tolong dong min staf UMBCAN, ", "Min mau ngadu perihal transparansi evaluasi dan survei kampus, ",
    "Mohon tanggapannya pihak Biro Kepuasan Pengguna UMB, ", "Punten admin Pusat Karier dan Tracer Study Mercu Buana, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera ditindaklanjuti demi perbaikan mutu kampus.", " Tlg bgt min responnya penting bgt buat syarat ambil ijazah.",
    " Makasih sebelumnya atas perhatian pihak Rektorat.", " Ditunggu evaluasi dan perbaikan transparansinya ya tim BKP.",
    " Tolong banget ini urgen untuk kelulusan dan persiapan kerja.", " Semoga aspirasi dan evaluasi mahasiswa benar-benar didengar.",
    " Thanks min.", " Trims admin UMBCAN dan Rektorat UMB.", " Mohon arahannya ya min jangan dipersulit prosesnya.",
    " Jangan sampai survei cuma jadi formalitas tahunan tanpa bukti nyata.", " Tolong jamin keamanan data dan anonimitas mahasiswa yang mengisi."
]

# ==============================================================================
# 2. PEMETAAN 17 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "survei kepuasan tidak dapat diakses": {
        "issue_type": "survei_kepuasan_tidak_dapat_diakses",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Portal kuesioner Survei Kepuasan Mahasiswa (SKM) atau Evaluasi Dosen tidak dapat diakses saat periode pengisian"
    },
    "lowongan atau magang kurang tersedia": {
        "issue_type": "ketersediaan_lowongan_magang_minim",
        "priority": "Sedang",
        "emotion": "kecewa_berharap",
        "core_base": "Informasi lowongan magang industri dan kesempatan kerja pada portal UMBCAN dinilai masih sangat terbatas"
    },
    "form lulusan atau tracer bermasalah": {
        "issue_type": "portal_tracer_study_eror",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Formulir kuesioner pelacakan alumni Tracer Study pada portal mengalami eror saat diisi oleh calon wisudawan"
    },
    "pengisian survei dijadikan syarat akses": {
        "issue_type": "survei_syarat_akses_portal",
        "priority": "Sedang",
        "emotion": "frustrasi_keberatan",
        "core_base": "Kewajiban pengisian kuesioner survei kepuasan memblokir akses mahasiswa untuk melihat KHS atau pengisian KRS"
    },
    "informasi lowongan kerja atau magang": {
        "issue_type": "informasi_karier_dan_magang",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan informasi dan jadwal bursa kerja kampus (Campus Hiring) serta peluang magang bersertifikat MBKM"
    },
    "hasil survei tidak transparan": {
        "issue_type": "transparansi_hasil_survei_layanan",
        "priority": "Sedang",
        "emotion": "kecewa_skeptis",
        "core_base": "Hasil rekapitulasi Survei Kepuasan Pelayanan Mahasiswa dan tindak lanjut evaluasi dinilai tidak dipublikasikan secara transparan"
    },
    "survei dirasa memberatkan atau berlebihan": {
        "issue_type": "beban_kuesioner_terlalu_banyak",
        "priority": "Rendah",
        "emotion": "jenuh_keberatan",
        "core_base": "Jumlah instrumen kuesioner evaluasi dosen dan survei kepuasan biro dirasa terlalu panjang dan memberatkan mahasiswa"
    },
    "takut pembalasan setelah memberi penilaian jujur": {
        "issue_type": "kekhawatiran_anonimitas_penilaian_dosen",
        "priority": "Tinggi",
        "emotion": "cemas_takut",
        "core_base": "Mahasiswa merasa cemas dan khawatir identitasnya terungkap kepada dosen pengampu setelah mengisi evaluasi secara kritis"
    },
    "takut jujur dalam survei karena khawatir dampak": {
        "issue_type": "keraguan_keamanan_data_survei",
        "priority": "Tinggi",
        "emotion": "cemas_takut",
        "core_base": "Kekhawatiran mahasiswa terhadap jaminan kerahasiaan identitas saat memberikan kritik objektif pada evaluasi mutu kampus"
    },
    "tracer study dijadikan syarat kelulusan": {
        "issue_type": "tracer_study_syarat_ijazah",
        "priority": "Sedang",
        "emotion": "keberatan_bingung",
        "core_base": "Keluhan mahasiswa tingkat akhir mengenai kewajiban pengisian formulir Tracer Study sebagai prasyarat pengambilan ijazah"
    },
    "permintaan layanan karier": {
        "issue_type": "permohonan_konseling_karier",
        "priority": "Rendah",
        "emotion": "bertanya_berharap",
        "core_base": "Permohonan bimbingan persiapan karier, tinjauan CV ATS, serta simulasi wawancara kerja melalui UMBCAN"
    },
    "survei dianggap hanya formalitas": {
        "issue_type": "survei_formalitas_tanpa_tindak_lanjut",
        "priority": "Sedang",
        "emotion": "skeptis_kecewa",
        "core_base": "Penilaian bahwa pengisian survei kepuasan mahasiswa selama ini hanya formalitas tanpa adanya perbaikan nyata di lapangan"
    },
    "mengisi form lulusan atau tracer study": {
        "issue_type": "prosedur_pengisian_tracer_study",
        "priority": "Rendah",
        "emotion": "bertanya_santun",
        "core_base": "Permohonan panduan dan verifikasi bukti tuntas pengisian formulir kuesioner pelacakan lulusan Tracer Study"
    },
    "kesulitan mendapat tempat magang tanpa dukungan kampus": {
        "issue_type": "dukungan_penyaluran_magang_mitra",
        "priority": "Sedang",
        "emotion": "bingung_berharap",
        "core_base": "Mahasiswa mengalami kesulitan mendapatkan tempat magang industri karena minimnya kemitraan resmi penyaluran dari kampus"
    },
    "admin UMBCAN tidak merespons": {
        "issue_type": "respons_admin_umbcan_lambat",
        "priority": "Sedang",
        "emotion": "kesal_menunggu",
        "core_base": "Pengelola portal karier UMBCAN dan narahubung Tracer Study lambat merespons pesan konfirmasi mahasiswa"
    },
    "survei dianggap percuma": {
        "issue_type": "efektivitas_survei_kepuasan",
        "priority": "Sedang",
        "emotion": "kecewa_skeptis",
        "core_base": "Keluhan mengenai pengisian survei evaluasi layanan yang dianggap percuma karena fasilitas dan birokrasi kampus tidak berbenah"
    },
    "keraguan atas anonimitas survei": {
        "issue_type": "jaminan_anonimitas_kuesioner",
        "priority": "Tinggi",
        "emotion": "ragu_cemas",
        "core_base": "Keraguan mahasiswa terhadap jaminan anonimitas sistem survei kepuasan dan evaluasi kinerja pengajaran kampus"
    }
}

# ==============================================================================
# 3. BUILDER VARIATIF UNTUK 6 SPEKTRUM GAYA BAHASA (VERBATIM EVIDENCE SPAN)
# ==============================================================================

def build_bkp_complaint_text(raw_phrase, style, lokasi, layanan, smt, tgl):
    prefix = random.choice(TEXT_PREFIXES)
    suffix = random.choice(TEXT_SUFFIXES)

    if style == "formal_santun":
        templates = [
            f"Kepada Yth. Kepala Biro Kepuasan Pengguna dan Rektorat Universitas Mercu Buana, sehubungan dengan {layanan}, kami memohon evaluasi tindak lanjut terkait kendala {raw_phrase}.{suffix}",
            f"Selamat siang staf Pusat Karier UMBCAN dan Tracer Study, perkenankan kami menanyakan perihal {raw_phrase} di {lokasi}.{suffix}",
            f"Dengan hormat, kami mahasiswa tingkat akhir menyampaikan masukan konstruktif atas kendala {raw_phrase} demi peningkatan tata kelola universitas.{suffix}",
            f"Yth. Pimpinan Rektorat UMB, mohon kiranya dapat ditinjau ulang kebijakan terkait {raw_phrase} pada pelaksanaan {layanan}.{suffix}",
            f"Kepada Yth. Pengelola Portal Evaluasi Mutu Kampus Meruya, kami bermaksud mengklarifikasi jaminan sistem terkait {raw_phrase}.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "typo_singkatan":
        templates = [
            f"{prefix}min tlg {raw_phrase} d {lokasi} ga bs d akses pdhl bsk sdh h-1 dftar wisuda bwt {layanan} tlg bgt ya min{suffix}",
            f"{prefix}lapor min bkp, sy mw ngurus {layanan} tp {raw_phrase} mhon d bntu gercep tkt tlat pendaftaran{suffix}",
            f"{prefix}halo admin umbcan tlg bgt {raw_phrase} form sdh krm dr tgl {tgl} ttp blm ad tanggapan tlg kroscek{suffix}",
            f"{prefix}min {raw_phrase} gmn solusinya y kuesioner sdh sy submit tp d sia msh d kunci tlg buka krs sy{suffix}",
            f"{prefix}sy mhs smstr {smt} mw ngadu {raw_phrase} web tracer ga bs d buka tlg perbaiki admin umbcan{suffix}"
        ]
        text = random.choice(templates)

    elif style == "slang_jakarta":
        templates = [
            f"{prefix}literally overthinking dan waswas parah gara-gara {raw_phrase}, which is katanya survei kepuasan anonim tapi kok wajib login NIM{suffix}",
            f"{prefix}jujurly birokrasi di kampus makin aneh, masa {raw_phrase} malah dijadiin syarat buat bisa liat nilai KHS semester ini{suffix}",
            f"{prefix}gokil sih {raw_phrase} di {lokasi}, udah ngisi kuesioner panjang kali lebar tapi ga pernah ada perubahan nyata{suffix}",
            f"{prefix}asli bad mood seharian ngurus {layanan}, tolong dong admin BKP responsif dikit pas {raw_phrase}{suffix}",
            f"{prefix}parah bgt {raw_phrase} belum kelar juga, giliran mau cari magang atau kerjaan malah dicuekin sama admin UMBCAN{suffix}"
        ]
        text = random.choice(templates)

    elif style == "campur_kode":
        templates = [
            f"{prefix}Mohon assistance dari tim UMBCAN terkait {raw_phrase} at {lokasi}, because kami butuh info internship update ASAP for career preparation.{suffix}",
            f"{prefix}Kindly check the evaluation system, issue {raw_phrase} is totally blocking our process for {layanan}. We really need a solution.{suffix}",
            f"{prefix}Dear BKP team, please ensure the privacy and confidentiality of our feedback, soalnya {raw_phrase} bikin mahasiswa insecure untuk submit evaluasi jujur.{suffix}",
            f"{prefix}Sistem Tracer Study error saat submit data alumni, and {raw_phrase} becomes a big problem when applying for graduation clearance. Please take action.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "curhat_panjang":
        templates = [
            f"{prefix}Saya mahasiswa semester {smt} yang selama ini berusaha aktif memberikan masukan demi kemajuan kampus merasa sangat kecewa karena {raw_phrase}. Kami mengisi kuesioner evaluasi di {lokasi} dengan harapan mutu dosen dan fasilitas diperbaiki, namun kenyataannya dari semester ke semester tidak ada transparansi hasil maupun tindak lanjut. Justru mahasiswa merasa khawatir penilaian jujur kami berdampak pada nilai akademik. Kami memohon perhatian serius dari pimpinan Rektorat UMB agar sistem evaluasi ini benar-benar membawa dampak nyata.{suffix}",
            f"{prefix}Mohon perhatian pengelola UMBCAN dan bagian kemitraan karier, saya ingin mengadukan minimnya fasilitasi kampus di mana {raw_phrase}. Sebagai mahasiswa tingkat akhir yang bersiap memasuki dunia kerja, kami sangat membutuhkan bimbingan karier dan relasi magang industri yang kredibel dari universitas. Namun portal dan layanan pendukung yang ada saat ini terasa sangat pasif dan kurang responsif. Tolong bantu generasi lulusan UMB agar memiliki daya saing yang baik.{suffix}",
            f"{prefix}Saya ingin menyampaikan kendala administrasi wisuda pada sistem Tracer Study di mana {raw_phrase}. Seluruh berkas skripsi dan bebas pustaka sudah lengkap, tetapi kami terganjal verifikasi formulir pelacakan alumni yang terus menerus bermasalah. Kami sangat memohon admin Biro Kepuasan Pengguna dapat memvalidasi data kami secara manual agar ijazah dan transkrip kelulusan tidak tertahan.{suffix}"
        ]
        text = random.choice(templates)

    elif style == "sarkasme":
        templates = [
            f"{prefix}Luar biasa sekali program evaluasi tahunan kampus kita, tiap semester disuruh ngisi berlembar-lembar kuesioner tapi giliran {raw_phrase} mendadak hening tanpa tindak lanjut.{suffix}",
            f"{prefix}Terima kasih banyak atas suguhan survei kepuasannya, baru tahu kalau pengisian survei sukarela sekarang berubah fungsi jadi {raw_phrase}. Sangat demokratis.{suffix}",
            f"{prefix}Keren banget ya jargon kampus siap kerja dan berintegritas, tapi giliran mahasiswa ngadepin {raw_phrase} di portal UMBCAN malah disuruh pasrah.{suffix}",
            f"{prefix}Hebat betul sistem transparansinya, mahasiswa disuruh jujur menilai pelayanan biro, tapi pas {raw_phrase} malah mahasiswa yang dibikin waswas dan takut nilai diancam.{suffix}"
        ]
        text = random.choice(templates)

    else:
        text = f"{prefix}Keluhan layanan BKP dan kemitraan UMBCAN mengenai {raw_phrase} pada {lokasi}.{suffix}"

    return text.strip()


# ==============================================================================
# 4. GENERATOR UTAMA DENGAN PENYERAPAN 100% LEKSIKON LUKMAN (ADR-014)
# ==============================================================================

def generate_bkp_massive_dataset(target_count=4050):
    print("=" * 70)
    print("[START] MEMULAI GENERASI DATASET MASIF BIRO KEPUASAN PENGGUNA (BKP - LNN)")
    print(f"[TARGET] Target Volume: {target_count} baris data unik terstandarisasi")
    print("=" * 70)

    # 1. Baca entri kamus Lukman kategori 'frasa_kepuasan' dan 'frasa_umbcan'
    dict_df = pd.read_csv(DICT_FILE)
    bkp_dict = dict_df[dict_df["kategori"].isin(["frasa_kepuasan", "frasa_umbcan"])].copy()
    phrases = bkp_dict.to_dict("records")
    print(f"-> Membaca kamus Lukman: Ditemukan {len(phrases)} entri 'frasa_kepuasan' & 'frasa_umbcan'")

    used_phrases = set()
    styles = [
        "typo_singkatan", "slang_jakarta", "formal_santun",
        "campur_kode", "curhat_panjang", "sarkasme"
    ]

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
        phrase_id = phrase_entry.get("id", "L-BKP")

        # Config Klaster
        config = CLUSTER_CONFIG.get(baku_label, {
            "issue_type": "layanan_kepuasan_dan_karier_umum",
            "priority": "Sedang",
            "emotion": "kecewa_menunggu",
            "core_base": f"Permasalahan evaluasi kepuasan mahasiswa dan layanan karier terkait {baku_label}"
        })

        # Slot Context Randomization
        lokasi_full, lokasi_short = random.choice(LOKASI_LIST)
        layanan_full, layanan_short = random.choice(LAYANAN_LIST)
        smt = random.choice(SEMESTER_LIST)
        tgl = random.choice(TANGGAL_LIST)

        style = random.choice(styles)

        # Build complaint text
        complaint_body = build_bkp_complaint_text(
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
            "biro": "BKP",
            "kategori": "Biro Kepuasan Pengguna & Rektorat",
            "kampus": "Universitas Mercu Buana",
            "layanan": layanan_full,
            "lokasi": lokasi_full,
            "jenis_isu": config["issue_type"],
            "referensi_lukman_id": phrase_id
        }

        row = {
            "id": f"BKP-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BKP",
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
    print("[SUCCESS] HASIL GENERASI DATASET BIRO KEPUASAN PENGGUNA (BKP)")
    print(f"[FILE] Lokasi File   : {OUTPUT_FILE.resolve()}")
    print(f"[ROWS] Total Baris   : {len(records)} baris data unik terverifikasi")
    print(f"[DICT] Kamus Lukman  : {len(used_phrases)}/{len(phrases)} entri frasa_kepuasan & frasa_umbcan terserap ({len(used_phrases)/len(phrases)*100:.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    generate_bkp_massive_dataset(4050)
