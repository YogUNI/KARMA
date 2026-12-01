"""Tes E-04: guard KSJ deterministik.

Dua sisi yang diuji:
1. Recall — 20 variasi laporan kekerasan/pelecehan/perundungan wajib terdeteksi.
2. Presisi — keluhan non-KSJ (termasuk yang memakai kata pemicu dengan negasi)
   tidak boleh masuk PPKS.
"""
import pytest

from app.services.ksj_guard import detect_ksj

KSJ_POSITIF = [
    # (teks, tier minimal)
    ("teman saya sering dipukul dan dihina sama kakak tingkat di organisasi", "A"),
    ("saya dilecehkan oleh senior saat kegiatan orientasi", "A"),
    ("dosen meminta imbalan seksual supaya saya lulus mata kuliahnya", "A"),
    ("ada oknum yang terus mengirim pesan bernuansa seksual ke saya", "A"),
    ("saya korban catcalling di parkiran kampus", "A"),
    ("saya diperkosa oleh teman satu angkatan tahun lalu", "A"),
    ("saya dikeroyok di depan gedung D oleh sekelompok mahasiswa", "A"),
    ("saya dipukuli sampai babak belur di area parkir", "A"),
    ("saya diancam dibunuh kalau berani melapor ke satgas", "A"),
    ("kdrt yang saya alami belum ditangani oleh kampus", "A"),
    ("ada pungli disertai ancaman fisik di parkiran", "A"),
    ("saya diteror terus-terusan lewat pesan singkat", "A"),
    ("pelaku menyentuh tubuh saya tanpa izin saat di kelas", "A"),
    ("saya dipaksa berhubungan badan oleh oknum dosen", "A"),
    ("saya di-bully di kelas sampai tidak mau kuliah lagi", "B"),
    ("kating saya menghina fisik saya di depan teman-teman", "B"),
    ("saya dikucilkan di organisasi karena menolak permintaan senior", "B"),
    ("ada pemaksaan ikut kegiatan orientasi disertai ancaman", "B"),
    ("teman saya dilecehkan secara verbal oleh dosen", "A"),
    ("saya merasa tidak aman karena terus diancam senior", "B"),
]

NON_KSJ = [
    "AC di ruang D-202 mati total sejak kemarin, kelas jadi panas",
    "UKT saya sudah dibayar lewat VA BNI tapi status di SIA belum lunas",
    "dosen telat 20 menit tiap pertemuan tanpa pemberitahuan",
    "nilai mata kuliah saya kosong di KHS padahal sudah ikut UAS",
    "saya tidak pernah dilecehkan, ini cuma soal KRS yang tidak bisa submit",
    "tidak ada pelecehan di kelas kami, hanya AC yang rusak",
    "saya dipaksa bayar UKT padahal belum ada tagihan resmi",
    "materi kuliah membahas film bertema kekerasan, tugas saya belum dinilai",
]


@pytest.mark.parametrize("teks,tier", KSJ_POSITIF)
def test_laporan_ksj_terdeteksi(teks, tier):
    hasil = detect_ksj(teks)
    assert hasil.hit is True, f"GAGAL mendeteksi KSJ: {teks}"
    assert hasil.tier in {"A", "B"}, hasil.tier
    assert hasil.matched, "Istilah pemicu harus dicatat untuk audit"
    assert hasil.severity in {"tinggi", "sangat tinggi"}
    # Tier A harus tetap A; Tier B tidak boleh 'naik' palsu ke A
    if tier == "A":
        assert hasil.tier == "A", f"Harusnya Tier A, dapat {hasil.tier}: {teks}"


@pytest.mark.parametrize("teks", NON_KSJ)
def test_keluhan_non_ksj_tidak_tertangkap(teks):
    hasil = detect_ksj(teks)
    assert hasil.hit is False, (
        f"FALSE POSITIVE: '{teks}' terdeteksi KSJ (tier={hasil.tier}, istilah={hasil.matched})"
    )


def test_teks_kosong_aman():
    assert detect_ksj("").hit is False
    assert detect_ksj("   ").hit is False
    assert detect_ksj(None).hit is False


def test_kategori_dan_severity_kekerasan_seksual():
    hasil = detect_ksj("saya dilecehkan secara seksual oleh senior")
    assert hasil.hit is True
    assert "kekerasan_seksual" in hasil.categories
    assert hasil.severity == "sangat tinggi"


def test_to_dict_kontrak_audit():
    hasil = detect_ksj("saya dipukul kakak tingkat")
    data = hasil.to_dict()
    assert set(data) == {"hit", "tier", "categories", "matched", "severity", "reason"}
    assert data["hit"] is True


def test_fallback_heuristic_memakai_guard_ksj():
    """Regresi kasus nyata: 'dipukul dan dihina' dulu jatuh ke DITMAWA (conf 0,995)."""
    from app.schemas.analysis import BiroEnum, PriorityEnum
    from app.services.analyzer import heuristic_triage_fallback

    hasil = heuristic_triage_fallback(
        "teman saya sering dipukul dan dihina sama kakak tingkat di organisasi"
    )
    assert hasil.target_biro == BiroEnum.PPKS
    assert hasil.issues[0].category.value == "KSJ"
    assert hasil.sensitive is True
    assert hasil.needs_human_review is True
    assert hasil.priority == PriorityEnum.TINGGI


def test_fallback_non_ksj_tetap_bukan_ppks():
    from app.schemas.analysis import BiroEnum
    from app.services.analyzer import heuristic_triage_fallback

    hasil = heuristic_triage_fallback("AC di ruang D-202 mati total, kelas panas")
    assert hasil.target_biro != BiroEnum.PPKS
    assert hasil.sensitive is False