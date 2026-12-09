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

import hashlib
import shutil
import tempfile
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

# Nilai optimizer yang VALID untuk transformers 5.19.0 (terverifikasi).
# `"adamw"` TIDAK ada di OptimizerNames; yang sah adalah `"adamw_torch"`.
OPTIMIZER_VALID = "adamw_torch"
_ALIAS_OPTIMIZER = {
    "adamw": OPTIMIZER_VALID,
    "adam_w": OPTIMIZER_VALID,
    "adamw_torch": OPTIMIZER_VALID,
}
OPTIMIZER = "adamw"  # istilah di proposal; dinormalisasi di SpekM2


def normalisasi_optimizer(nama: str) -> str:
    """Petakan nama optimizer ke nilai yang dikenali transformers 5.19.0."""
    kunci = (nama or "").strip().lower()
    if kunci in _ALIAS_OPTIMIZER:
        return _ALIAS_OPTIMIZER[kunci]
    raise ValueError(
        f"optimizer '{nama}' tidak dikenali. Gunakan 'adamw' (dipetakan ke "
        f"'{OPTIMIZER_VALID}' untuk transformers 5.19.0)."
    )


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
        if self.optimizer.lower() not in _ALIAS_OPTIMIZER:
            raise ValueError(f"optimizer harus ADAMW/ADAMW_TORCH, dapat {self.optimizer}")
        # Dinormalisasi ke nama yang dikenali transformers 5.19.0.
        self.optimizer = normalisasi_optimizer(self.optimizer)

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
    """8 konfigurasi dasar Tabel 4.6 (LR x batch x max_len) untuk satu seed."""
    return [
        SpekM2(lr=lr, batch_size=bs, max_length=ml, seed=seed)
        for lr in GRID_LR
        for bs in GRID_BATCH
        for ml in GRID_MAX_LEN
    ]


def training_arguments_kwargs(spek: SpekM2, output_dir: str, ada_val: bool) -> dict[str, Any]:
    """Kwargs TrainingArguments yang benar untuk transformers 5.19.0.

    Fungsi murni (tanpa torch) agar bisa diuji. Menegakkan kombinasi WAJIB untuk
    EarlyStoppingCallback:
        save_strategy="epoch" + load_best_model_at_end=True
        + metric_for_best_model + greater_is_better
    tanpa itu transformers 5.x melempar ValueError saat pelatihan dimulai.
    """
    kwargs: dict[str, Any] = {
        "output_dir": output_dir,
        "learning_rate": spek.lr,
        "per_device_train_batch_size": spek.batch_size,
        "per_device_eval_batch_size": spek.batch_size * 2,
        "num_train_epochs": spek.epochs,
        "optim": spek.optimizer,  # "adamw_torch"
        "seed": spek.seed,
        "eval_strategy": "epoch" if ada_val else "no",
        "logging_strategy": "no",
        "report_to": [],
    }
    if ada_val:
        kwargs.update(
            {
                "save_strategy": "epoch",
                "save_total_limit": 1,
                "load_best_model_at_end": True,
                "metric_for_best_model": "macro_f1",
                "greater_is_better": True,
            }
        )
    else:
        kwargs.update({"save_strategy": "no", "load_best_model_at_end": False})
    return kwargs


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


def _import_torch_stack():
    """Impor torch/transformers; gagal -> RuntimeError yang jelas."""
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
    return {
        "torch": torch,
        "Dataset": Dataset,
        "AutoModelForSequenceClassification": AutoModelForSequenceClassification,
        "AutoTokenizer": AutoTokenizer,
        "EarlyStoppingCallback": EarlyStoppingCallback,
        "Trainer": Trainer,
        "TrainingArguments": TrainingArguments,
        "set_seed": set_seed,
    }


