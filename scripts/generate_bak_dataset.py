import csv
import json
import random
from pathlib import Path

# Path output
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "biro" / "dataset_bak_keuangan.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 1. TEMPLATE DASAR LINGUISTIK KEUANGAN & PEMBAYARAN KULIAH (BAK)
# Kategori isu:
# 1. Status pembayaran UKT / SPP via Virtual Account (VA) belum sinkron lunas
# 2. Tagihan ganda (double billing) biaya praktikum lab / SKS semester
# 3. Permohonan dispensasi cicilan uang kuliah tahap 2/3 karena orang tua sakit/kendala ekonomi
# 4. Denda keterlambatan pembayaran membengkak tanpa reminder resmi
# 5. Kendala generate nomor Virtual Account (VA expired / bank mitra offline)
# 6. Keterlambatan pencairan refund kelebihan bayar uang kuliah
# 7. Penolakan registrasi KRS karena sistem keuangan belum buka kunci lunas

BASE_SCENARIOS = [
    # ISU 1: Status Pembayaran UKT via VA Belum Tersinkronisasi Lunas
    {
        "issue_type": "ukt_va_belum_lunas",
        "core_template": "Status pembayaran UKT via Virtual Account {bank_name} belum tersinkronisasi lunas di portal SIA sudah {durasi}",
        "evidence_base": "Saya sudah bayar UKT via Virtual Account {bank_name} dari {durasi} tapi di status portal SIA belum terverifikasi lunas",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "variations": [
            # Singkatan ekstrem / Typo
            ("min sy sdh trf ukt via va {bank_singkat} dr {durasi_singkat} resi ada tp d sia msh blm lunas tkt kelewat tgl krs tlg bak sync", "typo_singkatan"),
            ("byr spp lwt va {bank_singkat} saldo sdh kepotong tp status portal msh nunggak tlg admin bak update pmbayaran nim sy", "typo_singkatan"),
            ("halo bak tlg bgt verifikasi manual bayar ukt va {bank_singkat} udh {durasi_singkat} blm centang ijo d sia tkt cuti paksa", "typo_singkatan"),
            # Slang Jaksel / Gen-Z
            ("jujurly panik bgt bayar UKT via VA {bank_name} udah dari {durasi} tapi status di SIA masih merah belum lunas, which is besok terakhir isi KRS", "slang_jakarta"),
            ("literally uang kuliah udah sukses didebit sama {bank_name} tapi sistem BAK lelet bgt update datanya, please help min", "slang_jakarta"),
            ("BAK tolong gercep dong, bukti transfer VA {bank_name} udah valid tapi portal masih nolak pilih mata kuliah", "slang_jakarta"),
            # Formal santun
            ("Yth. Bagian Rekonsiliasi Pembayaran BAK UMB, saya telah melakukan pembayaran UKT semester ini melalui Virtual Account {bank_name} pada {durasi}. Namun status pada portal akademik SIA masih belum terverifikasi lunas. Mohon sinkronisasi data.", "formal_santun"),
            ("Selamat siang Biro Administrasi Keuangan, mohon bantuan pengecekan transaksi pembayaran kuliah saya via VA {bank_name}. Mutasi rekening telah terpotong namun portal belum ter-update. Terima kasih.", "formal_santun"),
            # Sarkasme / Emosi
            ("Giliran mahasiswa telat bayar denda cepet banget muncul, giliran udah bayar UKT via {bank_name} status lunasnya ga diupdate berhari-hari.", "sarkasme")
        ]
    },
    # ISU 2: Tagihan Ganda (Double Billing) Biaya Praktikum / SKS
    {
        "issue_type": "tagihan_ganda_double_billing",
        "core_template": "Muncul tagihan ganda {jenis_tagihan} pada rincian pembayaran semester mahasiswa di portal keuangan",
        "evidence_base": "muncul tagihan ganda {jenis_tagihan} di rincian tagihan semester ini, padahal cuma ambil 1 mata kuliah",
        "priority": "Tinggi",
        "emotion": "kaget_marah",
        "variations": [
            # Singkatan ekstrem
            ("min ada tagihan ganda {jenis_tagihan_singkat} d rincian spp smstr ini tbtb nambah {nominal} pdhl cmn ambil 1 matkul tlg revisi", "typo_singkatan"),
            ("knp tagihan uang lab d portal bak kluar 2x ya min dobel bayar {nominal} mhon d hapus 1 tagihan yg dobel", "typo_singkatan"),
            ("rincian bpp sy ga ssuai sks yg d ambil ada selisih biaya {nominal} lbh mhal tlg cek sistem billing bak", "typo_singkatan"),
            # Slang Jaksel
            ("shock bgt liat billing semester ini ada double charge {jenis_tagihan} sebesar {nominal}, which is gue ga pernah ambil kelas itu", "slang_jakarta"),
            ("literally sistem billing BAK ngaco parah, masa biaya praktikum ditagih dua kali tolong direvisi secepatnya", "slang_jakarta"),
            # Formal santun
            ("Yth. Sub Bagian Verifikasi Tagihan BAK, terdapat kekeliruan perhitungan tagihan ganda pada akun saya berupa {jenis_tagihan} dengan kelebihan nominal {nominal}. Mohon penerbitan tagihan koreksi.", "formal_santun")
        ]
    },
    # ISU 3: Permohonan Dispensasi Cicilan Uang Kuliah
    {
        "issue_type": "dispensasi_cicilan_ukt",
        "core_template": "Permohonan dispensasi cicilan pembayaran uang kuliah tahap {tahap_cicilan} belum diproses pihak BAK",
        "evidence_base": "mohon bantuan dispensasi pembayaran cicilan uang kuliah tahap {tahap_cicilan} karena orang tua sedang sakit, surat permohonan ke BAK belum direspons",
        "priority": "Tinggi",
        "emotion": "cemas_berharap",
        "variations": [
            # Singkatan ekstrem
            ("mhon bntuan dispensasi cicilan ukt thp {tahap_cicilan} krena ortu kena phk surat sdh d ajukan k loket bak tp blm respon tkt d drop out", "typo_singkatan"),
            ("min sy ajukan penangguhan spp smpe tgl {tgl_janji} berkas d bak blm d ttd kabiro tlg bgt buka akses krs dlu", "typo_singkatan"),
            ("bap sm bak tolong bntu dispensasi byr uang kuliah sy ortu msh sakit blm ada dana full tlg ksh wktu smp akhir bln", "typo_singkatan"),
            # Slang Jaksel
            ("plis BAK tolong approve pengajuan cicilan UKT tahap {tahap_cicilan} keluarga gue lagi ada musibah, takut bgt ga bisa lanjut semester ini", "slang_jakarta"),
            ("literally butuh dispensasi waktu bayar cicilan SPP beberapa minggu ke depan, surat keterangan ke BAK belum ada kabar sama sekali", "slang_jakarta"),
            # Formal santun
            ("Kepada Yth. Kepala Biro Administrasi Keuangan UMB, sehubungan dengan kondisi finansial keluarga yang terdampak musibah, saya mengajukan permohonan dispensasi penangguhan pembayaran cicilan UKT tahap {tahap_cicilan}. Mohon kebijaksanaan pihak kampus.", "formal_santun")
        ]
    },
    # ISU 4: Denda Keterlambatan Membengkak Tanpa Reminder
    {
        "issue_type": "denda_keterlambatan_membengkak",
        "core_template": "Pemberlakuan denda keterlambatan SPP sebesar {nominal_denda} membengkak tanpa adanya pemberitahuan resmi dari BAK",
        "evidence_base": "Denda keterlambatan pembayaran spp langsung membengkak tanpa ada surat pemberitahuan reminder sebelumnya dari biro keuangan",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "variations": [
            # Singkatan ekstrem
            ("denda telat byr spp lgsg muncul {nominal_denda} pdhl cmn telat 1 hr ga ada wa/email reminder dr bak kberatan bgt", "typo_singkatan"),
            ("min knp denda keterlambatan ukt tbtb bengkak {nominal_denda} tnp info resmi d kalender akademik tlg hapus dendanya", "typo_singkatan"),
            # Slang Jaksel
            ("parah bgt denda telat bayar UKT langsung digetok {nominal_denda} padahal baru lewat sehari dari deadline, ga ada toleransi sama sekali", "slang_jakarta"),
            # Formal santun
            ("Yth. Layanan Keuangan BAK, kami ingin menyampaikan keberatan atas pembebanan denda keterlambatan sebesar {nominal_denda} yang muncul pada tagihan portal tanpa adanya peringatan resmi sebelumnya.", "formal_santun")
        ]
    },
    # ISU 5: Nomor Virtual Account Expired / Bank Offline
    {
        "issue_type": "va_expired_bank_error",
        "core_template": "Nomor Virtual Account pembayaran {bank_name} berstatus kadaluarsa (expired) dan gagal di-generate ulang di portal BAK",
        "evidence_base": "Nomor Virtual Account pembayaran {bank_name} expired dan tidak bisa bayar di m-banking",
        "priority": "Tinggi",
        "emotion": "panik",
        "variations": [
            # Singkatan ekstrem
            ("min nomor va {bank_singkat} d portal sia expired pas mau trf d mbanking kluar 'tagihan kadaluarsa' tlg generate ulang va baru", "typo_singkatan"),
            ("va bank {bank_singkat} sy eror ga kluar nomor va nya tombol 'bayar' d portal bak ga bs d klik tlg bntu min", "typo_singkatan"),
            # Slang Jaksel
            ("literally nomor VA {bank_name} gue expired pas mau bayar di ATM, pas mau generate ulang tombolnya disable tolong BAK fix", "slang_jakarta"),
            # Formal santun
            ("Selamat siang pihak BAK, nomor Virtual Account bank mitra {bank_name} pada akun mahasiswa saya tidak dapat digunakan (inquiry failed / expired). Mohon bantuan penerbitan kode bayar yang baru.", "formal_santun")
        ]
    },
    # ISU 6: Keterlambatan Refund / Pengembalian Kelebihan Bayar
    {
        "issue_type": "refund_kelebihan_bayar_mandek",
        "core_template": "Proses pengembalian dana (refund) kelebihan bayar uang kuliah sebesar {nominal} belum cair sudah {durasi}",
        "evidence_base": "pengajuan refund kelebihan bayar uang kuliah sebesar {nominal} belum ditransfer ke rekening",
        "priority": "Sedang",
        "emotion": "kecewa_menunggu",
        "variations": [
            # Singkatan ekstrem
            ("pengajuan refund kelebihan byr ukt sy {nominal} dr {durasi_singkat} blm d trf k rek tlg bak kpn cairnya", "typo_singkatan"),
            ("uang refund praktikum sy blm kluar d bak pdhl berkas buku tabungan udh d ksh dr {durasi_singkat} lalu", "typo_singkatan"),
            # Slang Jaksel
            ("proses refund kelebihan bayar SPP di BAK lama bgt udah {durasi}, padahal pas nagih mahasiswa harus on time", "slang_jakarta"),
            # Formal santun
            ("Yth. Bagian Perbendaharaan BAK UMB, permohonan pengembalian dana (refund) atas kelebihan pembayaran uang kuliah dengan nomor ajuan resmi belum terealisasi sejak {durasi}. Mohon informasi estimasi pencairan dana ke rekening.", "formal_santun")
        ]
    },
    # ISU 7: Gembok KRS Akibat Administrasi Keuangan
    {
        "issue_type": "krs_terkunci_status_keuangan",
        "core_template": "Akses pengisian KRS terkunci di sistem karena status keuangan belum divalidasi oleh BAK",
        "evidence_base": "menu pemilihan KRS terkunci dengan keterangan belum menyelesaikan administrasi keuangan",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "variations": [
            # Singkatan ekstrem
            ("krs sy d gembok sia tulisan 'selesaikan administrasi keuangan' pdhl sy udh lunas tlg bak sinkron k bap sgera", "typo_singkatan"),
            ("min tlg buka gembok krs sy bukti bayar bpp udh sah tp sia ttp nolak tkt ga dpt kls smstr ini", "typo_singkatan"),
            # Slang Jaksel
            ("literally menu KRS gue digembok sistem dengan alasan belum bayar, padahal resi pelunasan udah ada di tangan tolong BAK koordinasi sama akademik", "slang_jakarta"),
            # Formal santun
            ("Dengan hormat pihak BAK, mohon pembukaan blokir akses KRS pada portal akademik saya dikarenakan kewajiban administrasi keuangan telah diselesaikan secara penuh.", "formal_santun")
        ]
    }
]

