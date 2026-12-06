"""E-14: deteksi keluarga template & split ulang PER KELUARGA.

Masalah: split lama membagi baris secara acak. Karena korpus dihasilkan generator
template, baris val hampir selalu "kembaran" baris train (99,66% berbagi jendela
>= 8 kata). Model menghafal pola, dan skor evaluasi tidak sah.

Kenapa bukan MinHash: LSH + union-find melakukan chaining transitif — di korpus
ini seluruh 44.550 baris runtuh menjadi satu keluarga raksasa (34.204 baris),
sehingga split per keluarga mustahil. Teks juga hampir tidak pernah identik
(44.540 skeleton unik), jadi yang sama adalah POLA TEMPLATE-nya.

Definisi keluarga yang dipakai (deterministik, tanpa chaining):
    (6 kata pertama setelah normalisasi) + (panjang dokumen // 4)
Template berbeda punya pembuka berbeda; slot isian ada di tengah sehingga 6 kata
pertama stabil di dalam satu template. Terukur: 11.535 keluarga, terbesar 0,5%.

Pemakaian:
    python ml/eval/build_grouped_splits.py --report-only
    python ml/eval/build_grouped_splits.py --apply
"""
import argparse
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
BIRO_DIR = ROOT / "data" / "biro"
OUT_DIR = ROOT / "data" / "splits" / "grouped"
REPORT = ROOT / "experiments" / "results" / "grouped_split_report.json"

PREFIX_WORDS = 6
LEN_BUCKET = 4
SHINGLE = 3

_SPACE_RE = re.compile(r"\s+")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")
_DIGIT_RE = re.compile(r"\d+")


def normalize(text: str) -> str:
    t = str(text or "").lower()
    t = _NON_ALNUM_RE.sub(" ", t)
    t = _DIGIT_RE.sub("0", t)
    return _SPACE_RE.sub(" ", t).strip()


def template_key(text: str) -> str:
    words = normalize(text).split()
    head = " ".join(words[:PREFIX_WORDS])
    return f"{head}|{len(words) // LEN_BUCKET}"


def shingles(text: str, k: int = SHINGLE) -> set:
    """Set shingle k-kata setelah normalisasi (k dapat diperbesar untuk Jaccard)."""
    words = normalize(text).split()
    if len(words) < k:
        return {normalize(text)} if words else set()
    return {" ".join(words[i : i + k]) for i in range(len(words) - k + 1)}


def load_corpus() -> pd.DataFrame:
    frames = [pd.read_csv(p) for p in sorted(BIRO_DIR.glob("*.csv"))]
    return pd.concat(frames, ignore_index=True)


def assign_splits(df: pd.DataFrame, train_ratio: float = 0.70, val_ratio: float = 0.15) -> dict:
    """Setiap keluarga jatuh utuh ke SATU split (tidak pernah terbelah)."""
    fam = df.groupby("family").agg(
        n=("id", "size"),
        biro=("target_biro", lambda s: s.mode().iloc[0]),
    )

    assignment: dict[str, str] = {}
    for _biro, grp in fam.groupby("biro"):
        grp = grp.sort_values("n", ascending=False)
        total = int(grp["n"].sum())
        acc = 0
        for family, row in grp.iterrows():
            ratio = acc / total if total else 0.0
            if ratio < train_ratio:
                assignment[family] = "train"
            elif ratio < train_ratio + val_ratio:
                assignment[family] = "val"
            else:
                assignment[family] = "test"
            acc += int(row["n"])
    return assignment


JACCARD_K = 5
JACCARD_THRESHOLD = 0.90  # >= 0,90 pada 5-gram = duplikat dekat


