"""Kalibrasi ambang deteksi duplikat (E-18).

Masalah: `DUP_THRESHOLD_HIGH=0,85` dan `LOW=0,65` selama ini **tidak pernah diukur**.
Tanpa pengukuran, ambang itu hanya tebakan: bisa terlalu longgar (kasus berbeda
dianggap duplikat) atau terlalu ketat (duplikat nyata lolos).

Skrip ini:
1. Membangun pasangan teks **berlabel** dari dataset: pasangan dari keluarga
   template yang sama = duplikat (positif), beda biro = bukan duplikat (negatif).
2. Menyapu ambang kandidat dan menghitung precision/recall/F1.
3. Memilih ambang terbaik secara terukur, bukan tebakan.
4. Menulis hasil ke `experiments/results/dup_threshold_calibration.json`.

Pemakaian:
    python ml/eval/calibrate_duplicates.py --samples 400
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from app.services.embeddings import compute_text_embedding, cosine_similarity  # noqa: E402
from ml.eval.build_grouped_splits import template_key  # noqa: E402

BIRO_DIR = ROOT / "data" / "biro"
OUT = ROOT / "experiments" / "results" / "dup_threshold_calibration.json"


def bangun_pasangan(df: pd.DataFrame, n_pos: int, n_neg: int, seed: int = 0):
    """Bangun pasangan positif (keluarga sama) dan negatif (biro beda)."""
    rng = random.Random(seed)
    df = df.copy()
    df["family"] = [template_key(t) for t in df["text_masked"]]

    # Positif: dua baris dari keluarga yang sama, teks berbeda
    per_fam: dict[str, list[int]] = {}
    for idx, fam in zip(df.index, df["family"]):
        per_fam.setdefault(fam, []).append(idx)
    fam_multi = [f for f, idxs in per_fam.items() if len(idxs) >= 2]
    rng.shuffle(fam_multi)

    positif = []
    for fam in fam_multi:
        if len(positif) >= n_pos:
            break
        a, b = rng.sample(per_fam[fam], 2)
        ta, tb = str(df.loc[a, "text_masked"]), str(df.loc[b, "text_masked"])
        if ta != tb:  # pasangan identik tidak informatif untuk kalibrasi
            positif.append((ta, tb, 1))

    # Negatif: dua baris dengan target_biro BERBEDA
    by_biro: dict[str, list[int]] = {}
    for idx, biro in zip(df.index, df["target_biro"]):
        by_biro.setdefault(str(biro), []).append(idx)
    biros = [b for b, idxs in by_biro.items() if idxs]
    negatif = []
    while len(negatif) < n_neg and len(biros) >= 2:
        b1, b2 = rng.sample(biros, 2)
        a = rng.choice(by_biro[b1])
        b = rng.choice(by_biro[b2])
        negatif.append((str(df.loc[a, "text_masked"]), str(df.loc[b, "text_masked"]), 0))

    return positif, negatif


def metrik_pada_ambang(pasangan_skor: list[tuple[float, int]], ambang: float) -> dict:
    """Precision/recall/F1 bila skor >= ambang dianggap duplikat."""
    tp = fp = fn = tn = 0
    for skor, label in pasangan_skor:
        tebak = skor >= ambang
        if tebak and label == 1:
            tp += 1
        elif tebak and label == 0:
            fp += 1
        elif not tebak and label == 1:
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {
        "ambang": round(ambang, 2),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Kalibrasi ambang duplikat (E-18)")
    ap.add_argument("--samples", type=int, default=400, help="Pasangan positif & negatif masing-masing")
    ap.add_argument("--json-out", default=str(OUT))
    args = ap.parse_args()

    print("[1/4] Muat korpus")
    df = pd.concat([pd.read_csv(p) for p in sorted(BIRO_DIR.glob("*.csv"))], ignore_index=True)
    print(f"    {len(df)} baris")

    print(f"[2/4] Bangun pasangan berlabel ({args.samples} positif, {args.samples} negatif)")
    positif, negatif = bangun_pasangan(df, args.samples, args.samples)
    print(f"    positif {len(positif)} | negatif {len(negatif)}")

    print("[3/4] Hitung kemiripan setiap pasangan")
    pasangan_skor: list[tuple[float, int]] = []
    for ta, tb, label in positif + negatif:
        va = compute_text_embedding(ta)
        vb = compute_text_embedding(tb)
        pasangan_skor.append((cosine_similarity(va, vb), label))

    skor_pos = sorted(s for s, label in pasangan_skor if label == 1)
    skor_neg = sorted(s for s, label in pasangan_skor if label == 0)

    def kuantil(xs, q):
        if not xs:
            return None
        return round(xs[min(len(xs) - 1, int(q * len(xs)))], 4)

    print("[4/4] Sapu ambang")
    hasil = []
    for i in range(20, 96, 5):  # 0.20 .. 0.95
        hasil.append(metrik_pada_ambang(pasangan_skor, i / 100))

    terbaik = max(hasil, key=lambda r: (r["f1"], r["precision"]))
    print(f"    {'AMBANG':>7} {'PREC':>7} {'REC':>7} {'F1':>7}")
    for r in hasil:
        tanda = " <- terbaik" if r is terbaik else ""
        print(f"    {r['ambang']:>7.2f} {r['precision']:>7.3f} {r['recall']:>7.3f} {r['f1']:>7.3f}{tanda}")

    report = {
        "_provenance": {
            "status": "TERUKUR",
            "metode": (
                "Pasangan berlabel dari korpus template: keluarga template sama = duplikat, "
                "target_biro berbeda = bukan duplikat. Embedding sesuai EMBEDDING_BACKEND aktif."
            ),
            "catatan": (
                "Angka ini mengukur kemampuan embedding saat ini pada pola template. "
                "Pada teks manusia hasilnya wajib diukur ulang (butuh data riil, E-15)."
            ),
            "n_positif": len(positif),
            "n_negatif": len(negatif),
        },
        "distribusi_skor": {
            "positif": {"median": kuantil(skor_pos, 0.5), "p10": kuantil(skor_pos, 0.10), "p90": kuantil(skor_pos, 0.90)},
            "negatif": {"median": kuantil(skor_neg, 0.5), "p90": kuantil(skor_neg, 0.90), "maks": round(max(skor_neg), 4) if skor_neg else None},
        },
        "sapuan_ambang": hasil,
        "ambang_terbaik": terbaik,
        "ambang_lama": {"high": 0.85, "low": 0.65, "terukur": False},
        "rekomendasi": (
            f"Set DUP_THRESHOLD_HIGH={terbaik['ambang']:.2f} "
            f"(precision {terbaik['precision']:.2f}, recall {terbaik['recall']:.2f}). "
            "Turunkan/revisi bila data manusia tersedia."
        ),
    }

    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nDitulis: {out.relative_to(ROOT)}")
    print(report["rekomendasi"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
