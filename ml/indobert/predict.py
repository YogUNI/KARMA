"""
Modul Inferensi Deep Learning IndoBERT Base (11 Biro Resmi UMB) — FASE 2 Step 2.4.

Menyediakan engine inferensi berkecepatan tinggi (< 20 ms di GPU RTX 4060, < 50 ms di CPU)
untuk mendisposisikan teks keluhan mahasiswa kampus UMB secara lokal, mandiri, dan akurat.
Mendukung pemanggilan via:
1. Kelas OOP: `IndoBertPredictor` (Singleton via `get_indobert_predictor()`)
2. Fungsi modular: `predict_biro(text: str) -> dict`
3. CLI terminal execution: `python ml/indobert/predict.py --text "keluhan..."`
"""

import argparse
import json
import logging
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Union

# Nonaktifkan panggilan jaringan Hugging Face Hub agar loading bobot lokal instan & offline-safe
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForSequenceClassification, AutoTokenizer

if hasattr(torch, "accelerator"):
    try:
        torch.accelerator.current_accelerator()
    except Exception:
        torch.accelerator.current_accelerator = lambda: None

logger = logging.getLogger(__name__)

# Direktori Proyek
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_WEIGHTS_DIR = BASE_DIR / "ml" / "indobert" / "weights" / "best_model"
# Kalibrator probabilitas (E-10). Dibuat oleh ml/eval/calibrate_indobert.py.
CALIBRATOR_PATH = BASE_DIR / "ml" / "calibration" / "calibrator.json"

# 11 Biro Resmi UMB
OFFICIAL_BIROS = [
    "BAK",
    "BAP",
    "BIMA",
    "BKP",
    "BPM",
    "BSP",
    "BTI",
    "HUMAS",
    "PERPUS",
    "PPKS",
    "ULT",
]

BIRO_FULL_NAMES = {
    "BAK": "Biro Administrasi Keuangan (Pembayaran SPP, Cicilan, Virtual Account)",
    "BAP": "Biro Administrasi Pembelajaran (KRS, Jadwal Kuliah, KHS, Nilai, Transkrip)",
    "BIMA": "Biro Inovasi, Prestasi & Kemahasiswaan / DITMAWA (Beasiswa, Ormawa, Lomba)",
    "BKP": "Biro Kepuasan Pengguna & Kerjasama (Survei Mutu, EDOM, Keluhan Civitas)",
    "BPM": "Biro Penjaminan Mutu (Kinerja Dosen, Standar RPS, Evaluasi Pembelajaran)",
    "BSP": "Biro Sarana dan Prasarana (AC, Lift, Toilet, Parkir, Fasilitas Fisik)",
    "BTI": "Biro Teknologi Informasi (Wi-Fi, Portal SIA, E-Learning, Akun SSO)",
    "HUMAS": "Biro Hubungan Masyarakat & Promosi Kampus (Penerimaan Mahasiswa Baru, Brosur)",
    "PERPUS": "Perpustakaan Universitas (Peminjaman Buku, Akses Jurnal Ilmiah, Bebas Pustaka)",
    "PPKS": "Satgas Pencegahan & Penanganan Kekerasan Seksual (Konseling & Pendampingan Kasus)",
    "ULT": "Unit Layanan Terpadu (Legalisir Ijazah, Surat Keterangan Mahasiswa Aktif)",
}


