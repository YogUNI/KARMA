"""
Modul Arsitektur dan Pelatihan Fine-Tuning IndoBERT (Metode B) - Step 2.2.
Model: AutoModelForSequenceClassification (indobenchmark/indobert-base-p1).
Mengklasifikasikan keluhan mahasiswa ke dalam 11 Biro Resmi UMB.

Ketetapan Hardware & Arsitektur (ADR-016 & ADR-017):
- Dijalankan secara mandiri pada GPU Lokal: NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, CUDA 12.8, Tensor Cores).
- Mixed Precision: fp16=True untuk efisiensi komputasi VRAM.
- Zero Test Leakage: Strictly TIDAK membaca atau menyentuh data/splits/test_locked/test.csv (Aturan Wajib #1).
- Menyimpan model terbaik ke ml/indobert/weights/best_model/ dan metrik ke experiments/results/indobert_val.json.
"""

import os
import sys
import time
import json
import random
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    EarlyStoppingCallback,
    set_seed
)
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix
)

# Direktori proyek
BASE_DIR = Path(__file__).resolve().parent.parent.parent
TRAIN_CSV = BASE_DIR / "data" / "splits" / "train.csv"
VAL_CSV = BASE_DIR / "data" / "splits" / "val.csv"
WEIGHTS_DIR = BASE_DIR / "ml" / "indobert" / "weights"
RESULTS_DIR = BASE_DIR / "experiments" / "results"

DEFAULT_MODEL_NAME = "indobenchmark/indobert-base-p1"
OFFICIAL_BIROS = [
    "BAK", "BAP", "BIMA", "BKP", "BPM", "BSP", 
    "BTI", "HUMAS", "PERPUS", "PPKS", "ULT"
]

BIRO_FULL_NAMES = {
    "BAK": "Biro Administrasi Keuangan (Pembayaran SPP, Cicilan, Virtual Account)",
    "BAP": "Biro Administrasi Pembelajaran (KRS, Jadwal Kuliah, KHS, Nilai, Transkrip)",
    "BIMA": "Biro Inovasi, Prestasi & Kemahasiswaan / DITMAWA (Beasiswa, Ormawa, Lomba)",
    "BKP": "Biro Kepuasan Pengguna & Kerjasama (Survei Mutu, EDOM, Keluhan Civitas)",
    "BPM": "Biro Penjaminan Mutu (Kinerja Dosen, Standar RPS, Evaluasi Pembelajaran)",
    "BSP": "Biro Sarana dan Prasarana (AC, Lift, Toilet, Parkir, Fasilitas Fisik)",
    "BTI": "Biro Teknologi Informasi (Wi-Fi, Portal SIA, E-Learning, Akun SSO)",
    "HUMAS": "Biro Humas dan Protokoler (Informasi Publik, Brosur, Media Sosial)",
    "PERPUS": "Perpustakaan UMB (Katalog Buku, E-Journal, Akses Skripsi, Denda)",
    "PPKS": "Satgas PPKS (Pencegahan & Penanganan Kekerasan Seksual Kampus)",
    "ULT": "Unit Layanan Terpadu Gedung D (Legalisir, Surat Keterangan Aktif, Sidang)"
}


class KarmaIndoBertDataset(Dataset):
    """
    PyTorch Dataset untuk tokenisasi batch teks keluhan mahasiswa.
    """
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_length: int = 128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self) -> int:
        return len(self.texts)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        text = str(self.texts[idx])
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt"
        )
        item = {key: val.squeeze(0) for key, val in encoding.items()}
        if self.labels is not None:
            item["labels"] = torch.tensor(self.labels[idx], dtype=torch.long)
        return item


def compute_metrics(eval_pred) -> Dict[str, float]:
    """
    Menghitung metrik evaluasi selama validasi Trainer:
    - Accuracy, Macro-F1, Weighted-F1, Macro-Precision, Macro-Recall
    """
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=1)
    
    acc = accuracy_score(labels, preds)
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        labels, preds, average="macro", zero_division=0
    )
    p_weight, r_weight, f1_weight, _ = precision_recall_fscore_support(
        labels, preds, average="weighted", zero_division=0
    )
    
    return {
        "accuracy": float(acc),
        "macro_f1": float(f1_macro),
        "macro_precision": float(p_macro),
        "macro_recall": float(r_macro),
        "weighted_f1": float(f1_weight)
    }


