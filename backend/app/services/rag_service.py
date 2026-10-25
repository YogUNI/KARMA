"""
Module Engine RAG (Retrieval-Augmented Generation) & Knowledge Base Biro UMB.
Bertanggung jawab atas:
1. Memuat dan mem-parsing dokumen SOP resmi 10 unit biro UMB + Satgas PPKS di backend/app/knowledge_base/
2. Semantic Chunking berbasis struktur bab & paragraf (150-250 kata)
3. Komputasi vektor embedding semantik dan pencarian kemiripan Cosine Similarity (< 20ms)
4. Multi-Tenant Biro Filter (mengisolasi pencarian hanya pada wewenang biro yang relevan)
5. Format konteks rujukan regulasi resmi untuk diinjeksikan ke prompt draf balasan biro
"""

import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.services.embeddings import compute_text_embedding, cosine_similarity

logger = logging.getLogger(__name__)

# Direktori bank pengetahuan SOP kampus UMB
KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"

# Pemetaan Kode Biro ke berkas SOP resmi
BIRO_SOP_FILE_MAP = {
    "BSP": "sop_bsp_sarana.md",
    "BAP": "sop_bap_pembelajaran.md",
    "ULT": "sop_ult_layanan.md",
    "BTI": "sop_bti_teknologi.md",
    "BAK": "sop_bak_keuangan.md",
    "BPM": "sop_bpm_mutu_dosen.md",
    "DITMAWA": "sop_ditmawa_kemahasiswaan.md",
    "BIMA": "sop_ditmawa_kemahasiswaan.md",  # Alias backward compatibility
    "PPKS": "sop_ppks_satgas.md",
    "HUMAS": "sop_humas_customer_care.md",
    "PERPUS": "sop_perpustakaan_riset.md",
    "BKP": "sop_bkp_karir.md",
}

# Cache in-memory untuk dokumen chunk & vektor embedding (singleton)
_CHUNKS_CACHE: Optional[List[Dict[str, Any]]] = None


def chunk_markdown_document(filepath: Path, biro_code: str) -> List[Dict[str, Any]]:
    """
    Memecah satu dokumen Markdown SOP menjadi potongan semantik (chunks)
    berdasarkan struktur heading (##) dan paragraf.
    Setiap chunk mempertahankan informasi biro, judul bab/pasal, dan nomor referensi.
    """
    if not filepath.exists():
        logger.warning(f"Berkas SOP tidak ditemukan: {filepath}")
        return []

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception as exc:
        logger.error(f"Gagal membaca berkas SOP {filepath}: {exc}")
        return []

    # Ambil judul utama dokumen (# ...)
    title_match = re.search(r"^#\s+(.+)$", content, flags=re.MULTILINE)
    doc_title = title_match.group(1).strip() if title_match else filepath.stem

    # Pecah berdasarkan section heading (## ...)
    sections = re.split(r"\n(?=##\s+)", content)
    chunks = []
    chunk_index = 0

    for section in sections:
        section = section.strip()
        if not section:
            continue

        # Ekstraksi judul sub-bab
        sec_header_match = re.match(r"^##\s+(.+)$", section, flags=re.MULTILINE)
        section_title = sec_header_match.group(1).strip() if sec_header_match else doc_title

        # Bersihkan header dari teks body
        body = re.sub(r"^##\s+.+$", "", section, flags=re.MULTILINE).strip()
        if not body:
            continue

        # Jika body section terlalu panjang (> 250 kata), pecah per sub-paragraf (### atau baris kosong ganda)
        paragraphs = re.split(r"\n\s*\n", body)
        current_chunk_words = []
        current_subheading = section_title

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # Cek jika ada sub-heading (### ...)
            if para.startswith("###"):
                if current_chunk_words:
                    chunk_text = " ".join(current_chunk_words).strip()
                    chunks.append({
                        "chunk_id": f"{biro_code}_{chunk_index:03d}",
                        "biro": biro_code,
                        "doc_title": doc_title,
                        "section_title": current_subheading,
                        "content": chunk_text,
                        "source_file": filepath.name,
                        "embedding": compute_text_embedding(f"{current_subheading}\n{chunk_text}"),
                    })
                    chunk_index += 1
                    current_chunk_words = []

                lines = para.split("\n", 1)
                sub_header = lines[0].strip()
                sub_match = re.match(r"^###\s+(.+)$", sub_header)
                if sub_match:
                    current_subheading = f"{section_title} - {sub_match.group(1).strip()}"
                if len(lines) > 1 and lines[1].strip():
                    para = lines[1].strip()
                else:
                    continue

            para_words = para.split()

            # Jika penambahan paragraf ini melebihi 220 kata, simpan chunk sebelumnya
            if len(current_chunk_words) + len(para_words) > 220 and current_chunk_words:
                chunk_text = " ".join(current_chunk_words).strip()
                chunks.append({
                    "chunk_id": f"{biro_code}_{chunk_index:03d}",
                    "biro": biro_code,
                    "doc_title": doc_title,
                    "section_title": current_subheading,
                    "content": chunk_text,
                    "source_file": filepath.name,
                    "embedding": compute_text_embedding(f"{current_subheading}\n{chunk_text}"),
                })
                chunk_index += 1
                # Pertahankan overlap 30 kata terakhir untuk kontinuitas semantik
                current_chunk_words = current_chunk_words[-30:] + para_words
            else:
                current_chunk_words.extend(para_words)

        if current_chunk_words:
            chunk_text = " ".join(current_chunk_words).strip()
            chunks.append({
                "chunk_id": f"{biro_code}_{chunk_index:03d}",
                "biro": biro_code,
                "doc_title": doc_title,
                "section_title": current_subheading,
                "content": chunk_text,
                "source_file": filepath.name,
                "embedding": compute_text_embedding(f"{current_subheading}\n{chunk_text}"),
            })
            chunk_index += 1

    return chunks


