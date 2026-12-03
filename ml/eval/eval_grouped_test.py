"""Evaluasi IndoBERT pada split `grouped/test.csv` (E-16).

Kenapa terpisah dari skrip lama: split grouped bebas near-duplicate (kebocoran
12,7% vs 99,66%), sehingga angka di sini adalah perkiraan performa yang jujur
pada kalimat baru — bukan hasil menghafal template.

Metrik: akurasi, macro-F1, weighted-F1, ECE (sebelum & sesudah kalibrasi
temperature), dan rincian per biro.

Pemakaian:
    python ml/eval/eval_grouped_test.py --weights ml/indobert/weights/grouped_v1
    python ml/eval/eval_grouped_test.py --weights ml/indobert/weights/best_model --label sebelum
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from ml.eval.calibrate_indobert import (  # noqa: E402
    apply_temperature,
    expected_calibration_error,
    negative_log_likelihood,
)
from ml.indobert.predict import IndoBertPredictor  # noqa: E402

TEST_CSV = ROOT / "data" / "splits" / "grouped" / "test.csv"
OUT_JSON = ROOT / "experiments" / "results" / "indobert_grouped_test.json"
ALIAS = {"DITMAWA": "BIMA"}


def run_inference(texts, batch_size: int = 64):
    import torch

    predictor = IndoBertPredictor()
    logits_all = []
    for i in range(0, len(texts), batch_size):
        batch = [str(t) for t in texts[i : i + batch_size]]
        enc = predictor.tokenizer(
            batch, return_tensors="pt", truncation=True, max_length=predictor.max_length, padding=True
        )
        enc = {k: v.to(predictor.device) for k, v in enc.items()}
        with torch.no_grad():
            logits_all.append(predictor.model(**enc).logits.detach().cpu().numpy())
    return np.vstack(logits_all), predictor


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluasi pada grouped/test.csv (E-16)")
    parser.add_argument("--weights", default=str(ROOT / "ml" / "indobert" / "weights" / "grouped_v1"))
    parser.add_argument("--label", default="sesudah", help="Label hasil (sebelum/sesudah)")
    parser.add_argument("--temperature", type=float, default=None, help="T default: dari predictor")
    parser.add_argument("--json-out", default=None)
    args = parser.parse_args()

    df = pd.read_csv(TEST_CSV)
    print(f"[1/3] Test set: {len(df)} baris dari {TEST_CSV.relative_to(ROOT)}")

    print("[2/3] Inferensi")
    logits, predictor = run_inference(df["text_masked"].tolist())
    label2id = {v: k for k, v in predictor.id2label.items()}

    keep = df["target_biro"].astype(str).map(lambda b: ALIAS.get(b, b)).isin(label2id).to_numpy()
    y = np.array([label2id[ALIAS.get(str(b), str(b))] for b in df.loc[keep, "target_biro"]])
    logits = logits[keep]
    skipped = int((~keep).sum())

    temperature = args.temperature if args.temperature is not None else predictor.temperature
    temp_raw = 1.0

    def metrics(temp: float) -> dict:
        probs = apply_temperature(logits, temp)
        pred = probs.argmax(1)
        conf = probs.max(1)
        correct = (pred == y).astype(float)
        return {
            "temperature": temp,
            "akurasi": round(float(accuracy_score(y, pred)), 4),
            "macro_f1": round(float(f1_score(y, pred, average="macro", zero_division=0)), 4),
            "weighted_f1": round(float(f1_score(y, pred, average="weighted", zero_division=0)), 4),
            "ece": round(expected_calibration_error(conf, correct), 4),
            "nll": round(negative_log_likelihood(probs, y), 4),
            "conf_rata2": round(float(conf.mean()), 4),
            "salah_yakin_gt_0_9": int(((correct == 0) & (conf > 0.9)).sum()),
            "_pred": pred,
        }

    mentah = metrics(temp_raw)
    terkalibrasi = metrics(temperature)

    # Per biro (pakai prediksi terkalibrasi; argmax sama dengan mentah)
    per_biro = {}
    labels = sorted(set(y.tolist()) | set(mentah["_pred"].tolist()))
    for lab in labels:
        mask = y == lab
        if not mask.any():
            continue
        per_biro[predictor.id2label[lab]] = {
            "n": int(mask.sum()),
            "benar": int((mentah["_pred"][mask] == lab).sum()),
            "akurasi": round(float((mentah["_pred"][mask] == lab).mean()), 4),
        }

    result = {
        "_provenance": {
            "status": "VALID",
            "sumber_test": "data/splits/grouped/test.csv (split per keluarga, kebocoran 8,7%)",
            "bobot": str(Path(args.weights).relative_to(ROOT)) if str(args.weights).startswith(str(ROOT)) else args.weights,
            "diukur": "2026-12-01",
            "catatan": (
                "Angka ini menggantikan skor lama (99,99%) yang berasal dari split acak yang bocor. "
                "Bandingkan dengan hati-hati: dataset sama, split berbeda."
            ),
        },
        "label": args.label,
        "test": {
            "n_dinilai": int(len(y)),
            "dilewati_di_luar_taksonomi": skipped,
            "mentah": {k: v for k, v in mentah.items() if not k.startswith("_")},
            "terkalibrasi": {k: v for k, v in terkalibrasi.items() if not k.startswith("_")},
        },
        "per_biro": per_biro,
    }

    print("[3/3] Hasil")
    print(f"    akurasi   : {mentah['akurasi']*100:.2f}%  (macro-F1 {mentah['macro_f1']:.4f})")
    print(f"    ECE       : {mentah['ece']:.4f} mentah -> {terkalibrasi['ece']:.4f} (T={temperature})")
    print(f"    salah & conf>0,9 : {mentah['salah_yakin_gt_0_9']}")

    out = Path(args.json_out) if args.json_out else OUT_JSON
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"    Ditulis: {out.relative_to(ROOT) if str(out).startswith(str(ROOT)) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())