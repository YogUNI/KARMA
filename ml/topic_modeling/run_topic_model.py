"""
Topic Modeling & Academic Mindmap Engine (Step 17)
Mata Kuliah: Natural Language Processing (NLP)
Universitas Mercu Buana (UMB)

Metode:
1. Pra-pemrosesan Teks Bahasa Indonesia (Normalisasi kata gaul/slang, pembersihan tanda baca, stopword removal).
2. Representasi Fitur N-Gram & TF-IDF (Term Frequency - Inverse Document Frequency).
3. Pemodelan Topik LSA / Truncated SVD (Latent Semantic Analysis) & K-Means Clustered Topics.
4. Ekstraksi Topik Utama, Kata Kunci Dominan, dan Representasi Mindmap Hierarkis.
5. Penyimpanan Artefak Ilmiah JSON dan Ringkasan Visual Markdown.
"""

import os
import re
import glob
import json
import logging
from typing import Dict, Any

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import KMeans

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("topic_modeling")

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data/biro"))
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../experiments/results"))

# Daftar stopword bahasa Indonesia kontekstual kampus UMB
INDONESIAN_STOPWORDS = {
    "yang", "di", "dan", "ini", "itu", "ke", "dari", "untuk", "pada", "adalah", "dengan", "saya", "kami",
    "aku", "gue", "gw", "lu", "loe", "nya", "udah", "sudah", "blm", "belum", "ga", "gak", "nggak", "tidak",
    "tak", "bisa", "bisaa", "kalo", "kalau", "karna", "karena", "krn", "jadi", "juga", "banget", "bgt",
    "parah", "bener", "beneran", "tolong", "mohon", "min", "admin", "halo", "selamat", "pagi", "siang",
    "sore", "malam", "terima", "kasih", "terimakasih", "tks", "thx", "kak", "bro", "pak", "bu", "bapak",
    "ibu", "pas", "saat", "waktu", "ada", "lagi", "terus", "tapi", "tp", "namun", "kok", "sih", "dong",
    "deh", "nih", "tuh", "ya", "yaa", "yah", "kan", "lah", "aja", "saja", "buat", "biar", "agar",
    "sampai", "sampe", "tiap", "setiap", "hari", "minggu", "bulan", "semester", "selalu", "sering", "kali",
    "banyak", "kurang", "sedikit", "mau", "akan", "pengen", "bisa", "kenapa", "gimana", "bagaimana",
    "seperti", "kayak", "kek", "gini", "gitu", "padahal", "pdhl", "mana", "mana2", "bahkan", "hal",
    "soal", "terkait", "mengenai", "tentang", "mo", "udh", "dlm", "dalam", "atas", "bawah", "luar"
}

# E-18: stopword ARTEFAK TEMPLATE. Kata-kata ini muncul karena korpus dibangkitkan
# dari template (nama biro, penanda placeholder), bukan karena isi keluhan. Tanpa
# dibuang, topic modeling hanya akan menemukan kembali nama biro.
STOPWORD_TEMPLATE = {
    # Identitas kampus & biro (muncul karena template, bukan karena isi keluhan)
    "umb", "universitas", "mercubuana", "mercubuan", "kampus", "satgas", "ppks",
    "satgas_ppks", "nim", "nama", "email", "nomor_hp", "dosen", "karma",
    "biro", "unit", "layanan", "mahasiswa", "sistem", "portal",
    # Sapaan & permintaan sopan (sama di semua template)
    "tlg", "tolong", "mohon", "bantu", "terima", "kasih", "hormat", "salam",
    # Frasa penutup template: kata kunci ini muncul di SEMUA biro karena
    # generator menutup setiap keluhan dengan kalimat sopan, bukan karena isi.
    "gara", "bikin", "lapor", "kendala", "segera", "kelancaran", "perhatian",
    "kesediaan", "waktu", "during", "please", "all", "makes", "yang", "atas",
    # Sapaan & pembuka surat resmi Indonesia (template menirukan gaya formal)
    "yth", "yang_terhormat", "sehubungan", "memohon", "tindak", "responnya",
    "kiranya", "diharapkan", "mengharap", "terhormat",
    # Placeholder hasil anonimisasi
    "ult", "perpus", "perpustakaan", "humas", "informasi", "biro_keuangan_bak",
}

