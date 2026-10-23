import csv
import json
import random
from pathlib import Path

# ==============================================================================
# SCRIPT GENERATOR DATASET MASIF BIRO ADMINISTRASI KEUANGAN (BAK - KEU)
# Terintegrasi Penuh dengan Kamus Leksikon Otentik Lukman (ADR-014)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "biro" / "dataset_bak_keuangan.csv"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

DICT_FILE = PROJECT_ROOT / "data" / "dictionaries" / "karma_kamus_singkatan_slang.csv"

# ==============================================================================
# 1. ENTITAS KEUANGAN, BANK MITRA & KOMPONEN BIAYA KULIAH UMB
# ==============================================================================

BANK_LIST = [
    ("Bank Central Asia (VA BCA)", "BCA"),
    ("Bank Negara Indonesia (VA BNI)", "BNI"),
    ("Bank Mandiri (VA Mandiri)", "Mandiri"),
    ("Bank Syariah Indonesia (VA BSI)", "BSI"),
    ("Bank DKI (VA Bank DKI)", "Bank DKI")
]

KOMPONEN_BIAYA_LIST = [
    ("Uang Kuliah Tunggal (UKT)", "UKT"),
    ("BPP Pokok Semester", "BPP pokok"),
    ("SKS Variabel Semester", "SKS variabel"),
    ("Biaya Praktikum Laboratorium Komputer", "uang lab"),
    ("Biaya Ujian Skripsi dan Tugas Akhir", "uang sidang"),
    ("Biaya Pendaftaran Wisuda dan Toga", "uang wisuda"),
    ("Biaya Ujian Remedial Semester Antara", "uang remed")
]

TAHAP_CICILAN_LIST = ["Tahap 1", "Tahap 2", "Tahap 3", "Tahap 4", "Semester Antara"]

SEMESTER_LIST = ["1", "2", "3", "4", "5", "6", "7", "8", "Antara"]

NOMINAL_LIST = [
    "Rp 250.000", "Rp 500.000", "Rp 750.000", "Rp 1.200.000",
    "Rp 2.500.000", "Rp 3.800.000", "Rp 5.400.000", "Rp 7.600.000"
]

STUDENT_NAMES = [
    "Tiara Safitri", "Muhammad Ilham", "Rizky Ramadhan", "Dinda Ayu Lestari",
    "Fajar Prasetyo", "Nabila Putri", "Dimas Anggara", "Siti Nurhaliza",
    "Bagus Setiawan", "Alya Zahra", "Aldi Pratama", "Clarissa Amanda",
    "Rendy Kurniawan", "Farhan Maulana", "Annisa Rahmawati", "Kevin Sanjaya",
    "Vania Stephanie", "Bima Arya", "Syifa Nurul", "Fikri Ramadhani",
    "Aditya Nugraha", "Zahra Salsabila", "Reza Pratama", "Maya Anggraini",
    "Bayu Wicaksono", "Dian Sastro", "Nurul Hidayati", "Putri Maharani"
]

NIM_LIST = [
    "41522010045", "41619010012", "41821010088", "41520010099",
    "55121010034", "41122010023", "41220010067", "41421010011",
    "41523010156", "41822010044", "41620010089", "55221010078",
    "41521010002", "41120010055", "41823010112", "41622010071",
    "41521010077", "41522010012", "41820010044", "41522010199"
]

TEXT_PREFIXES = [
    "", "Lapor min, ", "Halo BAK UMB, ", "Mau tanya sekaligus lapor kendala pembayaran, ",
    "Permisi admin keuangan, ", "Selamat siang bagian kasir BAK, ", "Pagi admin, ", "Sore min BAK, ",
    "Malam bagian administrasi keuangan, ", "Tolong dong min, ", "Min mau ngadu soal tagihan kuliah, ",
    "Mohon bantuannya min, ", "Punten admin BAK, "
]

