"""TAHAP 6 — evaluasi final sekali pakai pada held-out test manusia (`--final`).

Skrip ini KHUSUS penelitian (terpisah dari `ml/eval/run_final_eval.py` yang
memakai taksonomi lama). Aturan yang ditegakkan:

1. **Wajib `--final`.** Tanpa flag itu, skrip menolak berjalan dan TIDAK
   membaca `data/splits/test_human_locked/`.
2. **Verifikasi integritas.** SHA-256 `test_human_locked/checksum.sha256`
   dicocokkan dengan isi `test.csv`, dan `s4_frozen_config.json` diverifikasi
   lewat hash-nya (mengubah T*/τ setelah beku = hasil final batal).
3. **Satu kali evaluasi terpisah** untuk rezim S1, S2, S3, dan S4 pada
   himpunan uji manusia yang SAMA.
4. **Uji H₁/H₂/H₃** (Tabel 3.12) memakai `stat_tests.py`.
5. **Ekspor kandidat Error Analysis** (Tabel 3.11 #9) untuk analisis kualitatif.

Seluruh angka ditulis ke `experiments/results/research/` (Aturan #7: sumber
tunggal angka). Tidak memanggil LLM dan tidak melatih GPU di unit test:
`pemuat_model`/`pemuat_final` dapat diinjeksi model tiruan.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
import pandas as pd

from ml.research.common import (
    RESEARCH_OUT,
    TAKSONOMI,
    assert_bukan_data_terkunci,
    sha256_berkas,
    simpan_json,
)
from ml.research.error_analysis import kandidat_error_analysis
from ml.research.run_scenarios import (
    buat_model,
    metrik_lengkap,
    proba_matriks_11,
    profil_dataset,
)
from ml.research.s4_selective import (
    kurva_risk_coverage,
    muat_config,
    predict_with_abstain,
    ringkas_keputusan,
    softmax,
)
from ml.research.stat_tests import (
    bootstrap_ci_metrik,
    koreksi_holm,
    mcnemar,
    mcnemar_subset_diterima,
    paired_bootstrap_cluster,
    route_mask,
)

ROOT = Path(__file__).resolve().parents[2]
TEST_HUMAN = ROOT / "data" / "splits" / "test_human_locked"
FROZEN_DEFAULT = RESEARCH_OUT / "s4_frozen_config.json"

SKENARIO_FINAL = ("S1", "S2", "S3", "S4")


class ButuhFlagFinal(RuntimeError):
    """Dilempar bila evaluasi final diminta tanpa `--final` eksplisit."""


# --------------------------------------------------------------- verifikasi
def verifikasi_checksum(test_dir: Path, final: bool) -> dict[str, Any]:
    """Cocokkan SHA-256 test.csv dengan checksum.sha256 (wajib `--final`)."""
    if not final:
        raise ButuhFlagFinal(
            "Evaluasi final menolak berjalan tanpa `--final`. Data held-out test "
            "manusia hanya boleh dibuka atas instruksi eksplisit pemilik repo."
        )
    test_dir = Path(test_dir)
    path_test = test_dir / "test.csv"
    path_checksum = test_dir / "checksum.sha256"
    assert_bukan_data_terkunci(path_test, final=True)
    if not path_test.exists():
        raise FileNotFoundError(f"{path_test} tidak ditemukan.")
    if not path_checksum.exists():
        raise FileNotFoundError(f"{path_checksum} tidak ditemukan; segel hilang.")
    tercatat = path_checksum.read_text(encoding="utf-8").strip().split()[0]
    aktual = sha256_berkas(path_test)
    if aktual != tercatat:
        raise ValueError(
            "Checksum test_human_locked TIDAK cocok — data uji berubah setelah "
            f"disegel (tercatat {tercatat[:12]}…, aktual {aktual[:12]}…)."
        )
    return {
        "test_dir": str(test_dir),
        "checksum": tercatat,
        "terverifikasi": True,
        "n_baris": int(len(pd.read_csv(path_test))),
    }


def verifikasi_frozen(path: Path | None) -> dict[str, Any]:
    """Verifikasi hash konfigurasi beku (T*, τ, model)."""
    target = Path(path) if path else FROZEN_DEFAULT
    if not target.exists():
        raise FileNotFoundError(
            f"{target} tidak ada. Jalankan TAHAP 3 (S4) dan bekukan konfigurasi "
            "sebelum evaluasi final."
        )
    cfg = muat_config(target.parent)
    return {
        "path": str(target),
        "config_hash": cfg.get("config_hash"),
        "temperature": cfg.get("temperature", {}).get("T"),
        "threshold": cfg.get("threshold", {}).get("tau"),
    }


# --------------------------------------------------------------- pemuat data
def muat_data_final(
    skenario: Sequence[str], test_dir: Path | str = TEST_HUMAN
) -> dict[str, dict[str, pd.DataFrame]]:
    """Pemuat data NYATA untuk evaluasi final (dipakai hanya setelah --final lolos).

    - S1 : `muat_skenario("S1")` (train/val sintetis grouped) + `val_sintetis`
           untuk perbandingan H₁;
    - S2 : `muat_skenario("S2")` (train/val manusia);
    - S3 : `muat_skenario("S3")` (hybrid);
    - S4 : basis S3 (fallback S2) — evaluasi kalibrasi/abstention di atas model
           yang sama, bukan training baru.
    `test` SELALU `test_human_locked/test.csv`; fungsi ini dipanggil hanya
    setelah `verifikasi_checksum(..., final=True)` sukses di `main()`.
    """
    from ml.research.run_scenarios import DatasetTidakTersedia, ada_data_primer, muat_skenario

    test_dir = Path(test_dir)
    path_test = test_dir / "test.csv"
    assert_bukan_data_terkunci(path_test, final=True)
    if not path_test.exists():
        raise FileNotFoundError(f"{path_test} tidak ditemukan; jalankan TAHAP 0 dulu.")
    test = pd.read_csv(path_test)
    for kolom in ("text_masked", "target_biro"):
        if kolom not in test.columns:
            raise ValueError(f"{path_test.name} wajib punya kolom '{kolom}'")

    hasil: dict[str, dict[str, pd.DataFrame]] = {}
    cache: dict[str, dict[str, pd.DataFrame]] = {}

    def _basis(nama: str) -> dict[str, pd.DataFrame]:
        if nama not in cache:
            cache[nama] = muat_skenario(nama)
        return cache[nama]

    for s in skenario:
        if s == "S1":
            basis = _basis("S1")
            hasil[s] = {
                "train": basis["train"],
                "val": basis["val"],
                "test": test,
                "val_sintetis": basis["val"],
            }
        elif s == "S2":
            basis = _basis("S2")
            hasil[s] = {"train": basis["train"], "val": basis["val"], "test": test}
        elif s == "S3":
            basis = _basis("S3")
            hasil[s] = {"train": basis["train"], "val": basis["val"], "test": test}
        elif s == "S4":
            nama = "S3" if ada_data_primer() else "S2"
            try:
                basis = _basis(nama)
            except DatasetTidakTersedia as err:
                raise DatasetTidakTersedia(
                    f"S4 butuh data primer ({nama}): {err}"
                ) from err
            hasil[s] = {"train": basis["train"], "val": basis["val"], "test": test}
        else:
            raise ValueError(f"skenario tidak dikenal: {s}")
    return hasil


# --------------------------------------------------------------- evaluasi
def _fit_model(skenario: str, model: str, seed: int, data, spek_m2, pemuat_model):
    train = data["train"]
    teks_train = train["text_masked"].astype(str).tolist()
    y_train = train["target_biro"].astype(str).tolist()
    groups = train["family"].astype(str).tolist() if "family" in train.columns else None

    if pemuat_model is not None:
        clf = pemuat_model(skenario, model, seed)
    else:
        clf = buat_model(model, seed, groups=groups is not None, spek_m2=spek_m2)

    val = data.get("val")
    teks_val = val["text_masked"].astype(str).tolist() if val is not None else None
    label_val = val["target_biro"].astype(str).tolist() if val is not None else None
    try:
        clf.fit(teks_train, y_train, groups=groups, teks_val=teks_val, label_val=label_val)
    except TypeError:
        clf.fit(teks_train, y_train, groups=groups)
    return clf


def _proba_dari_logits_atau_proba(clf, teks, proba) -> np.ndarray:
    """Ambil logits mentah bila tersedia; jika tidak, log(proba) sebagai proksi sah."""
    if hasattr(clf, "predict_logits"):
        try:
            return np.asarray(clf.predict_logits(teks), dtype=float)
        except (RuntimeError, AttributeError):
            pass
    return np.log(np.clip(proba, 1e-12, 1.0))


def evaluasi_rezim(
    skenario: str,
    data: dict[str, pd.DataFrame],
    model: str = "m2",
    seed: int = 42,
    spek_m2: Any = None,
    suhu: float = 1.0,
    tau: float | None = None,
    pemuat_model: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Latih sesuai rezim lalu evaluasi SEKALI pada held-out test manusia.

    `data` wajib memuat `train` (sesuai rezim) dan `test` (held-out manusia).
    Untuk S4, `suhu` & `tau` berasal dari konfigurasi beku.
    """
    if "test" not in data:
        raise ValueError("`data['test']` (held-out manusia) wajib diberikan.")
    clf = _fit_model(skenario, model, seed, data, spek_m2, pemuat_model)

    test = data["test"]
    teks = test["text_masked"].astype(str).tolist()
    y_true = test["target_biro"].astype(str).tolist()
    pred = [str(p) for p in clf.predict(teks)]
    proba = proba_matriks_11(
        np.asarray(clf.predict_proba(teks), dtype=float), list(clf.classes_)
    )
    metrik = metrik_lengkap(y_true, pred, proba)

    hasil: dict[str, Any] = {
        "skenario": skenario,
        "model": model,
        "seed": seed,
        "n_test": len(y_true),
        "metrik": metrik,
        "profil_test": profil_dataset(test.get("source", [])),
    }

    # S4: selective prediction (T=1,0 vs T*) — bila suhu/tau diberikan.
    logits = _proba_dari_logits_atau_proba(clf, teks, proba)
    if tau is not None:
        proba_ts = softmax(logits / max(suhu, 1e-6))
        keputusan = predict_with_abstain(logits, temperature=suhu, tau=tau)
        kurva = kurva_risk_coverage(proba_ts, y_true)
        hasil.update(
            {
                "suhu": suhu,
                "tau": tau,
                "nll_t1": round(
                    float(-np.mean(np.log(np.clip(
                        proba[np.arange(len(y_true)),
                              [TAKSONOMI.index(t) for t in y_true]], 1e-12, 1.0)))), 6
                ),
                "nll_ts": round(
                    float(-np.mean(np.log(np.clip(
                        proba_ts[np.arange(len(y_true)),
                                 [TAKSONOMI.index(t) for t in y_true]], 1e-12, 1.0)))), 6
                ),
                "ringkasan_aksi": ringkas_keputusan(keputusan),
                "kurva_risk_coverage": kurva,
            }
        )

    # Error analysis (Tabel 3.11 #9)
    hasil["error_analysis"] = kandidat_error_analysis(
        y_true,
        pred,
        proba,
        secondary_topics=(
            test["secondary_topics"].astype(str).tolist()
            if "secondary_topics" in test.columns
            else None
        ),
        teks_masked=teks,
        respondent_id=(
            test["respondent_id"].astype(str).tolist()
            if "respondent_id" in test.columns
            else None
        ),
    )

    # Simpan prediksi per baris untuk uji statistik (logits & proba).
    hasil["_arrays"] = {
        "y_true": y_true,
        "y_pred": pred,
        "proba": proba,
        "logits": logits,
        "groups": (
            test["respondent_id"].astype(str).tolist()
            if "respondent_id" in test.columns
            else [f"baris-{i}" for i in range(len(y_true))]
        ),
    }
    return hasil


