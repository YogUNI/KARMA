"""Evaluasi routing pada keluhan mahasiswa asli di luar template generator (E-07).

Dataset: `ml/eval/realworld_routing_set.json` — 61 keluhan bergaya mahasiswa
(slang, typo, campur kode, sarkasme, curhat, formal, multi-intent, adversarial),
ditulis manual untuk mengukur perilaku di luar distribusi korpus template.

Mode:
    --mode heuristic  : fallback heuristik + leksikon (tanpa model lokal) — cepat, dipakai CI
    --mode local      : model lokal (IndoBERT + baseline) yang dipakai produksi
    --mode both       : keduanya (default)

Contoh:
    python ml/eval/run_realworld_eval.py --mode both --json-out experiments/results/realworld_routing_eval.json
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from app.services.analyzer import heuristic_triage_fallback, predict_local_models  # noqa: E402
from app.services.masking import mask_complaint  # noqa: E402
from app.services.normalizer import normalisasi  # noqa: E402

DATASET = ROOT / "ml" / "eval" / "realworld_routing_set.json"
ALIAS = {"BIMA": "DITMAWA"}


def canon(biro) -> str:
    return ALIAS.get(str(biro), str(biro))


def load_cases() -> list:
    return json.loads(DATASET.read_text(encoding="utf-8"))


def is_correct(pred: str, case: dict) -> bool:
    if pred == canon(case["biro"]):
        return True
    alt = case.get("expected_alt")
    return bool(alt) and pred == canon(alt)


def _empty_local(_text: str) -> dict:
    """Menonaktifkan model lokal (dipakai mode heuristic agar deterministik & cepat)."""
    return {
        "indobert": None,
        "baseline": None,
        "best_local_biro": None,
        "best_local_conf": 0.0,
        "consensus": False,
        "source_method": None,
    }


def evaluate(mode: str, cases: list, local_predictor) -> dict:
    rows = []
    per_biro = defaultdict(lambda: {"n": 0, "benar": 0})
    confusion = Counter()

    original = predict_local_models
    if mode == "heuristic":
        # Fallback heuristik tanpa model lokal (deterministik, tanpa beban GPU)
        import app.services.analyzer as analyzer_module

        analyzer_module.predict_local_models = _empty_local
        try:
            rows = _run_all(cases, per_biro, confusion, "heuristic")
        finally:
            analyzer_module.predict_local_models = original
    elif mode == "local":
        rows = _run_all(cases, per_biro, confusion, "local", local_predictor)
    else:
        rows = _run_all(cases, per_biro, confusion, "both")

    total = len(rows)
    benar = sum(1 for r in rows if r["benar"])
    return {
        "mode": mode,
        "total": total,
        "benar": benar,
        "akurasi": round(benar / total, 4) if total else 0.0,
        "per_biro": {k: v for k, v in sorted(per_biro.items())},
        "confusion": [{"expected": e, "predicted": p, "jumlah": n} for (e, p), n in confusion.most_common(15)],
        "rows": rows,
    }


def _run_all(cases, per_biro, confusion, mode, local_predictor=None) -> list:
    rows = []
    for case in cases:
        raw = case["text"]
        masked = mask_complaint(raw).text_masked
        norm = normalisasi(masked).get("normal") or masked

        if mode == "local":
            local = local_predictor(norm)
            pred = canon(local.get("best_local_biro") or "?")
            conf = float(local.get("best_local_conf") or 0.0)
        else:
            res = heuristic_triage_fallback(masked, text_normalized=norm)
            pred = canon(res.target_biro.value if hasattr(res.target_biro, "value") else res.target_biro)
            conf = float(res.confidence or 0.0)

        exp = canon(case["biro"])
        ok = is_correct(pred, case)
        per_biro[exp]["n"] += 1
        per_biro[exp]["benar"] += 1 if ok else 0
        if not ok:
            confusion[(exp, pred)] += 1

        rows.append(
            {
                "id": case["id"],
                "gaya": case.get("style"),
                "expected": exp,
                "predicted": pred,
                "benar": ok,
                "confidence": round(conf, 3),
                "text_preview": raw[:70],
            }
        )
    return rows


def print_report(result: dict) -> None:
    print("=" * 78)
    print(f"MODE: {result['mode']} | akurasi {result['benar']}/{result['total']} = {result['akurasi']*100:.1f}%")
    print("=" * 78)
    print(f"{'biro':8} {'n':>3} {'benar':>6} {'akurasi':>8}")
    for biro, d in result["per_biro"].items():
        acc = d["benar"] / d["n"] * 100 if d["n"] else 0
        print(f"{biro:8} {d['n']:>3} {d['benar']:>6} {acc:>7.1f}%")
    if result["confusion"]:
        print("\nKesalahan terbanyak (expected -> predicted):")
        for item in result["confusion"][:10]:
            print(f"  {item['expected']:8} -> {item['predicted']:8} : {item['jumlah']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluasi routing keluhan asli (E-07)")
    parser.add_argument("--mode", choices=["heuristic", "local", "both"], default="both")
    parser.add_argument("--json-out", type=str, default=None, help="simpan hasil ke berkas JSON")
    parser.add_argument("--min-accuracy", type=float, default=None, help="gagal (exit 1) bila akurasi di bawah ambang")
    args = parser.parse_args()

    cases = load_cases()

    outputs = []
    if args.mode in ("heuristic", "both"):
        res = evaluate("heuristic", cases, None)
        print_report(res)
        outputs.append(res)
    if args.mode in ("local", "both"):
        res = evaluate("local", cases, predict_local_models)
        print_report(res)
        outputs.append(res)

    if args.json_out:
        payload = {
            "_provenance": {
                "dataset": "ml/eval/realworld_routing_set.json",
                "sumber": "ditulis manual, di luar template generator (bukan data latih)",
                "status": "VALID",
                "catatan": (
                    "Mengukur perilaku di luar distribusi korpus template. "
                    "Label adalah penilaian penulis; kasus ambigu memakai expected_alt."
                ),
            },
            "hasil": outputs,
        }
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nHasil ditulis: {out}")

    if args.min_accuracy is not None:
        for res in outputs:
            if res["akurasi"] < args.min_accuracy:
                print(
                    f"\n❌ mode {res['mode']}: akurasi {res['akurasi']*100:.1f}% "
                    f"< ambang {args.min_accuracy*100:.1f}%"
                )
                return 1
        print(f"\n✅ Semua mode memenuhi ambang {args.min_accuracy*100:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
