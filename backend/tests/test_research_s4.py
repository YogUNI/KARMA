"""Tes TAHAP 3 (S4) + regresi 3 bug yang ditemukan code review.

Bug yang dikunci:
1. NLL SEJATI (multi-class) — prediksi salah berkeyakinan tinggi -> NLL besar,
   bukan 0. `metrik_lengkap` menerima matriks probabilitas N x 11.
2. `optim="adamw_torch"` untuk transformers 5.19.0; kwargs early stopping
   (save_strategy=epoch, load_best_model_at_end, metric_for_best_model,
   greater_is_better, save_total_limit=1); `ModelM2` punya `predict_logits()`.
3. `--eval-target` (grouped_val | primary_val | both) untuk evaluasi domain shift.

S4:
- T* dioptimasi dari LOGITS pada val manusia; menolak val sintetis.
- Kurva Risk–Coverage + pemilihan τ.
- Pembekuan (model, T*, τ) + hash, dan deteksi bila diubah.
- ABSTAIN: PPKS -> HUMAN_REVIEW_PPKS (predicted_biro tetap PPKS, auto_route False);
  non-PPKS & conf < τ -> ABSTAIN; non-PPKS & conf >= τ -> ROUTE.

Semua tes memakai fixture mini; tanpa GPU; tidak menyentuh test_locked/.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research import run_scenarios as rs  # noqa: E402
from ml.research.common import TAKSONOMI  # noqa: E402
from ml.research.m2_indobert import (  # noqa: E402
    OPTIMIZER_VALID,
    ModelM2,
    SpekM2,
    normalisasi_optimizer,
    training_arguments_kwargs,
)
from ml.research.s4_selective import (  # noqa: E402
    AKSI_ABSTAIN,
    AKSI_HUMAN_REVIEW_PPKS,
    AKSI_ROUTE,
    ValidasiSintetisError,
    bekukan_config,
    cari_temperature,
    hash_config,
    kurva_risk_coverage,
    muat_config,
    nll_dari_logits,
    pastikan_val_manusia,
    pilih_tau,
    predict_with_abstain,
    putuskan,
    ringkas_keputusan,
    softmax,
)

IDX_PPKS = TAKSONOMI.index("PPKS")


def _logits_yakin(n=10, idx_benar=0, idx_pred=1):
    """Logits: model yakin kelas `idx_pred`, label sebenarnya `idx_benar`."""
    logits = np.zeros((n, len(TAKSONOMI)))
    logits[:, idx_pred] = 12.0
    y = [TAKSONOMI[idx_benar]] * n
    return logits, y


# ============================================================ BUG 1: NLL
def test_nll_tinggi_untuk_salah_yakin():
    """Prediksi salah berkeyakinan tinggi -> NLL SANGAT BESAR (bukan 0)."""
    logits, y = _logits_yakin(idx_benar=TAKSONOMI.index("BSP"), idx_pred=TAKSONOMI.index("BAK"))
    nll = nll_dari_logits(logits, rs.idx_label(y) if hasattr(rs, "idx_label") else np.zeros(len(y), dtype=int))
    # hitung langsung via s4 (nll_dari_logits menerima idx)
    from ml.research.s4_selective import idx_label as s4_idx

    nll = nll_dari_logits(logits, s4_idx(y), temperature=1.0)
    assert nll > 5.0, f"NLL harus besar untuk salah-yakin, dapat {nll}"


def test_nll_kecil_untuk_benar_yakin():
    logits, y = _logits_yakin(idx_benar=TAKSONOMI.index("BSP"), idx_pred=TAKSONOMI.index("BSP"))
    from ml.research.s4_selective import idx_label as s4_idx

    nll = nll_dari_logits(logits, s4_idx(y), temperature=1.0)
    assert nll < 0.01, f"NLL harus kecil untuk benar-yakin, dapat {nll}"


def test_metrik_lengkap_menerima_proba_dan_nll_sejati():
    """metrik_lengkap memakai probabilitas kelas TARGET, bukan 0 untuk yang salah."""
    n = 4
    proba = np.zeros((n, len(TAKSONOMI)))
    # baris 0: benar & yakin; baris 1: salah & yakin; baris 2,3 benar moderate
    proba[0, TAKSONOMI.index("BSP")] = 0.99
    proba[1, TAKSONOMI.index("BAK")] = 0.99  # prediksi BAK, label BSP -> salah
    proba[2, TAKSONOMI.index("BAP")] = 0.70
    proba[3, TAKSONOMI.index("BTI")] = 0.60
    for i, k in [(0, "BSP"), (2, "BAP"), (3, "BTI")]:
        sisa = 1.0 - proba[i, TAKSONOMI.index(k)]
        for j in range(len(TAKSONOMI)):
            if j != TAKSONOMI.index(k):
                proba[i, j] += sisa / (len(TAKSONOMI) - 1)

    y_true = ["BSP", "BSP", "BAP", "BTI"]
    y_pred = ["BSP", "BAK", "BAP", "BTI"]
    m = rs.metrik_lengkap(y_true, y_pred, proba)

    assert m["nll"] > 1.0, (
        "NLL harus besar karena ada satu prediksi salah berkeyakinan tinggi; "
        f"dapat {m['nll']} — rumus lama (× correct) akan memberi 0 di baris itu"
    )
    assert 0.0 <= m["ece_15bin"] <= 1.0
    assert len(m["confusion_matrix_11x11"]["matrix"]) == 11


def test_metrik_lengkap_menolak_bentuk_salah():
    with pytest.raises(ValueError, match="proba"):
        rs.metrik_lengkap(["BSP"], ["BSP"], np.zeros((1, 3)))


def test_proba_matriks_11_memetakan_kelas():
    raw = np.array([[0.7, 0.3]])  # kelas model: BSP, BAK
    mat = rs.proba_matriks_11(raw, ["BSP", "BAK"])
    assert mat.shape == (1, len(TAKSONOMI))
    assert mat[0, TAKSONOMI.index("BSP")] == pytest.approx(0.7)
    assert mat[0, TAKSONOMI.index("BAK")] == pytest.approx(0.3)
    assert mat[0, TAKSONOMI.index("PPKS")] == 0.0


# ============================================== BUG 2: transformers 5.19
def test_optimizer_dinormalisasi_ke_adamw_torch():
    assert normalisasi_optimizer("adamw") == OPTIMIZER_VALID == "adamw_torch"
    assert normalisasi_optimizer("adamw_torch") == "adamw_torch"
    assert SpekM2().optimizer == "adamw_torch"
    with pytest.raises(ValueError):
        normalisasi_optimizer("sgd")


def test_optimizer_valid_di_environment():
    """Nilai yang kita pakai benar-benar dikenali transformers terpasang."""
    try:
        from transformers.training_args import OptimizerNames
    except ImportError:
        pytest.skip("transformers tidak terpasang")

    valid = [v.value for v in OptimizerNames]
    assert OPTIMIZER_VALID in valid, f"{OPTIMIZER_VALID} tidak ada di {valid[:10]}"


def test_kwargs_early_stopping_lengkap():
    kw = training_arguments_kwargs(SpekM2(), "out", ada_val=True)
    assert kw["optim"] == "adamw_torch"
    assert kw["save_strategy"] == "epoch"
    assert kw["load_best_model_at_end"] is True
    assert kw["metric_for_best_model"] == "macro_f1"
    assert kw["greater_is_better"] is True
    assert kw["save_total_limit"] == 1
    assert kw["eval_strategy"] == "epoch"
    assert "evaluation_strategy" not in kw, "evaluation_strategy sudah usang di 5.x"


def test_kwargs_tanpa_val_tidak_memaksa_early_stopping():
    kw = training_arguments_kwargs(SpekM2(), "out", ada_val=False)
    assert kw["eval_strategy"] == "no"
    assert kw["load_best_model_at_end"] is False
    assert kw["save_strategy"] == "no"


def test_modelm2_punya_predict_logits():
    """Wrapper M2 harus menyediakan logits mentah untuk Temperature Scaling."""
    assert hasattr(ModelM2, "predict_logits")
    m = ModelM2(SpekM2())
    with pytest.raises(RuntimeError, match="belum dilatih"):
        m.predict_logits(["teks"])


def test_buat_model_m2_tidak_lagi_runtimeerror_palsu():
    """--model m2 harus menghasilkan ModelM2 (bukan RuntimeError placeholder)."""
    m = rs.buat_model("m2", seed=42, groups=True)
    assert isinstance(m, ModelM2)


def test_mock_m2_punya_logits_dan_proba():
    from ml.research.m2_indobert import MockModelM2

    mock = MockModelM2(SpekM2(seed=7)).fit(["a", "b"], ["BSP", "BAK"])
    logits = mock.predict_logits(["a"])
    proba = mock.predict_proba(["a"])
    assert logits.shape == (1, 2)
    assert proba.shape == (1, 2)
    assert proba.sum() == pytest.approx(1.0)


# ============================================== BUG 3: --eval-target
def test_eval_target_grouped_val_default(monkeypatch, tmp_path):
    df = _frame()
    p = tmp_path / "gv.csv"
    df.to_csv(p, index=False)
    monkeypatch.setattr(rs, "GROUPED_VAL", p)

    hasil = rs.muat_data_evaluasi("grouped_val", "S1")
    assert len(hasil) == 1 and hasil[0]["nama"] == "grouped_val"
    assert hasil[0]["sintetis"] is True


def test_eval_target_primary_val_menolak_tanpa_data(monkeypatch, tmp_path):
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", tmp_path / "x.csv")
    monkeypatch.setattr(rs, "PRIMARY_VAL", tmp_path / "y.csv")
    with pytest.raises(rs.DatasetTidakTersedia, match="primer"):
        rs.muat_data_evaluasi("primary_val", "S1")


def test_eval_target_both_melewati_bila_primer_belum_ada(monkeypatch, tmp_path, capsys):
    df = _frame()
    p = tmp_path / "gv.csv"
    df.to_csv(p, index=False)
    monkeypatch.setattr(rs, "GROUPED_VAL", p)
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", tmp_path / "nope.csv")

    hasil = rs.muat_data_evaluasi("both", "S1")
    assert [d["nama"] for d in hasil] == ["grouped_val"]
    assert "belum tersedia" in capsys.readouterr().out


def test_eval_target_both_memuat_dua_set_bila_primer_ada(monkeypatch, tmp_path):
    df = _frame()
    gv, pv, pt = tmp_path / "gv.csv", tmp_path / "pv.csv", tmp_path / "pt.csv"
    df.to_csv(gv, index=False)
    prim = _frame()
    prim["source"] = "real"
    prim.to_csv(pv, index=False)
    prim.to_csv(pt, index=False)

    monkeypatch.setattr(rs, "GROUPED_VAL", gv)
    monkeypatch.setattr(rs, "PRIMARY_VAL", pv)
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", pt)

    hasil = rs.muat_data_evaluasi("both", "S1")
    assert {d["nama"] for d in hasil} == {"grouped_val", "primary_val"}
    assert next(d for d in hasil if d["nama"] == "primary_val")["sintetis"] is False


def test_eval_target_tidak_dikenal():
    with pytest.raises(ValueError, match="eval-target"):
        rs.muat_data_evaluasi("ngawur", "S1")


# ================================================== S4: temperature scaling
def test_cari_temperature_meminimalkan_nll():
    """Model overconfident: T* > 1 harus menurunkan NLL."""
    rng = np.random.default_rng(0)
    n = 400
    # logits terlalu tajam (overconfident) tetapi 40% salah
    logits = rng.normal(0, 1.0, size=(n, len(TAKSONOMI)))
    y = [TAKSONOMI[i] for i in rng.integers(0, len(TAKSONOMI), size=n)]
    for i in range(0, n, 5):  # 20% yakin salah
        logits[i] *= 6.0

    hasil = cari_temperature(logits, y, grid=[0.5, 1.0, 2.0, 3.0, 5.0])
    assert hasil["T"] > 0
    assert hasil["nll_terkalibrasi"] <= hasil["nll_t1"] + 1e-9, (
        "T* harus memberi NLL tidak lebih buruk daripada T=1"
    )


def test_cari_temperature_menolak_t_kosong():
    with pytest.raises(ValueError, match="temperature"):
        nll_dari_logits(np.zeros((1, 11)), np.array([0]), temperature=0)


def test_cari_temperature_menolak_panjang_tidak_cocok():
    with pytest.raises(ValueError):
        cari_temperature(np.zeros((2, 11)), ["BSP"])


# ================================================== S4: risk–coverage & tau
def test_kurva_risk_coverage_monoton():
    rng = np.random.default_rng(1)
    n = 300
    logits = rng.normal(0, 2, size=(n, len(TAKSONOMI)))
    y = [TAKSONOMI[i] for i in rng.integers(0, len(TAKSONOMI), size=n)]
    proba = softmax(logits)

    kurva = kurva_risk_coverage(proba, y, n_titik=11)
    titik = [t for t in kurva["titik"] if t["risk"] is not None]
    assert titik, "Kurva tidak boleh kosong"
    # coverage menurun saat tau naik (tau terurut naik)
    coverage = [t["coverage"] for t in titik]
    assert coverage == sorted(coverage, reverse=True), "Coverage harus menurun saat τ naik"


def test_pilih_tau_memenuhi_coverage_minimum():
    kurva = {
        "titik": [
            {"tau": 0.9, "coverage": 0.2, "risk": 0.01, "n": 20},
            {"tau": 0.7, "coverage": 0.7, "risk": 0.10, "n": 70},
            {"tau": 0.5, "coverage": 0.95, "risk": 0.30, "n": 95},
        ]
    }
    hasil = pilih_tau(kurva, min_coverage=0.60)
    assert hasil["tau"] in {0.7, 0.5}
    assert hasil["coverage"] >= 0.60


def test_pilih_tau_menolak_kurva_kosong():
    with pytest.raises(ValueError):
        pilih_tau({"titik": []})


# ================================================== S4: keputusan & PPKS
def _proba(conf: float, idx: int) -> np.ndarray:
    p = np.full(len(TAKSONOMI), (1.0 - conf) / (len(TAKSONOMI) - 1))
    p[idx] = conf
    return p


def test_ppks_selalu_human_review_berapa_pun_confidence():
    for conf in (0.51, 0.9, 0.999):
        d = putuskan(_proba(conf, IDX_PPKS), tau=0.5)
        assert d.predicted_biro == "PPKS", "PPKS harus TETAP dilaporkan (metrik ppks_recall)"
        assert d.action == AKSI_HUMAN_REVIEW_PPKS
        assert d.auto_route is False
        assert d.needs_human_review is True


def test_non_ppks_di_bawah_tau_abstain():
    idx = TAKSONOMI.index("BSP")
    d = putuskan(_proba(0.55, idx), tau=0.80)
    assert d.predicted_biro == "BSP"
    assert d.action == AKSI_ABSTAIN
    assert d.auto_route is False
    assert d.needs_human_review is True


def test_non_ppks_di_atas_tau_route():
    idx = TAKSONOMI.index("BSP")
    d = putuskan(_proba(0.95, idx), tau=0.80)
    assert d.action == AKSI_ROUTE
    assert d.auto_route is True
    assert d.needs_human_review is False


def test_batas_tau_tepat_sama_dianggap_route():
    idx = TAKSONOMI.index("BSP")
    d = putuskan(_proba(0.80, idx), tau=0.80)
    assert d.action == AKSI_ROUTE


def test_predict_with_abstain_menerapkan_temperature():
    logits = np.zeros((2, len(TAKSONOMI)))
    logits[0, TAKSONOMI.index("PPKS")] = 20.0
    logits[1, TAKSONOMI.index("BSP")] = 1.0

    hasil = predict_with_abstain(logits, temperature=3.0, tau=0.99)
    assert hasil[0]["action"] == AKSI_HUMAN_REVIEW_PPKS
    assert hasil[1]["action"] == AKSI_ABSTAIN


def test_predict_with_abstain_menolak_t_nol():
    with pytest.raises(ValueError):
        predict_with_abstain(np.zeros((1, 11)), temperature=0, tau=0.5)


def test_ringkas_keputusan():
    keputusan = [
        {"action": AKSI_ROUTE},
        {"action": AKSI_ROUTE},
        {"action": AKSI_ABSTAIN},
        {"action": AKSI_HUMAN_REVIEW_PPKS},
    ]
    r = ringkas_keputusan(keputusan)
    assert r["n"] == 4
    assert r["route"] == 2
    assert r["abstain"] == 1
    assert r["human_review_ppks"] == 1
    assert r["coverage_auto"] == pytest.approx(0.5)


# ============================================ S4: penjaga val sintetis & beku
def test_pastikan_val_manusia_menolak_sintetis():
    with pytest.raises(ValidasiSintetisError, match="SINTETIS"):
        pastikan_val_manusia(["template_generated", "template_generated"])


def test_pastikan_val_manusia_menerima_real():
    profil = pastikan_val_manusia(["real", "real", "real"])
    assert profil == {"real": 3}


def test_pastikan_val_manusia_boleh_sintetis_bila_diizinkan():
    profil = pastikan_val_manusia(["template_generated"], izinkan_sintetis=True)
    assert profil == {"template_generated": 1}


def test_bekukan_dan_muat_config(tmp_path):
    cfg = bekukan_config(
        model_info={"model": "ModelM2", "kelas": TAKSONOMI},
        temperature={"T": 1.8, "nll_terkalibrasi": 0.9},
        ambang={"tau": 0.72, "coverage": 0.65, "risk": 0.14},
        profil_val={"real": 500},
        out_dir=tmp_path,
    )
    assert "config_hash" in cfg
    dimuat = muat_config(tmp_path)
    assert dimuat["config_hash"] == cfg["config_hash"]
    assert dimuat["temperature"]["T"] == 1.8
    assert dimuat["threshold"]["tau"] == 0.72


def test_muat_config_mendeteksi_perubahan(tmp_path):
    """Mengubah τ/T setelah dibekukan harus terdeteksi (hash mismatch)."""
    bekukan_config(
        model_info={"model": "x"},
        temperature={"T": 1.5},
        ambang={"tau": 0.7},
        profil_val={"real": 10},
        out_dir=tmp_path,
    )
    path = tmp_path / "s4_frozen_config.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["threshold"]["tau"] = 0.3  # diubah diam-diam
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(ValueError, match="TIDAK cocok"):
        muat_config(tmp_path)


def test_hash_config_deterministik():
    a = {"x": 1, "y": [1, 2]}
    b = {"y": [1, 2], "x": 1}
    assert hash_config(a) == hash_config(b)


# ------------------------------------------------------------ fixture util
def _frame(n_per_kelas: int = 8, kelas: list[str] | None = None):
    import pandas as pd

    kelas = kelas or TAKSONOMI[:3]
    kosakata = {"BAK": "ukt cicilan", "BAP": "krs jadwal", "BSP": "ac mati"}
    baris = []
    for k in kelas:
        for i in range(n_per_kelas):
            baris.append(
                {
                    "text_masked": f"{kosakata.get(k, 'umum')} keluhan {k.lower()} {i}",
                    "target_biro": k,
                    "source": "template_generated",
                    "family": f"fam-{k}-{i % 3}",
                }
            )
    return pd.DataFrame(baris)
