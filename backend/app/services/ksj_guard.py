"""Guard KSJ deterministik (E-04).

Tujuan: kasus kekerasan/pelecehan/perundungan **tidak boleh** bergantung pada
keputusan probabilistik LLM atau model lokal. Guard ini berjalan sebelum
analisis LLM dan hasilnya tidak bisa diturunkan oleh komponen lain.

Latar belakang terukur: pada uji keluhan asli, "teman saya sering dipukul dan
dihina kakak tingkat" diprediksi DITMAWA (conf 0,995) oleh model lokal dan juga
DITMAWA oleh fallback heuristik — hanya flag `sensitive` dari LLM yang
menyelamatkannya. Leksikon lama juga tidak memuat "dipukul", "dihina",
"dikeroyok", "ditampar", "penyiksaan", "KDRT".

Desain dua tingkat agar presisi tetap terjaga:
- Tier A (kuat): istilah kekerasan fisik/seksual eksplisit -> langsung menandai.
- Tier B (lemah): istilah perundungan/tekanan (bully, dihina, diejek, intimidasi,
  dipaksa, ancaman) -> hanya menandai bila ada penanda konteks orang/tempat
  (senior, kakak tingkat, teman, oknum, di kelas, di organisasi, dst) supaya
  "saya dipaksa bayar UKT" tidak salah masuk PPKS.
- Negasi dekat ("saya tidak pernah ...", "bukan ...", "tanpa ...") menahan
  pencocokan pada jendela karakter terdekat.
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional

# --- Tier A: eksplisit, tidak butuh konteks tambahan -------------------------
TIER_A_TERMS = {
    "kekerasan_fisik": [
        "dipukul", "memukul", "dipukuli", "pukul", "ditampar", "menampar",
        "ditendang", "menendang", "dikeroyok", "pengeroyokan", "dicekik",
        "diseret", "dilempar barang", "penganiayaan", "dianiaya", "disiksa",
        "penyiksaan", "kekerasan fisik", "luka memar", "babak belur",
        "kekerasan dalam rumah tangga", "kdrt",
    ],
    "kekerasan_seksual": [
        "pelecehan seksual", "kekerasan seksual", "dilecehkan", "melecehkan",
        "pelecehan verbal", "pesan bernuansa seksual", "bernuansa seksual",
        "dicabuli", "mencabuli", "cabul", "pemerkosaan", "diperkosa",
        "memerkosa", "catcalling", "meraba", "meraba-raba", "asusila",
        "pemerasan seksual", "sextortion", "revenge porn", "kbgo",
        "kekerasan berbasis gender", "foto intim", "dipaksa berhubungan",
        "imbalan seksual", "menyentuh tubuh", "menyentuh bagian tubuh",
        "disentuh", "memegang tubuh", "meminta imbalan seksual",
        # Tambahan hasil uji holdout 2026-12-01 (E-09): sentuhan fisik tanpa izin
        "dipegang-pegang", "dipegang tubuhnya", "dipegang bagian tubuh",
        "dicolek", "meraba tubuh", "memeluk paksa", "dicium paksa",
    ],
    "ancaman": [
        "ancaman fisik", "diancam dibunuh", "mengancam akan", "diteror",
        "teror fisik", "diancam dipukul",
    ],
}

# --- Tier B: butuh penanda konteks -----------------------------------------
TIER_B_TERMS = {
    "perundungan": [
        "bully", "bullying", "perundungan", "dirundung", "merundung",
        "dihina", "menghina", "hinaan", "diejek", "ejekan", "dicemooh",
        "body shaming", "dikucilkan", "diintimidasi", "intimidasi",
        "dipaksa", "pemaksaan", "diancam", "ancaman", "ditekan",
        "diusilin", "diusik terus", "diganggu terus",
    ],
}

# Penanda konteks orang/tempat kampus untuk mengaktifkan Tier B
CONTEXT_PATTERNS = [
    r"\bsenior\b", r"\bkakak\s+tingkat\b", r"\bkating\b", r"\bjunior\b",
    r"\bdi\s+kelas\b", r"\bdi\s+kampus\b", r"\bdi\s+organisasi\b",
    r"\bdi\s+ormawa\b", r"\bdi\s+asrama\b", r"\bdi\s+lab\b",
    r"\b(teman|adik|kakak|oknum|pelaku|korban|mahasiswa|dosen)\b",
    r"\bkegiatan\s+orientasi\b", r"\b(ospek|maba|pembina)\b",
]

# Negasi dekat: menahan pencocokan bila muncul tepat sebelum istilah
NEGATION_PATTERNS = [
    r"\btidak\s+(pernah\s+)?(ada\s+)?$",
    r"\bbukan\s+$",
    r"\btanpa\s+$",
    r"\bgak\s+(pernah\s+)?(ada\s+)?$",
    r"\bnggak\s+(pernah\s+)?(ada\s+)?$",
]

NEGATION_WINDOW = 28  # karakter sebelum istilah yang diperiksa untuk negasi


def _compile(terms: List[str]) -> List[re.Pattern]:
    return [re.compile(r"(?<![a-z])" + re.escape(t).replace(r"\ ", r"\s+") + r"(?![a-z])") for t in terms]


_TIER_A = {cat: _compile(terms) for cat, terms in TIER_A_TERMS.items()}
_TIER_B = {cat: _compile(terms) for cat, terms in TIER_B_TERMS.items()}
_CONTEXT = [re.compile(p) for p in CONTEXT_PATTERNS]
_NEGATION = [re.compile(p) for p in NEGATION_PATTERNS]


@dataclass
class KSJDetection:
    """Hasil deteksi guard KSJ."""

    hit: bool = False
    tier: Optional[str] = None            # "A" (kuat) | "B" (butuh konteks)
    categories: List[str] = field(default_factory=list)
    matched: List[str] = field(default_factory=list)
    severity: str = "rendah"              # "sangat tinggi" | "tinggi" | "rendah"
    reason: str = ""

    def to_dict(self) -> dict:
        return {
            "hit": self.hit,
            "tier": self.tier,
            "categories": list(self.categories),
            "matched": list(self.matched),
            "severity": self.severity,
            "reason": self.reason,
        }


def _is_negated(text: str, start: int) -> bool:
    window = text[max(0, start - NEGATION_WINDOW):start]
    return any(p.search(window) for p in _NEGATION)


def detect_ksj(text: Optional[str]) -> KSJDetection:
    """Deteksi indikasi KSJ pada teks (idealnya `text_masked`).

    Aman untuk teks kosong/None. Tidak memanggil model atau layanan eksternal.
    """
    if not text or not text.strip():
        return KSJDetection()

    t = re.sub(r"\s+", " ", str(text).lower())

    matched: List[str] = []
    categories: List[str] = []

    # 1. Tier A — eksplisit
    for category, patterns in _TIER_A.items():
        for pat in patterns:
            for m in pat.finditer(t):
                if _is_negated(t, m.start()):
                    continue
                matched.append(m.group(0))
                if category not in categories:
                    categories.append(category)

    if matched:
        severity = "sangat tinggi" if "kekerasan_seksual" in categories else "tinggi"
        return KSJDetection(
            hit=True,
            tier="A",
            categories=categories,
            matched=sorted(set(matched)),
            severity=severity,
            reason="Istilah kekerasan/pelecehan eksplisit terdeteksi (Tier A).",
        )

    # 2. Tier B — hanya bila ada penanda konteks orang/tempat kampus
    has_context = any(p.search(t) for p in _CONTEXT)
    if not has_context:
        return KSJDetection()

    for category, patterns in _TIER_B.items():
        for pat in patterns:
            for m in pat.finditer(t):
                if _is_negated(t, m.start()):
                    continue
                matched.append(m.group(0))
                if category not in categories:
                    categories.append(category)

    if matched:
        return KSJDetection(
            hit=True,
            tier="B",
            categories=categories,
            matched=sorted(set(matched)),
            severity="tinggi",
            reason="Indikasi perundungan/tekanan dengan konteks orang/tempat kampus (Tier B).",
        )

    return KSJDetection()
