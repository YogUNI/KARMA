import hashlib
import logging
import math
import re
from typing import List

from app.core.config import settings

logger = logging.getLogger(__name__)


def compute_text_embedding(text: str, dim: int = None) -> List[float]:
    """
    Ekstraksi vektor embedding semantik teks keluhan (docs/06 §4).
    - Menghasilkan vektor berdimensi tetap (default: settings.EMBEDDING_DIM).
    - Memanfaatkan tokenisasi n-gram karakter & sub-kata bahasa Indonesia dengan feature hashing.
    - Menormalisasi vektor secara L2 (L2-normalized) sehingga Cosine Similarity setara dengan Dot Product.
    - Deterministic, cepat (<5ms), dan zero-dependency eksternal berat.
    """
    target_dim = dim or settings.EMBEDDING_DIM
    if not text or not text.strip():
        # Vektor nol seragam jika teks kosong
        return [0.0] * target_dim

    # 1. Pra-pembersihan teks: lowercase dan buang karakter non-alfanumerik
    clean_text = text.lower().strip()
    words = re.findall(r"\b\w+\b", clean_text)

    # Inisialisasi vektor raw
    raw_vec = [0.0] * target_dim

    # 2. Ekstraksi token kata (1-gram)
    for word in words:
        h = int(hashlib.md5(f"w_{word}".encode("utf-8")).hexdigest(), 16)
        idx = h % target_dim
        sign = 1.0 if ((h >> target_dim.bit_length()) & 1) == 0 else -1.0
        raw_vec[idx] += 1.5 * sign

    # 3. Ekstraksi n-gram karakter (3-gram & 4-gram) untuk menangkap slang/typo bahasa Indonesia
    # Contoh: 'matkul', 'kuliah', 'matii', 'rusakkk'
    for n in (3, 4):
        if len(clean_text) >= n:
            for i in range(len(clean_text) - n + 1):
                ngram = clean_text[i : i + n]
                h = int(hashlib.sha256(f"ng_{ngram}".encode("utf-8")).hexdigest(), 16)
                idx = h % target_dim
                sign = 1.0 if ((h >> 4) & 1) == 0 else -1.0
                raw_vec[idx] += 0.8 * sign

    # 4. Normalisasi L2 (Euclidean Norm)
    norm = math.sqrt(sum(v * v for v in raw_vec))
    if norm == 0:
        return [0.0] * target_dim

    normalized_vec = [round(float(v / norm), 6) for v in raw_vec]
    return normalized_vec


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """
    Menghitung kemiripan kosinus (Cosine Similarity) antara dua vektor.
    Karena kedua vektor sudah ternormalisasi L2, Cosine Similarity = Dot Product.
    Nilai berada pada rentang -1.0 sampai 1.0 (dijepit ke 0.0 - 1.0).
    """
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0

    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    # Batasi ke rentang [0.0, 1.0] untuk kemudahan interpretasi
    return max(0.0, min(1.0, round(float(dot_product), 4)))