# ------------------------------------------------------------------- H1-H3
def uji_h1(
    sintetis: dict[str, Any],
    manusia: dict[str, Any],
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 42,
) -> dict[str, Any]:
    """H₁: S1 val sintetis vs S1 held-out manusia (Macro-F1, ECE, NLL).

    Barisnya TIDAK berpasangan (himpunan berbeda) → CI klaster dihitung per
    himpunan, selisih dilaporkan sebagai titik estimasi, dan `berpasangan=False`
    dicatat jujur.
    """
    keluaran: dict[str, Any] = {"hipotesis": "H1", "berpasangan": False}
    for nama_metrik in ("macro_f1", "ece_15bin", "nll"):
        ci_s = bootstrap_ci_metrik(
            sintetis["y_true"], sintetis["y_pred"], sintetis["groups"],
            metric=nama_metrik,
            proba=sintetis["proba"] if nama_metrik != "macro_f1" else None,
            n_resamples=n_resamples, alpha=alpha, seed=seed,
        )
        ci_m = bootstrap_ci_metrik(
            manusia["y_true"], manusia["y_pred"], manusia["groups"],
            metric=nama_metrik,
            proba=manusia["proba"] if nama_metrik != "macro_f1" else None,
            n_resamples=n_resamples, alpha=alpha, seed=seed,
        )
        keluaran[nama_metrik] = {
            "sintetis": ci_s,
            "manusia": ci_m,
            "selisih_titik": round(ci_s["nilai"] - ci_m["nilai"], 6),
            "ci_tidak_tumpang_tindih": bool(
                ci_s["ci_upper"] < ci_m["ci_lower"] or ci_m["ci_upper"] < ci_s["ci_lower"]
            ),
        }
    turun = keluaran["macro_f1"]["selisih_titik"] > 0
    naik_ece = keluaran["ece_15bin"]["selisih_titik"] < 0
    naik_nll = keluaran["nll"]["selisih_titik"] < 0
    keluaran["penurunan_terdeteksi"] = bool(turun or naik_ece or naik_nll)
    keluaran["catatan"] = (
        "H₁ membandingkan dua himpunan berbeda; tidak ada uji berpasangan. "
        "Kesimpulan memakai arah selisih + CI klaster per himpunan."
    )
    return keluaran


