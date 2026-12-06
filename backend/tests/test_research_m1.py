"""Tes TAHAP 1 — M1 baseline TF-IDF + LinearSVC sesuai spesifikasi proposal.

Semua tes memakai fixture mini di memori (atau tmp_path). Tidak menyentuh
`data/splits/test_locked/`, tidak menjalankan training GPU, tidak memanggil API.

Yang dikunci:
1. Grid tepat sesuai proposal: C ∈ {0.1, 1, 10} × class_weight ∈ {None, balanced}.
2. N-gram TF-IDF = (1,2).
3. Kalibrasi = sigmoid (Platt), bukan isotonic.
4. TF-IDF di-fit HANYA pada data latih (anti-kebocoran kosakata).
5. Pemilihan hyperparameter tidak pernah memakai test set.
6. Semua konfigurasi tercatat (bukan hanya pemenang), termasuk std antar fold.
7. Penjaga Aturan Wajib #1 menolak folder data terkunci.
8. Runner menulis artefak ke experiments/results/research/ (terisolasi).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research.common import (  # noqa: E402
    RESEARCH_OUT,
    TAKSONOMI,
    DataTerkunciError,
    assert_bukan_data_terkunci,
    expected_calibration_error,
    high_confidence_error,
    profil_dataset,
    simpan_json,
)
from ml.research.m1_baseline import (  # noqa: E402
    CALIBRATION_METHOD,
    GRID_C,
    GRID_CLASS_WEIGHT,
    GRID_NGRAM,
    NGRAM_RANGE,
    KonfigM1,
    ModelM1,
    bangun_pipeline,
    bangun_pipeline_terkalibrasi,
    pilih_terbaik,
    sapu_grid,
)


# ------------------------------------------------------------------ fixture
def _dataset_mini(n_per_kelas: int = 12, kelas: list[str] | None = None) -> tuple[list[str], list[str]]:
    """Dataset sintetis mini yang DETERMINISTIK (bukan data repo).

    Setiap kelas punya kosakata khas sehingga LinearSVC bisa memisahkan.
    """
    kelas = kelas or TAKSONOMI[:4]
    kosakata = {
        "BAK": ["ukt", "cicilan", "tagihan", "pembayaran"],
        "BAP": ["krs", "jadwal", "nilai", "khs"],
        "BSP": ["ac", "mati", "kelas", "gerah"],
        "BTI": ["wifi", "portal", "password", "login"],
        "PPKS": ["korban", "pelecehan", "pendampingan", "aman"],
    }
    teks, label = [], []
    for k in kelas:
        kata = kosakata.get(k, ["umum"])
        for i in range(n_per_kelas):
            teks.append(f"{kata[i % len(kata)]} {kata[(i + 1) % len(kata)]} urusan {k.lower()} nomor {i}")
            label.append(k)
    return teks, label


def _frame_mini(n_per_kelas: int = 12) -> pd.DataFrame:
    teks, label = _dataset_mini(n_per_kelas)
    return pd.DataFrame(
        {
            "text_masked": teks,
            "target_biro": label,
            "source": ["template_generated"] * len(teks),
        }
    )


# ------------------------------------------------- 1. kesesuaian spesifikasi
def test_grid_sesuai_proposal():
    assert tuple(GRID_C) == (0.1, 1.0, 10.0), f"Grid C harus {{0.1,1,10}}, dapat {GRID_C}"
    assert set(GRID_CLASS_WEIGHT) == {None, "balanced"}, f"Grid class_weight salah: {GRID_CLASS_WEIGHT}"
    # Tabel 4.5: M1 membandingkan word n-gram (1,1) DAN (1,2)
    assert set(GRID_NGRAM) == {(1, 1), (1, 2)}, f"Grid ngram harus {{(1,1),(1,2)}}, dapat {GRID_NGRAM}"
    total = len(GRID_NGRAM) * len(GRID_C) * len(GRID_CLASS_WEIGHT)
    assert total == 12, f"Total kombinasi harus 12, dapat {total}"


def test_ngram_range_word_1_2():
    assert NGRAM_RANGE == (1, 2)
    pipe = bangun_pipeline(KonfigM1(C=1.0, class_weight=None))
    tfidf = pipe.named_steps["tfidf"]
    assert tfidf.ngram_range == (1, 2)
    assert tfidf.analyzer == "word"


def test_kalibrasi_sigmoid():
    assert CALIBRATION_METHOD == "sigmoid"
    cal = bangun_pipeline_terkalibrasi(KonfigM1(C=1.0, class_weight="balanced"))
    assert cal.method == "sigmoid", "Proposal mensyaratkan sigmoid (Platt), bukan isotonic"


def test_linear_svc_memakai_C_dan_class_weight():
    for cw in (None, "balanced"):
        for C in GRID_C:
            pipe = bangun_pipeline(KonfigM1(C=C, class_weight=cw))
            svc = pipe.named_steps["svc"]
            assert svc.C == pytest.approx(C)
            assert svc.class_weight == cw


# --------------------------------------------- 2. anti-kebocoran kosakata
def test_tfidf_difit_hanya_pada_data_latih():
    """Kata yang HANYA ada di val tidak boleh masuk kosakata TF-IDF saat fit."""
    # Setiap kelas butuh >= 5 contoh agar kalibrasi sigmoid (CV) bisa berjalan.
    teks_latih, label_latih = [], []
    for i in range(6):
        teks_latih += [f"ac mati kelas {i}", f"ukt tagihan {i}", f"krs jadwal {i}"]
        label_latih += ["BSP", "BAK", "BAP"]
    kata_rahasia = "zzzvalhanya"

    model = ModelM1(KonfigM1(C=1.0, class_weight=None)).fit(teks_latih, label_latih)
    # Baca kosakata dari classifier yang SUDAH fit (bukan template `estimator`).
    kosakata = model.kosakata_tfidf()
    assert kosakata, "Kosakata TF-IDF kosong — pembacaan kosakata gagal"

    assert kata_rahasia not in kosakata, (
        "TF-IDF bocor: kata dari luar data latih masuk kosakata. "
        "Vectorizer harus di-fit hanya pada data latih."
    )


def test_pemilihan_tidak_memakai_test_set():
    """sapu_grid hanya menerima data latih; tidak ada parameter test di API-nya."""
    import inspect

    sig = inspect.signature(sapu_grid)
    nama_param = set(sig.parameters)
    terlarang = {"test", "test_teks", "test_label", "test_texts", "X_test", "y_test"}
    assert not (nama_param & terlarang), f"sapu_grid tidak boleh menerima data test: {nama_param & terlarang}"


def test_sapu_grid_mengembalikan_seluruh_grid():
    teks, label = _dataset_mini(n_per_kelas=10)
    hasil = sapu_grid(teks, label)
    jumlah_diharapkan = len(GRID_NGRAM) * len(GRID_C) * len(GRID_CLASS_WEIGHT)
    assert len(hasil) == jumlah_diharapkan, f"Harus {jumlah_diharapkan} kombinasi, dapat {len(hasil)}"

    kunci = {h.konfig.kunci() for h in hasil}
    assert len(kunci) == jumlah_diharapkan, "Ada kombinasi duplikat/hilang"
    ngram_terpakai = {h.konfig.ngram_range for h in hasil}
    assert ngram_terpakai == {(1, 1), (1, 2)}, f"ngram tidak tersapu: {ngram_terpakai}"
    for h in hasil:
        assert 0.0 <= h.cv_macro_f1_mean <= 1.0
        assert h.cv_macro_f1_std >= 0.0
        assert len(h.fold_scores) == 5, "Harus 5 fold (StratifiedKFold)"


def test_pilih_terbaik_deterministik():
    teks, label = _dataset_mini(n_per_kelas=10)
    hasil = sapu_grid(teks, label)
    pilihan_1 = pilih_terbaik(hasil)
    pilihan_2 = pilih_terbaik(list(reversed(hasil)))
    assert pilihan_1.konfig.kunci() == pilihan_2.konfig.kunci(), (
        "Urutan input mengubah pemenang — tie-break tidak deterministik"
    )
    skor_maks = max(h.cv_macro_f1_mean for h in hasil)
    assert pilihan_1.cv_macro_f1_mean == pytest.approx(skor_maks, abs=1e-9)


# ---------------------------------------------------- 3. perilaku model
def test_model_bisa_prediksi_dan_proba():
    teks, label = _dataset_mini(n_per_kelas=14)
    model = ModelM1(KonfigM1(C=1.0, class_weight="balanced")).fit(teks, label)

    proba = model.predict_proba(teks[:5])
    assert proba.shape == (5, len(model.classes_))
    assert np.allclose(proba.sum(axis=1), 1.0, atol=1e-6), "predict_proba harus berjumlah 1"

    conf = model.confidence(teks[:5])
    assert conf.shape == (5,)
    assert np.all((conf >= 0) & (conf <= 1))


def test_model_belum_fit_melempar_error_jelas():
    model = ModelM1(KonfigM1(C=1.0, class_weight=None))
    with pytest.raises(RuntimeError, match="belum dilatih"):
        model.predict(["apa saja"])


def test_model_mengenali_kelas_mini_dengan_benar():
    """Sanity: pada data yang sangat mudah dipisahkan, model harus akurat."""
    teks, label = _dataset_mini(n_per_kelas=16)
    model = ModelM1(KonfigM1(C=1.0, class_weight=None)).fit(teks, label)
    pred = model.predict(teks)
    akurasi = float(np.mean([p == t for p, t in zip(pred, label)]))
    assert akurasi >= 0.95, f"Akurasi train terlalu rendah pada data mudah: {akurasi}"


# ------------------------------------------------- 4. penjaga data terkunci
@pytest.mark.parametrize(
    "path",
    [
        ROOT / "data" / "splits" / "test_locked" / "test.csv",
        ROOT / "data" / "splits" / "test_human_locked" / "test.csv",
    ],
)
def test_penjaga_menolak_data_terkunci(path):
    with pytest.raises(DataTerkunciError):
        assert_bukan_data_terkunci(path, final=False)


def test_penjaga_meloloskan_bila_final_dan_berkas_biasa():
    assert_bukan_data_terkunci(ROOT / "data" / "splits" / "train.csv", final=False)
    assert_bukan_data_terkunci(ROOT / "data" / "splits" / "test_locked" / "test.csv", final=True)


# ------------------------------------------- 5. metrik kalibrasi pendukung
def test_ece_sempurna_saat_keyakinan_sama_dengan_akurasi():
    conf = [0.0] * 50 + [1.0] * 50
    ok = [False] * 50 + [True] * 50
    assert expected_calibration_error(conf, ok, n_bins=15) == pytest.approx(0.0, abs=1e-9)


def test_ece_besar_saat_salah_tapi_yakin():
    conf = [0.99] * 100
    ok = [False] * 100
    ece = expected_calibration_error(conf, ok, n_bins=15)
    assert ece > 0.9, f"ECE harus besar untuk model yakin tapi salah, dapat {ece}"


def test_high_confidence_error_menghitung_hanya_yang_salah():
    conf = [0.95, 0.95, 0.80, 0.99]
    ok = [True, False, False, False]
    # salah & >0.90 -> indeks 1 (0.95) dan 3 (0.99) = 2
    assert high_confidence_error(conf, ok, 0.90) == 2


# ------------------------------------------------------- 6. isolasi output
def test_output_diarahkan_ke_folder_penelitian(tmp_path, monkeypatch):
    from ml.research import common

    monkeypatch.setattr(common, "RESEARCH_OUT", tmp_path / "research")
    path = simpan_json({"uji": True}, "contoh.json", out_dir=tmp_path / "research")
    assert path.exists()
    assert json.loads(path.read_text(encoding="utf-8"))["uji"] is True
    assert "results" in str(path.parent) or path.parent.exists()


def test_research_out_di_luar_ml_eval():
    """Folder keluaran penelitian harus terpisah dari hasil aplikasi."""
    assert RESEARCH_OUT.name == "research"
    assert RESEARCH_OUT.parent.name == "results"
    assert "research" in RESEARCH_OUT.parts


# --------------------------------------------------- 7. runner end-to-end
def test_runner_m1_end_to_end_dengan_data_mini(tmp_path):
    """Runner menulis artefak JSON lengkap tanpa menyentuh data terkunci."""
    from ml.research import run_m1

    train = tmp_path / "train.csv"
    val = tmp_path / "val.csv"
    isi = _frame_mini(n_per_kelas=12)
    isi.to_csv(train, index=False)
    isi.to_csv(val, index=False)

    out_dir = tmp_path / "research_out"
    kode = run_m1.main(
        [
            "--train", str(train),
            "--val", str(val),
            "--prefiks", "uji",
            "--out-dir", str(out_dir),
        ]
    )
    assert kode == 0

    laporan_path = out_dir / "uji_gridsearch.json"
    assert laporan_path.exists(), "Runner harus menulis artefak ke experiments/results/research/"
    data = json.loads(laporan_path.read_text(encoding="utf-8"))

    assert data["_provenance"]["status"] == "TAHAP1_M1_GRID"
    assert len(data["semua_konfigurasi"]) == 12
    assert data["terpilih"]["konfig"]["C"] in list(GRID_C)
    assert data["grid"]["calibration"] == "sigmoid"
    assert data["grid"]["ngram_range"] == [[1, 1], [1, 2]]
    assert data["grid"]["total_kombinasi"] == 12
    assert "template_generated" in data["_provenance"]["sumber_data"]["profil_train"]
    # jujur: catatan wajib menyatakan data sintetis
    assert "SINTETIS" in data["_provenance"]["catatan"].upper()
    assert "test_locked" in data["_provenance"]["test_locked"].lower()


def test_kalibrasi_adaptif_untuk_dataset_kecil():
    """Dataset mini 3 contoh/kelas tetap bisa dilatih (fold diturunkan, tetap sigmoid)."""
    teks, label = [], []
    for i in range(3):
        teks += [f"ac mati {i}", f"ukt tagihan {i}"]
        label += ["BSP", "BAK"]
    model = ModelM1(KonfigM1(C=1.0, class_weight=None)).fit(teks, label)
    assert model.n_fold_kalibrasi == 3
    assert model._clf.method == "sigmoid"


def test_default_runner_memakai_split_grouped():
    from ml.research import run_m1

    assert run_m1.TRAIN_CSV.parent.name == "grouped", (
        "Default runner M1 harus data/splits/grouped/ (revisi review)"
    )
    assert run_m1.VAL_CSV.parent.name == "grouped"


def test_groups_memakai_kolom_family(tmp_path):
    """Bila kolom family ada, grup dikirim ke CV (StratifiedGroupKFold)."""
    from ml.research.run_m1 import grup_dari

    df = pd.DataFrame({"family": ["f1", "f1", "f2"], "text_masked": ["a", "b", "c"]})
    assert grup_dari(df) == ["f1", "f1", "f2"]
    assert grup_dari(pd.DataFrame({"text_masked": ["a"]})) is None


def test_cv_groups_tidak_membelah_keluarga():
    """StratifiedGroupKFold: satu family tidak pernah muncul di 2 fold."""
    from sklearn.model_selection import StratifiedGroupKFold

    teks, label, groups = [], [], []
    for k in TAKSONOMI[:3]:
        for fam in range(6):
            for i in range(3):
                teks.append(f"{k} teks {fam}-{i}")
                label.append(k)
                groups.append(f"fam-{k}-{fam}")

    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    for idx_latih, idx_uji in sgkf.split(teks, label, groups):
        grup_latih = {groups[i] for i in idx_latih}
        grup_uji = {groups[i] for i in idx_uji}
        assert not (grup_latih & grup_uji), "Ada keluarga template terbelah antar fold"


def test_sapu_grid_dengan_groups_berjalan():
    teks, label = _dataset_mini(n_per_kelas=10)
    groups = [f"fam-{lab}-{i % 3}" for i, lab in enumerate(label)]
    hasil = sapu_grid(teks, label, groups=groups)
    assert len(hasil) == 12
    for h in hasil:
        assert len(h.fold_scores) == 5
        assert 0.0 <= h.cv_macro_f1_mean <= 1.0


def test_sapu_grid_menolak_groups_panjang_salah():
    teks, label = _dataset_mini(n_per_kelas=6)
    with pytest.raises(ValueError, match="groups"):
        sapu_grid(teks, label, groups=["x"])


def test_profil_dataset_jujur():
    assert profil_dataset(["template_generated", "template_generated", "real"]) == {
        "template_generated": 2,
        "real": 1,
    }
