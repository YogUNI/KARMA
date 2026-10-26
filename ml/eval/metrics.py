"""
Modul Metrik Ilmiah Klasifikasi NLP KARMA (ml/eval/metrics.py)
Mengimplementasikan fungsi evaluasi metrik terstandarisasi untuk T-21 dan T-29 (docs/08 §8 & §9).

Metrik yang Dihitung:
1. Akurasi (Accuracy)
2. Precision, Recall, F1-Score (Macro, Micro, Weighted)
3. Evaluasi Terstratifikasi per-Biro (11 Unit Resmi Kampus UMB)
4. Evaluasi Ketahanan per-Ragam Bahasa (6 Gaya Bahasa Mahasiswa)
5. Matriks Kebingungan (Confusion Matrix Summary)
"""

from typing import Dict, List, Any, Optional
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix
)

OFFICIAL_BIROS = [
    "BAK", "BAP", "BIMA", "BKP", "BPM", "BSP",
    "BTI", "HUMAS", "PERPUS", "PPKS", "ULT"
]

LINGUISTIC_STYLES = [
    "campur_kode",
    "curhat_panjang",
    "formal_santun",
    "sarkasme",
    "slang_jakarta",
    "typo_singkatan"
]


def calculate_overall_metrics(
    y_true: List[str],
    y_pred: List[str]
) -> Dict[str, float]:
    """
    Menghitung metrik klasifikasi global: Accuracy, Macro-F1, Micro-F1, Weighted-F1,
    Macro-Precision, dan Macro-Recall.
    """
    if len(y_true) == 0 or len(y_pred) == 0:
        return {
            "accuracy": 0.0,
            "macro_f1": 0.0,
            "macro_precision": 0.0,
            "macro_recall": 0.0,
            "micro_f1": 0.0,
            "weighted_f1": 0.0,
        }

    acc = float(accuracy_score(y_true, y_pred))

    macro_p, macro_r, macro_f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    micro_p, micro_r, micro_f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="micro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )

    return {
        "accuracy": round(acc, 4),
        "macro_f1": round(float(macro_f), 4),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "micro_f1": round(float(micro_f), 4),
        "weighted_f1": round(float(weighted_f), 4),
    }


def calculate_per_class_metrics(
    y_true: List[str],
    y_pred: List[str],
    classes: Optional[List[str]] = None
) -> Dict[str, Dict[str, Any]]:
    """
    Menghitung rincian Precision, Recall, F1-Score, dan Support untuk setiap unit biro.
    """
    target_classes = classes or OFFICIAL_BIROS
    p, r, f1, sup = precision_recall_fscore_support(
        y_true, y_pred, labels=target_classes, zero_division=0
    )

    per_class = {}
    for i, cls_name in enumerate(target_classes):
        per_class[cls_name] = {
            "precision": round(float(p[i]), 4),
            "recall": round(float(r[i]), 4),
            "f1_score": round(float(f1[i]), 4),
            "support": int(sup[i])
        }
    return per_class


def calculate_per_style_metrics(
    y_true: List[str],
    y_pred: List[str],
    styles: List[str]
) -> Dict[str, Dict[str, Any]]:
    """
    Menghitung kinerja model untuk masing-masing ragam bahasa mahasiswa.
    """
    assert len(y_true) == len(y_pred) == len(styles), "Panjang input harus seragam"

    style_indices: Dict[str, List[int]] = {}
    for idx, st in enumerate(styles):
        clean_style = str(st).strip().lower()
        if clean_style not in style_indices:
            style_indices[clean_style] = []
        style_indices[clean_style].append(idx)

    per_style = {}
    for style_name, indices in sorted(style_indices.items()):
        sub_true = [y_true[i] for i in indices]
        sub_pred = [y_pred[i] for i in indices]

        acc = float(accuracy_score(sub_true, sub_pred)) if sub_true else 0.0
        _, _, macro_f, _ = precision_recall_fscore_support(
            sub_true, sub_pred, average="macro", zero_division=0
        )
        per_style[style_name] = {
            "accuracy": round(acc, 4),
            "macro_f1": round(float(macro_f), 4),
            "support": len(indices)
        }
    return per_style


def get_confusion_matrix_dict(
    y_true: List[str],
    y_pred: List[str],
    classes: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Menghasilkan representasi matriks kebingungan (confusion matrix) siap JSON/tabel.
    """
    target_classes = classes or OFFICIAL_BIROS
    cm = confusion_matrix(y_true, y_pred, labels=target_classes)
    return {
        "classes": target_classes,
        "matrix": cm.tolist()
    }
