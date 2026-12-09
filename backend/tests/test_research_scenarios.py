"""Tes TAHAP 2 — runner skenario S1/S2/S3 multi-seed + agregator mean±std.

Semua tes memakai fixture mini & MockModel. Tidak ada training GPU, tidak ada
pemanggilan API, tidak menyentuh test_locked/ maupun test_human_locked/.

Yang dikunci:
1. S2 & S3 MENOLAK jalan dengan pesan jelas bila data primer manusia belum ada.
2. S1 memakai split grouped (bukan non-grouped) dan memakai `family` sebagai groups.
3. Grid M2 sesuai Tabel 4.6 (lr/batch/max_len/epoch/patience/adamw).
4. Runner menulis {scenario}_{model}_seed{seed}.json + summary dengan mean ± std.
5. Agregasi: mean/std benar, confusion matrix dijumlahkan (bukan dirata-rata).
6. Metrik wajib ada: macro-F1, accuracy, ECE 15 bin, NLL, CM 11x11.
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

from ml.research import run_scenarios as rs  # noqa: E402
from ml.research.common import TAKSONOMI  # noqa: E402
from ml.research.m2_indobert import (  # noqa: E402
    EARLY_STOPPING_PATIENCE,
    GRID_BATCH,
    GRID_LR,
    GRID_MAX_LEN,
    MODEL_NAME_DEFAULT,
    MockModelM2,
    SpekM2,
    semua_kombinasi_spek,
)


# --------------------------------------------------------------- fixture
def _frame(n_per_kelas: int = 8, kelas: list[str] | None = None, with_family: bool = True):
    kelas = kelas or TAKSONOMI[:3]
    kosakata = {"BAK": "ukt cicilan tagihan", "BAP": "krs jadwal nilai", "BSP": "ac mati gerah"}
    baris = []
    for k in kelas:
        for i in range(n_per_kelas):
            baris.append(
                {
                    "text_masked": f"{kosakata.get(k, 'umum')} keluhan {k.lower()} nomor {i}",
                    "target_biro": k,
                    "source": "template_generated",
                    "family": f"fam-{k}-{i % 3}",
                }
            )
    df = pd.DataFrame(baris)
    if not with_family:
        df = df.drop(columns=["family"])
    return df


class MockClf:
    """Model palsu: antarmuka ModelM1 (termasuk predict_proba), deterministik."""

    def __init__(self, seed: int):
        self.seed = seed
        self.classes_ = None
        self.groups = None

    def fit(self, teks, label, groups=None, teks_val=None, label_val=None):
        self.classes_ = np.asarray(sorted(set(label)))
        self.groups = groups
        return self

    def predict_proba(self, teks):
        out = np.zeros((len(list(teks)), len(self.classes_)), dtype=float)
        for i in range(len(out)):
            out[i, (i + self.seed) % len(self.classes_)] = 0.8
            out[i] += 0.2 / len(self.classes_)
        return out

    def predict(self, teks):
        return [self.classes_[(i + self.seed) % len(self.classes_)] for i, _ in enumerate(teks)]

    def confidence(self, teks):
        return self.predict_proba(teks).max(axis=1)


# --------------------------------------------------- 1. penolakan S2 & S3
@pytest.mark.parametrize("skenario", ["S2", "S3"])
def test_s2_s3_menolak_tanpa_data_primer(skenario, monkeypatch, tmp_path):
    """Dataset manusia belum ada -> DatasetTidakTersedia dengan pesan jelas."""
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", tmp_path / "tidak_ada_train.csv")
    monkeypatch.setattr(rs, "PRIMARY_VAL", tmp_path / "tidak_ada_val.csv")

    with pytest.raises(rs.DatasetTidakTersedia) as exc:
        rs.muat_skenario(skenario)

    pesan = str(exc.value)
    assert "primer" in pesan.lower() or "source=real" in pesan
    assert "prepare_primary_dataset" in pesan, "Pesan harus menyebut langkah perbaikan"
    assert skenario in pesan


@pytest.mark.parametrize("skenario", ["S2", "S3"])
def test_cli_s2_s3_kode_keluar_bukan_nol(skenario, monkeypatch, tmp_path, capsys):
    """CLI harus keluar dengan kode != 0 dan pesan GAGAL, bukan crash."""
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", tmp_path / "x.csv")
    monkeypatch.setattr(rs, "PRIMARY_VAL", tmp_path / "y.csv")
    kode = rs.main(["--scenario", skenario, "--model", "m1"])
    assert kode == 3
    assert "GAGAL" in capsys.readouterr().out


def test_ada_data_primer_false_tanpa_berkas(tmp_path, monkeypatch):
    monkeypatch.setattr(rs, "PRIMARY_TRAIN", tmp_path / "nope.csv")
    assert rs.ada_data_primer() is False


# ------------------------------------------------------------- 2. S1 grouped
def test_s1_default_memakai_split_grouped():
    assert rs.GROUPED_TRAIN.name == "train.csv"
    assert rs.GROUPED_TRAIN.parent.name == "grouped", "S1 harus default ke data/splits/grouped/"
    assert rs.GROUPED_VAL.parent.name == "grouped"


def test_s1_memakai_kolom_family_sebagai_groups(tmp_path, monkeypatch):
    train, val = tmp_path / "train.csv", tmp_path / "val.csv"
    _frame(with_family=True).to_csv(train, index=False)
    _frame(with_family=True).to_csv(val, index=False)
    monkeypatch.setattr(rs, "GROUPED_TRAIN", train)
    monkeypatch.setattr(rs, "GROUPED_VAL", val)

    data = rs.muat_skenario("S1")
    assert "family" in data["train"].columns

    ditangkap = {}

    def pemuat(seed):
        clf = MockClf(seed)

        asli_fit = clf.fit

        def fit(teks, label, groups=None, teks_val=None, label_val=None):
            ditangkap["groups"] = groups
            return asli_fit(teks, label, groups, teks_val, label_val)

        clf.fit = fit
        return clf

    rs.jalankan_seed("S1", "m1", 42, data, pemuat_model=pemuat)
    assert ditangkap["groups"] is not None, "S1 harus meneruskan family sebagai groups"
    assert len(ditangkap["groups"]) == len(data["train"])


# ----------------------------------------------------------- 3. spesifikasi M2
def test_grid_m2_sesuai_tabel_4_6():
    assert set(GRID_LR) == {2e-5, 3e-5}
    assert set(GRID_BATCH) == {16, 8}
    assert set(GRID_MAX_LEN) == {128, 256}
    assert EARLY_STOPPING_PATIENCE == 2
    assert MODEL_NAME_DEFAULT == "indobenchmark/indobert-base-p1"

    kombinasi = semua_kombinasi_spek(seed=42)
    assert len(kombinasi) == 8, f"LR(2) x batch(2) x maxlen(2) = 8, dapat {len(kombinasi)}"
    for spek in kombinasi:
        # Bug 2: optimizer dinormalisasi ke nama yang valid di transformers 5.19.0
        assert spek.optimizer == "adamw_torch"
        assert 3 <= spek.epochs <= 5
        assert spek.patience == 2


@pytest.mark.parametrize(
    "kwargs",
    [
        {"lr": 1e-3},
        {"batch_size": 32},
        {"max_length": 512},
        {"epochs": 9},
        {"patience": 5},
        {"optimizer": "sgd"},
    ],
)
def test_spek_m2_menolak_di_luar_spesifikasi(kwargs):
    with pytest.raises(ValueError):
        SpekM2(**kwargs)


def test_spek_m2_fp16_dicatat():
    assert SpekM2().to_dict()["mixed_precision"] == "fp16"


def test_m2_tanpa_torch_melempar_error_jelas():
    """latih_indobert harus gagal jelas bila torch/transformers tidak ada."""
    from ml.research.m2_indobert import latih_indobert

    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401

        pytest.skip("torch & transformers terpasang; jalur error tidak diuji")
    except ImportError:
        pass

    with pytest.raises(RuntimeError, match="torch"):
        latih_indobert(SpekM2(), ["ac mati"], ["BSP"])


def test_mock_model_m2_antarmuka_sama():
    mock = MockModelM2(SpekM2(seed=7), kelas=["BSP", "BAK"])
    mock.fit(["ac mati", "ukt"], ["BSP", "BAK"])
    proba = mock.predict_proba(["ac mati"])
    assert proba.shape == (1, 2)
    assert proba.sum() == pytest.approx(1.0)
    assert mock.predict(["ac mati"])[0] in {"BSP", "BAK"}


# ------------------------------------------------- 4. metrik & agregasi
def test_metrik_lengkap_memuat_semua_wajib():
    y_true = ["BSP", "BAK", "BAP", "BSP"]
    y_pred = ["BSP", "BAK", "BAP", "BAK"]
    # Bug 1: metrik_lengkap menerima matriks probabilitas N x 11
    proba = np.zeros((4, len(TAKSONOMI)))
    for i, t in enumerate(y_true):
        proba[i] = 0.05
        proba[i, TAKSONOMI.index(y_pred[i])] = 0.85
    m = rs.metrik_lengkap(y_true, y_pred, proba)

    for kunci in ("accuracy", "macro_f1", "ece_15bin", "nll"):
        assert kunci in m, f"Metrik wajib hilang: {kunci}"
    cm = m["confusion_matrix_11x11"]
    assert cm["labels"] == TAKSONOMI
    assert len(cm["matrix"]) == 11, "Confusion matrix harus 11x11"
    assert all(len(baris) == 11 for baris in cm["matrix"])
    assert m["n"] == 4


def test_agregasi_mean_std_benar():
    hasil = [
        {"seed": 42, "metrik": {"accuracy": 0.8, "macro_f1": 0.7, "ece_15bin": 0.1, "nll": 0.5,
                                "confusion_matrix_11x11": {"labels": TAKSONOMI,
                                                           "matrix": [[1] + [0] * 10] + [[0] * 11] * 10}}},
        {"seed": 123, "metrik": {"accuracy": 0.9, "macro_f1": 0.9, "ece_15bin": 0.2, "nll": 0.3,
                                 "confusion_matrix_11x11": {"labels": TAKSONOMI,
                                                            "matrix": [[2] + [0] * 10] + [[0] * 11] * 10}}},
    ]
    ringkas = rs.agregasi(hasil)
    assert ringkas["n_seed"] == 2
    assert ringkas["seed"] == [42, 123]
    assert ringkas["metrik"]["macro_f1"]["mean"] == pytest.approx(0.8)
    assert ringkas["metrik"]["macro_f1"]["std"] == pytest.approx(0.1)
    # confusion matrix DIJUMLAHKAN, bukan dirata-rata
    assert ringkas["confusion_matrix_11x11"]["matrix_jumlah_lintas_seed"][0][0] == 3


def test_agregasi_menolak_kosong():
    with pytest.raises(ValueError):
        rs.agregasi([])


# ------------------------------------------------- 5. runner end-to-end
def test_runner_s1_menulis_seed_dan_summary(tmp_path, monkeypatch):
    train, val = tmp_path / "train.csv", tmp_path / "val.csv"
    _frame().to_csv(train, index=False)
    _frame().to_csv(val, index=False)
    monkeypatch.setattr(rs, "GROUPED_TRAIN", train)
    monkeypatch.setattr(rs, "GROUPED_VAL", val)

    out = tmp_path / "out"
    kode = rs.main(
        ["--scenario", "S1", "--model", "m1", "--seeds", "42,123", "--out-dir", str(out)],
        pemuat_model=lambda seed: MockClf(seed),
    )
    assert kode == 0

    seed_files = sorted(out.glob("S1_m1_seed*.json"))
    assert len(seed_files) == 2, f"Harus 2 berkas seed, dapat {[p.name for p in seed_files]}"
    assert (out / "S1_m1_summary.json").exists()

    ringkas = json.loads((out / "S1_m1_summary.json").read_text(encoding="utf-8"))
    assert ringkas["n_seed"] == 2
    assert ringkas["seed"] == [42, 123]
    assert "mean" in ringkas["metrik"]["macro_f1"]
    assert "std" in ringkas["metrik"]["macro_f1"]
    assert ringkas["confusion_matrix_11x11"]["labels"] == TAKSONOMI

    # provenance jujur untuk S1
    per_seed = json.loads(seed_files[0].read_text(encoding="utf-8"))
    assert "SINTETIS" in per_seed["_provenance"]["catatan"].upper()
    assert "template_generated" in per_seed["_provenance"]["profil_train"]


def test_runner_dry_run_tidak_menulis(tmp_path, monkeypatch):
    train, val = tmp_path / "train.csv", tmp_path / "val.csv"
    _frame().to_csv(train, index=False)
    _frame().to_csv(val, index=False)
    monkeypatch.setattr(rs, "GROUPED_TRAIN", train)
    monkeypatch.setattr(rs, "GROUPED_VAL", val)

    out = tmp_path / "out_dry"
    kode = rs.main(["--scenario", "S1", "--model", "m1", "--dry-run", "--out-dir", str(out)])
    assert kode == 0
    assert not out.exists() or not list(out.glob("*.json"))


def test_runner_menolak_skenario_tidak_dikenal():
    with pytest.raises(SystemExit):
        rs.main(["--scenario", "S9"])


def test_m3_menolak_dengan_pesan_jelas():
    with pytest.raises(NotImplementedError, match="IndoBERTweet"):
        rs.buat_model("m3", 42, groups=True)


# ------------------------------------------------ Tabel 3.10 & 3.9 (v3.docx)
TAKS_11 = ["BAK", "BAP", "BIMA", "BKP", "BPM", "BSP", "BTI", "HUMAS",
           "PERPUS", "PPKS", "ULT"]


def test_metrik_per_kelas_11_baris_lengkap():
    y = TAKS_11
    pred = TAKS_11[:10] + ["BAK"]
    tabel = rs.metrik_per_kelas(y, pred)
    assert len(tabel) == 11
    assert [b["kelas"] for b in tabel] == TAKS_11
    for baris in tabel:
        assert set(baris) == {"kelas", "support", "precision", "recall", "f1"}
        assert baris["support"] == 1
    # ULT salah diprediksi sebagai BAK -> recall 0; PPKS benar -> recall 1
    ult = next(b for b in tabel if b["kelas"] == "ULT")
    assert ult["recall"] == 0.0
    ppks = next(b for b in tabel if b["kelas"] == "PPKS")
    assert ppks["recall"] == 1.0


def test_metrik_lengkap_memuat_per_kelas():
    y = ["BSP", "BAK"]
    pred = ["BSP", "BAK"]
    proba = np.zeros((2, len(TAKSONOMI)))
    proba[0, TAKSONOMI.index("BSP")] = 1.0
    proba[1, TAKSONOMI.index("BAK")] = 1.0
    m = rs.metrik_lengkap(y, pred, proba)
    assert "per_kelas" in m and len(m["per_kelas"]) == 11


def test_agregasi_memuat_per_kelas_11():
    def _hasil(seed, f1_ppks):
        per = [
            {"kelas": k, "support": 2, "precision": 1.0, "recall": f1_ppks, "f1": f1_ppks}
            for k in TAKSONOMI
        ]
        return {
            "seed": seed,
            "metrik": {
                "accuracy": 0.9, "macro_f1": 0.9, "ece_15bin": 0.1, "nll": 0.5,
                "confusion_matrix_11x11": {
                    "labels": TAKSONOMI,
                    "matrix": np.zeros((11, 11), dtype=int).tolist(),
                },
                "per_kelas": per,
            },
        }

    ringkas = rs.agregasi([_hasil(1, 1.0), _hasil(2, 0.0)])
    assert "per_kelas_11" in ringkas["metrik"]
    ppks = ringkas["metrik"]["per_kelas_11"]["PPKS"]
    assert ppks["recall_mean"] == pytest.approx(0.5)
    assert ppks["support_total"] == 4


def _frame_11(kelas=TAKS_11, n_per_kelas=2):
    import pandas as pd

    rows = []
    for k in kelas:
        for i in range(n_per_kelas):
            rows.append(
                {
                    "text_masked": f"keluhan {k} {i}",
                    "target_biro": k,
                    "source": "real",
                    "respondent_id": f"r-{k}-{i}",
                    "family": f"fam-{i}",
                }
            )
    return pd.DataFrame(rows)


def test_ekspor_prediksi_per_baris_memuat_logits(tmp_path):
    from ml.research.m2_indobert import MockModelM2, SpekM2

    df = _frame_11()
    data = {"train": df, "val": df}
    hasil = rs.jalankan_seed(
        "S1", "m2", 42, data,
        pemuat_model=lambda seed: MockModelM2(SpekM2(seed=seed)),
        simpan_prediksi=True,
        out_dir_prediksi=tmp_path,
    )
    path = hasil["evaluasi"]["grouped_val"]["prediksi_per_baris"]
    import json
    baris = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]
    assert len(baris) == len(df)
    kunci = set(baris[0])
    assert {"respondent_id", "y_true", "y_pred", "conf", "correct", "proba", "logits"} <= kunci
    assert len(baris[0]["proba"]) == 11
    assert len(baris[0]["logits"]) == 11
    assert baris[0]["respondent_id"].startswith("r-")


def test_sweep_m2_menghasilkan_8_kombinasi(tmp_path):
    from ml.research.m2_indobert import MockModelM2, SpekM2

    df = _frame_11(n_per_kelas=1)
    data = {"train": df, "val": df}
    data_eval = [{"nama": "grouped_val", "label": "sintetis", "df": df, "sintetis": True}]

    ringkas = rs.jalankan_sweep_m2(
        "S1", data, data_eval, [42],
        pemuat_model=lambda seed, spek=None: MockModelM2(spek or SpekM2(seed=seed)),
        out_dir=tmp_path,
    )
    assert ringkas["n_kombinasi"] == 8
    assert "terbaik" in ringkas and "kunci" in ringkas["terbaik"]
    assert (tmp_path / "S1_m2_sweep.json").exists()
    # 8 kombinasi = 2 lr x 2 batch x 2 max_length
    pasangan = {(h["spek"]["lr"], h["spek"]["batch_size"], h["spek"]["max_length"])
                for h in ringkas["per_kombinasi"]}
    assert len(pasangan) == 8


def test_sweep_menghitung_mean_lintas_seed_dan_meneruskan_pemenang(monkeypatch, tmp_path):
    """Pemenang sweep = rata-rata Macro-F1 lintas seed, dan spek itu dipakai run utama."""
    from ml.research.m2_indobert import MockModelM2, SpekM2

    df = _frame_11(n_per_kelas=1)
    data = {"train": df, "val": df}
    data_eval = [{"nama": "grouped_val", "label": "sintetis", "df": df, "sintetis": True}]
    monkeypatch.setattr(rs, "muat_skenario", lambda _s: data)
    monkeypatch.setattr(rs, "muat_data_evaluasi", lambda *_a, **_k: data_eval)

    spek_terpakai = []

    def pemuat(seed, spek=None):
        spek_terpakai.append(spek)
        return MockModelM2(spek or SpekM2(seed=seed))

    rc = rs.main(
        [
            "--scenario", "S1", "--model", "m2", "--seeds", "42,123",
            "--sweep-m2", "--out-dir", str(tmp_path),
        ],
        pemuat_model=pemuat,
    )
    assert rc == 0

    import json
    ringkas = json.loads((tmp_path / "S1_m2_sweep.json").read_text(encoding="utf-8"))
    assert ringkas["n_konfigurasi"] == 8
    assert ringkas["terbaik"]["n_seed"] == 2  # rata-rata 2 seed
    menang = ringkas["terbaik"]["spek"]

    # Panggilan pemuat terakhir = run utama; spek-nya harus spek pemenang.
    spek_utama = spek_terpakai[-1]
    assert spek_utama is not None
    assert (spek_utama.lr, spek_utama.batch_size, spek_utama.max_length) == (
        menang["lr"], menang["batch_size"], menang["max_length"]
    )
    # Seed run utama mengikuti loop (bukan seed bawaan spek)
    assert spek_utama.seed in (42, 123)