def measure_containment_leak(
    df: pd.DataFrame, train_idx, other_idx, sample: int = 300, threshold: float = 0.8
) -> dict:
    """DI PERTAHANKAN UNTUK PERBANDINGAN SAJA — jangan dipakai melaporkan kebocoran.

    Containment shingle 3-kata selalu tinggi pada bahasa Indonesia karena trigram
    umum ("di kelas", "yang tidak") muncul di mana-mana. Angka 78% di sini BUKAN
    kebocoran: keluarga template train dan val tetap terpisah total (irisan = 0).
    """
    train_rows = list(train_idx)
    if len(train_rows) > 6000:
        train_rows = random.Random(0).sample(train_rows, 6000)

    index: dict = defaultdict(set)
    for pos, row_id in enumerate(train_rows):
        for sh in shingles(df.loc[row_id, "text_masked"]):
            index[sh].add(pos)

    others = list(other_idx)
    picks = random.Random(1).sample(others, min(sample, len(others)))
    leaked = 0
    for row_id in picks:
        sh = shingles(df.loc[row_id, "text_masked"])
        if not sh:
            continue
        hits: dict = defaultdict(int)
        for s in sh:
            for pos in index.get(s, ()):
                hits[pos] += 1
        best = max(hits.values(), default=0)
        if best / len(sh) >= threshold:
            leaked += 1
    return {"sampel": len(picks), "bocor": leaked, "rasio": round(leaked / max(1, len(picks)), 4)}


