# Rekomendasi Dataset Pendukung untuk Proyek KARMA
*Hasil Deep Research Dataset NLP Bahasa Indonesia & Konteks Pengaduan Mahasiswa*
*Disusun untuk Tim KARMA (Yoga, Haikal, Lukman) - Sesuai Aturan docs/07_DATA_AND_LABELING.md*

---

## 🎯 1. Konteks Kebutuhan Dataset KARMA
Proyek KARMA memiliki karakteristik spesifik yang membedakannya dari sentimen biasa:
1. **Domain Akademik & Layanan Kampus**: 8 Taksonomi (`AKD`, `DSN`, `FAS`, `KEU`, `ADM`, `KMH`, `KSJ`, `LNN`).
2. **Gaya Bahasa Mahasiswa**: Slang, bahasa gaul Jaksel/SMS, typo berat, campur kode Inggris-Indonesia, dan sindiran/sarkasme.
3. **Multi-label & Multi-task**: Klasifikasi multi-isu, deteksi emosi dominan (6 emosi), deteksi sarkasme, deteksi duplikat semantik, dan deteksi kasus sensitif (`KSJ`).

---

## 📚 2. Daftar Dataset Publik Paling Relevan & Siap Pakai

Berikut adalah 4 kelompok dataset nyata (real data) yang dapat digunakan sebagai **pendukung augmentasi training**, **pembelajaran transfer baseline IndoBERT**, dan **evaluasi modul NLP**:

| Nama Dataset | Sumber / Akses | Ukuran | Kegunaan Spesifik di KARMA | Kelebihan & Catatan |
|---|---|---|---|---|
| **Indonesian Lapor! Public Complaint Dataset** | [Mendeley Data / data.go.id](https://data.mendeley.com/datasets/vzn5jdgn4t/2) | ~1.500 - 5.000 aduan | **Klasifikasi Pengaduan & Prioritas Triase** | Dataset aduan masyarakat Indonesia nyata dari aplikasi SP4N-LAPOR!. Sangat cocok untuk menguji model klasifikasi teks komplain vs teks saran biasa. |
| **IndoNLU: EmoT (Emotion Classification)** | [HuggingFace: `indonlp/indonlu`](https://huggingface.co/datasets/indonlp/indonlu) | ~4.400 tweet Indonesia | **Deteksi Emosi Dominan Mahasiswa** | Berisi tweet bahasa gaul/slang Indonesia berlabel emosi (`anger`, `fear`, `happy`, `love`, `sadness`). Langsung cocok untuk memvalidasi fitur deteksi emosi KARMA (`kecewa`, `frustrasi`, `marah`, `cemas`). |
| **Indonesian Sarcasm & Satire Dataset** | [HuggingFace: `w11wo/twitter_indonesia_sarcastic`](https://huggingface.co/datasets/w11wo/twitter_indonesia_sarcastic) & [`reddit_indonesia_sarcastic`](https://huggingface.co/datasets/w11wo/reddit_indonesia_sarcastic) | ~14.000+ data | **Modul Deteksi Sarkasme (FR-15)** | Menilai kemampuan model membedakan keluhan bernada sarkastik ("Wah makasih ya dosennya baik banget ngasih tugas jam 12 malem"). Kritis untuk mencegah AI salah tafsir kalimat bernada positif palsu. |
| **IndoNLU: SmSA (Sentiment Analysis)** | [HuggingFace: `indonlp/indonlu`](https://huggingface.co/datasets/indonlp/indonlu) | ~12.700 kalimat | **Fine-tuning Baseline IndoBERT** | Standar emas untuk sentimen bahasa Indonesia dengan slang dan kata singkatan sehari-hari. |

---

## 🏫 3. Strategi Pengumpulan Data Mahasiswa Real (Domain-Spesifik Kampus)

Karena dataset khusus keluhan akademik mahasiswa bersifat internal kampus dan jarang dibuka bebas demi menjaga kerahasiaan kampus, tim KARMA direkomendasikan menjalankan strategi gabungan:

### A. Google Form Anonim Mahasiswa (Data Utama Resmi)
- **Target**: 300 - 500 keluhan mahasiswa nyata (sesuai `docs/07 §2`).
- **Keunggulan**: Memenuhi syarat **Aturan Wajib #1 & #2** bahwa data uji (`test_locked`) **WAJIB 100% real human data**, tidak boleh sintetis.
- **Formulir**: Disertai teks klausul privasi bahwa data disamarkan secara otomatis untuk riset NLP.

### B. Scraping Menfess / Forum Mahasiswa (Sebagai Data Tambahan)
- **Sumber**: Akun base Menfess kampus di X/Twitter (misal: Menfess kampus, tweet tentang "KRS", "Dosen pembimbing", "UKT", "AC kampus").
- **Catatan Etika**: Wajib langsung disamarkan menggunakan `mask_complaint()` sebelum disimpan ke repositori.

### C. Dataset Sintetis KARMA v1 (Sudah Tersedia di Repositori!)
- **File**: `data/synthetic/complaints_synthetic_v1.csv` (4.000 baris keluhan terlabel lengkap 8 taksonomi).
- **Peran**: Augmentasi data latih (*training augmentation*) dan *stress-test* pipeline tanpa mengotori data uji resmi.

---

## 📋 4. Aturan Kepatuhan Proyek (`docs/07` & `AGENTS.md`)
1. Data dari Mendeley LAPOR! / Twitter / Reddit **hanya boleh masuk data train / augmentasi**.
2. Data uji resmi (`data/splits/test_locked/`) **hanya boleh diisi oleh respons mahasiswa asli** (Google Form).
3. Seluruh teks keluhan publik yang diunduh **wajib melewati `masking.py`** sebelum diproses lebih lanjut.
