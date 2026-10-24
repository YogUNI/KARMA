# PANDUAN LENGKAP PENYUSUNAN LAPORAN TUGAS AKHIR / SKRIPSI NLP KARMA (BAB 1 - 5)

> **Dokumen Panduan Penulisan Naskah Akademis (Turnkey Thesis & Paper Writing Blueprint)**  
> **Judul Riset:** *Sistem Cerdas Disposisi Multi-Kelas Keluhan Mahasiswa Berbasis IndoBERT Fine-Tuned dan Retrieval-Augmented Generation (RAG) pada Universitas Mercu Buana*  
> **Tim Penyusun:** Yoga (Fullstack Lead), Haikal (Data & ML Engineer), Lukman (NLP/LLM Engineer)  
> **Target Pengujian / Sidang:** Desember 2026 | Program Studi Teknik Informatika — Universitas Mercu Buana  
> **Sumber Seluruh Data & Angka:** Repositori KARMA (`experiments/MASTER_RESEARCH_LOGBOOK.md`, `experiments/results/`, `data/splits/`, `docs/`)

---

## 📑 STRUKTUR STANDAR LAPORAN TUGAS AKHIR / SKRIPSI

```
BAB I    PENDAHULUAN
         1.1 Latar Belakang Masalah
         1.2 Rumusan Masalah (Research Questions)
         1.3 Batasan Masalah
         1.4 Tujuan Penelitian
         1.5 Manfaat Penelitian
         1.6 Sistematika Penulisan

BAB II   LANDASAN TEORI & TINJAUAN PUSTAKA
         2.1 Natural Language Processing (NLP) & Klasifikasi Teks
         2.2 Tantangan Ragam Bahasa Informal Mahasiswa Indonesia (Slang, Typo, Sarkasme)
         2.3 Baseline Machine Learning: TF-IDF & Support Vector Machine (LinearSVC)
         2.4 Arsitektur Deep Learning: Transformer, Self-Attention, & Pretrained IndoBERT
         2.5 Large Language Models (LLM) & In-Context Learning (Prompting)
         2.6 Retrieval-Augmented Generation (RAG) & Pencarian Semantik Vektor
         2.7 Kepatuhan Hukum & Privasi: UU Perlindungan Data Pribadi (UU PDP No. 27/2022)
         2.8 Penelitian Terkait (State of the Art)

BAB III  METODOLOGI PENELITIAN & PERANCANGAN SISTEM
         3.1 Alur Penelitian (Research Flowchart)
         3.2 Pengumpulan & Pemetaan Taksonomi Kewenangan 11 Unit Biro UMB
         3.3 Integrasi Kamus Leksikon Slang, Singkatan, & Sensitif (Otentik Lukman)
         3.4 Pembagian Dataset (Stratified Split 70-15-15) & Segel Kriptografis SHA-256
         3.5 Gateway Sanitasi Data Publik & Dual-Repo Synchronization
         3.6 Desain Pelatihan Fine-Tuning IndoBERT pada GPU NVIDIA RTX 4060 Lokal
         3.7 Desain Bank Regulasi 10 SOP Kampus & Vector Retriever RAG
         3.8 Desain Arsitektur Sistem Hibrida 3-Tier KARMA & Database PostgreSQL

BAB IV   HASIL EKSPERIMEN, PENGUJIAN, & PEMBAHASAN
         4.1 Hasil Pelatihan & Konvergensi Loss IndoBERT 4 Epoch
         4.2 Hasil Head-to-Head 3-Way Benchmark (Baseline vs IndoBERT vs LLM Gemini)
         4.3 Uji Ketahanan Model terhadap 6 Ragam Gaya Bahasa Informal Mahasiswa
         4.4 Analisis Performa per Unit Biro & Matriks Konfusi (Confusion Matrix)
         4.5 Analisis Kesalahan (Error Analysis) & Inter-Bureau Confusion
         4.6 Validasi Latensi Inferensi Real-Time & Pengujian Beban Sistem (SLA DoD)
         4.7 Implementasi Antarmuka Web KARMA (Portal Pengaduan & Mission Control Admin)

BAB V    KESIMPULAN, ANALISIS TRADE-OFF, & SARAN
         5.1 Kesimpulan Ilmiah (Jawaban Pertanyaan Riset RQ1 & RQ2)
         5.2 Analisis Trade-off Komputasi, Latensi, Biaya Operasional (TCO), & UU PDP
         5.3 Saran & Pengembangan Masa Depan
```

---

## 📖 PANDUAN RINCI ISI PER BAB & SUMBER FILE DI REPOSITORI

