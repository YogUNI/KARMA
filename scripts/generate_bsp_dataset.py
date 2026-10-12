import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bsp_sarpras.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK FASILITAS / SARPRAS (BSP)
# Kategori isu: AC, Proyektor, Lift, Toilet, Kursi/Meja, Parkiran, Penerangan/Kelistrikan, Kebersihan Gedung, Wifi fisik/Lab.

BASE_SCENARIOS = [
    # ISU 1: AC (Pendingin Ruangan)
    {
        "issue_type": "ac_rusak",
        "core_template": "Pendingin ruangan (AC) di {ruang} mati total dan ruangan pengap",
        "evidence_base": "AC di {ruang} mati total {durasi}",
        "priority": "Sedang",
        "emotion": "kecewa",
        "variations": [
            # Singkatan ekstrem / Typo
            ("min tlg bgt ac d {ruang_singkat} mati dr {durasi_singkat} hawanya engap bgt ga konsen bljr", "typo_singkatan"),
            ("ac {ruang_singkat} mati total tlg d benerin dong min panas parah bkn ngantuk", "typo_singkatan"),
            ("udh dr {durasi_singkat} ac ruangan {ruang_singkat} rusak cmn kluar angin doang gerah bgt", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("jujurly ac di {ruang} mati total which is bikin satu kelas sauna gratis padahal bayar ukt mahal", "slang_jakarta"),
            ("literally ac di {ruang} udah {durasi} ga dingin sama sekali, vibesnya panas poll ga nyaman bgt", "slang_jakarta"),
            ("plis sarpras gercep dong ac {ruang} mati total, kelas jam siang bener2 ga kondusif", "slang_jakarta"),
            # Formal santun
            ("Yth. Biro Sarana dan Prasarana, kami ingin menginfokan bahwa AC di ruang {ruang} mati total sejak {durasi}. Mohon perbaikannya agar perkuliahan nyaman.", "formal_santun"),
            ("Selamat siang pihak sarpras UMB, pendingin ruangan di {ruang} tidak berfungsi optimal dan ruangan terasa sangat panas. Terima kasih.", "formal_santun"),
            # Campur kode / Sarkasme
            ("AC di {ruang} mati total since {durasi}, seriously ini panas bgt bikin bad mood pas presentasi.", "campur_kode"),
            ("kampus elite AC di {ruang} mati kayak oven, tolong maintenance segera ditindaklanjuti.", "sarkasme")
        ]
    },
    # ISU 2: Proyektor & Display HDMI
    {
        "issue_type": "proyektor_rusak",
        "core_template": "Kabel HDMI dan proyektor di {ruang} rusak kedap-kedip",
        "evidence_base": "proyektor di {ruang} kabel hdmi nya rusak kedap-kedip",
        "priority": "Sedang",
        "emotion": "frustrasi",
        "variations": [
            # Singkatan ekstrem
            ("proyektor d {ruang_singkat} kabel hdmi kendor layar kdap kdip wrna merah trs dsn ga bs nampilin materi tlg bgt", "typo_singkatan"),
            ("min lcd proyektor {ruang_singkat} mati total pas mau presen tugas klmpok tlg ganti kabelnya", "typo_singkatan"),
            ("kabel vga proyektor d {ruang_singkat} putus d dlem gambarnya buram bgt ga keliatan", "typo_singkatan"),
            # Slang Jaksel
            ("proyektor di {ruang} kedip2 mulu kayak lampu disko which is materi dosen jadi ga kebaca sama sekali", "slang_jakarta"),
            ("literally frustrasi bgt proyektor di {ruang} kabel hdmi nya loose jd presentasi ketunda setengah jam", "slang_jakarta"),
            # Formal santun
            ("Mohon bantuan pergantian kabel HDMI display proyektor di ruang {ruang} yang mengalami kerusakan dan tampilan layar tidak stabil saat kuliah.", "formal_santun"),
            ("Yth. Bagian Perlengkapan Sarpras, proyektor di {ruang} tidak dapat menyala saat dihubungkan ke laptop dosen pengampu. Mohon pengecekan teknisi.", "formal_santun"),
            # Sarkasme / Emosi
            ("kuliah bayar praktikum tapi proyektor di {ruang} warnanya ijo kedip2 berasa nonton bioskop jadul.", "sarkasme"),
            ("Display monitor proyektor {ruang} error parah, dosen terpaksa cuma nerangin lisan ga ada visual.", "campur_kode")
        ]
    },
    # ISU 3: Lift Gedung Kuliah
    {
        "issue_type": "lift_macet",
        "core_template": "Operasional lift di {gedung} macet dan rusak saat jam padat",
        "evidence_base": "lift di {gedung} macet dan antrean membeludak",
        "priority": "Tinggi",
        "emotion": "kesal",
        "variations": [
            # Singkatan ekstrem
            ("lift {gedung_singkat} mati 1 tgl 1 yg jalan antreannya parah bgt smp lobi lt dasar capek naek tngga", "typo_singkatan"),
            ("lift d {gedung_singkat} srg bgt eror tbtb mandek d lt 3 ngeri bgt tlg d servis rutin", "typo_singkatan"),
            ("tlg bgt min lift {gedung_singkat} rusak bikin telat masuk kls di lantai atas", "typo_singkatan"),
            # Slang Jaksel
            ("literally lift di {gedung} macet pas jam rush hour which is antreannya mengular sampe pintu masuk", "slang_jakarta"),
            ("lift {gedung} bunyi derit serem bgt pas naik, parno anjlok tolong pihak sarpras periksa sensornya", "slang_jakarta"),
            # Formal santun
            ("Kepada pengelola fasilitas kampus, unit lift di {gedung} mengalami kendala teknis dan tidak dapat beroperasi sejak pagi. Mohon segera dilakukan perbaikan demi kelancaran mahasiswa dan dosen.", "formal_santun"),
            ("Kami memohon perhatian unit Sarpras terkait keamanan lift di {gedung} yang sering tersendat ketika membawa muatan normal.", "formal_santun"),
            # Sarkasme
            ("Gedung tinggi tapi lift {gedung} selalu out of service, mahasiswa disuruh cardio naik tangga lantai 6 tiap hari.", "sarkasme")
        ]
    },
    # ISU 4: Toilet & Sanitasi
    {
        "issue_type": "toilet_kotor_rusak",
        "core_template": "Kran air mati dan toilet di {gedung_lantai} kotor berbau",
        "evidence_base": "toilet di {gedung_lantai} airnya mati dan kran bocor",
        "priority": "Tinggi",
        "emotion": "jijik_kecewa",
        "variations": [
            # Singkatan ekstrem
            ("toilet cwo lt {lantai} {gedung_singkat} aer nya mati total bau pesing bgt ga bs d siram", "typo_singkatan"),
            ("kran toilet {gedung_singkat} bocor air mbleber k lorong licin bgt bkin org kpleset", "typo_singkatan"),
            ("tlg bgt min sabun cuci tgn sm tisu d toilet {gedung_singkat} ga prnh diisi ulang", "typo_singkatan"),
            # Slang Jaksel
            ("toilet di {gedung_lantai} baunya bener2 ga ketolong gegara airnya mati seharian, najis bgt tolong cs sarpras bersihin", "slang_jakarta"),
            ("literally toilet lantai {lantai} {gedung} airnya zonk, kran patah ga bisa ditutup buang2 air", "slang_jakarta"),
            # Formal santun
            ("Mohon perhatian Biro Sarana dan Prasarana, fasilitas toilet pria dan wanita di {gedung_lantai} mengalami masalah suplai air bersih dan kran pembuangan bocor sehingga menimbulkan bau tidak sedap.", "formal_santun"),
            ("Selamat siang, kami mahasiswa kelas malam mengeluhkan kondisi kebersihan toilet di {gedung_lantai} yang kran airnya tidak mengalir. Mohon penanganan tim kebersihan.", "formal_santun"),
            # Sarkasme
            ("Fasilitas toilet di {gedung_lantai} udah kayak toilet umum pasar, air mati kran dol tolong dana sarpras dialokasikan bener.", "sarkasme")
        ]
    },
    # ISU 5: Kursi Kuliah & Meja Rusak
    {
        "issue_type": "kursi_rusak",
        "core_template": "Baut kursi lipat di {ruang} copot dan sandaran patah",
        "evidence_base": "kursi lipat kuliah di {ruang} bautnya copot dan miring",
        "priority": "Sedang",
        "emotion": "khawatir",
        "variations": [
            # Singkatan ekstrem
            ("kursi lipet d {ruang_singkat} byk yg patah tatanan papannya smpe baju robek kcantol baut tlg ganti", "typo_singkatan"),
            ("byk kursi kuliah {ruang_singkat} goyang bgt baut kendor bahaya bgt kalo didudukin tbtb ambruk", "typo_singkatan"),
            ("meja d {ruang_singkat} byk yg kecoret coret dan papan tulis spidolnya hbs ga bs dipake", "typo_singkatan"),
            # Slang Jaksel
            ("kursi lipat di {ruang} sandarannya patah parah which is bikin punggung encok pas dengerin kuliah 3 sks", "slang_jakarta"),
            ("parah bgt kursi di {ruang} pada reyot semua, kemarin ada anak yg nyaris kejungkal tolong dicek sarpras", "slang_jakarta"),
            # Formal santun
            ("Kepada pengelola aset ruang kelas UMB, beberapa unit kursi lipat mahasiswa di ruang {ruang} dalam kondisi rusak, baut lepas, dan tidak layak pakai. Mohon diganti dengan unit yang kokoh.", "formal_santun"),
            # Sarkasme
            ("Kursi kuliah di {ruang} udah uzur banget baut lepas sana sini, nunggu ada korban ambruk dulu baru diganti kah?", "sarkasme")
        ]
    },
    # ISU 6: Parkiran Kampus & Keamanan Motor
    {
        "issue_type": "parkir_semrawut",
        "core_template": "Tata kelola dan penataan parkiran motor {lokasi_parkir} semrawut dan merusak helm",
        "evidence_base": "parkiran motor di {lokasi_parkir} semrawut dan helm lecet",
        "priority": "Rendah",
        "emotion": "kesal",
        "variations": [
            # Singkatan ekstrem
            ("parkiran motor {lokasi_parkir_singkat} semrawut bgt juru parkir maksa desek2an helm jd lecet sm spion patah", "typo_singkatan"),
            ("keluar parkir {lokasi_parkir_singkat} macet parah tiket barcode srg eror scanner nya ga kebaca", "typo_singkatan"),
            ("atap parkiran motor {lokasi_parkir_singkat} bolong kalo ujan becek parah motor pd kotor", "typo_singkatan"),
            # Slang Jaksel
            ("literally parkiran motor {lokasi_parkir} hectic bgt, helm mahal temen gue baret2 gara2 dipindahin kasar sama jukir", "slang_jakarta"),
            ("penataan motor di {lokasi_parkir} bener2 ga karuan, jalur keluar ketutup motor yg diparkir liar", "slang_jakarta"),
            # Formal santun
            ("Mohon evaluasi penataan area parkir kendaraan mahasiswa di {lokasi_parkir}. Kapasitas kendaraan sangat padat dan sering mengakibatkan kerusakan helm serta spion motor mahasiswa.", "formal_santun")
        ]
    },
    # ISU 7: Penerangan & Stop Kontak / Kelistrikan
    {
        "issue_type": "listrik_lampu_mati",
        "core_template": "Lampu penerangan di {lokasi_lampu} mati padam dan stop kontak rusak",
        "evidence_base": "lampu di {lokasi_lampu} mati padam gelap gulita",
        "priority": "Tinggi",
        "emotion": "takut_cemas",
        "variations": [
            # Singkatan ekstrem
            ("lampu tangga darurat {lokasi_lampu_singkat} mati total gelap bgt rawan bgt kpleset malem2 tlg ganti bohlam", "typo_singkatan"),
            ("stop kontak colokan d {ruang_singkat} konslet nyetrum pas dicolokin charger laptop bahaya bgt", "typo_singkatan"),
            ("lampu koridor {lokasi_lampu_singkat} kedip2 redup bgt ngeri ky rumah hantu", "typo_singkatan"),
            # Slang Jaksel
            ("lampu di {lokasi_lampu} gelap gulita parah which is bahaya bgt buat mahasiswi kelas malem kalo mau turun", "slang_jakarta"),
            ("colokan listrik di {ruang} banyak yang gosong dan ga ada arusnya, mahasiswa pada rebutan nyolok laptop", "slang_jakarta"),
            # Formal santun
            ("Selamat malam pihak Sarpras Kampus, penerangan tangga darurat dan koridor di {lokasi_lampu} padam total. Kondisi ini sangat membahayakan keselamatan civitas saat evakuasi malam hari.", "formal_santun")
        ]
    }
]

# SLOT DICTIONARIES (ENTITAS NYATA UMB)
RUANG_LIST = [
    ("D-201", "d201"), ("D-202", "d202"), ("D-301", "d301"), ("D-302", "d302"), ("D-401", "d401"), ("D-402", "d402"),
    ("B-101", "b101"), ("B-102", "b102"), ("B-201", "b201"), ("B-202", "b202"), ("B-301", "b301"),
    ("C-101", "c101"), ("C-204", "c204"), ("C-302", "c302"),
    ("Menara Lt 3 R.305", "menara lt3"), ("Menara Lt 5 R.502", "menara lt5"), ("Menara Lt 7 R.701", "menara lt7"),
    ("Lab Komputer B202", "lab b202"), ("Lab Jaringan D304", "lab d304"), ("Lab Multimedia C103", "lab c103")
]

GEDUNG_LIST = [
    ("Gedung D Meruya", "gd d"), ("Gedung Menara Tower UMB", "gd menara"), ("Gedung B Fakultas Teknik", "gd b"),
    ("Gedung C Fakultas Ilmu Komputer", "gd c"), ("Gedung Rektorat Lt 2", "gd rektorat")
]

DURASI_LIST = [
    ("3 hari", "3hr"), ("1 minggu", "1mggu"), ("2 minggu", "2mgg"), ("dari kemarin", "dr kmrn"),
    ("hampir sebulan", "hmpir sebulan"), ("dari awal semester", "dr awal smstr")
]

LANTAI_LIST = ["2", "3", "4", "5", "6"]

LOKASI_PARKIR_LIST = [
    ("Kampus Meruya Gerbang Belakang", "meruya blkg"),
    ("Kampus Meruya Pos Utama", "meruya pos utama"),
    ("Area Parkir Gedung Menara", "parkir menara"),
    ("Kampus Menteng Jakarta Pusat", "kampus menteng"),
    ("Kampus Warung Buncit Jakarta Selatan", "warung buncit")
]

LOKASI_LAMPU_LIST = [
    ("Tangga Darurat Gedung D", "tngga gd d"),
    ("Koridor Lantai 4 Gedung Menara", "koridor lt 4 menara"),
    ("Area Lorong Menuju Lab Komputer B202", "lorong lab b202"),
    ("Tangga Timur Gedung C", "tngga timur gd c"),
    ("Parkiran Belakang Dekat Kantin", "parkir blkg kantin")
]

STUDENT_NAMES = [
    "Budi Santoso", "Siti Rahmawati", "Ahmad Fauzi", "Rian Hidayat", "Dewi Lestari",
    "Kevin Pratama", "Nabila Putri", "Dimas Anggara", "Anisa Maharani", "Fajar Nugraha"
]

NIM_LIST = [
    "41521010099", "41522010045", "41820010032", "41619010012", "41523010115",
    "41121010078", "41220010065", "41421010091", "41522010150", "41821010088"
]


def generate_bsp_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        ruang, ruang_s = random.choice(RUANG_LIST)
        gedung, gedung_s = random.choice(GEDUNG_LIST)
        durasi, durasi_s = random.choice(DURASI_LIST)
        lantai = random.choice(LANTAI_LIST)
        gedung_lantai = f"{gedung} Lantai {lantai}"
        lokasi_parkir, lokasi_parkir_s = random.choice(LOKASI_PARKIR_LIST)
        lokasi_lampu, lokasi_lampu_s = random.choice(LOKASI_LAMPU_LIST)

        # Format teks keluhan
        raw_text = tmpl_text.format(
            ruang=ruang, ruang_singkat=ruang_s,
            gedung=gedung, gedung_singkat=gedung_s,
            gedung_lantai=gedung_lantai,
            durasi=durasi, durasi_singkat=durasi_s,
            lantai=lantai,
            lokasi_parkir=lokasi_parkir, lokasi_parkir_singkat=lokasi_parkir_s,
            lokasi_lampu=lokasi_lampu, lokasi_lampu_singkat=lokasi_lampu_s
        )

        core_subject = scenario["core_template"].format(
            ruang=ruang, gedung=gedung, gedung_lantai=gedung_lantai,
            lokasi_parkir=lokasi_parkir, lokasi_lampu=lokasi_lampu, lantai=lantai
        )

        # Evidence span otentik: ambil potongan frase dari raw_text
        words = raw_text.split()
        if len(words) <= 7:
            evidence_span = raw_text
        else:
            # Ambil 5-10 kata penting pertama/tengah yang memuat kata kunci
            evidence_span = " ".join(words[:min(8, len(words))])

        # Penambahan PII (Nama / NIM) pada sebagian data (30%) untuk menguji penyamaran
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

        # Validasi integritas evidence_span
        assert evidence_span.lower() in text_raw.lower(), f"Evidence span '{evidence_span}' tidak cocok pada '{text_raw}'"

        row = {
            "id": f"BSP-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BSP",
            "topic_category": "FAS",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BSP",
                "kategori": "Fasilitas & Sarpras",
                "kampus": "Universitas Mercu Buana",
                "lokasi_spesifik": ruang if "ruang" in tmpl_text else gedung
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
    generate_bsp_massive_dataset(1050)