# SLOT ENTITAS REALISTIS KEUANGAN KAMPUS UNIVERSITAS MERCU BUANA (UMB)
BANK_LIST = [
    ("Bank BCA", "bca"),
    ("Bank Mandiri", "mandiri"),
    ("Bank BNI", "bni"),
    ("Bank BRI", "bri")
]

DURASI_LIST = [
    ("3 hari lalu", "3hr lalu"), ("2 hari yang lalu", "2hr lalu"), ("dari kemarin", "dr kmrn"),
    ("hampir seminggu", "hmpir 1mggu"), ("sejak 5 hari lalu", "5hr lalu")
]

NOMINAL_LIST = ["Rp 750.000", "Rp 1.200.000", "Rp 500.000", "Rp 2.500.000", "Rp 1.800.000"]
NOMINAL_DENDA_LIST = ["Rp 150.000", "Rp 250.000", "Rp 300.000", "Rp 500.000"]
JENIS_TAGIHAN_LIST = [
    ("biaya praktikum laboratorium komputer", "uang lab"),
    ("biaya SKS mata kuliah paralel", "sks paralel"),
    ("iuran pengembangan fasilitas kemahasiswaan", "iuran fas"),
    ("biaya sertifikasi kompetensi profesi", "uang sertifikasi")
]

