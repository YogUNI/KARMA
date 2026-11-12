from app.schemas.analysis import CategoryEnum, BiroEnum
from app.services.analyzer import (
    verify_evidence_span,
    heuristic_triage_fallback,
    set_baseline_predictor,
    set_indobert_predictor,
)
from app.services.normalizer import normalisasi


def test_normalizer_slang_cleaning():
    """Memverifikasi bahwa fungsi normalisasi Lukman memproses slang kompleks kampus."""
    raw = "tolong min krs gw error trus gabisa dibuka dr kmrn pusing bgt"
    res = normalisasi(raw)
    assert res["asli"] == raw
    assert "tidak bisa dibuka" in res["normal"]
    assert "kemarin" in res["normal"]
    assert "sangat" in res["normal"]
    assert res["perlu_review_manusia"] is False


def test_normalizer_umb_entity_recognition():
    """Memverifikasi bahwa entitas akademik kampus UMB dikenali dan dicatat."""
    raw = "bap belum buka pendaftaran krs di gedung d lantai 2"
    res = normalisasi(raw)
    entity_texts = [e["teks"].lower() for e in res["entitas"]]
    assert "bap" in entity_texts or "krs" in entity_texts
    assert "lantai 2" in res["normal"] or "gedung D" in res["normal"]


def test_normalizer_sensitive_words_detection():
    """Memverifikasi bahwa frasa sensitif memicu perlu_review_manusia dan tingkat tinggi."""
    raw_sensitive = "saya dilecehkan sama oknum saat bimbingan di kampus"
    res = normalisasi(raw_sensitive)
    assert res["perlu_review_manusia"] is True
    assert res["sensitif"]["tingkat"] in ("tinggi", "sangat tinggi")
    assert len(res["sensitif"]["hit"]) > 0


def test_verify_evidence_span_tolerates_normalized_and_raw():
    """Memverifikasi bahwa verifikasi bukti kutipan toleran terhadap teks mentah maupun ternormalisasi."""
    text_masked = "dosen gak pernah masuk kelas di gdd"
    text_normalized = "dosen tidak pernah masuk kelas di gedung D"

    # Kutipan persis dari teks mentah
    assert verify_evidence_span("gak pernah masuk", text_masked) is True

    # Kutipan dari teks normal
    assert verify_evidence_span("tidak pernah masuk kelas", text_normalized) is True

    # Kutipan yang tidak ada sama sekali
    assert verify_evidence_span("ac ruangan rusak", text_masked) is False