class ModelM2:
    """Wrapper IndoBERT seragam untuk runner skenario & TAHAP 3.

    Antarmuka:
        fit(teks, label)      -> fine-tuning (early stopping pada val)
        predict(teks)         -> label prediksi
        predict_proba(teks)   -> probabilitas N x K (softmax)
        predict_logits(teks)  -> LOGITS MENTAH N x K (sebelum softmax),
                                 dibutuhkan Temperature Scaling (TAHAP 3)
        confidence(teks)      -> max(predict_proba)
    """

    def __init__(self, spek: SpekM2 | None = None):
        self.spek = spek or SpekM2()
        self.classes_: np.ndarray | None = None
        self._trainer = None
        self._tokenizer = None
        self.hasil_latih: HasilLatih | None = None

    def fit(
        self,
        teks: Sequence[str],
        label: Sequence[str],
        groups: Sequence[str] | None = None,
        teks_val: Sequence[str] | None = None,
        label_val: Sequence[str] | None = None,
        dir_checkpoint: str | None = None,
    ) -> "ModelM2":
        """Latih model. `dir_checkpoint=None` -> direktori sementara unik per seed
        (dibuat dengan `tempfile.mkdtemp` dan dihapus setelah `train()` selesai)."""
        _ = groups  # CV berbasis kelompok tidak dipakai saat fine-tuning
        t = _import_torch_stack()
        torch = t["torch"]
        t["set_seed"](self.spek.seed)

        self.classes_ = np.asarray(sorted(set(label)))
        label2id = {k: i for i, k in enumerate(self.classes_)}
        id2label = {i: k for k, i in label2id.items()}

        self._tokenizer = t["AutoTokenizer"].from_pretrained(self.spek.model_name)
        model = t["AutoModelForSequenceClassification"].from_pretrained(
            self.spek.model_name,
            num_labels=len(label2id),
            id2label=id2label,
            label2id=label2id,
        )

        tokenizer = self._tokenizer
        max_length = self.spek.max_length
        Dataset = t["Dataset"]

        class _DS(Dataset):  # pragma: no cover - butuh torch nyata
            def __init__(self, teks_, label_):
                self.enc = tokenizer(
                    list(teks_),
                    truncation=True,
                    padding=True,
                    max_length=max_length,
                    return_tensors="pt",
                )
                self.y = torch.tensor([label2id[v] for v in label_], dtype=torch.long)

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

        ada_val = bool(teks_val) and bool(label_val)
        # Bug fix review: direktori checkpoint unik per seed via TemporaryDirectory
        # (otomatis dibersihkan setelah fit), agar tidak bertabrakan antar-seed
        # dan tidak memenuhi SSD saat training nyata.
        if dir_checkpoint is None:
            tmpdir = tempfile.mkdtemp(prefix=f"karma_m2_seed{self.spek.seed}_")
            sementara = True
        else:
            tmpdir = dir_checkpoint
            sementara = False

        kwargs = training_arguments_kwargs(
            self.spek, output_dir=tmpdir, ada_val=ada_val
        )
        kwargs["fp16"] = bool(torch.cuda.is_available())
        args = t["TrainingArguments"](**kwargs)

        callbacks = (
            [t["EarlyStoppingCallback"](early_stopping_patience=self.spek.patience)]
            if ada_val
            else []
        )
        self._trainer = t["Trainer"](
            model=model,
            args=args,
            train_dataset=_DS(teks, label),
            eval_dataset=_DS(teks_val, label_val) if ada_val else None,
            compute_metrics=_metrik,
            callbacks=callbacks,
        )
        try:
            keluaran = self._trainer.train()
        finally:
            # Bersihkan checkpoint sementara (unique per seed) agar tidak menumpuk
            # di SSD. Model terbaik sudah dimuat ke memori (load_best_model_at_end),
            # jadi checkpoint di disk tidak lagi dibutuhkan untuk inferensi.
            if sementara:
                shutil.rmtree(tmpdir, ignore_errors=True)
        self.hasil_latih = HasilLatih(
            spek=self.spek,
            train_loss_terakhir=float(keluaran.training_loss),
            epochs_dijalankan=int(round(keluaran.global_step)),
            riwayat_val=[h for h in self._trainer.state.log_history if "eval_macro_f1" in h],
            catatan="dilatih dengan torch/transformers nyata",
        )
        return self

    def _pastikan_fit(self):
        if self._trainer is None or self.classes_ is None:
            raise RuntimeError("ModelM2 belum dilatih. Panggil fit() lebih dulu.")
        return self._trainer

    def predict_logits(self, teks: Sequence[str]) -> np.ndarray:
        """Logits MENTAH N x K — sebelum softmax (dibutuhkan Temperature Scaling)."""
        trainer = self._pastikan_fit()
        teks = list(teks)
        if not teks:
            return np.zeros((0, len(self.classes_)), dtype=float)

        torch = _import_torch_stack()["torch"]
        model = trainer.model
        model.eval()
        device = next(model.parameters()).device
        keluaran = []
        for i in range(0, len(teks), 32):
            batch = teks[i : i + 32]
            enc = self._tokenizer(
                batch,
                truncation=True,
                padding=True,
                max_length=self.spek.max_length,
                return_tensors="pt",
            )
            enc = {k: v.to(device) for k, v in enc.items()}
            with torch.no_grad():
                logits = model(**enc).logits
            keluaran.append(logits.detach().cpu().numpy())
        return np.vstack(keluaran)

    def predict_proba(self, teks: Sequence[str]) -> np.ndarray:
        from scipy.special import softmax

        logits = self.predict_logits(teks)
        if logits.size == 0:
            return logits
        return softmax(logits, axis=1)

    def predict(self, teks: Sequence[str]) -> np.ndarray:
        proba = self.predict_proba(teks)
        if proba.size == 0:
            return np.asarray([], dtype=object)
        return self.classes_[proba.argmax(axis=1)]

    def confidence(self, teks: Sequence[str]) -> np.ndarray:
        proba = self.predict_proba(teks)
        if proba.size == 0:
            return np.asarray([], dtype=float)
        return proba.max(axis=1)

    def info(self) -> dict[str, Any]:
        return {
            "model": "ModelM2",
            "spek": self.spek.to_dict(),
            "kelas": self.classes_.tolist() if self.classes_ is not None else None,
            "hasil_latih": self.hasil_latih.to_dict() if self.hasil_latih else None,
        }