# Kamus normalisasi slang kampus ringkas
SLANG_MAP = {
    "ac": "pendingin_ruangan",
    "wifi": "internet_wifi",
    "hotspot": "internet_wifi",
    "krs": "kartu_rencana_studi",
    "khs": "kartu_hasil_studi",
    "sia": "portal_sia",
    "siakad": "portal_sia",
    "sso": "single_sign_on",
    "postiga": "portal_skripsi_postiga",
    "ukt": "biaya_ukt",
    "spp": "biaya_kuliah",
    "va": "virtual_account",
    "atm": "pembayaran_bank",
    "hima": "himpunan_mahasiswa",
    "bem": "badan_eksekutif_mahasiswa",
    "ukm": "unit_kegiatan_mahasiswa",
    "skp": "satuan_kredit_prestasi",
    "satgas": "satgas_ppks",
    "bap": "biro_akademik_bap",
    "bsp": "biro_sarpras_bsp",
    "bti": "biro_it_bti",
    "bak": "biro_keuangan_bak",
    "bima": "biro_kemahasiswaan_bima",
    "bpm": "penjaminan_mutu_bpm",
    "ppks": "satgas_ppks",
    "ruang": "ruangan",
    "lab": "laboratorium",
}


# Pola token nama unit/biro yang dihasilkan SLANG_MAP (bukan isi keluhan).
_NAMA_BIRO_RE = re.compile(
    r"(?:^|_)(?:bap|bsp|ult|bti|bak|bpm|ditmawa|bima|ppks|humas|perpus|bkp|biro|unit|satgas)(?:_|$)",
    re.IGNORECASE,
)