TEXT_SUFFIXES = [
    "", " Mohon segera dicek ya pihak BAK.", " Tlg bgt min responnya penting bgt.",
    " Makasih sebelumnya atas bantuannya.", " Ditunggu verifikasinya ya tim keuangan.",
    " Tolong banget ini urgen mau isi KRS.", " Semoga sistem billing segera normal.",
    " Thanks min.", " Trims admin BAK.", " Mohon konfirmasinya ya min.",
    " Bikin panik banget takut kena cuti paksa.", " Tolong dibantu ya min jangan dipersulit."
]

# ==============================================================================
# 2. PEMETAAN 21 KLASTER BENTUK BAKU LUKMAN KE PRIORITAS, EMOSI, & CORE SUBJECT
# ==============================================================================

CLUSTER_CONFIG = {
    "sudah membayar tetapi belum tercatat lunas": {
        "issue_type": "ukt_va_belum_lunas",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Pembayaran uang kuliah via {bank} sudah berhasil dipotong namun status di portal SIA belum tercatat lunas"
    },
    "tagihan menghalangi akses KRS atau ujian": {
        "issue_type": "krs_terkunci_keuangan",
        "priority": "Tinggi",
        "emotion": "panik_marah",
        "core_base": "Akses pengisian KRS atau cetak kartu ujian terkunci oleh sistem karena status verifikasi keuangan belum dibuka"
    },
    "permohonan keringanan biaya": {
        "issue_type": "keringanan_biaya_kuliah",
        "priority": "Sedang",
        "emotion": "cemas_berharap",
        "core_base": "Permohonan keringanan biaya kuliah atau penyesuaian nominal SPP semester ini ke biro keuangan"
    },
    "rincian biaya tidak jelas": {
        "issue_type": "rincian_biaya_tidak_transparan",
        "priority": "Sedang",
        "emotion": "bingung_kecewa",
        "core_base": "Rincian komponen tagihan biaya kuliah pada portal keuangan tidak transparan dan tidak ada penjelasan pos rincian"
    },
    "potongan beasiswa belum diterapkan": {
        "issue_type": "beasiswa_belum_terpotong",
        "priority": "Tinggi",
        "emotion": "cemas_kaget",
        "core_base": "Potongan beasiswa prestasi/KIP belum diterapkan pada tagihan semester sehingga masih tertagih nominal penuh"
    },
    "bukti pembayaran tidak diakui": {
        "issue_type": "bukti_transfer_ditolak",
        "priority": "Tinggi",
        "emotion": "marah_frustrasi",
        "core_base": "Bukti transfer pembayaran kuliah dan struk bank resmi tidak diakui valid oleh loket keuangan BAK"
    },
    "pembayaran belum terdeteksi": {
        "issue_type": "transaksi_belum_terdeteksi",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Transaksi pembayaran uang kuliah melalui {bank} belum terdeteksi pada sistem rekonsiliasi BAK"
    },
    "virtual account tidak dapat dipakai": {
        "issue_type": "va_tidak_dapat_digunakan",
        "priority": "Tinggi",
        "emotion": "panik",
        "core_base": "Nomor Virtual Account {bank} tidak dapat digunakan untuk transaksi pembayaran kuliah"
    },
    "tagihan belum muncul": {
        "issue_type": "tagihan_belum_terbit",
        "priority": "Sedang",
        "emotion": "bingung_cemas",
        "core_base": "Tagihan uang kuliah semester baru belum muncul di portal pembayaran menjelang batas akhir pembayaran"
    },
    "permohonan pembayaran cicilan": {
        "issue_type": "dispensasi_cicilan_ukt",
        "priority": "Tinggi",
        "emotion": "cemas_berharap",
        "core_base": "Permohonan pengajuan pembayaran cicilan uang kuliah tahap {tahap} belum diproses oleh BAK"
    },
    "pengajuan cicilan ditolak atau belum disetujui": {
        "issue_type": "cicilan_ditolak_belum_acc",
        "priority": "Tinggi",
        "emotion": "kecewa_cemas",
        "core_base": "Pengajuan cicilan uang kuliah tahap {tahap} ditolak atau belum disetujui oleh pimpinan BAK"
    },
    "keterlambatan pembayaran": {
        "issue_type": "keterlambatan_pembayaran_kuliah",
        "priority": "Sedang",
        "emotion": "cemas",
        "core_base": "Keterlambatan pembayaran uang kuliah dan permohonan pembukaan akses tenggat waktu pembayaran"
    },
    "denda keterlambatan": {
        "issue_type": "denda_keterlambatan_membengkak",
        "priority": "Sedang",
        "emotion": "kecewa_kesal",
        "core_base": "Pemberlakuan denda keterlambatan pembayaran SPP membengkak tanpa adanya pemberitahuan resmi"
    },
    "permohonan pengembalian dana": {
        "issue_type": "refund_kelebihan_bayar",
        "priority": "Sedang",
        "emotion": "berharap_kesal",
        "core_base": "Permohonan pengembalian dana (refund) kelebihan pembayaran uang kuliah belum dicairkan oleh BAK"
    },
    "biaya tambahan tidak jelas": {
        "issue_type": "biaya_tambahan_tidak_jelas",
        "priority": "Sedang",
        "emotion": "kaget_kecewa",
        "core_base": "Munculnya biaya tambahan tidak terduga pada rincian tagihan semester tanpa kejelasan pos penggunaan"
    },
    "permohonan bukti pembayaran atau surat bebas tagihan": {
        "issue_type": "surat_bebas_keuangan",
        "priority": "Rendah",
        "emotion": "berharap",
        "core_base": "Permohonan surat keterangan bebas tagihan keuangan atau kuitansi pembayaran resmi belum diterbitkan"
    },
    "informasi cara pembayaran": {
        "issue_type": "informasi_pembayaran_kuliah",
        "priority": "Rendah",
        "emotion": "bingung",
        "core_base": "Permintaan informasi panduan alur dan mekanisme pembayaran biaya kuliah via bank mitra UMB"
    },
    "virtual account bermasalah": {
        "issue_type": "virtual_account_error",
        "priority": "Tinggi",
        "emotion": "panik_kesal",
        "core_base": "Nomor Virtual Account pembayaran {bank} mengalami kedaluwarsa (expired) atau format tagihan keliru"
    },
    "tagihan tidak sesuai": {
        "issue_type": "nominal_tagihan_keliru",
        "priority": "Tinggi",
        "emotion": "kaget_kecewa",
        "core_base": "Nominal tagihan pembayaran kuliah di portal tidak sesuai dengan jumlah SKS atau skema pembayaran mahasiswa"
    },
    "kelebihan atau kesalahan pembayaran": {
        "issue_type": "kesalahan_transfer_kelebihan",
        "priority": "Tinggi",
        "emotion": "panik_cemas",
        "core_base": "Terjadi kelebihan transfer pembayaran kuliah atau kesalahan input nomor rekening pembayaran"
    },
    "tagihan ganda": {
        "issue_type": "tagihan_ganda_double_billing",
        "priority": "Tinggi",
        "emotion": "kaget_marah",
        "core_base": "Muncul tagihan ganda (double billing) untuk komponen perkuliahan yang sama pada portal keuangan"
    }
}