def latih_indobert(
    spek: SpekM2,
    teks_latih: Sequence[str],
    label_latih: Sequence[str],
    teks_val: Sequence[str] | None = None,
    label_val: Sequence[str] | None = None,
) -> tuple[ModelM2, HasilLatih]:
    """Latih IndoBERT sesuai `spek` (pembungkus kompatibilitas).

    Melempar RuntimeError dengan pesan jelas bila dependensi tidak tersedia —
    TIDAK diam-diam mengganti model (itu akan menyesatkan laporan skripsi).
    """
    model = ModelM2(spek).fit(teks_latih, label_latih, teks_val=teks_val, label_val=label_val)
    return model, model.hasil_latih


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

    def predict_logits(self, teks) -> np.ndarray:
        """Logits deterministik: kelas dari hash diberi skor tinggi.

        Dibuat deterministik (bukan probabilitas one-hot) agar mirip model nyata
        sehingga Temperature Scaling & ABSTAIN bisa diuji.
        """
        if not self.fitted:
            raise RuntimeError("MockModelM2 belum dilatih. Panggil fit() lebih dulu.")
        teks = list(teks)
        out = np.zeros((len(teks), len(self.classes_)), dtype=float)
        for i, t in enumerate(teks):
            h = int(hashlib.sha256(f"{self.spek.seed}|{t}".encode()).hexdigest()[:8], 16)
            out[i] = np.array([0.1 * j for j in range(len(self.classes_))])
            out[i, h % len(self.classes_)] += 5.0
        return out

    def predict_proba(self, teks):
        if not self.fitted:
            raise RuntimeError("MockModelM2 belum dilatih. Panggil fit() lebih dulu.")
        from scipy.special import softmax

        logits = self.predict_logits(teks)
        if logits.size == 0:
            return logits
        return softmax(logits, axis=1)

    def predict(self, teks):
        proba = self.predict_proba(teks)
        if proba.size == 0:
            return np.asarray([], dtype=object)
        return self.classes_[proba.argmax(axis=1)]

    def confidence(self, teks):
        return self.predict_proba(teks).max(axis=1)

    def info(self) -> dict[str, Any]:
        return {
            "model": "MockModelM2",
            "spek": self.spek.to_dict(),
            "kelas": self.classes_.tolist(),
        }