def load_all_sop_chunks(force_reload: bool = False) -> List[Dict[str, Any]]:
    """
    Memuat seluruh berkas SOP 10 Unit UMB ke dalam cache memori.
    Bersifat idempoten dan singleton.
    """
    global _CHUNKS_CACHE
    if _CHUNKS_CACHE is not None and not force_reload:
        return _CHUNKS_CACHE

    all_chunks = []
    # Gunakan set file unik agar alias BIMA -> DITMAWA tidak memicu pembacaan ganda
    loaded_files = set()

    for biro_code, filename in BIRO_SOP_FILE_MAP.items():
        if filename in loaded_files:
            continue
        filepath = KNOWLEDGE_BASE_DIR / filename
        if filepath.exists():
            doc_chunks = chunk_markdown_document(filepath, biro_code)
            all_chunks.extend(doc_chunks)
            loaded_files.add(filename)

    _CHUNKS_CACHE = all_chunks
    logger.info(f"RAG Knowledge Base dimuat: {len(all_chunks)} chunks semantik dari {len(loaded_files)} dokumen SOP.")
    return _CHUNKS_CACHE


def compute_lexical_similarity(query_text: str, doc_text: str, title_text: str = "") -> float:
    """
    Menghitung skor leksikal (keyword overlap & term density) antara keluhan dan potongan SOP.
    Memberikan bobot ekstra jika kata kunci muncul pada judul bab/seksi SOP.
    """
    if not query_text or not doc_text:
        return 0.0

    stopwords = {
        "yang", "di", "ke", "dari", "dan", "ini", "itu", "untuk", "pada", "adalah",
        "dengan", "oleh", "saya", "kami", "anda", "saudara", "bisa", "ada", "karena",
        "sudah", "belum", "akan", "lagi", "tolong", "mohon", "halo", "min", "pak", "bu",
        "siang", "pagi", "sore", "malam", "banget", "sangat", "nya", "dalam", "saat",
        "kenapa", "gimana", "kok", "terus", "jadi", "udah", "aja", "buat", "biar"
    }

    q_tokens = [w for w in re.findall(r"\b[a-zA-Z0-9_-]{2,}\b", query_text.lower()) if w not in stopwords]
    if not q_tokens:
        return 0.0

    doc_lower = doc_text.lower()
    title_lower = title_text.lower() if title_text else ""

    body_hits = 0
    title_hits = 0

    unique_tokens = set(q_tokens)
    for token in unique_tokens:
        if token in doc_lower:
            body_hits += 1
        if title_lower and token in title_lower:
            title_hits += 1

    denom = max(1, len(unique_tokens))
    score = (body_hits * 1.0 + title_hits * 1.5) / (denom * 1.5)
    return min(1.0, round(float(score), 4))


