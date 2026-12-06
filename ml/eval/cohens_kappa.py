"""Cohen's kappa & adjudikasi anotasi manusia (E-15).

Dipakai saat data keluhan nyata sudah dikumpulkan dan dilabeli dua anotator
independen. Menghitung:
  1. kappa per lapangan (priority, sensitive, category) — target >= 0,8.
  2. daftar baris yang BERBEDA untuk adjudikasi oleh anotator ketiga.
  3. agregat per biro untuk melihat kualitas label per unit.

Format masukan (CSV/Excel):
    kode_label, anotator_a, priority_a, sensitive_a, category_a,
               anotator_b, priority_b, sensitive_b, category_b

Contoh pemakaian:
    python ml/eval/cohens_kappa.py --file hasil_anotasi.csv
    python ml/eval/cohens_kappa.py --file hasil_anotasi.csv --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def cohen_kappa(ya_a: list, ya_b: list) -> float | None:
    """Cohen's kappa untuk dua daftar label yang berpasangan (None bila tidak bisa)."""
    n = len(ya_a)
    if n == 0:
        return None
    # Buang pasangan yang salah satu kosong (belum dianotasi)
    pasangan = [(a, b) for a, b in zip(ya_a, ya_b) if a is not None and b is not None]
    n = len(pasangan)
    if n == 0:
        return None
    agreement = sum(1 for a, b in pasangan if a == b) / n

    pe = sum(
            (fa / n) * (fb / n)
            for label in (set(a for a, _ in pasangan) | set(b for _, b in pasangan))
            for fa in [sum(1 for x, _ in pasangan if x == label)]
            for fb in [sum(1 for _, y in pasangan if y == label)]
        )
    if pe == 1.0:
        return 1.0 if agreement == 1.0 else None
    return (agreement - pe) / (1 - pe)


def _frequency(iterable):
    from collections import Counter

    return Counter(iterable)


def interp_kappa(k: float | None) -> str:
    if k is None:
        return "tidak dapat dihitung"
    if k >= 0.8:
        return "sangat baik (>= 0,8) ✓"
    if k >= 0.6:
        return "baik (0,6–0,8)"
    if k >= 0.4:
        return "sedang (0,4–0,6) — perbaiki rubrik"
    return "lemah (< 0,4) — WAJIB perbaiki rubrik"


def hitung(df) -> dict[str, Any]:
    """Kembalikan laporan kappa per lapangan + baris yang butuh adjudikasi."""
    laporan: dict[str, Any] = {"lapangan": {}, "per_biro": {}, "butuh_adjudikasi": []}

    for lapangan in ("priority", "sensitive", "category"):
        key_a = f"{lapangan}_a"
        key_b = f"{lapangan}_b"
        if key_a not in df.columns or key_b not in df.columns:
            continue

        def bersih(v):
            if v is None:
                return None
            s = str(v).strip().lower()
            if s in {"", "nan", "none", "null", "-"}:
                return None
            if lapangan == "sensitive":
                return s in {"true", "1", "ya", "yes"}
            return s

        a = [bersih(v) for v in df[key_a]]
        b = [bersih(v) for v in df[key_b]]
        k = cohen_kappa(a, b)
        cocok = sum(1 for x, y in zip(a, b) if x is not None and y is not None and x == y)
        total = sum(1 for x, y in zip(a, b) if x is not None and y is not None)
        laporan["lapangan"][lapangan] = {
            "kappa": round(k, 4) if k is not None else None,
            "interpretasi": interp_kappa(k),
            "cocok": cocok,
            "total": total,
            "agreement": round(cocok / total, 4) if total else None,
        }

    # Baris yang beda pada salah satu lapangan -> adjudikasi
    for _, row in df.iterrows():
        beda = []
        for lapangan in ("priority", "sensitive", "category"):
            key_a, key_b = f"{lapangan}_a", f"{lapangan}_b"
            if key_a not in df.columns or key_b not in df.columns:
                continue
            va = str(row.get(key_a, "")).strip().lower()
            vb = str(row.get(key_b, "")).strip().lower()
            if va in {"", "nan"} or vb in {"", "nan"}:
                continue
            if va != vb:
                beda.append(lapangan)
        if beda:
            laporan["butuh_adjudikasi"].append(
                {
                    "kode_label": row.get("kode_label", "?"),
                    "lapangan_beda": beda,
                    **{f"{f}_a": row.get(f"{f}_a") for f in ("priority", "sensitive", "category")},
                    **{f"{f}_b": row.get(f"{f}_b") for f in ("priority", "sensitive", "category")},
                }
            )

    # Per biro: dari kode_label prefix
    if "kode_label" in df.columns and "category_a" in df.columns:
        from collections import defaultdict

        per_biro: dict[str, list] = defaultdict(list)
        for _, row in df.iterrows():
            label = str(row.get("kode_label", ""))
            biro = label.split("-")[0] if "-" in label else "?"
            va = str(row.get("category_a", "")).strip().lower()
            vb = str(row.get("category_b", "")).strip().lower()
            if va in {"", "nan"} or vb in {"", "nan"}:
                continue
            per_biro[biro].append(1 if va == vb else 0)
        for biro, nilai in sorted(per_biro.items()):
            laporan["per_biro"][biro] = {
                "n": len(nilai),
                "cocok": sum(nilai),
                "agreement": round(sum(nilai) / len(nilai), 4),
            }

    return laporan


def _baca(path: Path):
    if path.suffix.lower() in (".xlsx", ".xls"):
        import pandas as pd

        return pd.read_excel(path)
    import pandas as pd

    return pd.read_csv(path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Cohen's kappa & adjudikasi anotasi (E-15)")
    ap.add_argument("--file", required=True, help="CSV/Excel hasil anotasi dua anotator")
    ap.add_argument("--json", action="store_true", help="Keluarkan laporan JSON")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"[GAGAL] Berkas tidak ditemukan: {path}")
        return 1

    df = _baca(path)
    laporan = hitung(df)

    if args.json:
        print(json.dumps(laporan, indent=2, ensure_ascii=False))
        return 0

    print("== Cohen's kappa per lapangan ==")
    for nama, r in laporan["lapangan"].items():
        print(
            f"  {nama:10} kappa={r['kappa']}  agreement={r['agreement']}  "
            f"({r['cocok']}/{r['total']})  {r['interpretasi']}"
        )
    print(f"\nBaris butuh adjudikasi: {len(laporan['butuh_adjudikasi'])}")
    for b in laporan["butuh_adjudikasi"][:10]:
        print(f"  {b['kode_label']}: {b['lapangan_beda']}")
    if laporan["per_biro"]:
        print("\nAgreement kategori per biro:")
        for biro, r in laporan["per_biro"].items():
            print(f"  {biro:6} n={r['n']:>4}  cocok={r['cocok']:>4}  agreement={r['agreement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