def uji_h2(
    pasangan: Sequence[dict[str, Any]],
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 42,
) -> dict[str, Any]:
    """H₂: McNemar + paired cluster bootstrap Macro-F1, dikoreksi Holm.

    `pasangan` tiap item: {label_a, label_b, y_true, pred_a, pred_b, groups}.
    """
    hasil = []
    p_values = {}
    for item in pasangan:
        label = f"{item['label_a']}_vs_{item['label_b']}"
        mc = mcnemar(item["y_true"], item["pred_a"], item["pred_b"], alpha=alpha)
        bs = paired_bootstrap_cluster(
            item["y_true"], item["pred_a"], item["pred_b"], item["groups"],
            metric="macro_f1", n_resamples=n_resamples, alpha=alpha, seed=seed,
        )
        hasil.append({"perbandingan": label, "mcnemar": mc, "bootstrap": bs})
        p_values[label] = mc["p_value"]
    return {
        "hipotesis": "H2",
        "perbandingan": hasil,
        "holm": koreksi_holm(p_values, alpha=alpha),
    }


def _hitung_hce(data: dict[str, Any], ambang: float = 0.90) -> int:
    """Jumlah salah prediksi dengan keyakinan > ambang (Tabel 3.11 #7)."""
    y_true = np.asarray(data["y_true"])
    y_pred = np.asarray(data["y_pred"])
    proba = np.asarray(data["proba"], dtype=float)
    conf = proba.max(axis=1)
    salah = y_pred != y_true
    return int((salah & (conf > ambang)).sum())


