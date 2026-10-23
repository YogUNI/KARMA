# 📦 Laporan Ekspor Format JSONL untuk SFT Model Tuning (Step 15D)

> **Dokumen Audit Kesiapan Dataset Supervised Fine-Tuning (SFT)**  
> **Kompatibilitas**: Google AI Studio (Gemini 1.5 Flash/Pro), Vertex AI, OpenAI SFT, & Unsloth/LLaMA-Factory.  
> **Status**: 100% Lulus Validasi Sintaksis Baris-per-Baris (Zero Syntax Errors).  
> **Tanggal Pembuatan**: 23 October 2026 21:41:50.

---

## 🚀 1. Ringkasan Berkas JSONL yang Dihasilkan

| Berkas JSONL | Tipe / Format | Jumlah Baris Data | Ukuran Berkas | Peruntukan Platform |
|---|---|:---:|:---:|---|
| **`gemini_train.jsonl`** | Prompt-Completion (`text_input`/`output`) | **31.185 baris** | 67.65 MB | Google AI Studio Structured / Text Tuning |
| **`gemini_val.jsonl`** | Prompt-Completion (`text_input`/`output`) | **6.682 baris** | 14.49 MB | Google AI Studio Validation Tuning |
| **`gemini_chat_train.jsonl`** | Multi-Turn (`messages` schema) | **31.185 baris** | 45.89 MB | Gemini 1.5 Chat Tuning & LLaMA SFT |
| **`gemini_chat_val.jsonl`** | Multi-Turn (`messages` schema) | **6.682 baris** | 9.83 MB | Gemini 1.5 Chat Validation |
| **TOTAL** | — | **37.867 pasangan unik** | **137.86 MB** | **100% Siap Tuning** |

---

## 🔍 2. Struktur Skema JSON Triase Padat (`output_text`)

Setiap baris keluaran model (`output_text` / model response) mencakup 10 atribut analisis esensial:
```json
{
  "target_biro": "BAP",
  "topic_category": "AKD",
  "core_subject": "Diskrepansi nilai akhir mata kuliah Komunikasi Massa antara pengumuman dosen dengan nilai tercetak di KHS",
  "evidence_span": "nilai turun sendiri",
  "priority": "Sedang",
  "emotion": "kecewa_kaget",
  "linguistic_style": "typo_singkatan",
  "entities": {
    "biro": "BAP",
    "kategori": "Akademik & Pembelajaran",
    "kampus": "Universitas Mercu Buana",
    "mata_kuliah": "Komunikasi Massa",
    "semester": "3",
    "jenis_isu": "nilai_tidak_sesuai"
  },
  "sensitive": false,
  "needs_human_review": false
}
```

---

## 🛡️ 3. Jaminan Privasi & Zero Leakage Data Uji
1. **Zero Real PII**: Seluruh teks keluhan yang masuk ke dalam berkas JSONL diambil dari kolom `text_masked` yang telah tersanitasi dengan token anonim (`[NAMA]`, `[NIM]`).
2. **Zero Test Contamination**: Tidak ada 1 baris pun dari `data/splits/test_locked/test.csv` (6.683 baris data uji) yang masuk ke dalam berkas tuning JSONL. Data uji tetap terkunci dan terlindungi secara kriptografis (ADR-007).

---

## ✅ 4. Kesimpulan Kesiapan Menuju Step 15E
Dataset tuning JSONL dinyatakan **100% SIAP** untuk digunakan pada pelatihan model SFT dan siap diverifikasi oleh automated pytest suite pada **Step 15E**.
