"""M2 — IndoBERT fine-tuning sesuai spesifikasi proposal (Tabel 4.6).

Spesifikasi yang diikuti:
    Model    : indobenchmark/indobert-base-p1
    Optimizer: AdamW
    LR       : {2e-5, 3e-5}
    Batch    : {16, 8}
    Max len  : {128, 256}
    Epoch    : 3–5 dengan early stopping patience 2 pada validation set
    Precision: Mixed Precision FP16 (bila CUDA tersedia)
    Seed     : dijalankan beberapa seed, dilaporkan mean ± std

Desain penting untuk keterujian:
- `SpekM2` hanya *data* konfigurasi (tanpa torch) sehingga 12 kombinasi spesifikasi
  bisa diuji tanpa GPU.
- Pelatihan nyata ada di `latih_indobert()` yang **mengimpor torch/transformers
  secara lokal**. Bila dependensi tidak ada, ia melempar `RuntimeError` dengan
  pesan jelas (bukan diam-diam kembali ke model lain).
- `MockModelM2` disediakan untuk unit test: antarmuka sama, tanpa GPU.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

MODEL_NAME_DEFAULT = "indobenchmark/indobert-base-p1"

# Tabel 4.6 — grid konfigurasi M2
GRID_LR: tuple[float, ...] = (2e-5, 3e-5)
GRID_BATCH: tuple[int, ...] = (16, 8)
GRID_MAX_LEN: tuple[int, ...] = (128, 256)
EPOCH_MIN, EPOCH_MAX = 3, 5
EARLY_STOPPING_PATIENCE = 2
OPTIMIZER = "adamw"


@dataclass
class SpekM2:
    """Satu konfigurasi pelatihan M2 (bagian dari Tabel 4.6)."""

    lr: float = 2e-5
    batch_size: int = 16
    max_length: int = 128
    epochs: int = 3
    patience: int = EARLY_STOPPING_PATIENCE
    model_name: str = MODEL_NAME_DEFAULT
    seed: int = 42
    optimizer: str = OPTIMIZER

    def __post_init__(self) -> None:
        if self.lr not in GRID_LR:
            raise ValueError(f"lr {self.lr} di luar grid proposal {GRID_LR}")
        if self.batch_size not in GRID_BATCH:
            raise ValueError(f"batch_size {self.batch_size} di luar grid proposal {GRID_BATCH}")
        if self.max_length not in GRID_MAX_LEN:
            raise ValueError(f"max_length {self.max_length} di luar grid proposal {GRID_MAX_LEN}")
        if not (EPOCH_MIN <= self.epochs <= EPOCH_MAX):
            raise ValueError(
                f"epochs harus {EPOCH_MIN}–{EPOCH_MAX} sesuai proposal, dapat {self.epochs}"
            )
        if self.patience != EARLY_STOPPING_PATIENCE:
            raise ValueError(
                f"early stopping patience harus {EARLY_STOPPING_PATIENCE}, dapat {self.patience}"
            )
        if self.optimizer.lower() != OPTIMIZER:
            raise ValueError(f"optimizer harus {OPTIMIZER.upper()}, dapat {self.optimizer}")

    def kunci(self) -> str:
        return (
            f"lr={self.lr:g}|bs={self.batch_size}|maxlen={self.max_length}"
            f"|ep={self.epochs}|seed={self.seed}"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_name": self.model_name,
            "lr": self.lr,
            "batch_size": self.batch_size,
            "max_length": self.max_length,
            "epochs": self.epochs,
            "patience": self.patience,
            "optimizer": self.optimizer,
            "seed": self.seed,
            "mixed_precision": "fp16",
        }


def semua_kombinasi_spek(seed: int = 42) -> list[SpekM2]:
    """12 konfigurasi dasar Tabel 4.6 (LR x batch x max_len) untuk satu seed."""
    return [
        SpekM2(lr=lr, batch_size=bs, max_length=ml, seed=seed)
        for lr in GRID_LR
        for bs in GRID_BATCH
        for ml in GRID_MAX_LEN
    ]


@dataclass
class HasilLatih:
    """Hasil pelatihan satu konfigurasi (dipakai runner & MockModel)."""

    spek: SpekM2
    train_loss_terakhir: float | None = None
    best_epoch: int | None = None
    epochs_dijalankan: int = 0
    riwayat_val: list[dict[str, float]] = field(default_factory=list)
    catatan: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "spek": self.spek.to_dict(),
            "train_loss_terakhir": self.train_loss_terakhir,
            "best_epoch": self.best_epoch,
            "epochs_dijalankan": self.epochs_dijalankan,
            "riwayat_val": self.riwayat_val,
            "catatan": self.catatan,
        }


def latih_indobert(
    spek: SpekM2,
    teks_latih: Sequence[str],
    label_latih: Sequence[str],
    teks_val: Sequence[str] | None = None,
    label_val: Sequence[str] | None = None,
    label2id: dict[str, int] | None = None,
) -> tuple[Any, HasilLatih]:
    """Latih IndoBERT sesuai `spek`. Membutuhkan torch + transformers + GPU/CPU.

    Melempar RuntimeError dengan pesan jelas bila dependensi tidak tersedia —
    TIDAK diam-diam mengganti model (itu akan membuat laporan skripsi menyesatkan).
    """
    try:
        import torch
        from torch.utils.data import Dataset
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            EarlyStoppingCallback,
            Trainer,
            TrainingArguments,
            set_seed,
        )
    except ImportError as exc:  # pragma: no cover - bergantung lingkungan
        raise RuntimeError(
            "Pelatihan M2 membutuhkan `torch` dan `transformers`. Pasang dependensi "
            "terlebih dahulu (butuh persetujuan Aturan Wajib #8)."
        ) from exc

    set_seed(spek.seed)
    device_cuda = torch.cuda.is_available()

    kelas = sorted(set(label_latih))
    label2id = label2id or {k: i for i, k in enumerate(kelas)}
    id2label = {v: k for k, v in label2id.items()}

    tokenizer = AutoTokenizer.from_pretrained(spek.model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        spek.model_name,
        num_labels=len(label2id),
        id2label=id2label,
        label2id=label2id,
    )

    class _DS(Dataset):  # pragma: no cover - butuh torch nyata
        def __init__(self, teks, label):
            self.enc = tokenizer(
                list(teks),
                truncation=True,
                padding=True,
                max_length=spek.max_length,
                return_tensors="pt",
            )
            self.y = torch.tensor([label2id[v] for v in label], dtype=torch.long)

        def __len__(self):
            return len(self.y)

        def __getitem__(self, i):
            item = {k: v[i] for k, v in self.enc.items()}
            item["labels"] = self.y[i]
            return item

    from sklearn.metrics import accuracy_score, f1_score

    def _metrik(eval_pred):  # pragma: no cover
        logits, labels = eval_pred
        pred = np.argmax(logits, axis=-1)
        return {
            "accuracy": float(accuracy_score(labels, pred)),
            "macro_f1": float(f1_score(labels, pred, average="macro", zero_division=0)),
        }

    args = TrainingArguments(
        output_dir=str(getattr(spek, "output_dir", "ml/research/_tmp_m2")),
        learning_rate=spek.lr,
        per_device_train_batch_size=spek.batch_size,
        per_device_eval_batch_size=spek.batch_size * 2,
        num_train_epochs=spek.epochs,
        optim=spek.optimizer,  # 'adamw'
        fp16=device_cuda,
        seed=spek.seed,
        eval_strategy="epoch" if teks_val else "no",
        save_strategy="no",
        logging_strategy="no",
        report_to=[],
    )

    callbacks = [EarlyStoppingCallback(early_stopping_patience=spek.patience)] if teks_val else []
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=_DS(teks_latih, label_latih),
        eval_dataset=_DS(teks_val, label_val) if teks_val else None,
        compute_metrics=_metrik,
        callbacks=callbacks,
    )
    hasil = trainer.train()
    riwayat = [h for h in trainer.state.log_history if "eval_macro_f1" in h]
    return trainer, HasilLatih(
        spek=spek,
        train_loss_terakhir=float(hasil.training_loss),
        best_epoch=int(hasil.global_step),
        epochs_dijalankan=int(round(hasil.global_step / max(1, len(teks_latih) // spek.batch_size))),
        riwayat_val=riwayat,
        catatan="dilatih dengan torch/transformers nyata",
    )


class MockModelM2:
    """Pengganti M2 untuk unit test: antarmuka sama, tanpa torch/GPU.

    Menghasilkan probabilitas deterministik dari hash teks sehingga tes bisa
    memeriksa alur (seed, agregasi, confusion matrix) tanpa melatih apa pun.
    """

    def __init__(self, spek: SpekM2 | None = None, kelas: Sequence[str] | None = None):
        self.spek = spek or SpekM2()
        self.classes_ = np.asarray(list(kelas) if kelas else ["BSP", "BAK", "BAP"])
        self.fitted = False

    def fit(self, teks, label, groups=None):
        self.classes_ = np.asarray(sorted(set(label)))
        self.fitted = True
        return self

    def predict_proba(self, teks):
        if not self.fitted:
            raise RuntimeError("MockModelM2 belum dilatih. Panggil fit() lebih dulu.")
        import hashlib

        out = np.zeros((len(list(teks)), len(self.classes_)), dtype=float)
        for i, t in enumerate(teks):
            h = int(hashlib.sha256(f"{self.spek.seed}|{t}".encode()).hexdigest()[:8], 16)
            out[i, h % len(self.classes_)] = 1.0
        return out

    def predict(self, teks):
        return self.classes_[self.predict_proba(teks).argmax(axis=1)]

    def confidence(self, teks):
        return self.predict_proba(teks).max(axis=1)

    def info(self) -> dict[str, Any]:
        return {
            "model": "MockModelM2",
            "spek": self.spek.to_dict(),
            "kelas": self.classes_.tolist(),
        }