TAHAP_CICILAN_LIST = ["2", "3", "4"]
TGL_JANJI_LIST = ["25 Oktober", "30 Oktober", "15 November", "10 Desember"]

STUDENT_NAMES = [
    "Dewi Anggraini", "Rizki Pratama", "Siti Nurhaliza", "Arif Budiman", "Nadira Azzahra",
    "Fikri Firmansyah", "Aulia Rahma", "Bayu Segara", "Indra Kusuma", "Lestari Ayu"
]

NIM_LIST = [
    "41521010087", "41522010014", "41820010065", "41619010043", "41523010021",
    "41121010098", "41220010034", "41421010076", "41522010177", "41821010045"
]


def generate_bak_massive_dataset(target_count=1050):
    records = []
    headers = [
        "id", "text_raw", "text_masked", "target_biro", "topic_category",
        "core_subject", "entities_json", "evidence_span", "priority", "emotion", "linguistic_style"
    ]

    count = 0
    while count < target_count:
        scenario = random.choice(BASE_SCENARIOS)
        tmpl_text, style = random.choice(scenario["variations"])

        bank, bank_s = random.choice(BANK_LIST)
        durasi, durasi_s = random.choice(DURASI_LIST)
        nominal = random.choice(NOMINAL_LIST)
        nominal_denda = random.choice(NOMINAL_DENDA_LIST)
        tagihan, tagihan_s = random.choice(JENIS_TAGIHAN_LIST)
        tahap_cicilan = random.choice(TAHAP_CICILAN_LIST)
        tgl_janji = random.choice(TGL_JANJI_LIST)

        raw_text = tmpl_text.format(
            bank_name=bank, bank_singkat=bank_s,
            durasi=durasi, durasi_singkat=durasi_s,
            nominal=nominal, nominal_denda=nominal_denda,
            jenis_tagihan=tagihan, jenis_tagihan_singkat=tagihan_s,
            tahap_cicilan=tahap_cicilan, tgl_janji=tgl_janji
        )

        core_subject = scenario["core_template"].format(
            bank_name=bank, durasi=durasi,
            nominal=nominal, nominal_denda=nominal_denda,
            jenis_tagihan=tagihan, tahap_cicilan=tahap_cicilan
        )

        words = raw_text.split()
        if len(words) <= 7:
            evidence_span = raw_text
        else:
            evidence_span = " ".join(words[:min(8, len(words))])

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
            "id": f"BAK-{count + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BAK",
            "topic_category": "KEU",
            "core_subject": core_subject,
            "entities_json": json.dumps({
                "biro": "BAK",
                "kategori": "Administrasi Keuangan & Pembayaran",
                "kampus": "Universitas Mercu Buana",
                "bank_rekanan": bank,
                "isu": scenario["issue_type"]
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
    generate_bak_massive_dataset(1050)