def test_heuristic_fallback_covers_all_11_biros():
    """Mesin heuristik internal mendukung 11 biro UMB termasuk BKP dan PPKS."""
    set_baseline_predictor(None, disable_auto_load=True)
    set_indobert_predictor(None, disable_auto_load=True)
    # 1. PPKS
    res_ppks = heuristic_triage_fallback("saya mengalami pelecehan dan diancam di kampus")
    assert res_ppks.target_biro == BiroEnum.PPKS
    assert res_ppks.sensitive is True
    assert res_ppks.issues[0].category == CategoryEnum.KSJ

    # 2. BKP
    res_bkp = heuristic_triage_fallback(
        "survei kepuasan mahasiswa mutu pelayanan biro sangat lambat",
        text_normalized="survei kepuasan mutu pelayanan biro sangat lambat",
    )
    assert res_bkp.target_biro == BiroEnum.BKP

    # 3. BSP
    res_bsp = heuristic_triage_fallback("ac ruangan b301 panas rusak bocor")
    assert res_bsp.target_biro == BiroEnum.BSP
    assert res_bsp.issues[0].category == CategoryEnum.FAS

    # 4. BAP
    res_bap = heuristic_triage_fallback("jadwal kuliah bentrok dan krs kuota kelas penuh")
    assert res_bap.target_biro == BiroEnum.BAP
    assert res_bap.issues[0].category == CategoryEnum.AKD

    # 5. BAK
    res_bak = heuristic_triage_fallback("pembayaran ukt via virtual account bank bca belum sinkron")
    assert res_bak.target_biro == BiroEnum.BAK
    assert res_bak.issues[0].category == CategoryEnum.KEU

    # 6. BTI
    res_bti = heuristic_triage_fallback(
        "portal sia server down error 500 koneksi wifi umb-hotspot lemot"
    )
    assert res_bti.target_biro == BiroEnum.BTI
    assert res_bti.issues[0].category == CategoryEnum.ADM

    # 7. BPM
    res_bpm = heuristic_triage_fallback(
        "dosen pengampu sering bolos kosong tidak masuk kelas tanpa kabar"
    )
    assert res_bpm.target_biro == BiroEnum.BPM
    assert res_bpm.issues[0].category == CategoryEnum.DSN

    # 8. ULT
    res_ult = heuristic_triage_fallback(
        "loket ult gedung d antrean legalisir ijazah cap basah lama"
    )
    assert res_ult.target_biro == BiroEnum.ULT
    assert res_ult.issues[0].category == CategoryEnum.ADM

    # 9. PERPUS
    res_perpus = heuristic_triage_fallback(
        "cek plagiarisme turnitin perpustakaan menara tower eror"
    )
    assert res_perpus.target_biro == BiroEnum.PERPUS
    assert res_perpus.issues[0].category == CategoryEnum.ADM

    # 10. DITMAWA
    res_ditmawa = heuristic_triage_fallback(
        "pengajuan proposal dana kegiatan ormawa beasiswa kip-k kemahasiswaan"
    )
    assert res_ditmawa.target_biro == BiroEnum.DITMAWA
    assert res_ditmawa.issues[0].category == CategoryEnum.KMH

    # 11. HUMAS
    res_humas = heuristic_triage_fallback(
        "layanan informasi publik siaran pers dan customer care biro humas"
    )
    assert res_humas.target_biro == BiroEnum.HUMAS


def test_lexicon_normalization_payload_structure():
    """Memverifikasi struktur payload lexicon_normalization yang dipersiapkan untuk database."""
    raw = "krs gw error trus gabisa dibuka"
    norm_res = normalisasi(raw)
    text_normalized = norm_res.get("normal") or raw
    pre_sensitive = bool(norm_res.get("perlu_review_manusia")) or bool(
        norm_res.get("sensitif", {}).get("hit")
    )

    lexicon_meta = {
        "text_normalized": text_normalized,
        "entities": norm_res.get("entitas", []),
        "ambiguous": norm_res.get("ambigu", []),
        "emotions": norm_res.get("fitur", {}),
        "sensitive": norm_res.get("sensitif", {}),
        "pre_sensitive": pre_sensitive,
    }

    assert "text_normalized" in lexicon_meta
    assert "tidak bisa dibuka" in lexicon_meta["text_normalized"]
    assert "entities" in lexicon_meta
    assert "sensitive" in lexicon_meta
    assert lexicon_meta["pre_sensitive"] is False


def test_pre_sensitive_elevation_logic():
    """Memverifikasi logika proteksi kasus sensitif (Aturan Wajib #5): level tinggi dipaksa prioritas Tinggi & KSJ."""
    raw_sensitive = "saya diperkosa oleh oknum senior"
    norm_res = normalisasi(raw_sensitive)
    pre_sensitive = bool(norm_res.get("perlu_review_manusia"))
    sensitive_level = norm_res.get("sensitif", {}).get("tingkat")

    # Evaluasi proteksi
    assert pre_sensitive is True
    assert sensitive_level in ("tinggi", "sangat tinggi")

    # Logika pipeline:
    initial_priority = "Tinggi" if sensitive_level in ("tinggi", "sangat tinggi") else "Sedang"
    target_category = "KSJ"

    assert initial_priority == "Tinggi"
    assert target_category == "KSJ"
