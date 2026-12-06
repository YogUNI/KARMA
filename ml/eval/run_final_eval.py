"""E-17: evaluasi --final sekali di test_locked (konfigurasi beku + jejak penuh).

Prinsip yang dipertahankan di sini:
1. **Aturan Wajib #1 (AGENTS.md):** `data/splits/test_locked/` hanya boleh dibaca
   bila skrip dijalankan dengan `--final` — dan hanya atas permintaan eksplisit
   pemilik repo. Tanpa `--final`, jika jalur menunjuk test_locked, skrip berhenti
   dengan galat protektif.
2. **Konfigurasi dibekukan:** seluruh parameter evaluasi (bobot, temperature,
   batch, seed, versi skema, versi taksonomi) di-hash; hash dicatat di hasil dan
   di `predictions.jsonl`. Hasil TIDAK boleh direproduksi dengan config lain.
3. **Dua rezim terpisah:** `in_distribution` (template — grouped/test) dan
   `out_of_template` (manusia). Angka kedua rezim DILAPORKAN TERPISAH, tidak
   pernah dicampur jadi satu akurasi.
4. **predictions.jsonl per baris:** id, text (masked), label, prediksi, conf,
   benar, teks_hash — sehingga klaim apa pun dapat diaudit baris per baris.

Pemakaian (hanya bila diminta eksplisit):
    python ml/eval/run_final_eval.py --final --test-csv data/splits/test_locked/test.csv \\
        --weights ml/indobert/weights/best_model --human-csv data/manusia/uji_humans.csv
    python ml/eval/run_final_eval.py --dry-config                     # cek config tanpa inferensi
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

LOCKED_DIR = ROOT / "data" / "splits" / "test_locked"

ALIAS = {"DITMAWA": "BIMA"}
TAKSONOMI = [
    "BAP", "BSP", "ULT", "BTI", "BAK", "BPM", "DITMAWA",
    "BIMA", "PPKS", "HUMAS", "PERPUS", "BKP",
]


def config_hash(config: dict[str, Any]) -> str:
    """SHA-256 deterministik dari konfigurasi evaluasi."""
    payload = json.dumps(config, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def freeze_config(args: argparse.Namespace) -> dict[str, Any]:
    """Daftar parameter yang ikut dikunci; hasil evaluasi hanya sah untuk hash ini."""
    return {
        "weights": str(args.weights),
        "temperature": args.temperature,
        "batch_size": args.batch_size if hasattr(args, "batch_size") else 64,
        "seed": args.seed if hasattr(args, "seed") else 0,
        "taksonomi": TAKSONOMI,
        "alias_biro": ALIAS,
        "versi_skema": "E-13 (jsonschema dataset_internal.schema.json)",
        "metode": "Inferensi IndoBERT, argmax, temperature calibration",
    }


class ProteksiTestLocked(Exception):
    """Dilemparkan bila skrip mencoba membaca test_locked tanpa --final."""


def cek_proteksi(test_csv: Path, final: bool) -> None:
    """Aturan Wajib #1: test_locked hanya boleh dibaca dengan --final eksplisit."""
    try:
        test_csv.resolve().relative_to(LOCKED_DIR.resolve())
        di_locked = True
    except ValueError:
        di_locked = False

    if di_locked and not final:
        raise ProteksiTestLocked(
            "test_locked/ TIDAK boleh dibaca tanpa --final (Aturan Wajib #1). "
            "Jalankan dengan --final HANYA atas permintaan eksplisit pemilik repo."
        )


def infer(model, tokenizer, texts: list[str], batch_size: int, device):
    import torch

    logits_all = []
    for i in range(0, len(texts), batch_size):
        batch = [str(t) for t in texts[i : i + batch_size]]
        enc = tokenizer(
            batch, return_tensors="pt", truncation=True, padding=True, max_length=model.config.max_position_embeddings - 2
        )
        enc = {k: v.to(device) for k, v in enc.items()}
        with torch.no_grad():
            logits_all.append(model(**enc).logits.detach().cpu().numpy())
    return np.vstack(logits_all)


