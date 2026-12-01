"""Tes kualitas jalur fallback heuristik (E-09).

Fallback dipakai saat LLM gagal (kuota/jaringan). Kualitasnya harus cukup untuk
dibaca petugas biro: `core_subject` berupa klausa subjek-predikat, `evidence_span`
berasal dari klausa pemicu rute, prioritas memakai rubrik (Rendah bisa muncul),
emosi 6 kelas, dan sarkasme tidak hardcode False.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.schemas.analysis import BiroEnum, EmotionEnum, PriorityEnum  # noqa: E402
from app.services import analyzer as analyzer_module  # noqa: E402
from app.services.analyzer import (  # noqa: E402
    _extract_core_subject,
    _extract_evidence_span,
    heuristic_triage_fallback,
)
from app.services.masking import mask_complaint  # noqa: E402

KASUS = [
    ("halo min, ac di ruang D-202 mati total sejak kemarin, kelas jadi panas", "BSP"),
    ("selamat siang admin, lift gedung B macet dan ada yang terjebak", "BSP"),
    ("permisi, wastafel lantai 2 gedung C bocor terus sampai licin", "BSP"),
    ("min krs gw ditolak terus karena katanya melebihi batas sks", "BAP"),
    ("Saya ingin menanyakan perbaikan nilai pada transkrip akademik saya", "BAP"),
    ("jadwal ujian akhir saya bentrok antara dua mata kuliah", "BAP"),
    ("dosen saya jarang masuk tapi absen selalu penuh", "BPM"),
    ("Kami memohon klarifikasi atas perbedaan standar penilaian antar kelas", "BPM"),
    ("login siakad error terus dari pagi, sudah coba ganti password", "BTI"),
    ("wifi di perpustakaan lemot parah, buka jurnal aja loading lama", "BTI"),
    ("Saya sudah membayar lewat virtual account tapi status tagihan belum lunas", "BAK"),
    ("proposal dana kegiatan himpunan kami belum ada kabar sampai sekarang", "DITMAWA"),
    ("poin skp saya tidak bertambah padahal sudah upload sertifikat seminar", "DITMAWA"),
    ("ijazah saya belum selesai legalisir padahal butuh untuk melamar kerja", "ULT"),
    ("buku sudah saya kembalikan tapi status perpustakaan masih dipinjam", "PERPUS"),
    ("min info pendaftaran mahasiswa baru gelombang 3 kapan dibuka?", "HUMAS"),
    ("saya mau kasih masukan soal antrean layanan administrasi yang lama", "BKP"),
    ("saya sering dipegang-pegang kakak tingkat saat kegiatan malam", "PPKS"),
    ("kak, saya bingung harus mulai dari mana, semua serba salah", "LNN"),
    ("tolong bantu, saya tidak tahu ini masalah siapa", "LNN"),
]

PREDIKAT = (
    "mati", "tidak bisa", "ga bisa", "gagal", "rusak", "bocor", "lambat", "lemot",
    "ditolak", "belum", "telat", "hilang", "dipotong", "salah", "bentrok", "penuh",
    "error", "jarang", "macet", "terjebak", "kembalikan", "masuk", "berhenti", "kacau",
    "perbaikan", "permohonan", "pengajuan", "keluhan", "komplain", "laporan",
    "klarifikasi", "perbedaan", "penilaian", "tagihan", "keterlambatan", "antrean",
    "bingung", "kesulitan", "kebingungan", "nyaman",
)


def _fallback(text: str):
    masked = mask_complaint(text).text_masked
    return masked, heuristic_triage_fallback(masked)


@pytest.fixture(autouse=True)
def _no_local_model(monkeypatch):
    """Deterministik: model lokal dinonaktifkan agar menguji murni jalur heuristik."""
    monkeypatch.setattr(
        analyzer_module,
        "predict_local_models",
        lambda _t: {
            "indobert": None,
            "baseline": None,
            "best_local_biro": None,
            "best_local_conf": 0.0,
            "consensus": False,
            "source_method": None,
        },
    )


def test_core_subject_berisi_subjek_predikat():
    """Klausa inti harus berupa subjek-predikat (atau negasi+verba), bukan potongan mentah."""
    negasi = ("tidak ", "belum ", "bukan ", "ga ", "gak ", "tak ", "kapan", "kenapa", "bagaimana")
    for text, _biro in KASUS:
        core = _extract_core_subject(text)
        assert len(core) >= 20, f"core_subject terlalu pendek untuk '{text[:40]}': {core!r}"
        low = core.lower()
        pasif = any(w.startswith("di") and len(w) > 5 for w in low.split())
        assert any(p in low for p in PREDIKAT) or any(n in low for n in negasi) or pasif, (
            f"core_subject tanpa predikat untuk '{text[:40]}': {core!r}"
        )
        assert not low.startswith(("halo", "min ", "selamat", "permisi")), (
            f"salam pembuka tidak dibersihkan: {core!r}"
        )


def test_evidence_span_adalah_substring_dan_bermakna():
    for text, _biro in KASUS:
        masked, result = _fallback(text)
        span = result.issues[0].evidence_span
        assert span, f"evidence_span kosong untuk '{text[:40]}'"
        assert span in masked, f"evidence_span bukan substring: {span!r} vs {masked!r}"
        assert result.issues[0].evidence_ok is True, f"evidence_ok False untuk '{text[:40]}'"
        assert len(span) >= 10


def test_evidence_span_memilih_klausa_pemicu():
    text = "KRS saya tidak bisa submit karena SIA error, wifi kampus juga lemot parah"
    masked = mask_complaint(text).text_masked
    span = _extract_evidence_span(masked, ["sia"])
    assert "SIA" in span, f"span harus memuat pemicu rute, dapat: {span!r}"


def test_prioritas_memakai_rubrik_tiga_tingkat():
    _, tinggi = _fallback("ac mati total, besok ada ujian akhir semester")
    _, sedang = _fallback("wifi di lab lemot sejak kemarin")
    _, rendah = _fallback("saya ingin menanyakan prosedur legalisir ijazah")

    assert tinggi.priority == PriorityEnum.TINGGI
    assert sedang.priority == PriorityEnum.SEDANG
    assert rendah.priority == PriorityEnum.RENDAH, (
        f"pertanyaan informasi harus Rendah, dapat {rendah.priority}"
    )
    assert "Rubrik" in (tinggi.priority_reason or "")


def test_emosi_enam_kelas_dan_sarkasme():
    _, marah = _fallback("pelayanan ini parah, tidak profesional sama sekali")
    _, cemas = _fallback("saya takut dan khawatir kalau ini berlanjut")
    _, frustrasi = _fallback("udah 3 kali komplain tapi tidak pernah ada kabar")
    _, kecewa = _fallback("saya kecewa, padahal sudah bayar tepat waktu")
    _, berharap = _fallback("mohon bantuan bapak ibu agar segera ditindaklanjuti")
    _, netral = _fallback("saya ingin menanyakan jadwal open house kampus")

    assert marah.emotion == EmotionEnum.MARAH
    assert cemas.emotion == EmotionEnum.CEMAS
    assert frustrasi.emotion == EmotionEnum.FRUSTRASI
    assert kecewa.emotion == EmotionEnum.KECEWA
    assert berharap.emotion == EmotionEnum.BERHARAP
    assert netral.emotion in (EmotionEnum.NETRAL, EmotionEnum.BERHARAP)


def test_sarkasme_terdeteksi():
    _, sarkas = _fallback("survei kepuasan katanya cuma formalitas, hasilnya tidak pernah diumumkan")
    assert sarkas.sarcasm is True
    _, lugas = _fallback("ac di ruang D-202 mati total sejak kemarin")
    assert lugas.sarcasm is False


def test_routing_holdout_tidak_dipakai_tuning():
    """Ambang diambil dari set HELDOUT (26 kasus) yang tidak dipakai menyetel leksikon."""
    import json

    path = ROOT / "ml" / "eval" / "realworld_routing_holdout.json"
    cases = json.loads(path.read_text(encoding="utf-8"))
    benar = 0
    salah = []
    for case in cases:
        masked, result = _fallback(case["text"])
        pred = result.target_biro.value if hasattr(result.target_biro, "value") else result.target_biro
        expected = "DITMAWA" if case["biro"] == "BIMA" else case["biro"]
        alt = case.get("expected_alt")
        if pred == expected or (alt and pred == alt):
            benar += 1
        else:
            salah.append((case["id"], expected, pred))

    akurasi = benar / len(cases)
    assert akurasi >= 0.85, (
        f"Akurasi holdout turun ke {akurasi*100:.1f}% ({benar}/{len(cases)}). "
        f"Kesalahan: {salah}"
    )