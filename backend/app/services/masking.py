import re
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class MaskResult:
    text_masked: str
    mapping: Dict[str, str] = field(default_factory=dict)
    stats: Dict[str, int] = field(default_factory=dict)


# Daftar awalan gelar dosen yang diakui
# Gelar tetap dipertahankan; nama sesudahnya disensor menjadi DOSEN_1, DOSEN_2, dst.
LECTURER_TITLES = [
    r"Prof\.",
    r"Dr\.",
    r"Drs\.",
    r"Ir\.",
    r"Pak",
    r"Bu",
    r"Ibu",
    r"Bapak"
]


def mask_complaint(text: str) -> MaskResult:
    """
    Fungsi deterministik murni untuk menyamarkan PII (NIM, Telepon, Email, URL, Dosen, Nama Mhs).
    Sesuai spesifikasi docs/06 §1 dan ADR-005.

    Mengembalikan:
      - text_masked: string teks hasil sensor
      - mapping: kamus nilai asli -> sensor (hanya disimpan di memori sementara)
      - stats: frekuensi sensor tiap kategori
    """
    if not text:
        return MaskResult(text_masked="", mapping={}, stats={})

    result = text
    mapping: Dict[str, str] = {}
    stats: Dict[str, int] = {
        "nim": 0,
        "phone": 0,
        "email": 0,
        "url": 0,
        "dosen": 0,
        "nama": 0,
        "nik": 0,
        "rekening": 0,
    }

    # -------------------------------------------------------------
    # 1. URL / Tautan Web (http/https/www)
    # Harus didahulukan sebelum telepon/email agar tidak terpotong
    # -------------------------------------------------------------
    url_pattern = re.compile(
        r"(https?://[^\s,]+|www\.[a-zA-Z0-9.\-_/]+)",
        re.IGNORECASE
    )
    for match in url_pattern.finditer(result):
        val = match.group(0).rstrip(".,)")
        if val and val not in mapping:
            mapping[val] = "[URL]"
            stats["url"] += 1
    # Ganti URL
    for val in sorted(mapping.keys(), key=len, reverse=True):
        if mapping[val] == "[URL]":
            result = result.replace(val, "[URL]")

    # -------------------------------------------------------------
    # 2. Email Address
    # -------------------------------------------------------------
    email_pattern = re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    )
    for match in email_pattern.finditer(result):
        val = match.group(0)
        if val not in mapping:
            mapping[val] = "[EMAIL]"
            stats["email"] += 1
            result = result.replace(val, "[EMAIL]")

    # -------------------------------------------------------------
    # 3. Nama Dosen dengan Gelar (Preserve Title, Replace Name with DOSEN_n)
    # Pola: Title diikuti 2-4 kata berkapital (misal: "Dr. Dewi Lestari")
    # Nama yang sama dalam satu teks harus mendapat indeks DOSEN_n yang sama
    # -------------------------------------------------------------
    dosen_map: Dict[str, str] = {}
    dosen_counter = 1

    # Gabungan regex title (bisa beruntun, misal "Dr. Ir." atau "Prof. Dr.")
    titles_regex = r"(?:" + "|".join(LECTURER_TITLES) + r")"

    # Tangkap satu atau lebih gelar berurutan, diikuti 1 hingga 3 kata berkapital
    dosen_pattern = re.compile(
        rf"\b((?:{titles_regex}\s*)+)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){{0,2}})\b"
    )

    def replace_dosen(match):
        nonlocal dosen_counter
        title = match.group(1)
        name = match.group(2)

        # Lewatkan jika nama adalah nama fasilitas/fakultas yang kebetulan kapital
        if name in ["Gedung D", "Gedung A", "Gedung B", "Gedung C", "Ruang Kelas"]:
            return match.group(0)

        clean_name = name.strip()
        if clean_name not in dosen_map:
            dosen_map[clean_name] = f"DOSEN_{dosen_counter}"
            dosen_counter += 1
            stats["dosen"] += 1

        placeholder = dosen_map[clean_name]
        mapping[f"{title} {clean_name}"] = f"{title} {placeholder}"
        return f"{title} {placeholder}"

    result = dosen_pattern.sub(replace_dosen, result)

    # -------------------------------------------------------------
    # 4. Pengenalan Diri Nama Mahasiswa
    # Pola: "Nama saya <Nama>", "nama saya <Nama>", "a.n. <Nama>", "nama ku <Nama>"
    # -------------------------------------------------------------
    # E-27: audit menemukan "saya Budi Santoso" dan "nama: budi santoso" lolos
    # karena pola lama hanya menerima "nama saya".
    # Dua pola dipisah supaya KATA KERJA tidak ikut tersensor:
    #   - label eksplisit ("nama:", "a.n.") boleh nama huruf kecil
    #   - pemicu "saya/aku" hanya menyensor kata berhuruf kapital (nama diri)
    NAMA_KAPITAL = r"[A-Z][a-zA-Z']+(?:\s+[A-Z][a-zA-Z']+){0,2}"

    # Pemisah dipisah dari label agar "Nama saya X" tidak berubah jadi "Nama saya: X".
    label_pattern = re.compile(
        r"\b(nama(?:\s+saya)?|namaku|a\.?n\.?)(\s*[:=]?\s+)([a-z][a-z']+(?:\s+[a-z][a-z']+){0,2})\b",
        re.IGNORECASE,
    )

    def replace_label(match):
        prefix, pemisah, name = match.group(1), match.group(2), match.group(3)
        mapping[name] = "[NAMA]"
        stats["nama"] += 1
        return f"{prefix}{pemisah}[NAMA]"

    result = label_pattern.sub(replace_label, result)

    self_intro_pattern = re.compile(r"\b(saya|aku)\s+(" + NAMA_KAPITAL + r")")
    KATA_BUKAN_NAMA = {
        "KRS", "UKT", "SPP", "SIA", "UMB", "NIM", "IPK", "IPS", "SKS", "AC", "WC", "RP",
    }

    def replace_self_intro(match):
        prefix, name = match.group(1), match.group(2)
        # "saya Rp 12.500.000" / "saya UKT" bukan nama diri.
        if name.split()[0].upper() in KATA_BUKAN_NAMA:
            return match.group(0)
        if not any(c.islower() for c in name):
            return match.group(0)
        mapping[name] = "[NAMA]"
        stats["nama"] += 1
        return f"{prefix} [NAMA]"

    result = self_intro_pattern.sub(replace_self_intro, result)

    # Sapaan + nama (pak/bu/kak/mas/mbak/bang). Nama bisa huruf kecil
    # ("pak ahmad"), tetapi kata umum seperti "tolong" tidak boleh ikut tersensor.
    # Honorific peka huruf besar-kecil; kata kedua hanya ikut bila berhuruf kapital
    # (agar "pak ahmad tolong bantu" tidak menelan kata "tolong").
    sapaan_pattern = re.compile(
        r"\b(?i:(pak|bu|ibu|bapak|kak|mas|mbak|bang))\s+(?i:([a-zA-Z][a-z']+))(?:\s+(?-i:([A-Z][a-z']+)))?"
    )
    SAPAAN_BUKAN_NAMA = {
        "tolong", "bantu", "mohon", "admin", "min", "dosen", "kampus", "mau", "yang",
        "saya", "kami", "bisa", "ada", "untuk", "dengan", "di", "ke", "dari", "itu",
    }

    def replace_sapaan(match):
        sapaan, nama1, nama2 = match.group(1).lower(), match.group(2), match.group(3)
        if nama1.lower() in SAPAAN_BUKAN_NAMA:
            return match.group(0)
        khusus = f" {nama2}" if nama2 else ""
        mapping[f"{nama1}{khusus}"] = "[NAMA]"
        stats["nama"] += 1
        return f"{sapaan} [NAMA]"

    result = sapaan_pattern.sub(replace_sapaan, result)

    # -------------------------------------------------------------
    # 4b. NIK (16 digit) dan nomor rekening (E-27)
    # Wajib SEBELUM pola NIM generik agar NIK tidak salah menjadi [NIM].
    # -------------------------------------------------------------
    nik_pattern = re.compile(r"\b(?:NIK|nik)\s*[:=]?\s*([0-9]{16})\b|\b([0-9]{16})\b")

    def replace_nik(match):
        value = match.group(1) or match.group(2)
        mapping[value] = "[NIK]"
        stats["nik"] += 1
        return "[NIK]"

    result = nik_pattern.sub(replace_nik, result)

    rekening_pattern = re.compile(
        r"\b(?:no\.?\s*rek(?:ening)?|rekening|norek|account)\s*[:=]?\s*([0-9][0-9\s\-]{7,18}[0-9])\b",
        re.IGNORECASE,
    )

    def replace_rekening(match):
        value = match.group(1)
        if len(re.sub(r"\D", "", value)) < 8:
            return match.group(0)
        mapping[value] = "[REKENING]"
        stats["rekening"] += 1
        return match.group(0).replace(value, "[REKENING]")

    result = rekening_pattern.sub(replace_rekening, result)

    # -------------------------------------------------------------
    # 5. NIM / NPM (Nomor Induk Mahasiswa)
    # Deteksi: Angka ≥ 8 digit (boleh dipisah spasi atau strip, misal 0048-5730-798 atau 41521010045)
    # Pengecualian: Nominal Rupiah (Rp ...), Tanggal/Tahun (2026), Nilai IPK (3,75 / 3.2)
    # -------------------------------------------------------------
    # Cari dengan konteks awalan NIM / NPM lebih dulu
    nim_labeled_pattern = re.compile(
        r"\b(NIM(?:\s+saya)?|NPM|nim|npm)\s*[:=]?\s*([0-9][0-9\s\-]{6,16}[0-9])\b"
    )
    def replace_nim_labeled(match):
        prefix = match.group(1)
        number_str = match.group(2)
        # Hitung jumlah digit murni
        digits = re.sub(r"\D", "", number_str)
        if len(digits) >= 8:
            mapping[number_str] = "[NIM]"
            stats["nim"] += 1
            return f"{prefix} [NIM]"
        return match.group(0)

    result = nim_labeled_pattern.sub(replace_nim_labeled, result)

    # -------------------------------------------------------------
    # 6. Nomor Telepon / WhatsApp
    # Pola: Awalan 08, +62, atau 62 diikuti 8-12 digit (bisa berspasi/strip)
    # -------------------------------------------------------------
    phone_pattern = re.compile(
        r"(?:(?:\+?62)|08)[0-9\s\-]{7,14}[0-9]"
    )
    for match in phone_pattern.finditer(result):
        candidate = match.group(0)
        digits = re.sub(r"\D", "", candidate)
        # Pastikan panjang digit telepon wajar (10-14 digit)
        if 9 <= len(digits) <= 14:
            if candidate not in mapping:
                mapping[candidate] = "[TELP]"
                stats["phone"] += 1
                result = result.replace(candidate, "[TELP]")

    # -------------------------------------------------------------
    # 7. Sisa NIM tanpa label (deret angka 8-12 digit beruntun yang bukan nominal/tanggal)
    # -------------------------------------------------------------
    raw_nim_pattern = re.compile(
        r"(?<!Rp\s)(?<!Rp)(?<![\d.,])\b(\d{8,12})\b(?![\d.,])"
    )
    for match in raw_nim_pattern.finditer(result):
        val = match.group(1)
        # Jangan sensor jika itu tahun (1990-2030)
        if len(val) == 4:
            continue
        if val not in mapping and "[TELP]" not in val:
            mapping[val] = "[NIM]"
            stats["nim"] += 1
            result = result.replace(val, "[NIM]")

    return MaskResult(text_masked=result, mapping=mapping, stats=stats)
