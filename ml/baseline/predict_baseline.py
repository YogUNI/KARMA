"""
Modul Inferensi Baseline Klasik TF-IDF (Metode A).
Memprediksi disposisi target biro (11 biro resmi UMB) secara instan (< 5 ms) menggunakan model yang telah dilatih.
Mendukung pemanggilan programatis via Python Class `BaselinePredictor` atau eksekusi CLI.
"""

import sys
import time
import json
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

import joblib
import numpy as np

# Impor fungsi pra-proses
try:
    from ml.baseline.train_baseline import preprocess_text, OFFICIAL_BIROS
except ImportError:
    from train_baseline import preprocess_text, OFFICIAL_BIROS

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SAVED_MODELS_DIR = BASE_DIR / "ml" / "baseline" / "saved_models"

class BaselinePredictor:
    """
    Inference Engine untuk model baseline TF-IDF + Linear SVM terkalibrasi.
    """
    def __init__(self, model_dir: Optional[Path] = None):
        self.model_dir = model_dir or SAVED_MODELS_DIR
        self.vectorizer_path = self.model_dir / "tfidf_vectorizer.joblib"
        self.model_path = self.model_dir / "baseline_calibrated_svm.joblib"
        self.fallback_model_path = self.model_dir / "baseline_linear_svm.joblib"
        self.metadata_path = self.model_dir / "model_metadata.json"
        
        self.vectorizer = None
        self.model = None
        self.is_calibrated = False
        self.biro_labels = OFFICIAL_BIROS
        
        self._load_models()

    def _load_models(self):
        """Memuat artefak model dari direktori penyimpanan."""
        if not self.vectorizer_path.exists():
            raise FileNotFoundError(
                f"TfidfVectorizer tidak ditemukan di {self.vectorizer_path}. "
                "Jalankan 'python ml/baseline/train_baseline.py' terlebih dahulu."
            )
            
        self.vectorizer = joblib.load(self.vectorizer_path)
        
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
            self.is_calibrated = True
        elif self.fallback_model_path.exists():
            self.model = joblib.load(self.fallback_model_path)
            self.is_calibrated = False
        else:
            raise FileNotFoundError(f"Model classifier tidak ditemukan di {self.model_dir}")
            
        if self.metadata_path.exists():
            try:
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                    self.biro_labels = meta.get("biro_labels", OFFICIAL_BIROS)
            except Exception:
                pass

    def predict(self, text: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Memprediksi disposisi biro untuk 1 teks keluhan.
        
        Returns:
            Dict dengan keys:
            - target_biro: str
            - confidence_score: float
            - top_biros: List[Dict[str, float]]
            - latency_ms: float
        """
        t0 = time.time()
        clean_text = preprocess_text(text)
        X_vec = self.vectorizer.transform([clean_text])
        
        classes = list(self.model.classes_)
        
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(X_vec)[0]
        else:
            # Fallback decision function softmax
            decision = self.model.decision_function(X_vec)[0]
            exp_dec = np.exp(decision - np.max(decision))
            probs = exp_dec / exp_dec.sum()
            
        top_indices = np.argsort(probs)[::-1][:top_k]
        predicted_class = classes[top_indices[0]]
        confidence = float(probs[top_indices[0]])
        
        top_biros = [
            {"biro": classes[idx], "confidence": round(float(probs[idx]), 4)}
            for idx in top_indices
        ]
        
        latency_ms = round((time.time() - t0) * 1000, 3)
        
        return {
            "target_biro": predicted_class,
            "confidence_score": round(confidence, 4),
            "top_biros": top_biros,
            "latency_ms": latency_ms,
            "clean_text": clean_text
        }

    def predict_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Memprediksi banyak teks sekaligus secara efisien."""
        t0 = time.time()
        clean_texts = [preprocess_text(t) for t in texts]
        X_vec = self.vectorizer.transform(clean_texts)
        
        classes = list(self.model.classes_)
        
        if hasattr(self.model, "predict_proba"):
            probs_matrix = self.model.predict_proba(X_vec)
        else:
            decision = self.model.decision_function(X_vec)
            exp_dec = np.exp(decision - np.max(decision, axis=1, keepdims=True))
            probs_matrix = exp_dec / exp_dec.sum(axis=1, keepdims=True)
            
        results = []
        for i, probs in enumerate(probs_matrix):
            best_idx = np.argmax(probs)
            results.append({
                "target_biro": classes[best_idx],
                "confidence_score": round(float(probs[best_idx]), 4)
            })
            
        return results


def main():
    parser = argparse.ArgumentParser(description="Inferensi Cepat Disposisi Biro KARMA Baseline TF-IDF.")
    parser.add_argument("--text", type=str, help="Teks keluhan mahasiswa untuk diklasifikasikan.")
    parser.add_argument("--top-k", type=int, default=3, help="Jumlah biro rekomendasi teratas (default: 3).")
    args = parser.parse_args()
    
    predictor = BaselinePredictor()
    
    if args.text:
        res = predictor.predict(args.text, top_k=args.top_k)
        print("\n" + "="*60)
        print("HASIL PREDIKSI DISPOSISI BASELINE TF-IDF + LINEAR SVM")
        print("="*60)
        print(f"Teks Masukan      : {args.text}")
        print(f"Biro Rekomendasi  : {res['target_biro']}")
        print(f"Tingkat Keyakinan : {res['confidence_score'] * 100:.2f}%")
        print(f"Latensi Inferensi : {res['latency_ms']} ms")
        print("\nTop Rekomendasi Biro:")
        for r in res["top_biros"]:
            print(f"  - {r['biro']}: {r['confidence']*100:.2f}%")
        print("="*60 + "\n")
    else:
        # Default test cases across multiple bureaus
        test_samples = [
            "AC di gedung D lantai 3 ruangan 302 mati total gerah banget min tolong benerin",
            "Jadwal kuliah bentrok di SIA pas isi KRS tolong bukain kuota kelasnya dong min",
            "Virtual account pembayaran spp cicilan 2 saya di portal bak belum terverifikasi padahal udah lunas",
            "Wifi mercubuana di perpustakaan lantai 2 lemot banget sering dc pas buka e-learning",
            "Bagaimana cara mengajukan permohonan surat keterangan aktif kuliah cetak dan legalisir ke ULT?"
        ]
        print("\n[*] Menjalankan uji inferensi cepat pada 5 sampel keluhan UMB:")
        for sample in test_samples:
            res = predictor.predict(sample)
            print(f" -> Teks: '{sample[:45]}...'")
            print(f"    Prediksi: {res['target_biro']} (Confidence: {res['confidence_score']*100:.1f}%, Latensi: {res['latency_ms']} ms)")
        print("\nSemua inferensi berhasil dijalankan.")


if __name__ == "__main__":
    main()