def preprocess_text(text: str) -> str:
    """Membersihkan dan menormalisasi teks keluhan mahasiswa."""
    text = text.lower()
    text = re.sub(r"\[(nim|nama|nomor_hp|email|dosen_\d+)\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"[^\w\s]", " ", text)
    tokens = text.split()
    normalized_tokens = [SLANG_MAP.get(tok, tok) for tok in tokens]
    filtered_tokens = [
        tok
        for tok in normalized_tokens
        if tok not in INDONESIAN_STOPWORDS
        and tok not in STOPWORD_TEMPLATE
        and not tok.startswith("dosen_")  # placeholder anonimisasi
        # E-18: token hasil SLANG_MAP untuk nama unit (biro_keuangan_bak,
        # penjaminan_mutu_bpm, biro_it_bti) adalah label biro, bukan isi keluhan.
        and not _NAMA_BIRO_RE.search(tok)
        and len(tok) > 2
    ]
    return " ".join(filtered_tokens)


def load_corpus_tokens(sample: int | None = None) -> list[list[str]]:
    """Muat korpus biro -> daftar token yang sudah diproses (siap untuk coherence).

    `sample` membatasi jumlah dokumen agar sapuan cepat saat pengembangan,
    tetapi hasil resmi harus memakai seluruh korpus (sample=None).
    """
    import glob as _glob

    import pandas as _pd

    files = sorted(_glob.glob(os.path.join(DATA_DIR, "dataset_*_*.csv")))
    if not files:
        raise FileNotFoundError(f"Dataset biro tidak ditemukan di {DATA_DIR}")

    docs: list[list[str]] = []
    for f in files:
        df = _pd.read_csv(f, usecols=["text_masked"])
        for text in df["text_masked"]:
            docs.append(_tokenize_doc(str(text)))
            if sample and len(docs) >= sample:
                return docs
    return docs


def _tokenize_doc(text: str) -> list[str]:
    """Token dokumen yang SUDAH diproses (untuk coherence)."""
    return [t for t in preprocess_text(text).split() if t]


def coherence_c_v(top_words_per_topic: list[list[str]], docs_tokens: list[list[str]], window: int = 10) -> float:
    """Coherence c_v sederhana (tanpa gensim): NPMI rata-rata per pasangan kata.

    Untuk setiap topik, ambil semua pasangan kata teratas; hitung NPMI
    (normalized pointwise mutual information) berdasarkan co-occurrence dalam
    jendela `window` kata. Rata-ratakan. Rentang [-1, 1], makin tinggi makin
    koheren — ini ukuran yang bisa dibandingkan antar nilai k, bukan klaim absolut.
    """
    from collections import Counter
    from math import log

    if not top_words_per_topic or not docs_tokens:
        return 0.0

    # Co-occurrence dalam jendela
    pair_counts: Counter = Counter()
    word_counts: Counter = Counter()
    for tokens in docs_tokens:
        for i, tok in enumerate(tokens):
            word_counts[tok] += 1
            for j in range(i + 1, min(i + window, len(tokens))):
                pair = tuple(sorted((tok, tokens[j])))
                if pair[0] != pair[1]:
                    pair_counts[pair] += 1

    n_docs = len(docs_tokens)
    skor_topik = []
    for words in top_words_per_topic:
        pairs = []
        for i in range(len(words)):
            for j in range(i + 1, len(words)):
                a, b = words[i], words[j]
                pair = tuple(sorted((a, b)))
                co = pair_counts.get(pair, 0) + 1  # +1 smoothing
                pa = word_counts.get(a, 0) + 1
                pb = word_counts.get(b, 0) + 1
                pmi = log((co / n_docs) / ((pa / n_docs) * (pb / n_docs)))
                npmi = pmi / (-log(co / n_docs)) if co / n_docs < 1 else 0.0
                pairs.append(max(-1.0, min(1.0, npmi)))
        if pairs:
            skor_topik.append(sum(pairs) / len(pairs))
    return round(sum(skor_topik) / len(skor_topik), 4) if skor_topik else 0.0


def pilih_jumlah_topik(docs_tokens: list[list[str]], kandidat: list[int]) -> dict:
    """Pilih k = jumlah topik dengan coherence c_v tertinggi (terukur, bukan tebakan)."""
    from sklearn.cluster import KMeans
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer

    hasil = []
    for k in kandidat:
        vec = TfidfVectorizer(ngram_range=(1, 2), max_df=0.85, min_df=5, max_features=2500)
        X = vec.fit_transform([" ".join(t) for t in docs_tokens])
        if X.shape[1] <= k:
            continue
        svd = TruncatedSVD(n_components=k, random_state=42)
        Z = svd.fit_transform(X)
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(Z)
        names = vec.get_feature_names_out()
        top_words = []
        for c in range(k):
            # centroid tiap klaster di ruang LSA (bukan memakai components_)
            mask = km.labels_ == c
            if mask.any():
                centroid = Z[mask].mean(axis=0)
            else:
                centroid = svd.components_[0]
            # proyeksikan centroid kembali ke ruang fitur TF-IDF
            in_feature_space = svd.inverse_transform(centroid.reshape(1, -1))[0]
            idx = in_feature_space.argsort()[::-1][:10]
            top_words.append([names[i] for i in idx])
        cv = coherence_c_v(top_words, docs_tokens)
        hasil.append({"k": k, "coherence_c_v": cv, "explained_variance": round(float(svd.explained_variance_ratio_.sum()), 4)})
    terbaik = max(hasil, key=lambda r: r["coherence_c_v"]) if hasil else {"k": 7, "coherence_c_v": 0.0}
    return {"sapuan": hasil, "terbaik": terbaik}


def run_topic_modeling(n_topics: int = 7) -> Dict[str, Any]:
    """
    Menjalankan pemodelan topik statistik LSA (TF-IDF + TruncatedSVD)
    dan ekstraksi klaster tema keluhan 7 biro UMB.
    """
    csv_files = glob.glob(os.path.join(DATA_DIR, "dataset_*_*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"Dataset biro tidak ditemukan di {DATA_DIR}")

    logger.info(f"Memuat {len(csv_files)} berkas dataset biro...")
    corpus_records = []
    for f in sorted(csv_files):
        df = pd.read_csv(f)
        for _, row in df.iterrows():
            corpus_records.append({
                "id": row["id"],
                "text_raw": str(row["text_raw"]),
                "text_masked": str(row["text_masked"]),
                "target_biro": str(row["target_biro"]),
                "core_subject": str(row["core_subject"]),
                "priority": str(row.get("priority", "Sedang")),
            })

    total_docs = len(corpus_records)
    logger.info(f"Total dokumen corpus yang dimuat: {total_docs:,} baris.")

    # 1. Preprocessing
    processed_texts = [preprocess_text(doc["text_masked"]) for doc in corpus_records]

    # 2. Vectorization (TF-IDF N-Gram: 1-gram & 2-gram)
    logger.info("Membangun representasi TF-IDF N-Gram...")
    tfidf_vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_df=0.85,
        min_df=5,
        max_features=2500,
    )
    tfidf_matrix = tfidf_vectorizer.fit_transform(processed_texts)
    feature_names = np.array(tfidf_vectorizer.get_feature_names_out())

    # 3. Topic Extraction via TruncatedSVD (LSA / Latent Semantic Analysis)
    logger.info(f"Mengekstrak {n_topics} topik laten via LSA...")
    lsa_model = TruncatedSVD(n_components=n_topics, random_state=42)
    lsa_matrix = lsa_model.fit_transform(tfidf_matrix)

    # 4. K-Means Clustering pada embedding LSA untuk klaster tegas
    kmeans = KMeans(n_clusters=n_topics, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(lsa_matrix)

    # Nama-nama Klaster Tema Temuan Saintifik
        # E-18 (audit): judul topik TIDAK LAGI di-hardcode per indeks. Pemetaan lama
    # "topik 0 = BSP" salah begitu jumlah/urutan klaster berubah — audit menemukan
    # topik berjudul "Infrastruktur IT" padahal isinya kata kunci PPKS/mutu.
    # Judul kini DITURUNKAN dari kata kunci + biro dominan klaster itu sendiri.
    def _judul_dari_klaster(kata_kunci: list[str], biro: str) -> str:
        inti = ", ".join(k for k in kata_kunci[:3] if k) or "tanpa kata kunci dominan"
        return f"[{biro}] {inti}"

    topics_extracted = []
    for topic_idx in range(n_topics):
        # Kata kunci dominan per komponen SVD
        top_indices = np.argsort(lsa_model.components_[topic_idx])[::-1][:10]
        dominant_keywords = [str(feature_names[i]) for i in top_indices]

        # Dokumen dalam klaster ini
        cluster_docs_indices = np.where(cluster_labels == topic_idx)[0]
        cluster_size = len(cluster_docs_indices)

        # Temukan core subjects paling representatif
        representative_subjects = []
        if cluster_size > 0:
            sample_indices = cluster_docs_indices[:5]
            representative_subjects = [corpus_records[i]["core_subject"] for i in sample_indices]

        # Biro paling dominan di klaster ini
        cluster_biros = [corpus_records[i]["target_biro"] for i in cluster_docs_indices]
        dominant_biro = max(set(cluster_biros), key=cluster_biros.count) if cluster_biros else "UNKNOWN"

        topics_extracted.append({
            "topic_id": topic_idx + 1,
            "title": _judul_dari_klaster(dominant_keywords, dominant_biro),
            "dominant_biro": dominant_biro,
            "sample_count": cluster_size,
            "sample_percentage": round((cluster_size / total_docs) * 100, 2),
            "top_keywords": dominant_keywords,
            "representative_core_subjects": representative_subjects,
        })

    # Susun Struktur Mindmap Akademis
    mindmap_nodes = {
        "id": "root",
        "name": "Peta Klaster Isu Kampus UMB (KARMA NLP Mindmap)",
        "children": [
            {
                "id": f"topic_{t['topic_id']}",
                # E-18: judul sudah memuat prefix biro -> jangan dobel
                "name": t['title'] if t['title'].startswith('[') else f"[{t['dominant_biro']}] {t['title']}",
                "metrics": {
                    "volume": t["sample_count"],
                    "share": f"{t['sample_percentage']}%",
                },
                "keywords": t["top_keywords"][:6],
                "sub_issues": t["representative_core_subjects"][:3],
            }
            for t in topics_extracted
        ],
    }

    summary_result = {
        "model": "Latent Semantic Analysis (LSA / TruncatedSVD) + K-Means",
        "dataset_size": total_docs,
        "vocabulary_size": len(feature_names),
        "number_of_topics": n_topics,
        "explained_variance_ratio_sum": float(np.sum(lsa_model.explained_variance_ratio_)),
        "topics": topics_extracted,
        "mindmap": mindmap_nodes,
    }

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    summary_path = os.path.join(OUTPUT_DIR, "topic_modeling_summary.json")

    # PENTING (E-05): blok `_validity` menandai bahwa clustering ini belum layak
    # dipakai sebagai klaim ilmiah. Berkas ini ditulis ulang setiap kali tes
    # dijalankan, jadi blok tersebut WAJIB dipertahankan agar peringatannya
    # tidak hilang diam-diam.
    previous_validity = None
    if os.path.exists(summary_path):
        try:
            with open(summary_path, "r", encoding="utf-8") as f:
                previous_validity = json.load(f).get("_validity")
        except (json.JSONDecodeError, OSError):
            previous_validity = None

    if previous_validity:
        summary_result = {"_validity": previous_validity, **summary_result}

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary_result, f, indent=2, ensure_ascii=False)

    logger.info(f"Hasil Topic Modeling sukses disimpan di: {summary_path}")
    return summary_result


if __name__ == "__main__":
    res = run_topic_modeling()
    print("\n" + "=" * 65)
    print("HASIL TOPIC MODELING & ISSUE CLUSTERING UMB (STEP 17)")
    print("=" * 65)
    print(f"Total Dokumen Corpus : {res['dataset_size']:,} keluhan")
    print(f"Jumlah Fitur TF-IDF  : {res['vocabulary_size']:,} terms")
    print(f"Explained Variance   : {res['explained_variance_ratio_sum'] * 100:.2f}%")
    print("-" * 65)
    for t in res["topics"]:
        print(f"\n[Topik {t['topic_id']}] {t['title']}")
        print(f"  • Biro Dominan : {t['dominant_biro']} ({t['sample_count']:,} sampel / {t['sample_percentage']}%)")
        print(f"  • Kata Kunci   : {', '.join(t['top_keywords'][:6])}")
        print(f"  • Contoh Inti  : \"{t['representative_core_subjects'][0]}\"")
    print("=" * 65)
