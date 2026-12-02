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
from typing import Dict, List, Any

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


def preprocess_text(text: str) -> str:
    """Membersihkan dan menormalisasi teks keluhan mahasiswa."""
    text = text.lower()
    text = re.sub(r"\[(nim|nama|nomor_hp|email|dosen_\d+)\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"[^\w\s]", " ", text)
    tokens = text.split()
    normalized_tokens = [SLANG_MAP.get(tok, tok) for tok in tokens]
    filtered_tokens = [tok for tok in normalized_tokens if tok not in INDONESIAN_STOPWORDS and len(tok) > 2]
    return " ".join(filtered_tokens)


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
    TOPIC_TITLES = {
        0: "Fasilitas Fisik, Aset Kampus & Kenyamanan Belajar (BSP)",
        1: "Administrasi Akademik, Pengisian KRS & Jadwal Kuliah (BAP)",
        2: "Infrastruktur IT, Server Portal SIA & Jaringan WiFi (BTI)",
        3: "Keuangan Mahasiswa, Sinkronisasi UKT & Virtual Account (BAK)",
        4: "Audit Mutu Pembelajaran, Kinerja & Etika Pengajaran Dosen (BPM)",
        5: "Kegiatan Ormawa, Dana Organisasi & Prestasi Kemahasiswaan (BIMA)",
        6: "Kekerasan Seksual, Perundungan & Perlindungan Mahasiswa (PPKS)",
    }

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
            "title": TOPIC_TITLES.get(topic_idx, f"Klaster Topik {topic_idx + 1}"),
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
                "name": f"[{t['dominant_biro']}] {t['title'].split('(')[0].strip()}",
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