class IndoBertPredictor:
    """
    Inference Engine untuk model fine-tuned IndoBERT Base klasifikasi 11 Biro UMB.

    Fitur:
    - Lazy loading dengan memory caching (hanya dimuat 1 kali).
    - Deteksi otomatis GPU (NVIDIA RTX 4060 CUDA) dengan fallback transparan ke CPU.
    - Tokenisasi dinamis dengan padding & truncation (max_length=128).
    - Menghitung distribusi probabilitas softmax penuh dan top-k biro.
    - Inferensi teks tunggal dan batch.
    """

    def __init__(
        self,
        weights_dir: Optional[Union[str, Path]] = None,
        device: Optional[str] = None,
        max_length: int = 128,
    ):
        self.weights_dir = Path(weights_dir) if weights_dir else DEFAULT_WEIGHTS_DIR
        self.max_length = max_length

        # Konfigurasi Hardware Akselerasi
        if device:
            self.device = torch.device(device)
        else:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.tokenizer = None
        self.model = None
        self.id2label: Dict[int, str] = {}
        self.label2id: Dict[str, int] = {}
        self.temperature: float = self._load_temperature()

        self._load_model()

    @staticmethod
    def _load_temperature() -> float:
        """Muat faktor temperature kalibrasi (E-10). Tanpa berkas -> 1.0 (tanpa kalibrasi)."""
        if os.getenv("KARMA_DISABLE_CALIBRATION") == "1":
            return 1.0
        try:
            if CALIBRATOR_PATH.exists():
                payload = json.loads(CALIBRATOR_PATH.read_text(encoding="utf-8"))
                temp = float(payload.get("temperature", 1.0))
                if temp > 0:
                    logger.info("Kalibrasi aktif: temperature=%.2f (%s)", temp, CALIBRATOR_PATH.name)
                    return temp
        except Exception as exc:  # noqa: BLE001
            logger.warning("Gagal memuat kalibrator (%s); memakai temperature=1.0", exc)
        return 1.0

    def _load_model(self):
        """Memuat tokenizer, metadata kelas, dan bobot model IndoBERT dari weights_dir."""
        if not self.weights_dir.exists():
            raise FileNotFoundError(
                f"Direktori bobot IndoBERT tidak ditemukan di: {self.weights_dir}.\n"
                "Pastikan Anda telah menjalankan notebook training 'notebooks/indobert_local_gpu.ipynb' "
                "atau skrip 'ml/indobert/train.py' terlebih dahulu."
            )

        # 1. Muat pemetaan label (id2label & label2id)
        id2label_path = self.weights_dir / "id2label.json"
        label2id_path = self.weights_dir / "label2id.json"

        if id2label_path.exists():
            with open(id2label_path, "r", encoding="utf-8") as f:
                raw_id2label = json.load(f)
                self.id2label = {int(k): v for k, v in raw_id2label.items()}
        else:
            self.id2label = {idx: biro for idx, biro in enumerate(sorted(OFFICIAL_BIROS))}

        if label2id_path.exists():
            with open(label2id_path, "r", encoding="utf-8") as f:
                self.label2id = json.load(f)
        else:
            self.label2id = {biro: idx for idx, biro in self.id2label.items()}

        # 2. Muat Tokenizer
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                str(self.weights_dir), local_files_only=True
            )
        except Exception:
            # Fallback ke base checkpoint HuggingFace jika tokenizer lokal tidak lengkap
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(
                    "indobenchmark/indobert-base-p1", local_files_only=True
                )
            except Exception:
                self.tokenizer = AutoTokenizer.from_pretrained("indobenchmark/indobert-base-p1")

        # 3. Muat Model
        self.model = AutoModelForSequenceClassification.from_pretrained(
            str(self.weights_dir),
            num_labels=len(self.id2label),
            id2label=self.id2label,
            label2id=self.label2id,
            ignore_mismatched_sizes=True,
            local_files_only=True,
        )

        try:
            self.model.to(self.device)
        except Exception as e:
            if "out of memory" in str(e).lower() or "cuda" in str(e).lower():
                logger.warning(
                    f"CUDA device {self.device} tidak tersedia atau VRAM penuh ({e}). Beralih otomatis ke CPU."
                )
                self.device = "cpu"
                self.model.to("cpu")
            else:
                raise e
        self.model.eval()

    def predict(self, text: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Memprediksi disposisi biro kampus UMB untuk 1 teks keluhan mahasiswa.

        Args:
            text: Teks keluhan mahasiswa (mentah atau tersamar [NAMA]/[NIM]).
            top_k: Jumlah rekomendasi biro teratas (default: 3).

        Returns:
            Dict berformat:
            - target_biro: Kode biro utama (misal: "BSP")
            - predicted_biro: Alias target_biro (konsistensi API)
            - biro_name: Nama resmi wewenang biro
            - confidence_score: Tingkat keyakinan model (float 0.0 - 1.0)
            - top_biros: List berisi top-k biro dan probabilitasnya
            - probabilities: Distribusi probabilitas ke seluruh 11 biro
            - latency_ms: Waktu inferensi dalam milidetik
            - device_used: "cuda" atau "cpu"
            - model_name: "indobenchmark/indobert-base-p1"
        """
        if not text or not isinstance(text, str) or not text.strip():
            raise ValueError("Teks keluhan tidak boleh kosong untuk diprediksi.")

        t0 = time.time()

        # Tokenisasi
        inputs = self.tokenizer(
            text.strip(),
            return_tensors="pt",
            truncation=True,
            max_length=self.max_length,
            padding=False,
        )

        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        # Forward pass inferensi
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probs_tensor = F.softmax(logits / self.temperature, dim=-1)[0]
            probs = probs_tensor.detach().cpu().numpy()

        latency_ms = round((time.time() - t0) * 1000, 2)

        # Ekstrak Top-K
        top_k = min(top_k, len(probs))
        top_indices = np.argsort(probs)[::-1][:top_k]

        predicted_idx = int(top_indices[0])
        predicted_biro = self.id2label.get(predicted_idx, "ULT")
        confidence_score = float(probs[predicted_idx])

        top_biros = []
        for idx in top_indices:
            idx_int = int(idx)
            biro_code = self.id2label.get(idx_int, "ULT")
            top_biros.append(
                {
                    "biro": biro_code,
                    "name": BIRO_FULL_NAMES.get(biro_code, biro_code),
                    "probability": round(float(probs[idx_int]), 4),
                }
            )

        # Distribusi probabilitas lengkap seluruh 11 biro
        all_probabilities = {}
        for idx in range(len(probs)):
            b_code = self.id2label.get(idx, f"BIRO_{idx}")
            all_probabilities[b_code] = round(float(probs[idx]), 4)

        return {
            "target_biro": predicted_biro,
            "predicted_biro": predicted_biro,
            "biro_name": BIRO_FULL_NAMES.get(predicted_biro, predicted_biro),
            "confidence_score": round(confidence_score, 4),
            "top_biros": top_biros,
            "probabilities": all_probabilities,
            "latency_ms": latency_ms,
            "device_used": str(self.device.type),
            "model_name": "indobenchmark/indobert-base-p1",
        }

    def predict_batch(
        self, texts: List[str], batch_size: int = 32, top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Memprediksi sekumpulan teks keluhan secara batch (paralel pada GPU RTX 4060).
        """
        if not texts:
            return []

        results = []
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i : i + batch_size]
            t0 = time.time()

            # Filter teks kosong
            valid_indices = [
                idx for idx, t in enumerate(batch_texts) if isinstance(t, str) and t.strip()
            ]
            valid_texts = [batch_texts[idx].strip() for idx in valid_indices]

            if not valid_texts:
                for _ in batch_texts:
                    results.append(
                        {
                            "target_biro": "ULT",
                            "predicted_biro": "ULT",
                            "biro_name": BIRO_FULL_NAMES["ULT"],
                            "confidence_score": 0.0,
                            "top_biros": [],
                            "probabilities": {},
                            "latency_ms": 0.0,
                            "device_used": str(self.device.type),
                            "model_name": "indobenchmark/indobert-base-p1",
                        }
                    )
                continue

            inputs = self.tokenizer(
                valid_texts,
                return_tensors="pt",
                truncation=True,
                max_length=self.max_length,
                padding=True,
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = F.softmax(outputs.logits / self.temperature, dim=-1).detach().cpu().numpy()

            batch_latency = (time.time() - t0) * 1000
            latency_per_sample = round(batch_latency / len(valid_texts), 2)

            for j, prob_arr in enumerate(probs):
                top_indices = np.argsort(prob_arr)[::-1][:top_k]
                pred_idx = int(top_indices[0])
                pred_biro = self.id2label.get(pred_idx, "ULT")

                top_biros = [
                    {
                        "biro": self.id2label.get(int(idx), "ULT"),
                        "name": BIRO_FULL_NAMES.get(self.id2label.get(int(idx), "ULT"), ""),
                        "probability": round(float(prob_arr[int(idx)]), 4),
                    }
                    for idx in top_indices
                ]

                all_probs = {
                    self.id2label.get(idx, f"B_{idx}"): round(float(prob_arr[idx]), 4)
                    for idx in range(len(prob_arr))
                }

                results.append(
                    {
                        "target_biro": pred_biro,
                        "predicted_biro": pred_biro,
                        "biro_name": BIRO_FULL_NAMES.get(pred_biro, pred_biro),
                        "confidence_score": round(float(prob_arr[pred_idx]), 4),
                        "top_biros": top_biros,
                        "probabilities": all_probs,
                        "latency_ms": latency_per_sample,
                        "device_used": str(self.device.type),
                        "model_name": "indobenchmark/indobert-base-p1",
                    }
                )

        return results


# Global Singleton Instance
_indobert_predictor: Optional[IndoBertPredictor] = None


def get_indobert_predictor(
    weights_dir: Optional[Union[str, Path]] = None, force_reload: bool = False
) -> IndoBertPredictor:
    """
    Mengambil atau menginisialisasi singleton instance IndoBertPredictor.
    Memastikan bobot model 124M parameter hanya dimuat sekali ke dalam VRAM.
    """
    global _indobert_predictor
    if _indobert_predictor is None or force_reload:
        _indobert_predictor = IndoBertPredictor(weights_dir=weights_dir)
    return _indobert_predictor


def predict_biro(text: str, top_k: int = 3) -> Dict[str, Any]:
    """
    Fungsi modular utama sesuai spesifikasi FASE 2 Step 2.4 (docs/23).

    Args:
        text: Teks keluhan mahasiswa UMB.
        top_k: Jumlah rekomendasi biro teratas (default: 3).

    Returns:
        Dict berisi predicted_biro, confidence_score, probabilities, dan latency.
    """
    predictor = get_indobert_predictor()
    return predictor.predict(text=text, top_k=top_k)


# CLI Execution Interface
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CLI Inferensi IndoBERT Klasifikasi Disposisi 11 Biro Resmi UMB"
    )
    parser.add_argument(
        "--text",
        type=str,
        default="Jujurly ac di ruang d302 mati total gerah parah bgt min tolong bgt difix secepatnya",
        help="Teks keluhan mahasiswa untuk diprediksi",
    )
    parser.add_argument("--top-k", type=int, default=3, help="Jumlah rekomendasi biro teratas")
    parser.add_argument(
        "--benchmark", action="store_true", help="Jalankan pengujian latensi 50 kali pengulangan"
    )

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    args = parser.parse_args()

    print("=" * 70)
    print("[+] KARMA INDOBERT INFERENCE ENGINE - STEP 2.4")
    print("=" * 70)

    predictor = get_indobert_predictor()
    print(f"[*] Hardware Aktif    : {predictor.device.type.upper()}")
    print(f"[*] Weights Direktori : {predictor.weights_dir}")
    print(f"[*] Jumlah Kelas Biro : {len(predictor.id2label)} Biro Resmi UMB")
    print("-" * 70)

    res = predictor.predict(args.text, top_k=args.top_k)
    print(f"Input Teks      : '{args.text}'")
    print(f"Disposisi Utama : {res['predicted_biro']} ({res['biro_name']})")
    print(f"Confidence      : {res['confidence_score'] * 100:.2f}%")
    print(f"Latensi         : {res['latency_ms']:.2f} ms")
    print("\nTop Rekomendasi:")
    for rank, item in enumerate(res["top_biros"], 1):
        print(f"  {rank}. {item['biro']:6s} - {item['probability'] * 100:6.2f}% | {item['name']}")

    if args.benchmark:
        print("\n" + "=" * 70)
        print("[*] MENJALANKAN BENCHMARK LATENSI (50 ITERASI)...")
        print("=" * 70)
        latencies = []
        for _ in range(50):
            r = predictor.predict(args.text)
            latencies.append(r["latency_ms"])
        print(f"  - Rata-rata Latensi : {np.mean(latencies):.2f} ms")
        print(f"  - Median Latensi    : {np.median(latencies):.2f} ms")
        print(f"  - Min / Max Latensi : {np.min(latencies):.2f} ms / {np.max(latencies):.2f} ms")
        passed = np.mean(latencies) < 20
        print(
            f"  - Status DoD (<20ms): {'[PASSED] LOLOS' if passed else '[WARNING] PERIKSA OPTIMASI'}"
        )
        print("=" * 70)