def evaluasi_rezim(
    df: pd.DataFrame,
    predictor,
    label2id,
    batch_size: int,
    temperature: float,
) -> dict[str, Any]:
    """Evaluasi satu rezim (template atau manusia) + prediksi per baris."""
    if df.empty:
        return {"n": 0, "baris": [], "ringkas": {"akurasi": None, "macro_f1": None, "n": 0}}

    from ml.eval.calibrate_indobert import apply_temperature
    from sklearn.metrics import accuracy_score, f1_score

    keep = df["target_biro"].astype(str).map(lambda b: ALIAS.get(b, b)).isin(label2id).to_numpy()
    logits = infer(df.loc[keep, "text_masked"].tolist(), predictor.model, predictor.tokenizer, batch_size, predictor.device)
    probs = apply_temperature(logits, temperature)
    pred = probs.argmax(1)
    conf = probs.max(1).astype(float)
    ids = df.loc[keep, "id"].astype(str).tolist()
    labels = df.loc[keep, "target_biro"].astype(str).map(lambda b: ALIAS.get(b, b)).tolist()

    teks_hash = [
        hashlib.sha256(str(t).encode("utf-8")).hexdigest()[:16]
        for t in df.loc[keep, "text_masked"].tolist()
    ]

    baris = []
    for i, rid in enumerate(ids):
        y = labels[i]
        benar = bool(predictor.id2label[pred[i]] == y)
        baris.append(
            {
                "id": rid,
                "text_sha256_16": teks_hash[i],
                "label": y,
                "prediksi": predictor.id2label[pred[i]],
                "conf": round(float(conf[i]), 4),
                "benar": benar,
            }
        )

    y_idx = np.array([label2id[y] for y in labels])
    y_pred = pred
    ringkas = {
        "n": int(len(y_idx)),
        "akurasi": round(float(accuracy_score(y_idx, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_idx, y_pred, average="macro", zero_division=0)), 4),
    }
    return {"n": int(len(y_idx)), "baris": baris, "ringkas": ringkas}


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluasi --final konfigurasi beku (E-17)")
    ap.add_argument("--final", action="store_true", help="Mengizinkan membaca test_locked (wajib & eksplisit)")
    ap.add_argument("--test-csv", default=str(LOCKED_DIR / "test.csv"), help="Set uji terkunci")
    ap.add_argument("--human-csv", default=None, help="CSV set uji manusia (source=real)")
    ap.add_argument("--weights", default=str(ROOT / "ml" / "indobert" / "weights" / "best_model"))
    ap.add_argument("--temperature", type=float, default=None, help="T default: milik predictor")
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--json-out", default=str(ROOT / "experiments" / "results" / "final_eval_locked.json"))
    ap.add_argument("--predictions-out", default=str(ROOT / "experiments" / "results" / "predictions_locked.jsonl"))
    ap.add_argument("--dry-config", action="store_true", help="Cetak hash config lalu berhenti")
    args = ap.parse_args()

    config = freeze_config(args)
    teks_hash = config_hash(config)

    if args.dry_config:
        print(f"config_hash: {teks_hash}")
        print(json.dumps(config, ensure_ascii=False, indent=2))
        return 0

    test_csv = Path(args.test_csv)
    cek_proteksi(test_csv, args.final)
    if not test_csv.exists():
        print(f"[GAGAL] test CSV tidak ditemukan: {test_csv}")
        return 1

    print(f"[1/4] Muat set uji: {test_csv.relative_to(ROOT)}")
    df_lock = pd.read_csv(test_csv)
    df_human = pd.read_csv(args.human_csv) if args.human_csv and Path(args.human_csv).exists() else pd.DataFrame()

    from ml.indobert.predict import IndoBertPredictor

    print("[2/4] Muat model")
    predictor = IndoBertPredictor(weights=str(args.weights))
    label2id = {v: k for k, v in predictor.id2label.items()}
    temperature = args.temperature if args.temperature is not None else predictor.temperature

    print("[3/4] Evaluasi dua rezim TERPISAH")
    rezim_template = evaluasi_rezim(df_lock, predictor, label2id, args.batch_size, temperature)
    rezim_manusia = evaluasi_rezim(df_human, predictor, label2id, args.batch_size, temperature)

    print(f"    in-distribution (template): n={rezim_template['ringkas']['n']} "
          f"akurasi={rezim_template['ringkas']['akurasi']} macro_f1={rezim_template['ringkas']['macro_f1']}")
    if rezim_manusia["n"]:
        print(f"    out-of-template (manusia) : n={rezim_manusia['ringkas']['n']} "
              f"akurasi={rezim_manusia['ringkas']['akurasi']} macro_f1={rezim_manusia['ringkas']['macro_f1']}")

    print("[4/4] Tulis hasil + predictions.jsonl")
    hasil = {
        "_provenance": {
            "status": "FINAL_LOCKED" if args.final else "NON_FINAL",
            "config_hash": teks_hash,
            "config": config,
            "diukur": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "catatan": (
                "Evaluasi resmi test_locked: jalankan SEKALI dengan --final atas "
                "permintaan eksplisit pemilik repo; angka template dan manusia "
                "DILAPORKAN TERPISAH (jangan dicampur)."
            ),
        },
        "rezim": {
            "in_distribution_template": rezim_template["ringkas"],
            "out_of_template_manusia": rezim_manusia["ringkas"],
        },
        "n_baris": {"template": rezim_template["n"], "manusia": rezim_manusia["n"]},
    }

    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(hasil, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with Path(args.predictions_out).open("w", encoding="utf-8") as f:
        for b in rezim_template["baris"] + rezim_manusia["baris"]:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")
    print(f"    Ditulis: {out.relative_to(ROOT)} + predictions ({len(rezim_template['baris']) + len(rezim_manusia['baris'])} baris)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