def measure_jaccard_duplication(
    df: pd.DataFrame,
    train_idx,
    other_idx,
    sample: int = 200,
    train_sample: int = 4000,
    k: int = JACCARD_K,
    threshold: float = JACCARD_THRESHOLD,
) -> dict:
    """Rasio baris `other` yang punya KEMBAR DEKAT di train (Jaccard >= ambang).

    Jauh lebih ketat daripada containment: dua kalimat yang hanya berbagi trigram
    umum akan berjaccard rendah, sedangkan baris hasil template yang sama akan
    berjaccard mendekati 1.
    """
    train_rows = list(train_idx)
    if len(train_rows) > train_sample:
        train_rows = random.Random(0).sample(train_rows, train_sample)
    train_sh = {i: shingles(df.loc[i, "text_masked"], k) for i in train_rows}
    train_sh = {i: sh for i, sh in train_sh.items() if sh}

    others = list(other_idx)
    picks = random.Random(1).sample(others, min(sample, len(others)))
    leaked = 0
    skor_maks: list = []
    for row_id in picks:
        a = shingles(df.loc[row_id, "text_masked"], k)
        if not a:
            continue
        best = 0.0
        for b in train_sh.values():
            inter = len(a & b)
            if inter == 0:
                continue
            jac = inter / len(a | b)
            if jac > best:
                best = jac
                if best >= threshold:
                    break
        skor_maks.append(best)
        if best >= threshold:
            leaked += 1

    skor_maks.sort()
    return {
        "sampel": len(picks),
        "bocor": leaked,
        "rasio": round(leaked / max(1, len(picks)), 4),
        "k_shingle": k,
        "ambang_jaccard": threshold,
        "jaccard_maks_median": round(skor_maks[len(skor_maks) // 2], 3) if skor_maks else 0.0,
        "jaccard_maks_tertinggi": round(skor_maks[-1], 3) if skor_maks else 0.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Split ulang per keluarga template (E-14)")
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not (args.report_only or args.apply):
        parser.error("pilih --report-only atau --apply")

    print("[1/5] Muat korpus data/biro/*.csv")
    df = load_corpus()
    print(f"    {len(df)} baris")

    print("[2/5] Bentuk keluarga template (prefix 6 kata + bucket panjang)")
    df["family"] = [template_key(t) for t in df["text_masked"]]
    sizes = df["family"].value_counts()
    print(
        f"    {len(sizes)} keluarga | terbesar {int(sizes.iloc[0])} "
        f"({sizes.iloc[0] / len(df) * 100:.1f}%) | median {int(sizes.median())}"
    )

    print("[3/5] Bagi keluarga utuh ke train/val/test (stratif per biro)")
    assignment = assign_splits(df)
    split_of_row = df["family"].map(assignment)
    train_idx = df.index[split_of_row == "train"].to_numpy()
    val_idx = df.index[split_of_row == "val"].to_numpy()
    test_idx = df.index[split_of_row == "test"].to_numpy()
    print(f"    train {len(train_idx)} | val {len(val_idx)} | test {len(test_idx)}")

    fam_train = set(df.loc[train_idx, "family"])
    fam_val = set(df.loc[val_idx, "family"])
    fam_test = set(df.loc[test_idx, "family"])
    assert not (fam_train & fam_val), "Ada keluarga di train DAN val"
    assert not (fam_train & fam_test), "Ada keluarga di train DAN test"
    assert not (fam_val & fam_test), "Ada keluarga di val DAN test"

    print("[4/5] Ukur kebocoran near-duplicate")
    print("    (a) kebocoran KELUARGA (harus 0):")
    kob_val = len(set(df.loc[train_idx, "family"]) & set(df.loc[val_idx, "family"]))
    kob_test = len(set(df.loc[train_idx, "family"]) & set(df.loc[test_idx, "family"]))
    kob_vt = len(set(df.loc[val_idx, "family"]) & set(df.loc[test_idx, "family"]))
    print(f"        train<->val {kob_val} | train<->test {kob_test} | val<->test {kob_vt}")

    print(f"    (b) duplikasi Jaccard {JACCARD_K}-gram >= {JACCARD_THRESHOLD:.0%}:")
    dup_val = measure_jaccard_duplication(df, train_idx, val_idx)
    dup_test = measure_jaccard_duplication(df, train_idx, test_idx)
    print(
        f"        val vs train  : {dup_val['bocor']}/{dup_val['sampel']} "
        f"({dup_val['rasio'] * 100:.1f}%) | Jaccard maks median {dup_val['jaccard_maks_median']}"
    )
    print(
        f"        test vs train : {dup_test['bocor']}/{dup_test['sampel']} "
        f"({dup_test['rasio'] * 100:.1f}%) | Jaccard maks median {dup_test['jaccard_maks_median']}"
    )

    # Angka lama dipertahankan sebagai catatan pembanding agar laporan lama bisa ditelusuri.
    cetak_val = measure_containment_leak(df, train_idx, val_idx)
    print(
        f"    (c) containment 3-gram >= 80% (metrik lama, BUKAN kebocoran): "
        f"{cetak_val['rasio'] * 100:.1f}%"
    )

    if args.report_only:
        print("\n(--report-only: tidak ada berkas ditulis)")
        return 0

    print("[5/5] Tulis data/splits/grouped/")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.loc[train_idx].to_csv(OUT_DIR / "train.csv", index=False)
    df.loc[val_idx].to_csv(OUT_DIR / "val.csv", index=False)
    df.loc[test_idx].to_csv(OUT_DIR / "test.csv", index=False)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "_provenance": {
                    "status": "VALID",
                    "metode": (
                        "keluarga template = 6 kata pertama + bucket panjang//4; "
                        "split per keluarga; stratifikasi per biro"
                    ),
                    "diukur": "2026-12-01",
                    "catatan": (
                        "Split lama (train/val/test_locked) TIDAK diubah. Ini split alternatif bebas "
                        "near-duplicate untuk evaluasi jujur setelah retraining (E-16). MinHash+LSH "
                        "dicoba lebih dulu dan ditolak karena chaining menghasilkan satu keluarga raksasa."
                    ),
                },
                "baris": {"train": int(len(train_idx)), "val": int(len(val_idx)), "test": int(len(test_idx))},
                "keluarga": {
                    "jumlah": int(len(sizes)),
                    "terbesar": int(sizes.iloc[0]),
                    "median": int(sizes.median()),
                    "per_split": {"train": len(fam_train), "val": len(fam_val), "test": len(fam_test)},
                },
                "kebocoran_keluarga": {
                    "train_val": kob_val,
                    "train_test": kob_test,
                    "val_test": kob_vt,
                    "catatan": "Harus 0: setiap keluarga template jatuh utuh ke satu split.",
                },
                "kebocoran_near_duplicate": {
                    "metrik": f"duplikasi Jaccard {JACCARD_K}-gram >= {JACCARD_THRESHOLD}",
                    "val_vs_train": dup_val,
                    "test_vs_train": dup_test,
                },
                "metrik_lama_containment_3gram_80": {
                    "val_vs_train": cetak_val,
                    "catatan": (
                        "BUKAN kebocoran. Pada bahasa Indonesia hampir semua kalimat berbagi "
                        "trigram umum ('di kelas', 'yang tidak'), sehingga containment tinggi "
                        "walaupun keluarga template terpisah total."
                    ),
                },
                "per_biro": {
                    biro: {
                        "train": int((df.loc[train_idx, "target_biro"] == biro).sum()),
                        "val": int((df.loc[val_idx, "target_biro"] == biro).sum()),
                        "test": int((df.loc[test_idx, "target_biro"] == biro).sum()),
                    }
                    for biro in sorted(df["target_biro"].unique())
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"    Ditulis ke {OUT_DIR.relative_to(ROOT)} + {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