def uji_h3(
    t1: dict[str, Any],
    tstar: dict[str, Any],
    tau: float,
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 42,
    pembanding: dict[str, Any] | None = None,
    ambang_hce: float = 0.90,
) -> dict[str, Any]:
    """H₃: T=1,0 vs T* — ECE, NLL, error>0,90, Risk–Coverage, McNemar.

    Catatan kejujuran: Temperature Scaling bersifat monoton pada logits dan
    TIDAK mengubah `argmax`, sehingga prediksi T=1,0 dan T* identik. McNemar
    pada subset ROUTE yang sama karena itu degenerat (b=c=0) — nilainya tetap
    dilaporkan dengan penanda `degenerate_argmax_invarian=True`. Efek T*
    diukur lewat ECE, NLL, error > 0,90, dan Risk(τ). Bila `pembanding`
    (model lain) diberikan, McNemar dijalankan pada subset ROUTE antara model
    tersebut dan T* — perbandingan yang bermakna.
    """
    mc_ece = paired_bootstrap_cluster(
        t1["y_true"], t1["y_pred"], tstar["y_pred"], t1["groups"],
        metric="ece_15bin", n_resamples=n_resamples, alpha=alpha, seed=seed,
        proba_a=t1["proba"], proba_b=tstar["proba"], tau=tau,
    )
    mc_nll = paired_bootstrap_cluster(
        t1["y_true"], t1["y_pred"], tstar["y_pred"], t1["groups"],
        metric="nll", n_resamples=n_resamples, alpha=alpha, seed=seed,
        proba_a=t1["proba"], proba_b=tstar["proba"], tau=tau,
    )
    mc_risk = paired_bootstrap_cluster(
        t1["y_true"], t1["y_pred"], tstar["y_pred"], t1["groups"],
        metric="risk", n_resamples=n_resamples, alpha=alpha, seed=seed,
        proba_a=t1["proba"], proba_b=tstar["proba"], tau=tau,
    )

    mcn_subset = mcnemar_subset_diterima(
        t1["y_true"], t1["y_pred"], tstar["y_pred"],
        proba_a=tstar["proba"], proba_b=tstar["proba"], tau=tau, alpha=alpha,
    )
    mcn_subset["degenerate_argmax_invarian"] = True
    mcn_subset["catatan"] = (
        "Temperature Scaling tidak mengubah argmax(logits); pada subset ROUTE "
        "yang sama b=c=0 (bukan bukti 'tidak ada perbedaan'). Efek T* diukur "
        "lewat ECE, NLL, error > 0,90, dan Risk(tau)."
    )

    hasil: dict[str, Any] = {
        "hipotesis": "H3",
        "tau": tau,
        "ece": mc_ece,
        "nll": mc_nll,
        "risk": mc_risk,
        "high_confidence_error": {
            "ambang": ambang_hce,
            "t1": _hitung_hce(t1, ambang_hce),
            "ts": _hitung_hce(tstar, ambang_hce),
            "delta_t1_minus_ts": _hitung_hce(t1, ambang_hce) - _hitung_hce(tstar, ambang_hce),
        },
        "mcnemar_subset_route": mcn_subset,
        "holm": koreksi_holm(
            {
                "ece": mc_ece["p_value"],
                "nll": mc_nll["p_value"],
                "risk": mc_risk["p_value"],
            },
            alpha=alpha,
        ),
        "coverage_route": float(route_mask(tstar["proba"], tau).mean()),
    }

    if pembanding is not None:
        # McNemar bermakna: dua MODEL BERBEDA pada subset ROUTE model A.
        hasil["mcnemar_vs_pembanding"] = mcnemar_subset_diterima(
            tstar["y_true"], tstar["y_pred"], pembanding["y_pred"],
            proba_a=tstar["proba"], proba_b=pembanding["proba"], tau=tau, alpha=alpha,
        )
    return hasil