def retrieve_relevant_sop(
    complaint_text: str,
    target_biro: Optional[str] = None,
    top_k: int = 2,
    min_similarity: float = 0.05,
) -> List[Dict[str, Any]]:
    """
    Mencari potongan regulasi SOP kampus yang paling relevan dengan teks keluhan mahasiswa
    menggunakan Hybrid Search (Dense Semantic Embedding + Sparse Lexical Keyword Matching).
    Parameter:
    - complaint_text: Teks keluhan mahasiswa (tersamar PII)
    - target_biro: Kode biro penanggung jawab (misal: 'BSP', 'BAP', 'ULT', 'DITMAWA')
                   Jika diisi, pencarian difilter hanya pada SOP biro tersebut.
    - top_k: Jumlah potongan SOP teratas yang dikembalikan (default: 2)
    - min_similarity: Ambang batas minimal kemiripan gabungan (Hybrid Score)
    """
    if not complaint_text or not complaint_text.strip():
        return []

    all_chunks = load_all_sop_chunks()
    if not all_chunks:
        return []

    # Normalisasi kode biro (misal: BIMA -> DITMAWA)
    biro_clean = target_biro.strip().upper() if target_biro else None
    if biro_clean == "BIMA":
        biro_clean = "DITMAWA"

    # Filter chunks berdasarkan biro
    candidate_chunks = []
    if biro_clean and biro_clean not in ("ALL", "BKP", "LNN"):
        candidate_chunks = [c for c in all_chunks if c["biro"] == biro_clean]
    
    # Jika biro tidak ditemukan di SOP atau biro_clean in ('ALL', 'BKP', 'LNN'), cari ke seluruh chunks
    if not candidate_chunks:
        candidate_chunks = all_chunks

    # Hitung embedding keluhan
    query_vec = compute_text_embedding(complaint_text)

    # Hitung Hybrid Similarity untuk setiap kandidat chunk
    scored_chunks = []
    for chunk in candidate_chunks:
        sim_sem = cosine_similarity(query_vec, chunk["embedding"])
        sim_lex = compute_lexical_similarity(
            query_text=complaint_text,
            doc_text=chunk.get("content", ""),
            title_text=chunk.get("section_title", ""),
        )
        # Hybrid Score: 60% Dense Semantic + 40% Sparse Lexical
        hybrid_sim = round(0.60 * sim_sem + 0.40 * sim_lex, 4)

        # Jika pencarian lintas biro (target_biro None), beri penyesuaian bobot pada section Disambiguation
        # agar potongan yang menerangkan ketidakwenangan biro tidak mengalahkan biro penanggung jawab utama
        if not biro_clean and "disambiguation" in chunk.get("section_title", "").lower():
            hybrid_sim = round(hybrid_sim * 0.85, 4)

        if hybrid_sim >= min_similarity or sim_sem >= min_similarity:
            chunk_copy = dict(chunk)
            chunk_copy["similarity"] = hybrid_sim
            chunk_copy["semantic_similarity"] = sim_sem
            chunk_copy["lexical_similarity"] = sim_lex
            scored_chunks.append(chunk_copy)

    # Urutkan berdasarkan hybrid similarity tertinggi
    scored_chunks.sort(key=lambda x: x["similarity"], reverse=True)

    # Ambil top_k
    top_results = scored_chunks[:top_k]

    # Bersihkan embedding vektor dari output agar ringan
    for res in top_results:
        res.pop("embedding", None)

    return top_results


def format_sop_context_for_prompt(chunks: List[Dict[str, Any]]) -> str:
    """
    Menyusun potongan SOP yang ditemukan ke dalam format teks rujukan baku
    yang siap disuntikkan ke dalam prompt LLM generator draf balasan biro.
    """
    if not chunks:
        return "Tidak ditemukan pasal SOP spesifik. Gunakan panduan etika layanan umum Universitas Mercu Buana."

    formatted_lines = ["[DOKUMEN REGULASI & SOP RESMI KAMPUS UNIVERSITAS MERCU BUANA]"]
    for i, c in enumerate(chunks, 1):
        formatted_lines.append(f"\n--- Rujukan #{i}: {c.get('doc_title', 'SOP Kampus')} ---")
        formatted_lines.append(f"Bagian/Pasal: {c.get('section_title', 'Ketentuan')}")
        formatted_lines.append(f"Tingkat Relevansi: {c.get('similarity', 0.0) * 100:.1f}%")
        formatted_lines.append(f"Isi Ketentuan:\n{c.get('content', '').strip()}")

    formatted_lines.append("\nATURAN MUTLAK GENERATOR BALASAN BIRO:")
    formatted_lines.append("1. Draf tanggapan WAJIB secara eksplisit merujuk nama ruangan, loket, kontak, atau alur pada kutipan SOP di atas.")
    formatted_lines.append("2. DILARANG membuat janji estimasi waktu di luar batas SLA resmi dokumen di atas.")
    formatted_lines.append("3. Gunakan bahasa santun, empatik, jelas, dan solusi konkret yang meringankan kendala mahasiswa.")

    return "\n".join(formatted_lines)
