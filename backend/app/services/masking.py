import re
from dataclasses import dataclass, field
from typing import Dict, Any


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
    nama_pattern = re.compile(
        r"\b((?:[Nn]ama saya|[Aa]ku|[Nn]ama ku|a\.n\.)\s+)([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\b"
    )
    def replace_nama(match):
        prefix = match.group(1)
        name = match.group(2)
        mapping[name] = "[NAMA]"
        stats["nama"] += 1
        return f"{prefix}[NAMA]"

    result = nama_pattern.sub(replace_nama, result)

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
