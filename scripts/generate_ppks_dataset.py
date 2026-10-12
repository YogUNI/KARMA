import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_ppks_satgas.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK KASUS SENSITIF & SATGAS PPKS (PPKS - KSJ)
# Kategori isu:
# 1. Pelecehan seksual verbal melalui pesan singkat / media sosial oleh oknum
# 2. Pelecehan fisik di lingkungan kampus (lorong sepi, lift, ruang tertutup)
# 3. Intimidasi pemerasan nilai / relasi kuasa akademis
# 4. Perundungan (bullying) dan intimidasi fisik terhadap mahasiswa baru
# 5. Stalking dan ancaman penyebaran foto/video pribadi (kekerasan berbasis gender online - KBGO)
# 6. Catcalling ekstrim dan sentuhan fisik tanpa persetujuan saat kegiatan kampus malam
# 7. Permintaan perlindungan saksi / whistleblower dan pendampingan psikologis trauma

BASE_SCENARIOS = [
    # ISU 1: Pelecehan Seksual Verbal via WhatsApp / Chat
    {
        "issue_type": "pelecehan_verbal_chat",
        "core_template": "Pelecehan seksual secara verbal melalui pesan singkat dari oknum {pelaku} kampus",
        "evidence_base": "menerima pesan pelecehan verbal bernada seksual lewat WhatsApp dari {pelaku} kampus",
        "priority": "Tinggi",
        "emotion": "takut_trauma",
        "variations": [
            # Singkatan ekstrem / Typo
            ("tlg bgt satgas ppks sy d chat wa ga senonoh trs sm {pelaku_singkat} d telfon mlm2 ajak k kosan tkt bgt k kmpus", "typo_singkatan"),
            ("sy dpt chat pelecehan seksual verbal dr {pelaku_singkat} kata2nya jorok bgt bukti ss chat sdh sy simpen mhon tndak ppks", "typo_singkatan"),
            ("min tolong privasi sy d lindungi sy sering d kirim foto ga senonoh sm {pelaku_singkat} d dm ig kampus tkt bgt", "typo_singkatan"),
            # Slang Jaksel / Curhat Trauma
            ("Saya merasa sangat tidak aman karena sering menerima pesan pelecehan verbal bernada seksual lewat WhatsApp dari {pelaku} kampus, tolong tindak tegas.", "slang_jakarta"),
            ("literally takut bgt masuk kelas gara2 oknum {pelaku} sering godain bernada mesum dan chat personal di luar jam kuliah", "slang_jakarta"),
            ("mental gue drop parah dichat pelecehan terus sama {pelaku}, Satgas PPKS tolong bantu mediasi dan beri sanksi", "slang_jakarta"),
            # Formal santun
            ("Kepada Yth. Satuan Tugas PPKS Universitas Mercu Buana, saya ingin melaporkan aduan tindakan pelecehan seksual secara verbal melalui pesan singkat yang dilakukan oleh oknum {pelaku}. Mohon kerahasiaan identitas saya dijaga penuh.", "formal_santun"),
            ("Dengan hormat Satgas PPKS, kami memohon pendampingan atas kasus dugaan pelecehan seksual non-fisik media daring yang dialami rekan kami di lingkungan civitas akademika.", "formal_santun")
        ]
    },
    # ISU 2: Pelecehan Fisik di Lingkungan Kampus
    {
        "issue_type": "pelecehan_fisik_kampus",
        "core_template": "Tindakan pelecehan fisik di {lokasi_kampus} dan permohonan pendampingan Satgas PPKS",
        "evidence_base": "Ada tindakan tidak senonoh dan pelecehan fisik saat kegiatan di area {lokasi_kampus}, saya takut dan butuh pendampingan Satgas PPKS",
        "priority": "Tinggi",
        "emotion": "trauma_takut",
        "variations": [
            # Singkatan ekstrem
            ("ada tndakan pelecehan fisik d area {lokasi_kampus_singkat} td sore pas sepi sy d pegang2 tnp izin tkt bgt tlg satgas ppks cek cctv", "typo_singkatan"),
            ("sy ngalamin pelecehan fisik d {lokasi_kampus_singkat} sm oknum kmpus tlg bgt dampingi sy bwt lapor resmi identitas tlg rahasiakan", "typo_singkatan"),
            # Slang Jaksel
            ("Ada tindakan tidak senonoh dan pelecehan fisik saat kegiatan di area {lokasi_kampus}, saya takut dan butuh pendampingan Satgas PPKS segera.", "slang_jakarta"),
            ("literally gemeteran dan nangis di toilet abis ngalamin pelecehan fisik di {lokasi_kampus}, tolong satgas usut pelakunya", "slang_jakarta"),
            # Formal santun
            ("Yth. Tim Investigasi Satgas PPKS UMB, saya melaporkan insiden kekerasan seksual fisik yang terjadi di area {lokasi_kampus}. Kami memohon peninjauan rekaman kamera pengawas CCTV dan perlindungan pelapor.", "formal_santun")
        ]
    },
    # ISU 3: Intimidasi Pemerasan Nilai / Relasi Kuasa
    {
        "issue_type": "pemerasan_nilai_relasi_kuasa",
        "core_template": "Intimidasi pemerasan nilai akademik dengan motif ajakan tidak wajar di luar kampus oleh oknum {pelaku}",
        "evidence_base": "Teman saya diancam nilainya digagalkan jika menolak ajakan tidak wajar di luar jam kampus oleh oknum {pelaku}",
        "priority": "Tinggi",
        "emotion": "terancam_takut",
        "variations": [
            # Singkatan ekstrem
            ("tmn sy d ancam dpt nilai E klo nolak ajakan k hotel/luar kmpus sm oknum {pelaku_singkat} tlg satgas ppks lindungi tmn sy tkt melapor", "typo_singkatan"),
            ("ada oknum {pelaku_singkat} manfaatin relasi kuasa bwt ajak jalan berduaan tnp busana ttp d ancam ga lulus skripsi tlg bgt", "typo_singkatan"),
            # Slang Jaksel
            ("Teman saya diancam nilainya digagalkan jika menolak ajakan tidak wajar di luar jam kampus oleh oknum {pelaku}, tolong privasi pelapor dilindungi penuh.", "slang_jakarta"),
            ("gila bgt ada pemerasan nilai berkedok ajakan ga senonoh sama oknum {pelaku}, mahasiswa diancam kalo berani speak up tolong satgas tindak", "slang_jakarta"),
            # Formal santun
            ("Kepada Satuan Tugas PPKS UMB, kami mengadukan indikasi penyalahgunaan wewenang dan pelecehan berbasis relasi kuasa oleh oknum {pelaku} yang mengancam kelulusan mahasiswa jika menolak ajakan asusila.", "formal_santun")
        ]
    },
    # ISU 4: Perundungan (Bullying) & Intimidasi Fisik Maba
    {
        "issue_type": "perundungan_bullying_fisik",
        "core_template": "Perundungan (bullying) dan kekerasan verbal terus-menerus dialami mahasiswa di {lokasi_perundungan}",
        "evidence_base": "Perundungan dan intimidasi fisik terus dialami mahasiswa di {lokasi_perundungan}, korban depresi dan butuh bantuan",
        "priority": "Tinggi",
        "emotion": "depresi_tertekan",
        "variations": [
            # Singkatan ekstrem
            ("ada bullying parah d {lokasi_perundungan_singkat} maba d labrak d ancam kekerasan fisik tkt bgt kuliah tlg satgas ppks kroscek", "typo_singkatan"),
            ("korban perundungan sm senior kmpus d kosan d gebuk sm d peras uang jajan tkt speak up korban depresi berat tlg bntuan konseling", "typo_singkatan"),
            # Slang Jaksel
            ("Perundungan dan intimidasi fisik terus dialami mahasiswa di {lokasi_perundungan}, korban depresi dan butuh bantuan satgas kampus.", "slang_jakarta"),
            ("literally ga wajar bgt tradisi perundungan di tongkrongan {lokasi_perundungan}, korban sampe gamau makan dan takut ke kampus", "slang_jakarta"),
            # Formal santun
            ("Yth. Satgas Pencegahan Kekerasan Kampus, kami melaporkan praktik perundungan terstruktur dan intimidasi fisik yang menimpa rekan mahasiswa baru di area {lokasi_perundungan}. Korban membutuhkan bantuan psikologis segera.", "formal_santun")
        ]
    },
    # ISU 5: Kekerasan Berbasis Gender Online (KBGO) & Pengancaman
    {
        "issue_type": "kbgo_ancaman_foto_pribadi",
        "core_template": "Ancaman penyebaran foto/video pribadi (KBGO) dan pemerasan oleh oknum {pelaku}",
        "evidence_base": "korban diancam foto pribadinya disebarkan jika tidak menuruti kemauan pelaku, korban sangat trauma",
        "priority": "Tinggi",
        "emotion": "panik_histeris",
        "variations": [
            # Singkatan ekstrem
            ("sy d ancam mantan pacar {pelaku_singkat} foto pribadi sy mau d sebar k grup wa kampus tlg satgas ppks bantu hukum dan amankan", "typo_singkatan"),
            ("kbgo parah sy d teror d telfon 24 jam d ancam mau d permaluin d sosmed tlg bgt privasi sy satgas ppks", "typo_singkatan"),
            # Slang Jaksel
            ("bener-bener panik dan trauma korban diancam foto pribadinya disebarkan jika tidak menuruti kemauan pelaku, tolong pendampingan hukum satgas", "slang_jakarta"),
            # Formal santun
            ("Kepada Satgas PPKS UMB, saya memohon perlindungan darurat atas kejahatan berbasis gender online (KBGO) berupa ancaman penyebaran materi pribadi tanpa persetujuan (non-consensual sharing) yang dilakukan oleh oknum mahasiswa.", "formal_santun")
        ]
    },
    # ISU 6: Catcalling Ekstrim & Sentuhan Tanpa Konsen
    {
        "issue_type": "catcalling_ekstrim_kegiatan_malam",
        "core_template": "Pelecehan seksual non-verbal dan catcalling ekstrim saat kegiatan malam di area {lokasi_kampus}",
        "evidence_base": "catcalling ekstrim dan sentuhan fisik tanpa izin saat kegiatan malam kampus, mahasiswi merasa terancam",
        "priority": "Tinggi",
        "emotion": "marah_takut",
        "variations": [
            # Singkatan ekstrem
            ("tiap plg kls mlm d lorong {lokasi_kampus_singkat} srg d catcall jorok sm gerombolan cowo smpe d hadang tlg satpam sm satgas tertibkan", "typo_singkatan"),
            ("ada oknum yg sengaja nyenggol bagian sensitif pas antre d {lokasi_kampus_singkat} tlg satgas ppks tindak lanjuti bukti saksi ada", "typo_singkatan"),
            # Slang Jaksel
            ("jujurly muak bgt sama catcalling ekstrim di area {lokasi_kampus}, kata-katanya udah mengarah ke pelecehan seksual tolong satgas pasang banner edukasi", "slang_jakarta"),
            # Formal santun
            ("Yth. Satgas PPKS UMB, kami mengadukan maraknya pelecehan verbal di area publik kampus {lokasi_kampus} saat jam perkuliahan malam yang mengganggu rasa aman civitas akademika perempuan.", "formal_santun")
        ]
    },
    # ISU 7: Permintaan Pendampingan Psikologis & Whistleblower Protection
    {
        "issue_type": "konseling_trauma_whistleblower",
        "core_template": "Permohonan pendampingan konseling psikologis trauma kekerasan seksual dengan jaminan perlindungan saksi",
        "evidence_base": "korban membutuhkan pendampingan konseling psikologis trauma dan jaminan kerahasiaan identitas saksi",
        "priority": "Tinggi",
        "emotion": "trauma_berharap",
        "variations": [
            # Singkatan ekstrem
            ("sy butuh bntuan konseling psikolog satgas ppks krena trauma berat akibat kekerasan seksual identitas mhon d rahasiakan penuh", "typo_singkatan"),
            ("tmn sy tkt lapor krena d ancam pelaku tlg satgas ksh jaminan perlindungan saksi aman dlu sblm mediasi", "typo_singkatan"),
            # Slang Jaksel
            ("teman saya sangat butuh bantuan konseling trauma psikologis satgas PPKS, mentalnya hancur dan butuh safe space tanpa dihakimi", "slang_jakarta"),
            # Formal santun
            ("Dengan hormat Satgas PPKS Universitas Mercu Buana, saya mengajukan permohonan pendampingan konseling klinis bagi korban kekerasan seksual serta memohon penerapan protokol perlindungan kerahasiaan pelapor sesuai pedoman Permendikbudristek.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS REALISTIS KASUS SENSITIF UMB
PELAKU_LIST = [
    ("senior organisasi kampus", "senior ormawa"),
    ("oknum asisten laboratorium", "oknum aslab"),
    ("oknum mahasiswa satu angkatan", "oknum mhs"),
    ("oknum pembina kegiatan mahasiswa", "oknum pembina"),
    ("oknum pengurus himpunan", "oknum pengurus")
]

LOKASI_KAMPUS_LIST = [
    ("lorong lantai 4 Gedung D yang sepi", "lorong lt 4 gd d"),
    ("tangga darurat Gedung Menara Tower", "tngga darurat menara"),
    ("area parkir belakang kampus Meruya saat malam", "parkir blkg meruya mlm"),
    ("ruang sekretariat UKM lantai dasar", "sekre ukm lt dasar"),
    ("koridor belakang Gedung C Fasilkom", "koridor gd c")
]

LOKASI_PERUNDUNGAN_LIST = [
    ("kosan sekitar kampus Meruya", "kosan sktr meruya"),
    ("warung tongkrongan luar gerbang kampus", "tongkrongan luar gerbang"),
    ("area basement parkir motor Gedung Menara", "basement menara"),
    ("ruang belakang kantin utama", "blkg kantin utama")
]

STUDENT_NAMES = [
    "Mahasiswi Anonim", "Saksi Pelapor", "Korban Terlindungi", "Pelapor Beretika", "Rekan Mahasiswa",
    "Saksi Kejadian", "Mahasiswa Tingkat 2", "Pelapor Anonim", "Pihak Saksi", "Mahasiswi Fasilkom"
]

NIM_LIST = [
    "41521010072", "41522010091", "41820010018", "41619010049", "41523010037",
    "41121010061", "41220010083", "41421010025", "41522010144", "41821010079"
]


def generate_ppks_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        pelaku, pelaku_s = random.choice(PELAKU_LIST)
        lokasi_k, lokasi_k_s = random.choice(LOKASI_KAMPUS_LIST)
        lokasi_p, lokasi_p_s = random.choice(LOKASI_PERUNDUNGAN_LIST)

        raw_text = tmpl_text.format(
            pelaku=pelaku, pelaku_singkat=pelaku_s,
            lokasi_kampus=lokasi_k, lokasi_kampus_singkat=lokasi_k_s,
            lokasi_perundungan=lokasi_p, lokasi_perundungan_singkat=lokasi_p_s
        )

        core_subject = scenario["core_template"].format(
            pelaku=pelaku,
            lokasi_kampus=lokasi_k,
            lokasi_perundungan=lokasi_p
        )

        words = raw_text.split()
        if len(words) <= 7:
            evidence_span = raw_text
        else:
            evidence_span = " ".join(words[:min(8, len(words))])

        # Untuk kasus sensitif, privasi sangat krusial. 30% memuat nama/NIM mock pelapor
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
            "id": f"PPKS-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "PPKS",
            "topic_category": "KSJ",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "PPKS",
                "kategori": "Kasus Sensitif & Satgas PPKS",
                "kampus": "Universitas Mercu Buana",
                "terlapor": pelaku if "pelaku" in tmpl_text else "oknum terlapor",
                "isu": scenario["issue_type"],
                "perlindungan": "Kerahasiaan Saksi & Korban Dijamin Penuh"
            }, ensure_ascii=False),
            "evidence_span": evidence_span,
            "priority": "Tinggi",  # Semua kasus PPKS berkategori Prioritas Tinggi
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
    generate_ppks_massive_dataset(1050)