# ---------------------------------------------------------------------- CLI
def _rangkai_arrays(hasil: dict[str, Any]) -> dict[str, Any]:
    arr = hasil.get("_arrays", {})
    return {
        "y_true": arr.get("y_true"),
        "y_pred": arr.get("y_pred"),
        "proba": arr.get("proba"),
        "groups": arr.get("groups"),
    }


def _tanpa_arrays(hasil: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in hasil.items() if k != "_arrays"}


def main(argv: list[str] | None = None, pemuat_final=None) -> int:
    ap = argparse.ArgumentParser(
        description="TAHAP 6 — evaluasi final sekali pakai pada held-out test manusia."
    )
    ap.add_argument("--final", action="store_true", help="Wajib: buka held-out test manusia.")
    ap.add_argument("--scenarios", default=",".join(SKENARIO_FINAL))
    ap.add_argument("--model", default="m2", choices=["m1", "m2"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--test-dir", default=str(TEST_HUMAN))
    ap.add_argument("--frozen-config", default=str(FROZEN_DEFAULT))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--n-resamples", type=int, default=2000)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if not args.final:
        print(
            "[GAGAL] Evaluasi final membutuhkan --final eksplisit. Data held-out "
            "test manusia tidak dibuka tanpa instruksi pemilik repo (Aturan #1)."
        )
        return 2

    out_dir = Path(args.out_dir) if args.out_dir else RESEARCH_OUT

    try:
        info_test = verifikasi_checksum(Path(args.test_dir), final=args.final)
        info_frozen = verifikasi_frozen(Path(args.frozen_config))
    except (ButuhFlagFinal, FileNotFoundError, ValueError) as err:
        print(f"[GAGAL] {err}")
        return 3

    print(f"[OK] checksum test: {info_test['checksum'][:12]}… ({info_test['n_baris']} baris)")
    print(f"[OK] frozen config: T={info_frozen['temperature']} tau={info_frozen['threshold']}")

    if args.dry_run:
        print("[dry-run] verifikasi lolos; evaluasi tidak dijalankan.")
        return 0

    skenario = [s.strip() for s in args.scenarios.split(",") if s.strip()]
    # Pemuat default NYATA; unit test menyuntik pemuat_final sendiri (tmp_path).
    pemuat = pemuat_final or muat_data_final
    try:
        data_semua = pemuat(skenario, Path(args.test_dir))
    except (FileNotFoundError, ValueError, RuntimeError) as err:
        print(f"[GAGAL] memuat data final: {err}")
        return 4
    hasil_rezim: dict[str, Any] = {}
    for nama in skenario:
        data = data_semua[nama]
        hasil = evaluasi_rezim(
            nama,
            data,
            model=args.model,
            seed=args.seed,
            suhu=float(info_frozen["temperature"] or 1.0),
            tau=float(info_frozen["threshold"]) if nama == "S4" else None,
        )
        simpan_json(
            _tanpa_arrays(hasil), f"final_{nama}_{args.model}.json", out_dir=out_dir
        )
        hasil_rezim[nama] = hasil

    keluaran: dict[str, Any] = {
        "provenance": {
            "status": "FINAL",
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "model": args.model,
            "seed": args.seed,
            "checksum_test": info_test["checksum"],
            "frozen": info_frozen,
        },
        "rezim": {k: _tanpa_arrays(v) for k, v in hasil_rezim.items()},
    }

    if "S1" in hasil_rezim and "S1" in data_semua:
        sintetis = data_semua["S1"].get("val_sintetis")
        if sintetis is not None:
            dari_sintetis = evaluasi_rezim(
                "S1_sintetis", {"train": data_semua["S1"]["train"], "test": sintetis},
                model=args.model, seed=args.seed,
            )
            keluaran["H1"] = uji_h1(
                _rangkai_arrays(dari_sintetis),
                _rangkai_arrays(hasil_rezim["S1"]),
                n_resamples=args.n_resamples,
            )

    humans = [s for s in ("S1", "S2", "S3") if s in hasil_rezim]
    if len(humans) >= 2:
        pasangan = []
        for i in range(len(humans)):
            for j in range(i + 1, len(humans)):
                a, b = humans[i], humans[j]
                pasangan.append(
                    {
                        "label_a": a,
                        "label_b": b,
                        "y_true": hasil_rezim[a]["_arrays"]["y_true"],
                        "pred_a": hasil_rezim[a]["_arrays"]["y_pred"],
                        "pred_b": hasil_rezim[b]["_arrays"]["y_pred"],
                        "groups": hasil_rezim[a]["_arrays"]["groups"],
                    }
                )
        keluaran["H2"] = uji_h2(pasangan, n_resamples=args.n_resamples)

    if "S4" in hasil_rezim:
        arr = hasil_rezim["S4"]["_arrays"]
        tstar = {
            "y_true": arr["y_true"],
            "y_pred": predict_with_abstain(
                arr["logits"], temperature=float(info_frozen["temperature"] or 1.0),
                tau=float(info_frozen["threshold"]),
            ),
            "proba": softmax(
                arr["logits"] / max(float(info_frozen["temperature"] or 1.0), 1e-6)
            ),
            "groups": arr["groups"],
        }
        # Ambil prediksi per baris dari keputusan (predicted_biro).
        tstar["y_pred"] = [k["predicted_biro"] for k in tstar["y_pred"]]
        keluaran["H3"] = uji_h3(
            arr, tstar, tau=float(info_frozen["threshold"]),
            n_resamples=args.n_resamples,
        )

    path = simpan_json(keluaran, "final_summary.json", out_dir=out_dir)
    print(f"[OK] hasil final: {path}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())