def load_lukman_bak_dictionary():
    """Membaca 533 entri frasa_bak otentik karya Lukman dari data/dictionaries/."""
    if not DICT_FILE.exists():
        raise FileNotFoundError(f"File kamus Lukman tidak ditemukan: {DICT_FILE}")

    with open(DICT_FILE, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        bak_entries = [row for row in reader if row.get("kategori") == "frasa_bak"]

    print(f"[INFO] Berhasil memuat {len(bak_entries)} frasa otentik BAK karya Lukman dari {DICT_FILE.name}")
    return bak_entries


# ==============================================================================
# 3. GENERATOR ENGINE DENGAN INTEGRASI KAMUS LUKMAN & 6 GAYA BAHASA
# ==============================================================================

def generate_bak_massive_dataset(target_count=4050):
    lukman_bak_phrases = load_lukman_bak_dictionary()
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
            "literally {frasa} pas lagi urgent bgt mau KRS, which is bikin panik ga bisa lanjut kuliah",
            "jujurly pas cek billing tagihan tuh {frasa}, vibesnya jadi ga kondusif tolong BAK gercep dong",
            "asli {frasa} di portal pembayaran semester {semester} bikin bad mood bgt padahal ortu udah transfer",
            "which is kok di bagian keuangan bisa {frasa}, tolong loket BAK ditindaklanjuti please",
            "plis pihak BAK gercep benerin, ada kendala {frasa} bikin heboh satu angkatan",
            "stress bgt {frasa} dari kemarin, masa kudu kena cuti paksa please help BAK",
            "gue udah bolak-balik cek mutasi bank tapi {frasa}, tolong rekonsiliasi BAK tanggap dong"
        ],
        "typo_singkatan": [
            "min tlg bgt {frasa} d portal keuangan sia dr kmrn tkt ktinggalan krs tlg bak sync",
            "lapor bak {frasa} d sia dr kmrn tkt knp2 tlg bgt responnya ya min",
            "udh lama {frasa} kok blm d benerin jg y min capek bgt nunggu status lunas",
            "min cek billing {bank_s} dong kyaknya {frasa} nih pdhl resi ada",
            "tlg min {frasa} bkn ribet bgt ganggu aktivitas krs smstr {semester}",
            "sy mhs smstr {semester} ngeluh {frasa} tlg d bntu solusinya gercep ya tim bak",
            "min gmn ini {frasa} tkt ga dpt kelas tlg d respon dan d update statusnya"
        ],
        "formal_santun": [
            "Selamat siang Biro Administrasi Keuangan (BAK) UMB, kami ingin menginformasikan bahwa terjadi kendala {frasa}. Mohon tindak lanjutnya.",
            "Yth. Tim Rekonsiliasi Keuangan BAK UMB, sehubungan dengan adanya permasalahan {frasa} pada semester {semester}, kami memohon verifikasi pembayaran.",
            "Dengan hormat, saya mahasiswa melaporkan perihal {frasa} terkait tagihan perkuliahan demi kelancaran administrasi akademik. Terima kasih.",
            "Kepada pengelola layanan keuangan kampus, kami memohon perhatian atas {frasa} agar segera dilakukan pembukaan status lunas pada portal.",
            "Permisi bapak/ibu kasir BAK, kami mendapati kendala {frasa}. Mohon konfirmasi mengenai tindak lanjut proses tersebut.",
            "Yth. Kepala Biro Administrasi Keuangan, sehubungan dengan tenggat waktu pembayaran, kami memohon kebijakan dan bantuan terkait {frasa}."
        ],
        "curhat_panjang": [
            "Dari kemarin saya sudah coba bolak-balik cek status tagihan di portal karena khawatir tidak bisa ikut perkuliahan di semester {semester}, tapi ternyata {frasa}. Padahal keluarga saya sudah mengusahakan pembayaran tepat waktu tapi statusnya belum ada kepastian sama sekali.",
            "Waktu mau menyelesaikan administrasi registrasi semester ini, prosesnya terhambat banget gara-gara {frasa}. Orang tua saya di kampung juga ikut cemas karena takut saya tidak bisa mengisi kartu rencana studi.",
            "Saya mau menyampaikan keluhan perihal kendala di bagian administrasi keuangan, masalahnya {frasa} ini sudah berlangsung berhari-hari dan takutnya berimbas pada status keaktifan kuliah saya.",
            "Tadi pas mau konfirmasi bukti transfer {bank} ke loket, kami mendapati kendala {frasa}, mohon sekali pihak BAK memberikan solusi yang jelas dan mempermudah mahasiswa.",
            "Sudah coba menghubungi kontak BAK tapi belum ada balasan, sementara di sistem {frasa}, tolong diprioritaskan penyelesaiannya agar mahasiswa tidak dirugikan."
        ],
        "sarkasme": [
            "Luar biasa layanan keuangan kampus kita, pas giliran mahasiswa telat bayar denda cepet banget muncul tapi pas {frasa} lambatnya bukan main.",
            "Mantap sistem billing BAK semester ini, bonus {frasa} serasa lagi diajak uji kesabaran tiap login portal.",
            "Terima kasih BAK atas suguhan {frasa}, bikin mahasiswa makin terbiasa bolak-balik loket tanpa hasil.",
            "Katanya universitas modern berbasis digital tapi urusan tagihan malah {frasa}, tolong kinerjanya dibuktikan.",
            "Hebat banget pelayanannya, sudah bayar lunas tepat waktu tapi statusnya {frasa}."
        ],
        "campur_kode": [
            "Excuse me BAK finance team, on my tuition billing portal I found {frasa}, really confused how to settle this.",
            "Please verify {frasa} ASAP, it makes all students super frustrated during enrollment period.",
            "Honestly regarding tuition fee payment there is an issue {frasa}, seriously need immediate assistance from BAK.",
            "We encountered {frasa} for semester {semester}, please kindly double check our payment record.",
            "Why is {frasa} still happening? This payment issue really blocks our study plan progress."
        ]
    }

    used_lukman_phrases = set()
    phrase_index = 0
    total_phrases = len(lukman_bak_phrases)

    max_attempts = target_count * 30
    attempts = 0

    while len(records) < target_count and attempts < max_attempts:
        attempts += 1

        # Utamakan frasa yang belum terserap agar 100% terserap tuntas
        unabsorbed = [e for e in lukman_bak_phrases if e["bentuk_tidak_baku"].strip() not in used_lukman_phrases]
        if unabsorbed:
            entry = unabsorbed[0]
        else:
            entry = lukman_bak_phrases[phrase_index % total_phrases]
            phrase_index += 1

        bentuk_tidak_baku = entry["bentuk_tidak_baku"].strip()
        bentuk_baku = entry["bentuk_baku"].strip()

        cfg = CLUSTER_CONFIG.get(bentuk_baku, {
            "issue_type": "kendala_keuangan_umum",
            "priority": "Sedang",
            "emotion": "cemas",
            "core_base": f"Permasalahan administrasi keuangan {bentuk_baku} di portal BAK"
        })

        # Pilih gaya bahasa secara seimbang
        style = random.choice(list(STYLE_TEMPLATES.keys()))
        tmpl = random.choice(STYLE_TEMPLATES[style])

        bank, bank_s = random.choice(BANK_LIST)
        komponen, komponen_s = random.choice(KOMPONEN_BIAYA_LIST)
        tahap = random.choice(TAHAP_CICILAN_LIST)
        semester = random.choice(SEMESTER_LIST)
        nominal = random.choice(NOMINAL_LIST)

        # Bangun kalimat keluhan dasar yang memuat persis bentuk_tidak_baku Lukman
        base_body = tmpl.format(
            frasa=bentuk_tidak_baku,
            bank=bank,
            bank_s=bank_s,
            komponen=komponen,
            komponen_s=komponen_s,
            tahap=tahap,
            semester=semester,
            nominal=nominal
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

        core_subject = cfg["core_base"].format(bank=bank, tahap=tahap, komponen=komponen, semester=semester)

        entities_data = {
            "biro": "BAK",
            "kategori": "Keuangan & Pembayaran",
            "kampus": "Universitas Mercu Buana",
            "bank_mitra": bank if "bank" in cfg["core_base"] else None,
            "komponen_biaya": komponen if "komponen" in cfg["core_base"] else None,
            "semester": semester,
            "jenis_isu": cfg["issue_type"],
            "referensi_lukman_id": entry.get("id", "")
        }

        row = {
            "id": f"BAK-{len(records) + 1:04d}",
            "text_raw": text_raw,
            "text_masked": text_masked,
            "target_biro": "BAK",
            "topic_category": "KEU",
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

    unique_phrases_count = len(set(e["bentuk_tidak_baku"].strip() for e in lukman_bak_phrases))
    print(f"\n[SUKSES] Dataset masif BAK berhasil dibuat dengan integrasi kamus Lukman!")
    print(f"File: {OUTPUT_FILE}")
    print(f"Total baris: {len(records)} baris data.")
    print(f"Total frasa otentik Lukman yang terserap: {len(used_lukman_phrases)} / {unique_phrases_count} unik ({len(used_lukman_phrases)/unique_phrases_count*100:.1f}%)")


if __name__ == "__main__":
    generate_bak_massive_dataset(4050)
