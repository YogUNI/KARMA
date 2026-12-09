"""Tes TAHAP 4 — uji statistik (McNemar + paired bootstrap klaster).

Yang dikunci:
1. McNemar cocok dengan hitungan tangan pada tabel 2x2 sintetis (b=10, c=2):
   - chi-square koreksi kontinuitas: (|10-2|-1)^2/12 = 49/12 ≈ 4,0833
   - exact binomial dua sisi: 79/4096 x 2 ≈ 0,038574
   - otomatis memakai exact bila b+c <= 25
2. Cluster bootstrap menjaga SELURUH baris milik `respondent_id` yang sama ikut
   tersampling bersamaan (tidak ada klaster yang terpecah).
3. Menolak panjang larik yang tidak cocok (prediksi vs label vs responden).
4. Hasil perbandingan terstruktur (S1 vs S3 / M1 vs M2 / T=1.0 vs T*) tersedia.

Tanpa GPU, tanpa data terkunci.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research import stat_tests as st  # noqa: E402


# ------------------------------------------------------------- McNemar 2x2
def _tabel_bc(b: int, c: int, terkunci: int = 5):
    """Bangun pasangan (y_true, pred_a, pred_b) dengan b & c sesuai permintaan.

    b = A benar & B salah ; c = A salah & B benar ; `terkunci` = keduanya benar.
    Semua label valid (BSP / BAK) supaya tak ada label asing.
    """
    y = ["BSP"] * (b + c + terkunci)
    a = ["BSP"] * b + ["BAK"] * c + ["BSP"] * terkunci
    bb = ["BAK"] * b + ["BSP"] * c + ["BSP"] * terkunci
    return y, a, bb


def test_mcnemar_cocok_hitungan_manual():
    y, a, b = _tabel_bc(b=10, c=2)
    hasil = st.mcnemar(y, a, b, exact=False)

    assert hasil["b"] == 10
    assert hasil["c"] == 2
    assert hasil["n_discordant"] == 12
    # (|10-2| - 1)^2 / 12 = 49/12
    assert hasil["statistic"] == pytest.approx(49.0 / 12.0, abs=1e-6)
    # chi2.sf(4.0833, df=1) ≈ 0.04331
    assert hasil["p_value_chi2"] == pytest.approx(0.04331, abs=1e-4)
    assert hasil["method"] == "chi2_continuity"
    assert hasil["p_value"] == hasil["p_value_chi2"]


def test_mcnemar_exact_binomial_dua_sisi():
    y, a, b = _tabel_bc(b=10, c=2)
    hasil = st.mcnemar(y, a, b, exact=True)
    # 2 * P(X <= 2), X ~ Binom(12, 0.5) = 2 * 79/4096
    harapan = 2.0 * 79.0 / 4096.0  # 0.038574... dibulatkan ke 6 desimal
    assert hasil["p_value_exact"] == pytest.approx(harapan, abs=1e-6)
    assert hasil["p_value"] == pytest.approx(harapan, abs=1e-6)
    assert hasil["method"] == "exact_binomial"


def test_mcnemar_otomatis_exact_untuk_diskordan_kecil():
    y, a, b = _tabel_bc(b=10, c=2)  # b+c = 12 <= 25
    assert st.mcnemar(y, a, b)["method"] == "exact_binomial"

    y2, a2, b2 = _tabel_bc(b=30, c=10)  # b+c = 40 > 25
    assert st.mcnemar(y2, a2, b2)["method"] == "chi2_continuity"


def test_mcnemar_tanpa_koreksi_kontinuitas():
    y, a, b = _tabel_bc(b=10, c=2)
    hasil = st.mcnemar(y, a, b, exact=False, continuity=False)
    # (10-2)^2 / 12 = 64/12
    assert hasil["statistic"] == pytest.approx(64.0 / 12.0, abs=1e-6)


def test_mcnemar_tanpa_diskordan():
    y = ["BSP"] * 6
    hasil = st.mcnemar(y, ["BSP"] * 6, ["BSP"] * 6)
    assert hasil["b"] == 0 and hasil["c"] == 0
    assert hasil["n_discordant"] == 0
    assert hasil["statistic"] == 0.0
    assert hasil["p_value"] == 1.0
    assert hasil["signifikan"] is False


def test_mcnemar_menolak_panjang_tidak_cocok():
    with pytest.raises(ValueError, match="tidak cocok"):
        st.mcnemar(["BSP", "BSP"], ["BSP"], ["BSP", "BSP"])
    with pytest.raises(ValueError, match="tidak cocok"):
        st.mcnemar(["BSP"], ["BSP"], ["BSP", "BSP"])


def test_mcnemar_menolak_data_kosong():
    with pytest.raises(ValueError):
        st.mcnemar([], [], [])


# ------------------------------------------------ cluster bootstrap (responden)
def test_indeks_per_cluster_mengelompokkan_baris():
    groups = ["r1", "r1", "r1", "r2", "r2", "r3"]
    indeks, unik = st.indeks_per_cluster(groups)

    assert list(unik) == ["r1", "r2", "r3"]
    assert [list(i) for i in indeks] == [[0, 1, 2], [3, 4], [5]]


def test_resample_cluster_tidak_memecah_responden():
    """Inti desain 3.8: semua baris satu responden selalu ikut bersamaan."""
    groups = np.array(["r1"] * 3 + ["r2"] * 3 + ["r3"] * 2 + ["r4"] * 4)
    indeks, _ = st.indeks_per_cluster(groups)
    rng = np.random.default_rng(2026)

    for _ in range(100):
        idx, pilih = st.resample_cluster(indeks, rng)
        ganda = np.bincount(pilih, minlength=len(indeks))  # berapa kali tiap klaster dipilih
        hitung_baris = np.bincount(idx, minlength=len(groups))

        for g, baris_g in enumerate(indeks):
            # Setiap baris dalam klaster g harus muncul TEPAT sebanyak klaster g dipilih.
            for i in baris_g:
                assert hitung_baris[i] == ganda[g], (
                    f"baris {i} dari klaster {g} muncul {hitung_baris[i]}x, "
                    f"padahal klaster dipilih {ganda[g]}x — klaster terpecah!"
                )
        # Total baris = jumlah ukuran klaster yang terpilih (bukan N baris acak).
        assert len(idx) == int((ganda * np.array([len(x) for x in indeks])).sum())


def test_paired_bootstrap_menolak_panjang_tidak_cocok():
    with pytest.raises(ValueError, match="tidak cocok"):
        st.paired_bootstrap_cluster(
            ["BSP", "BSP"], ["BSP", "BSP"], ["BSP"], groups=["r1", "r1"], n_resamples=10
        )
    with pytest.raises(ValueError, match="tidak cocok"):
        st.paired_bootstrap_cluster(
            ["BSP", "BSP"], ["BSP", "BSP"], ["BSP", "BSP"], groups=["r1"], n_resamples=10
        )


def test_paired_bootstrap_selisih_deterministik():
    """A selalu benar, B selalu salah -> delta = 1, CI [1,1], p = 0."""
    n = 20
    y = ["BSP"] * n
    a = ["BSP"] * n
    b = ["BAK"] * n
    groups = [f"r{i % 5}" for i in range(n)]

    hasil = st.paired_bootstrap_cluster(
        y, a, b, groups, metric="accuracy", n_resamples=200, seed=7
    )
    assert hasil["delta"] == pytest.approx(1.0)
    assert hasil["ci_lower"] == pytest.approx(1.0)
    assert hasil["ci_upper"] == pytest.approx(1.0)
    assert hasil["p_value"] == 0.0
    assert hasil["signifikan"] is True
    assert hasil["n_clusters"] == 5
    assert hasil["cluster"] is True
    assert hasil["cluster_key"] == "respondent_id"


def test_paired_bootstrap_seed_deterministik():
    n = 30
    rng = np.random.default_rng(3)
    y = list(rng.choice(["BSP", "BAK", "BAP"], size=n))
    a = list(rng.choice(["BSP", "BAK", "BAP"], size=n))
    b = list(rng.choice(["BSP", "BAK", "BAP"], size=n))
    groups = [f"r{i % 7}" for i in range(n)]

    h1 = st.paired_bootstrap_cluster(y, a, b, groups, n_resamples=100, seed=42)
    h2 = st.paired_bootstrap_cluster(y, a, b, groups, n_resamples=100, seed=42)
    assert h1 == h2


def test_paired_bootstrap_menolak_metric_tak_dikenal():
    with pytest.raises(ValueError, match="metric"):
        st.paired_bootstrap_cluster(
            ["BSP"], ["BSP"], ["BSP"], groups=["r1"], metric="auc_magic", n_resamples=5
        )


# ------------------------------------------- hasil perbandingan terstruktur
def test_bandingkan_terstruktur_lengkap():
    y, a, b = _tabel_bc(b=10, c=2)
    groups = [f"r{i % 4}" for i in range(len(y))]

    hasil = st.bandingkan(
        y, a, b, groups=groups, label_a="M1", label_b="M2", n_resamples=100
    )
    assert hasil["label_a"] == "M1"
    assert hasil["label_b"] == "M2"
    assert hasil["n"] == len(y)
    assert hasil["mcnemar"]["b"] == 10
    assert hasil["bootstrap"]["n_clusters"] == 4
    assert hasil["bootstrap"]["metric"] == "macro_f1"


def test_bandingkan_tanpa_groups_bootstrap_dilewati():
    y, a, b = _tabel_bc(b=3, c=1)
    hasil = st.bandingkan(y, a, b, groups=None, label_a="S1", label_b="S3")
    assert "dilewati" in hasil["bootstrap"]
    assert hasil["mcnemar"]["n_pairs"] == len(y)


def test_simpan_perbandingan_menulis_json(tmp_path):
    y, a, b = _tabel_bc(b=5, c=2)
    hasil = st.bandingkan(y, a, b, groups=None, label_a="T=1.0", label_b="T*")
    path = st.simpan_perbandingan(hasil, "perbandingan_tes.json", out_dir=tmp_path)

    assert path.exists()
    isi = json.loads(path.read_text(encoding="utf-8"))
    assert isi["label_a"] == "T=1.0"
    assert isi["label_b"] == "T*"
    assert "mcnemar" in isi