def load_and_prepare_data(
    train_path: Path, 
    val_path: Path, 
    sample_size: Optional[int] = None,
    text_col: str = "text_masked"
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, int], Dict[int, str]]:
    """
    Memuat dan mempersiapkan data latih dan validasi secara ketat:
    - Zero data leakage (hanya Train dan Val).
    - Memetakan 11 biro ke ID integer (0-10) dan sebaliknya.
    """
    if not train_path.exists():
        raise FileNotFoundError(f"File Train tidak ditemukan: {train_path}")
    if not val_path.exists():
        raise FileNotFoundError(f"File Val tidak ditemukan: {val_path}")
        
    print(f"[*] Memuat Train set dari: {train_path}")
    df_train = pd.read_csv(train_path)
    print(f"[*] Memuat Validation set dari: {val_path}")
    df_val = pd.read_csv(val_path)
    
    # Hapus missing values
    df_train = df_train.dropna(subset=[text_col, "target_biro"])
    df_val = df_val.dropna(subset=[text_col, "target_biro"])
    
    # Filter hanya biro resmi
    df_train = df_train[df_train["target_biro"].isin(OFFICIAL_BIROS)]
    df_val = df_val[df_val["target_biro"].isin(OFFICIAL_BIROS)]
    
    # Sampling jika mode eksperimen cepat / smoke-test
    if sample_size is not None and sample_size > 0:
        print(f"    [!] Mode sampling aktif: {sample_size} baris Train & Val")
        n_train_per_biro = max(2, sample_size // len(OFFICIAL_BIROS))
        n_val_per_biro = max(2, (sample_size // 4) // len(OFFICIAL_BIROS))
        df_train = df_train.groupby("target_biro", group_keys=False).sample(
            n=n_train_per_biro, random_state=42
        ).reset_index(drop=True)
        df_val = df_val.groupby("target_biro", group_keys=False).sample(
            n=n_val_per_biro, random_state=42
        ).reset_index(drop=True)
        
    print(f"    - Total baris Train aktif: {len(df_train):,}")
    print(f"    - Total baris Val aktif  : {len(df_val):,}")
    
    # Label encoding
    label2id = {biro: idx for idx, biro in enumerate(sorted(OFFICIAL_BIROS))}
    id2label = {idx: biro for biro, idx in label2id.items()}
    
    return df_train, df_val, label2id, id2label


def evaluate_detailed_breakdown(
    trainer: Trainer,
    eval_dataset: Dataset,
    df_val: pd.DataFrame,
    id2label: Dict[int, str]
) -> Dict[str, Any]:
    """
    Melakukan evaluasi mendalam per-biro dan per-gaya bahasa:
    - Per-Biro: Precision, Recall, F1, Support
    - Per-Linguistic-Style: Macro-F1 across 6 styles
    - Confusion Matrix (11x11)
    """
    print("\n[*] Menjalankan evaluasi mendalam per-biro dan per-gaya bahasa...")
    predictions_output = trainer.predict(eval_dataset)
    logits = predictions_output.predictions
    preds = np.argmax(logits, axis=1)
    y_true_ids = predictions_output.label_ids
    
    y_true_labels = [id2label[i] for i in y_true_ids]
    y_pred_labels = [id2label[i] for i in preds]
    
    sorted_biros = sorted(OFFICIAL_BIROS)
    
    # Per-class metrics
    p_class, r_class, f1_class, support_class = precision_recall_fscore_support(
        y_true_labels, y_pred_labels, labels=sorted_biros, average=None, zero_division=0
    )
    
    per_biro_metrics = {}
    for idx, biro in enumerate(sorted_biros):
        per_biro_metrics[biro] = {
            "name": BIRO_FULL_NAMES.get(biro, biro),
            "precision": round(float(p_class[idx]), 4),
            "recall": round(float(r_class[idx]), 4),
            "f1_score": round(float(f1_class[idx]), 4),
            "support": int(support_class[idx])
        }
        
    # Per-linguistic-style metrics
    df_val_eval = df_val.copy()
    df_val_eval["y_true"] = y_true_labels
    df_val_eval["y_pred"] = y_pred_labels
    
    styles = sorted(df_val["linguistic_style"].dropna().unique().tolist())
    per_style_metrics = {}
    
    for style in styles:
        subset = df_val_eval[df_val_eval["linguistic_style"] == style]
        if len(subset) > 0:
            s_acc = accuracy_score(subset["y_true"], subset["y_pred"])
            _, _, s_f1, _ = precision_recall_fscore_support(
                subset["y_true"], subset["y_pred"], average="macro", zero_division=0
            )
            per_style_metrics[style] = {
                "count": int(len(subset)),
                "accuracy": round(float(s_acc), 4),
                "macro_f1": round(float(s_f1), 4)
            }
            
    cm = confusion_matrix(y_true_labels, y_pred_labels, labels=sorted_biros).tolist()
    
    return {
        "per_biro": per_biro_metrics,
        "per_linguistic_style": per_style_metrics,
        "confusion_matrix": {
            "labels": sorted_biros,
            "matrix": cm
        }
    }


def train_indobert(
    model_name: str = DEFAULT_MODEL_NAME,
    epochs: int = 4,
    batch_size: int = 16,
    lr: float = 2e-5,
    max_length: int = 128,
    seed: int = 42,
    output_dir: Optional[Path] = None,
    dry_run: bool = False,
    sample_size: Optional[int] = None,
    text_col: str = "text_masked",
    train_path: Optional[Path] = None,
    val_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Fungsi utama untuk fine-tuning model IndoBERT pada GPU lokal.
    """
    start_total_time = time.time()
    set_seed(seed)
    
    weights_path = output_dir or (WEIGHTS_DIR / "best_model")
    weights_path.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Deteksi Hardware
    is_cuda = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if is_cuda else "CPU"
    print("\n" + "="*70)
    print("🚀 MEMULAI MODUL TRAINING INDOBERT UMB (STEP 2.2)")
    print("="*70)
    print(f"[*] Checkpoint Base : {model_name}")
    print(f"[*] Target Hardware : {device_name} (CUDA Aktif: {is_cuda})")
    print(f"[*] Mixed Precision : fp16={'True' if is_cuda else 'False'}")
    print(f"[*] Hyperparameters : Epochs={epochs}, BatchSize={batch_size}, LR={lr}, MaxLen={max_length}, Seed={seed}")
    print(f"[*] Direktori Output: {weights_path}")
    
    if is_cuda:
        torch.cuda.empty_cache()
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"[*] Dedicated VRAM  : {vram_gb:.2f} GB GDDR6")
        
    # 1. Muat Tokenizer
    print(f"\n[*] Menginisialisasi Tokenizer: {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    # 2. Muat Data
    if dry_run and sample_size is None:
        sample_size = 200
        epochs = 1
        print("    [!] Flag --dry-run terdeteksi: Menggunakan 200 sampel & 1 epoch untuk verifikasi cepat.")
        
    df_train, df_val, label2id, id2label = load_and_prepare_data(
        train_path or TRAIN_CSV,
        val_path or VAL_CSV,
        sample_size=sample_size,
        text_col=text_col,
    )
    
    train_texts = df_train[text_col].tolist()
    train_labels = [label2id[b] for b in df_train["target_biro"]]
    val_texts = df_val[text_col].tolist()
    val_labels = [label2id[b] for b in df_val["target_biro"]]
    
    train_dataset = KarmaIndoBertDataset(train_texts, train_labels, tokenizer, max_length=max_length)
    val_dataset = KarmaIndoBertDataset(val_texts, val_labels, tokenizer, max_length=max_length)
    
    # 3. Muat Model Pretrained
    print(f"\n[*] Mengunduh / Memuat AutoModelForSequenceClassification ({len(OFFICIAL_BIROS)} kelas)...")
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=len(OFFICIAL_BIROS),
        id2label=id2label,
        label2id=label2id,
        ignore_mismatched_sizes=True
    )
    model.config.num_labels = len(OFFICIAL_BIROS)
    model.config.id2label = id2label
    model.config.label2id = label2id
    
    # 4. Training Arguments
    total_steps = (len(train_dataset) // max(1, batch_size)) * epochs
    warmup_steps = max(5, int(total_steps * 0.1))
    
    checkpoints_tmp_dir = WEIGHTS_DIR / "checkpoints_tmp"
    training_args = TrainingArguments(
        output_dir=str(checkpoints_tmp_dir),
        eval_strategy="epoch",
        save_strategy="epoch",
        learning_rate=lr,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size * 2,
        num_train_epochs=epochs,
        weight_decay=0.01,
        warmup_steps=warmup_steps,
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        logging_steps=max(5, len(train_dataset) // (batch_size * 5)),
        save_total_limit=1,
        fp16=is_cuda,
        seed=seed,
        report_to="none"
    )
    
    callbacks = []
    if epochs > 2 and not dry_run:
        callbacks.append(EarlyStoppingCallback(early_stopping_patience=2))
        
    # 5. Inisialisasi Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
        callbacks=callbacks
    )
    
    # 6. Eksekusi Training
    print(f"\n[*] Memulai Pelatihan Model pada {device_name}...")
    t_train_start = time.time()
    train_result = trainer.train()
    train_duration = time.time() - t_train_start
    print(f"    - Pelatihan selesai dalam: {train_duration:.2f} detik ({train_duration / 60:.2f} menit)")
    
    # 7. Evaluasi Akhir pada Validation Set
    print("\n[*] Mengevaluasi performa model terbaik pada Validation Set...")
    t_eval_start = time.time()
    eval_metrics = trainer.evaluate(eval_dataset=val_dataset)
    eval_duration = time.time() - t_eval_start
    latency_per_sample_ms = (eval_duration / len(val_dataset)) * 1000
    
    print(f"    -> Val Accuracy  : {eval_metrics['eval_accuracy'] * 100:.2f}%")
    print(f"    -> Val Macro-F1  : {eval_metrics['eval_macro_f1'] * 100:.2f}%")
    print(f"    -> Val Weighted-F1: {eval_metrics['eval_weighted_f1'] * 100:.2f}%")
    print(f"    -> Latensi Rata-rata: {latency_per_sample_ms:.2f} ms/sampel")
    
    # 8. Evaluasi Rinci Per-Biro & Per-Gaya Bahasa
    breakdown = evaluate_detailed_breakdown(trainer, val_dataset, df_val, id2label)
    
    # 9. Simpan Model Terbaik dan Tokenizer
    print(f"\n[*] Menyimpan bobot model terbaik ke: {weights_path}...")
    trainer.save_model(str(weights_path))
    tokenizer.save_pretrained(str(weights_path))
    
    with open(weights_path / "label2id.json", "w", encoding="utf-8") as f:
        json.dump(label2id, f, indent=2)
    with open(weights_path / "id2label.json", "w", encoding="utf-8") as f:
        json.dump(id2label, f, indent=2)
        
    # Bersihkan checkpoint sementara
    if checkpoints_tmp_dir.exists():
        import shutil
        try:
            shutil.rmtree(checkpoints_tmp_dir)
        except Exception:
            pass
            
    total_duration = time.time() - start_total_time
    
    # 10. Struktur Hasil Eksperimen
    results_payload = {
        "metadata": {
            "experiment_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "model_name": model_name,
            "architecture": "IndoBERT Base Sequence Classification (11 Classes)",
            "hardware": {
                "device": device_name,
                "cuda_available": is_cuda,
                "mixed_precision": "fp16" if is_cuda else "none"
            },
            "hyperparameters": {
                "epochs": epochs,
                "batch_size": batch_size,
                "learning_rate": lr,
                "max_length": max_length,
                "seed": seed,
                "weight_decay": 0.01,
                "warmup_ratio": 0.1
            },
            "dataset_split": {
                "train_samples": len(train_dataset),
                "val_samples": len(val_dataset),
                "input_column": text_col,
                "classes_count": len(OFFICIAL_BIROS),
                "classes": OFFICIAL_BIROS
            },
            "execution_time": {
                "train_seconds": round(train_duration, 2),
                "eval_seconds": round(eval_duration, 2),
                "total_seconds": round(total_duration, 2),
                "latency_per_sample_ms": round(latency_per_sample_ms, 3)
            }
        },
        "metrics": {
            "accuracy": round(eval_metrics["eval_accuracy"], 4),
            "macro_f1": round(eval_metrics["eval_macro_f1"], 4),
            "macro_precision": round(eval_metrics["eval_macro_precision"], 4),
            "macro_recall": round(eval_metrics["eval_macro_recall"], 4),
            "weighted_f1": round(eval_metrics["eval_weighted_f1"], 4)
        },
        "per_biro": breakdown["per_biro"],
        "per_linguistic_style": breakdown["per_linguistic_style"],
        "confusion_matrix": breakdown["confusion_matrix"]
    }
    
    # Simpan hasil resmi JSON
    json_path = RESULTS_DIR / "indobert_val.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results_payload, f, indent=2, ensure_ascii=False)
    print(f"\n[+] Hasil resmi tersimpan di: {json_path}")
    
    # Buat Laporan Markdown
    md_path = RESULTS_DIR / "indobert_summary.md"
    generate_indobert_markdown_report(results_payload, md_path)
    print(f"[+] Laporan ringkasan tersimpan di: {md_path}")
    
    print("\n" + "="*70)
    print(f"[SUCCESS] FINE-TUNING INDOBERT SELESAI TUNTAS DALAM {total_duration:.2f} DETIK!")
    print(f"Validation Macro-F1 : {eval_metrics['eval_macro_f1'] * 100:.2f}%")
    print(f"Validation Accuracy : {eval_metrics['eval_accuracy'] * 100:.2f}%")
    print("="*70 + "\n")
    
    return results_payload


def generate_indobert_markdown_report(results: Dict[str, Any], output_path: Path):
    """
    Membuat laporan akademis Markdown untuk hasil fine-tuning IndoBERT.
    """
    meta = results["metadata"]
    metrics = results["metrics"]
    per_biro = results["per_biro"]
    per_style = results["per_linguistic_style"]
    
    md = [
        "# Laporan Ilmiah Fine-Tuning IndoBERT (Metode B) — Step 2.2",
        "",
        "> **Proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) — Universitas Mercu Buana**  ",
        f"> **Tanggal Eksperimen:** {meta['experiment_date']} | **Hardware:** {meta['hardware']['device']} ({meta['hardware']['mixed_precision']})  ",
        f"> **Base Checkpoint:** `{meta['model_name']}` | **Seed:** `{meta['hyperparameters']['seed']}`  ",
        "",
        "---",
        "",
        "## 1. Ringkasan Eksekutif",
        "",
        f"Pelatihan model deep learning bahasa Indonesia **IndoBERT** (`{meta['model_name']}`) telah dieksekusi secara mandiri pada GPU lokal developer via Antigravity IDE (ADR-017). Model dilatih pada dataset **Train Set ({meta['dataset_split']['train_samples']:,} baris)** dan dievaluasi ketat pada **Validation Set ({meta['dataset_split']['val_samples']:,} baris)**.",
        "",
        f"- **Validation Macro-F1:** **{metrics['macro_f1'] * 100:.2f}%**",
        f"- **Validation Accuracy:** **{metrics['accuracy'] * 100:.2f}%**",
        f"- **Macro-Precision:** **{metrics['macro_precision'] * 100:.2f}%**",
        f"- **Macro-Recall:** **{metrics['macro_recall'] * 100:.2f}%**",
        f"- **Waktu Latih:** **{meta['execution_time']['train_seconds']:.2f} detik** ({meta['execution_time']['train_seconds']/60:.2f} menit)",
        f"- **Latensi Inferensi:** **{meta['execution_time']['latency_per_sample_ms']:.2f} ms/sampel**",
        "",
        "---",
        "",
        "## 2. Rincian Metrik Per-Biro (11 Unit UMB)",
        "",
        "| Kode Biro | Nama Unit Biro Kampus UMB | Precision | Recall | F1-Score | Support |",
        "|---|---|---|---|---|---|"
    ]
    
    for biro, b_data in per_biro.items():
        md.append(
            f"| `{biro}` | {b_data['name']} | {b_data['precision']*100:.2f}% | "
            f"{b_data['recall']*100:.2f}% | **{b_data['f1_score']*100:.2f}%** | {b_data['support']} |"
        )
        
    md.extend([
        "",
        "---",
        "",
        "## 3. Ketahanan Model Terhadap Ragam Bahasa Mahasiswa (`linguistic_style`)",
        "",
        "| Ragam Bahasa | Jumlah Sampel Val | Akurasi | Macro-F1 | Status Ketahanan |",
        "|---|---|---|---|---|"
    ])
    
    for style, s_data in per_style.items():
        note = "Sangat Kokoh & Akurat" if s_data["macro_f1"] >= 0.90 else "Perlu Adaptasi Tambahan"
        md.append(
            f"| `{style}` | {s_data['count']:,} | {s_data['accuracy']*100:.2f}% | "
            f"**{s_data['macro_f1']*100:.2f}%** | {note} |"
        )
        
    md.extend([
        "",
        "---",
        "",
        "## 4. Konfigurasi Hyperparameter Pelatihan Lokal",
        "",
        f"- **Epochs:** {meta['hyperparameters']['epochs']}",
        f"- **Batch Size:** {meta['hyperparameters']['batch_size']}",
        f"- **Learning Rate:** {meta['hyperparameters']['learning_rate']}",
        f"- **Max Token Length:** {meta['hyperparameters']['max_length']}",
        f"- **Optimizer:** AdamW (`weight_decay=0.01`)",
        f"- **Warmup Ratio:** {meta['hyperparameters']['warmup_ratio']}",
        f"- **Mixed Precision:** {meta['hardware']['mixed_precision']}",
        "",
        "> Laporan ini digenerate secara otomatis oleh pipeline `ml/indobert/train.py`."
    ])
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fine-Tuning IndoBERT for KARMA Biro Classification.")
    parser.add_argument("--model-name", default=DEFAULT_MODEL_NAME, help=f"Pretrained HuggingFace model (default: {DEFAULT_MODEL_NAME})")
    parser.add_argument("--epochs", type=int, default=4, help="Number of training epochs (default: 4)")
    parser.add_argument("--batch-size", type=int, default=16, help="Batch size per device (default: 16)")
    parser.add_argument("--lr", type=float, default=2e-5, help="Learning rate (default: 2e-5)")
    parser.add_argument("--max-length", type=int, default=128, help="Max sequence length (default: 128)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed (default: 42)")
    parser.add_argument("--dry-run", action="store_true", help="Run rapid dry-run test on small subset for verification")
    parser.add_argument("--sample-size", type=int, default=None, help="Sample size for training/validation (optional)")
    parser.add_argument("--output-dir", type=str, default=None, help="Custom output directory for saved model weights")
    parser.add_argument("--train-path", type=str, default=None, help="CSV latih alternatif (mis. data/splits/grouped/train.csv)")
    parser.add_argument("--val-path", type=str, default=None, help="CSV validasi alternatif (mis. data/splits/grouped/val.csv)")
    args = parser.parse_args()
    
    out_path = Path(args.output_dir) if args.output_dir else None
    
    train_indobert(
        model_name=args.model_name,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        max_length=args.max_length,
        seed=args.seed,
        dry_run=args.dry_run,
        sample_size=args.sample_size,
        output_dir=out_path,
        train_path=Path(args.train_path) if args.train_path else None,
        val_path=Path(args.val_path) if args.val_path else None,
    )
