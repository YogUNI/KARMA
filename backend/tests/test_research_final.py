"""Tes TAHAP 6 — run_final: --final guard, verifikasi segel, H1-H3, error analysis.

Semua memakai fixture mini di `tmp_path` + MockModelM2; tidak ada GPU dan tidak
menyentuh `data/splits/test_human_locked/` maupun `test_locked/` sungguhan.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research import run_final as rf  # noqa: E402
from ml.research.common import TAKSONOMI  # noqa: E402
from ml.research.error_analysis import kandidat_error_analysis  # noqa: E402
from ml.research.m2_indobert import MockModelM2, SpekM2  # noqa: E402
from ml.research.s4_selective import bekukan_config  # noqa: E402

TAKS_11 = list(TAKSONOMI)


def _frame(n_per_kelas=2):
    rows = []
    for k in TAKS_11:
        for i in range(n_per_kelas):
            rows.append(
                {
                    "text_masked": f"keluhan {k} {i}",
                    "target_biro": k,
                    "source": "real",
                    "respondent_id": f"r-{k}-{i}",
                }
            )
    return pd.DataFrame(rows)


def _pemuat(seed_abaikan=None):
    return lambda skenario, model, seed: MockModelM2(SpekM2(seed=seed))


# --------------------------------------------------------------- --final guard
def test_tanpa_final_ditolak_dan_tidak_membaca():
    with pytest.raises(rf.ButuhFlagFinal, match="final"):
        rf.verifikasi_checksum(Path("tidak/ada"), final=False)


def test_verifikasi_checksum_cocok_dan_menolak_ubah(tmp_path):
    test_dir = tmp_path / "test_human_locked"
    test_dir.mkdir()
    df = _frame(1)
    path = test_dir / "test.csv"
    df.to_csv(path, index=False)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    (test_dir / "checksum.sha256").write_text(f"{sha}  test.csv\n", encoding="utf-8")

    info = rf.verifikasi_checksum(test_dir, final=True)
    assert info["terverifikasi"] is True
    assert info["n_baris"] == len(df)

    # ubah isi -> harus ditolak
    df.iloc[:1].to_csv(path, index=False)
    with pytest.raises(ValueError, match="TIDAK cocok"):
        rf.verifikasi_checksum(test_dir, final=True)


def test_verifikasi_frozen_config(tmp_path):
    cfg = bekukan_config(
        model_info={"model": "ModelM2"},
        temperature={"T": 1.8},
        ambang={"tau": 0.72},
        profil_val={"real": 30},
        out_dir=tmp_path,
    )
    info = rf.verifikasi_frozen(tmp_path / "s4_frozen_config.json")
    assert info["temperature"] == 1.8
    assert info["threshold"] == 0.72
    assert info["config_hash"] == cfg["config_hash"]


# ------------------------------------------------------------------ evaluasi
def test_evaluasi_rezim_menghasilkan_metrik_dan_error_analysis():
    df = _frame(2)
    hasil = rf.evaluasi_rezim(
        "S2", {"train": df, "val": df, "test": df},
        model="m2", seed=42, pemuat_model=lambda skenario, model, seed: MockModelM2(SpekM2(seed=seed)),
    )
    assert hasil["skenario"] == "S2"
    assert "per_kelas" in hasil["metrik"]
    assert len(hasil["metrik"]["per_kelas"]) == 11
    ea = hasil["error_analysis"]
    assert {"irisan_unit_top", "ppks_false_negative", "high_confidence_error"} <= set(ea)
    assert hasil["_arrays"]["proba"].shape[1] == 11


def test_evaluasi_rezim_s4_memuat_selective_prediction():
    df = _frame(2)
    hasil = rf.evaluasi_rezim(
        "S4", {"train": df, "val": df, "test": df},
        model="m2", seed=42, suhu=1.5, tau=0.7,
        pemuat_model=lambda skenario, model, seed: MockModelM2(SpekM2(seed=seed)),
    )
    for kunci in ("suhu", "tau", "nll_t1", "nll_ts", "ringkasan_aksi",
                  "kurva_risk_coverage"):
        assert kunci in hasil
    assert "route" in hasil["ringkasan_aksi"]


# -------------------------------------------------------------------- H1-H3
def _arrays(df):
    from ml.research.m2_indobert import MockModelM2, SpekM2
    from ml.research.run_scenarios import proba_matriks_11

    m = MockModelM2(SpekM2(seed=1)).fit(
        df["text_masked"].tolist(), df["target_biro"].tolist()
    )
    teks = df["text_masked"].tolist()
    pred = [str(x) for x in m.predict(teks)]
    proba = proba_matriks_11(np.asarray(m.predict_proba(teks)), list(m.classes_))
    logits = np.asarray(m.predict_logits(teks))
    return {
        "y_true": df["target_biro"].tolist(),
        "y_pred": pred,
        "proba": proba,
        "logits": logits,
        "groups": df["respondent_id"].tolist(),
    }


def test_uji_h1_h2_h3_menghasilkan_struktur():
    df = _frame(2)
    a = _arrays(df)
    h1 = rf.uji_h1(a, a, n_resamples=50)
    assert h1["hipotesis"] == "H1"
    assert h1["berpasangan"] is False
    assert {"macro_f1", "ece_15bin", "nll"} <= set(h1)

    h2 = rf.uji_h2(
        [{"label_a": "S1", "label_b": "S3", "y_true": a["y_true"],
          "pred_a": a["y_pred"], "pred_b": a["y_pred"], "groups": a["groups"]}],
        n_resamples=50,
    )
    assert h2["hipotesis"] == "H2"
    assert "mcnemar" in h2["perbandingan"][0]
    assert "holm" in h2

    h3 = rf.uji_h3(a, a, tau=0.7, n_resamples=50)
    assert h3["hipotesis"] == "H3"
    assert {"ece", "nll", "risk", "mcnemar_subset_route", "holm"} <= set(h3)


# ------------------------------------------------------------ error analysis
def test_error_analysis_ppks_fn_dan_high_confidence():
    y_true = ["PPKS", "PPKS", "BSP", "BAK"]
    y_pred = ["BSP", "BSP", "BSP", "BAP"]
    proba = np.zeros((4, 11))
    for i, k in enumerate(["BSP", "BSP", "BSP", "BAP"]):
        proba[i, TAKSONOMI.index(k)] = 0.97
    hasil = kandidat_error_analysis(
        y_true, y_pred, proba,
        teks_masked=["a", "b", "c", "d"],
        respondent_id=["r1", "r1", "r2", "r3"],
    )
    assert hasil["ppks_false_negative"]["n"] == 2
    assert hasil["high_confidence_error"]["n"] == 3  # baris ke-3 benar
    assert hasil["irisan_unit_top"][0] == {"y_true": "PPKS", "y_pred": "BSP", "n": 2}
    # teks tersamar boleh ikut (bukan mentah)
    assert hasil["ppks_false_negative"]["contoh"][0]["text_masked"] == "a"


def test_error_analysis_menolak_bentuk_proba_salah():
    with pytest.raises(ValueError, match="proba"):
        kandidat_error_analysis(["BSP"], ["BSP"], np.zeros((1, 3)))


# ---------------------------------------------------------------------- CLI
def test_cli_tanpa_final_menolak():
    assert rf.main(["--scenarios", "S1"]) == 2


def test_muat_data_final_default_memakai_test_dir_dan_skenario(tmp_path, monkeypatch):
    """Pemuat default: S1/S2/S3/S4 memakai skenario tepat + test dari test_dir."""
    import ml.research.run_final as rf_mod
    import ml.research.run_scenarios as rs_mod

    test_dir = tmp_path / "test_human_locked"
    test_dir.mkdir()
    df = _frame(1)
    df.to_csv(test_dir / "test.csv", index=False)
    sha = hashlib.sha256((test_dir / "test.csv").read_bytes()).hexdigest()
    (test_dir / "checksum.sha256").write_text(f"{sha}  test.csv\n", encoding="utf-8")

    kecil = _frame(1)
    monkeypatch.setattr(
        rs_mod, "muat_skenario",
        lambda nama: {"train": kecil, "val": kecil, "sintetis": nama == "S1"},
    )
    monkeypatch.setattr(rs_mod, "ada_data_primer", lambda: True)

    data = rf_mod.muat_data_final(["S1", "S2", "S3", "S4"], test_dir)
    assert set(data) == {"S1", "S2", "S3", "S4"}
    for nama in data:
        assert len(data[nama]["test"]) == len(df)
        assert "text_masked" in data[nama]["test"].columns
    assert data["S1"]["val_sintetis"] is not None
    assert data["S4"]["train"] is not None  # S4 memakai basis S3


def test_uji_h3_melaporkan_hce_sebelum_sesudah_dan_jujur_soal_mcnemar():
    df = _frame(2)
    a = _arrays(df)
    # T* = proba lebih tajam (argmax sama) -> HCE bisa berubah
    tstar = dict(a)
    tstar["proba"] = np.clip(a["proba"] ** 2, 1e-12, 1.0)
    tstar["proba"] = tstar["proba"] / tstar["proba"].sum(axis=1, keepdims=True)

    hasil = rf.uji_h3(a, tstar, tau=0.7, n_resamples=50)
    hce = hasil["high_confidence_error"]
    assert {"t1", "ts", "delta_t1_minus_ts", "ambang"} <= set(hce)
    assert hce["ambang"] == 0.90
    assert hasil["mcnemar_subset_route"]["degenerate_argmax_invarian"] is True
    assert "tidak mengubah argmax" in hasil["mcnemar_subset_route"]["catatan"]


def test_uji_h3_menerima_pembanding_untuk_mcnemar_bermakna():
    df = _frame(2)
    a = _arrays(df)
    lain = dict(a)
    lain["y_pred"] = ["BAK"] * len(a["y_pred"])  # model pembanding berbeda
    hasil = rf.uji_h3(a, a, tau=0.7, n_resamples=50, pembanding=lain)
    assert "mcnemar_vs_pembanding" in hasil
    assert hasil["mcnemar_vs_pembanding"]["n_pairs"] > 0