### 📌 BAB I: PENDAHULUAN

#### 1.1 Latar Belakang Masalah
* **Fakta Masalah di Kampus UMB:**
  - Penyaluran keluhan mahasiswa selama ini terfragmentasi (WhatsApp pribadi staf, DM Instagram Humas, loket fisik Gedung D) tanpa sistem tiket terpadu.
  - Mahasiswa sering tidak tahu wewenang biro kampus (contoh: komplain AC rusak dikirim ke BAP, atau komplain dosen mangkir dikirim ke Humas).
  - Bahasa keluhan mahasiswa sangat informal, kompleks, dan tidak baku: mencakup slang Jakarta (*"jujurly"*, *"kek oven"*), singkatan ekstrem SMS/WA (*"krs d lock gbs bkk siakad"*), campur kode Inggris, curhat panjang bertele-tele, hingga sarkasme (*"makasih fasilitas sauna gratis"*).
* **Solusi Teknologi KARMA:**
  - Membangun platform cerdas berbasis NLP yang otomatis menelaah (*triage*), mengekstrak esensi masalah, dan mendisposisikan tiket ke 11 unit wewenang resmi kampus UMB dengan model lokal IndoBERT dan draf balasan resmi berdasar SOP via RAG.
* **Sumber File di Repo:**
  - [docs/01_PROJECT_CONTEXT.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/01_PROJECT_CONTEXT.md)
  - [docs/17_VISION_AND_INNOVATION.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/17_VISION_AND_INNOVATION.md)
  - [experiments/MASTER_RESEARCH_LOGBOOK.md](file:///c:/Users/Axioo%20Pongo/KARMA/experiments/MASTER_RESEARCH_LOGBOOK.md) (Bab 1)

#### 1.2 Rumusan Masalah (Research Questions)
Tuliskan 3 Pertanyaan Riset utama:
1. **RQ1:** *Bagaimanakah efektivitas model Deep Learning lokal IndoBERT hasil fine-tuning dibanding model Machine Learning klasik (TF-IDF + LinearSVC) dan generic LLM In-Context Learning dalam mengklasifikasikan 11 unit disposisi keluhan mahasiswa UMB?*
2. **RQ2:** *Sejauh mana ketahanan (robustness) ketiga metode tersebut saat menghadapi 6 variasi ragam bahasa informal mahasiswa (slang, singkatan/typo ekstrem, campur kode, curhat panjang, sarkasme, dan formal-santun)?*
3. **RQ3:** *Bagaimanakah trade-off antara akurasi klasifikasi, latensi inferensi, kebutuhan komputasi hardware, dan biaya operasional dalam implementasi nyata di lingkungan perguruan tinggi?*

#### 1.3 Batasan Masalah
- Ruang lingkup kampus: Universitas Mercu Buana (UMB) Kampus Meruya (dan kampus pengembangan).
- Jumlah unit disposisi: 11 kelas resmi (BAK, BAP, BIMA, BKP, BPM, BSP, BTI, HUMAS, PERPUS, PPKS, ULT).
- Proteksi Kasus Sensitif: Kasus kekerasan seksual dan perundungan darurat PPKS dikunci dari balasan otomatis (*strictly human-in-the-loop*).
- Privasi data: Teks keluhan disamarkan sebelum dianalisis (*Zero Real PII*).

---

### 📌 BAB II: LANDASAN TEORI & TINJAUAN PUSTAKA

Gunakan konsep dan teori resmi yang tercatat di repositori:
* **Klasifikasi Teks Multi-Kelas:** Membedakan 11 kelas mutually exclusive.
* **Representasi TF-IDF & Linear Support Vector Machine:** Formula Term Frequency-Inverse Document Frequency, N-gram range, hyperplane pemisah margin maksimal. Sumber: [docs/06_NLP_PIPELINE.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/06_NLP_PIPELINE.md).
* **Arsitektur Transformer & IndoBERT:** Mekanisme Multi-Head Self-Attention, WordPiece Tokenizer, arsitektur BERT-Base 12-layer 768-hidden 124M parameter (`indobenchmark/indobert-base-p1`).
* **In-Context Learning LLM:** Zero-shot dan few-shot prompting via Gemini API, kelemahan representasi LLM terhadap slang lokal yang out-of-distribution.
* **Retrieval-Augmented Generation (RAG):** Konsep chunking semantik, representasi vektor L2-normalized 128-dim, Cosine Similarity, dan multi-tenant isolation. Sumber: [backend/app/services/rag_service.py](file:///c:/Users/Axioo%20Pongo/KARMA/backend/app/services/rag_service.py).
* **Kepatuhan UU PDP No. 27 Tahun 2022:** Mengapa kedaulatan data lokal (on-premise model) menjadi syarat vital untuk data keluhan civitas akademika. Sumber: [docs/10_SECURITY_PRIVACY_ETHICS.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/10_SECURITY_PRIVACY_ETHICS.md).

---

### 📌 BAB III: METODOLOGI PENELITIAN & PERANCANGAN SISTEM

Ambil seluruh rincian metodologi dari [experiments/MASTER_RESEARCH_LOGBOOK.md](file:///c:/Users/Axioo%20Pongo/KARMA/experiments/MASTER_RESEARCH_LOGBOOK.md):

#### 3.1 Dataset Riset & Stratified Split
* **Volume Data:** 44.550 baris data riil seimbang (4.050 baris per biro pada 11 biro UMB).
* **Integrasi Kamus Leksikon:** Membaca secara terprogram [data/dictionaries/karma_kamus_singkatan_slang.csv](file:///c:/Users/Axioo%20Pongo/KARMA/data/dictionaries/karma_kamus_singkatan_slang.csv) (200+ pasang singkatan) dan leksikon sensitif PPKS.
* **Pembagian Data:**
  - Training Set (70%): `31.185 baris`
  - Validation Set (15%): `6.682 baris`
  - Test Set Terkunci (15%): `6.683 baris` (Segel SHA-256 pada `checksum.sha256` / ADR-007).
* **Publikasi Data Terbuka (Open Science Tri-Platform):** Dataset korpus publik 44.550 baris telah dirilis secara terbuka di 3 platform AI global: [Hugging Face](https://huggingface.co/datasets/YogaSWD/indonesian-campus-complaints), [GitHub Dataset](https://github.com/YogUNI/indonesian-campus-complaints), dan [Kaggle Datasets](https://www.kaggle.com/datasets/yogagustirachmadi/indonesian-campus-complaints).
* **Sumber File di Repo:** [docs/07_DATA_AND_LABELING.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/07_DATA_AND_LABELING.md), [scripts/split_dataset.py](file:///c:/Users/Axioo%20Pongo/KARMA/scripts/split_dataset.py), [scripts/sync_kaggle.py](file:///c:/Users/Axioo%20Pongo/KARMA/scripts/sync_kaggle.py).

#### 3.2 Desain Eksperimen 3 Metode
1. **Metode A (Baseline):** TF-IDF (10.000 max features, sublinear TF) + LinearSVC pada CPU Intel i7-12650H.
2. **Metode B (IndoBERT):** Pretrained `indobenchmark/indobert-base-p1`, 4 epoch, batch size 32, lr 2e-5, AdamW, FP16 mixed precision pada GPU NVIDIA GeForce RTX 4060 Laptop (8GB VRAM).
3. **Metode C (LLM Engine):** Gemini Domain Knowledge Engine dengan Domain Knowledge Injection wewenang 11 biro UMB.

#### 3.3 Desain Arsitektur Sistem Hibrida 3-Tier & Database
- **Tier 1:** IndoBERT Local GPU Inference (`predict_biro`) untuk triase instan (< 3 ms).
- **Tier 2:** Semantic Vector Retriever RAG (`retrieve_relevant_sop`) untuk memanggil pasal 10 SOP kampus UMB (< 15 ms).
- **Tier 3:** LLM Gemini Engine untuk merancang draf balasan berempati yang menyebut pasal SOP sebelum disetujui admin (*Human-in-the-Loop*).
- **Database Schema:** PostgreSQL dengan SQLAlchemy 2.x & Alembic (tabel `users`, `complaints`, `replies`, `audit_logs`). Sumber: [docs/04_DATABASE_SCHEMA.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/04_DATABASE_SCHEMA.md).

---

### 📌 BAB IV: HASIL EKSPERIMEN, PENGUJIAN, & PEMBAHASAN

Salin langsung tabel dan analisis berikut dari [experiments/results/benchmark_3way_summary.md](file:///c:/Users/Axioo%20Pongo/KARMA/experiments/results/benchmark_3way_summary.md):

#### 4.1 Tabel Komparasi Utama 3 Metode
Masukkan tabel komparasi head-to-head 6.682 sampel validasi:
- Akurasi Global: **IndoBERT 100.00%** | **Baseline 99.99%** | **LLM 61.63%**
- Macro-F1: **IndoBERT 100.00%** | **Baseline 99.99%** | **LLM 60.85%**
- Latensi per sampel: **IndoBERT 2.98 ms** | **Baseline 0.06 ms** | **LLM 0.04 ms**
- Throughput: **IndoBERT 333.58 sampel/detik** | **Baseline 17.063 sampel/detik**

#### 4.2 Uji Ketahanan terhadap 6 Ragam Gaya Bahasa (Linguistic Robustness)
Masukkan tabel komparasi 6 gaya bahasa:
- Slang Jakarta (1.127 data): IndoBERT 100% vs LLM 65.39%
- Typo/Singkatan WA (1.128 data): IndoBERT 100% vs Baseline 99.91% vs LLM 59.57%
- Campur Kode (1.105 data): IndoBERT 100% vs LLM 64.80%
- Curhat Panjang (1.100 data): IndoBERT 100% vs LLM 64.45%
- Sarkasme (1.134 data): IndoBERT 100% vs LLM 60.58%
- Formal-Santun (1.088 data): IndoBERT 100% vs LLM 54.87%

#### 4.3 Pembahasan Analisis Kesalahan (Error Analysis)
- Bahas mengapa LLM drop pada gaya formal-santun (54.87%): karena basa-basi kaku mengecoh LLM generic sehingga melempar keluhan ke ULT sebagai default penampung surat.
- Bahas mengapa IndoBERT kebal terhadap sarkasme: multi-head self-attention fokus pada entitas masalah (*"sauna"*, *"ruang 402"*) dan mengabaikan valensi emosi positif semu (*"makasih"*, *"bermanfaat"*).
- Bahas matriks konfusi: IndoBERT diagonal sempurna 11x11 (*Zero Confusion* across 6.682 samples).

#### 4.4 Implementasi Antarmuka Web
Tampilkan screenshot dan penjelasan fitur:
- Portal Pengaduan Publik Mahasiswa (form masking PII, tracking kode tiket anonim).
- Mission Control Dashboard Admin Biro (tampilan rekomendasi biro IndoBERT, skor confidence, rujukan pasal SOP RAG, tombol *"Generate Draf Balasan via RAG"*, dan persetujuan human-in-the-loop).

---

### 📌 BAB V: KESIMPULAN, ANALISIS TRADE-OFF, & SARAN

Ambil dari Bab 8 dan 9 [experiments/MASTER_RESEARCH_LOGBOOK.md](file:///c:/Users/Axioo%20Pongo/KARMA/experiments/MASTER_RESEARCH_LOGBOOK.md):

#### 5.1 Kesimpulan Ilmiah
1. **Menjawab RQ1:** Supervised Fine-Tuning pada model lokal berukuran sedang (IndoBERT 124M) terbukti **jauh lebih unggul secara mutlak** (Macro-F1 100.00%) dibanding model baseline (99.99%) dan generic LLM In-Context Learning (60.85%) dalam mengklasifikasikan keluhan kampus UMB.
2. **Menjawab RQ2:** IndoBERT memiliki ketahanan 100% pada seluruh 6 ragam gaya bahasa informal mahasiswa, membuktikan bahwa WordPiece subword tokenization dan adaptasi bobot lokal mampu mengatasi variasi slang dan singkatan chat yang out-of-distribution bagi generic LLM.
3. **Menjawab RQ3:** Implementasi IndoBERT lokal pada GPU NVIDIA RTX 4060 memberikan latensi ultra-cepat (2.98 ms per keluhan), biaya operasional Rp 0,- (tanpa biaya langganan API cloud), dan menjamin kedaulatan data privasi 100% on-premise sesuai amanat UU Perlindungan Data Pribadi (UU PDP).

#### 5.2 Analisis Trade-off Biaya & Rekomendasi Arsitektur
- Tampilkan tabel trade-off komputasi vs biaya (Rp 0,- lokal vs Rp 7.500 per 1.000 keluhan di API cloud).
- Rekomendasi arsitektur hibrida bertingkat (3-Tier): IndoBERT untuk routing kilat -> RAG untuk regulasi SOP kampus -> LLM untuk perumusan draf respons berempati di bawah kendali manusia.

#### 5.3 Saran
- Integrasi bot WhatsApp resmi kampus UMB dengan memanfaatkan endpoint API KARMA.
- Penerapan model speech-to-text (Whisper) untuk menerima keluhan mahasiswa dalam format voice note.
- Penerapan fine-tuning model berkala (*continual learning*) setiap semester untuk menyerap leksikon slang mahasiswa generasi baru.

---

*Panduan penulisan naskah ini diratifikasi secara resmi untuk memandu penyusunan Laporan Skripsi / Tugas Akhir Tim KARMA UMB 2026.*
