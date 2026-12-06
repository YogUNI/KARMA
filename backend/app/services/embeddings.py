import hashlib
import json
import logging
import math
import os
import re
from pathlib import Path
from typing import List, Optional

from app.core.config import settings

logger = logging.getLogger(__name__)

# E-18: model sentence-transformers dimuat sekali per proses (mahal).
_ST_MODEL = None
_ST_MODEL_NAME: Optional[str] = None


def _cache_dir() -> Path:
    """Folder cache vektor (diabaikan git)."""
    d = Path(getattr(settings, "EMBEDDING_CACHE_DIR", ".cache/embeddings"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def _cache_path(text: str, model_name: str, dim: int) -> Path:
    key = hashlib.sha256(f"{model_name}|{dim}|{text}".encode("utf-8")).hexdigest()
    return _cache_dir() / f"{key}.json"


def load_st_model(model_name: str):
    """Muat model sentence-transformers sekali per proses. Error jelas bila gagal."""
    global _ST_MODEL, _ST_MODEL_NAME
    if _ST_MODEL is not None and _ST_MODEL_NAME == model_name:
        return _ST_MODEL
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:  # pragma: no cover - bergantung lingkungan
        raise RuntimeError(
            "EMBEDDING_BACKEND=sentence-transformers dipilih, tetapi paket "
            "`sentence-transformers` belum terpasang. Pasang dulu (butuh persetujuan "
            "Aturan Wajib #8) atau set EMBEDDING_BACKEND=hash untuk fallback."
        ) from exc
    logger.info("Memuat model embedding %s", model_name)
    _ST_MODEL = SentenceTransformer(model_name)
    _ST_MODEL_NAME = model_name
    return _ST_MODEL


def embedding_st(text: str, model_name: str, dim: int) -> List[float]:
    """Embedding semantik via sentence-transformers + cache disk."""
    cache = _cache_path(text, model_name, dim)
    if cache.exists():
        try:
            data = json.loads(cache.read_text(encoding="utf-8"))
            if isinstance(data, list) and len(data) == dim:
                return data
        except (json.JSONDecodeError, OSError):
            pass  # cache rusak -> hitung ulang

    model = load_st_model(model_name)
    vec = model.encode(text, normalize_embeddings=True).tolist()
    if len(vec) != dim:
        raise RuntimeError(
            f"Dimensi embedding model {model_name} = {len(vec)}, "
            f"sedangkan EMBEDDING_DIM={dim}. Samakan konfigurasi."
        )
    vec = [round(float(v), 6) for v in vec]
    try:
        cache.write_text(json.dumps(vec), encoding="utf-8")
    except OSError:
        pass  # cache tidak wajib
    return vec


def backend_aktif() -> str:
    """Nama backend yang akan dipakai `compute_text_embedding`."""
    return (getattr(settings, "EMBEDDING_BACKEND", "hash") or "hash").strip().lower()


def compute_text_embedding_semantik(text: str, dim: int = None) -> List[float]:
    """Embedding sesuai EMBEDDING_BACKEND, dengan fallback yang TERLIHAT di log."""
    target_dim = dim or settings.EMBEDDING_DIM
    if not text or not text.strip():
        return [0.0] * target_dim

    if backend_aktif() in {"sentence-transformers", "sentence_transformers", "st"}:
        model_name = getattr(settings, "EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
        try:
            return embedding_st(text, model_name, target_dim)
        except RuntimeError as err:
            if os.environ.get("EMBEDDING_ALLOW_HASH_FALLBACK", "false").lower() in {"1", "true", "yes"}:
                logger.warning("Fallback ke embedding hash: %s", err)
            else:
                raise
    return compute_text_embedding(text, dim=target_dim)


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
