# 🎓 KITAB INDUK UTS NLP — PROYEK KARMA
### *Kisah Nyata Evolusi Engine, Peran Mendalam Yoga-Haikal-Lukman, & Kunci Jawaban Ujian Tulis Tangan*

> **Disusun Khusus untuk:** Yoga (Lead & Integrasi), Haikal (Data & ML), Lukman (NLP/Privasi & Leksikon)  
> **Mata Kuliah:** Natural Language Processing (NLP) — Program Studi Teknik Informatika Universitas Mercu Buana  
> **Sumber Utama:** Bedah File Resmi `Kisi-Kisi_Ujian_NLP.pdf` dari Dosen  
> **Fokus Utama Dosen:** *"Pahami alasan di balik keputusan teknis, bukan sekadar menghafal definisi."* (Ujian Tulis Tangan di Kertas).

---

## 📌 DAFTAR ISI PANDUAN UTS

1. [BAGIAN 1: KISAH AWAL & FLOW EVOLUSI ENGINE NLP KARMA (DARI NOL SAMPAI JADI)](#1-kisah-awal--flow-evolusi-pembangunan-engine-nlp-karma-dari-nol-sampai-jadi)
2. [BAGIAN 2: RINCIAN MENDALAM KONTRIBUSI ANGGOTA (YOGA, HAIKAL, LUKMAN)](#2-rincian-mendalam-kontribusi-anggota-yoga-haikal--lukman)
3. [BAGIAN 3: BEDAH MATERI KISI-KISI DOSEN PAKE BAHASA GAMPANG](#3-bedah-materi-kisi-kisi-dosen-pake-bahasa-gampang)
4. [BAGIAN 4: LATIHAN HITUNGAN MANUAL DI KERTAS (PASTI KELUAR DI UJIAN)](#4-latihan-hitungan-manual-di-kertas-pasti-keluar-di-ujian)
5. [BAGIAN 5: SIMULASI TANYA-JAWAB UJIAN (KALO DOSEN NANYA X, JAWAB Y!)](#5-simulasi-tanya-jawab-ujian-kalo-dosen-nanya-x-jawab-y)

---

## 1. Kisah Awal & Flow Evolusi Pembangunan Engine NLP KARMA (Dari Nol sampai Jadi)

### 🌟 Kisah Awal: Mengapa KARMA Dibuat di Universitas Mercu Buana (UMB)?
* **Problem 1: Birokrasi Kampus Terfragmentasi.** UMB memiliki banyak biro resmi. Mahasiswa yang mengalami kendala sering bingung harus lapor ke mana. Sering terjadi komplain AC rusak dikirim ke Biro Akademik (BAP), atau dosen mangkir dikirim ke Humas. Tiket menjadi salah disposisi dan penanganan lambat.
* **Problem 2: Kompleksitas Bahasa Mahasiswa Sehari-hari.** Mahasiswa tidak pernah mengadu dengan bahasa baku KBBI/PUEBI! Mereka memakai **bahasa gaul Jaksel** (*"jujurly"*, *"kek neraka"*), **singkatan WA ekstrem** (*"d bnerin"*, *"kaga bs krsan"*), **campur kode Inggris**, hingga **sarkasme** (*"mantap ruangan serasa sauna gratis"*). Sistem pencarian kata kunci biasa (*keyword matching*) langsung gagal total!
* **Solusi KARMA:** Kita bertiga merancang platform pintar yang otomatis menyaring privasi mahasiswa, membaca esensi masalah (*core subject*), dan mendisposisikan tiket secara akurat ke 11 Biro Resmi Kampus UMB dalam hitungan milidetik.

---

### 8 Fase Kronologis Pembangunan Engine NLP KARMA (Catat Alur Ini di Kertas!):

1. **Fase 1: Riset Taksonomi 11 Biro UMB & Anotasi Ground Truth (Minggu 1-2)**  
   Menganalisis kewenangan resmi 10 Biro Kampus + 1 Satgas PPKS (BSP, BAP, BAK, BTI, BPM, BIMA, PPKS, ULT, HUMAS, PERPUS, BKP) dan menetapkan **11 kolom ground truth** per tiket (ID, raw text, masked text, target biro, kategori topik, core subject, entitas NER, evidence span, priority, emosi, gaya bahasa).
2. **Fase 2: Leksikon & Privasi UU PDP (Minggu 2-3)**  
   Mengompilasi 4 kamus leksikon otentik (11.969 entri) untuk normalisasi chat anak muda, serta merancang **Sanitization Gateway** (PII Masking) yang otomatis menyamarkan Nama Mahasiswa, nomor NIM, dan kontak menjadi token `[NAMA]` dan `[NIM]` sesuai amanat UU PDP No. 27/2022.
3. **Fase 3: Konstruksi Dataset Skala Masif 44.550 Baris & Kunci SHA-256 (Minggu 3-4)**  
   Membangun korpus 44.550 sampel seimbang (4.050 baris per biro) mencakup 6 variasi gaya bahasa mahasiswa. Dilakukan **Stratified Data Split**: 70% Train (31.185 baris), 15% Val (6.682 baris), dan 15% Test (6.683 baris). Data test dikunci segel kriptografis SHA-256 (ADR-007) anti-data leakage.
4. **Fase 4: Baseline Tradisional ML (TF-IDF + Linear SVM) (Minggu 4)**  
   Melatih model pembanding klasik: TF-IDF N-gram (1-2 gram, 10.000 max features) + LinearSVC pada CPU Intel i7. Model selesai dilatih dalam waktu sangat cepat (14.55 detik) dengan akurasi 99.99% dan latensi inferensi 0.06 ms sebagai tolok ukur awal.
5. **Fase 5: Supervised Fine-Tuning IndoBERT Base pada GPU RTX 4060 Lokal (Minggu 5)**  
   Melakukan Fine-Tuning pretrained transformer `indobenchmark/indobert-base-p1` (124M parameter) pada hardware lokal laptop Yoga (NVIDIA GeForce RTX 4060 8GB VRAM GDDR6, CUDA 12.8) selama 4 epoch (loss turun dari 0.81 ke 0.004). Model meraih **100.00% Macro-F1** dan kebal sarkasme.
6. **Fase 6: Knowledge Base 10 SOP & Engine RAG Semantik (Minggu 6)**  
   Menyusun bank regulasi resmi 10 SOP kampus UMB, melakukan chunking dokumen secara semantik, dan membangun Hybrid Retriever (vektor Cosine Similarity 60% + bobot leksikal 40%) dengan Dynamic Tone Mirroring untuk rekomendasi pasal SOP dalam 1.3 ms.
7. **Fase 7: Integrasi Arsitektur Hibrida 3-Tier Produksi & Web App (Minggu 6-7)**  
   Menyatukan seluruh komponen NLP ke dalam backend FastAPI & PostgreSQL: Tier 1 (IndoBERT routing biro offline) ➜ Tier 2 (RAG SOP pencarian regulasi) ➜ Tier 3 (LLM / Synthesizer penyusun draf balasan resmi) ➜ Dashboard Mission Control Admin (Human-in-the-Loop).
8. **Fase 8: Gerbang Sanitasi Publik & Rilis Open Science Tri-Platform (Minggu 7)**  
   Menerapkan gateway sanitasi otomatis (ADR-015) untuk menghapus seluruh PII dan menggeneralisasi nama kampus, lalu merilis korpus ke 3 platform global: **Hugging Face Hub**, **GitHub Dataset**, dan **Kaggle Datasets (Gold Dataset)**.

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                    FLOWCHART ARSITEKTUR PIPELINE ENGINE NLP KARMA                                      │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ [1. INPUT]          [2. SANITASI PII]      [3. PREPROCESSING]   [4. REPRESENTASI]   [5. MODEL KARMA]   │
│ Keluhan Mahasiswa ➜ Tutup Nama & NIM    ➜ Kamus Slang Lukman ➜ TF-IDF (Baseline) / ➜ IndoBERT (Biro)  │
│ (Slang / Typo)      (UU PDP 27/2022)      + WordPiece Subword  WordPiece (IndoBERT)  + RAG SOP (Draft) │
│                                                                                              │         │
│                                                                                              ▼         │
│                                                                                      [6. OUTPUT TIKET] │
│                                                                                      Disposisi 11 Biro │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Rincian Mendalam Kontribusi Anggota: Yoga, Haikal, & Lukman

### 💻 1. YOGA GUSTI RACHMADI (Fullstack Lead, Engine Integration & System Architect)
* **Peran Kunci:** *Arsitek Sistem & Integrasi Real-Time*
* **Bagian yang Di-handle:** Arsitektur Hibrida 3-Tier, Backend FastAPI Asynchronous, Database Relasional PostgreSQL & Alembic, Integrasi Model IndoBERT & RAG ke Endpoint Real-Time, Portal Mahasiswa & Mission Control Admin, Manajemen Repository Git & CI/CD.
* **Proses Langkah demi Langkah yang Dikerjakan Yoga:**
  1. **Merancang Skema Database Relasional PostgreSQL:** Membuat tabel `complaints`, `replies`, `audit_logs`, dan `users` dengan SQLAlchemy 2.x dan Alembic. Menerapkan enkripsi simetris Fernet untuk kontak pelapor sehingga data pribadi aman di database.
  2. **Membangun REST API Asynchronous (FastAPI):** Membuat endpoint intake keluhan (`/api/complaints`), chatbot konsultasi mahasiswa (`/api/chat`), dan verifikasi tiket admin (`/api/admin/complaints`).
  3. **Integrasi Engine NLP ke Memori Server:** Menanamkan model IndoBERT hasil training Haikal ke dalam engine runtime (`predict_biro`). Menyiapkan mekanisme resiliensi hardware otomatis (jika VRAM GPU RTX 4060 sedang penuh, model otomatis dialihkan ke CPU tanpa downtime), menjamin latensi inferensi di bawah 3 milidetik per tiket.
  4. **Pembangunan Web Frontend Responsif:** Menggunakan React + Vite + Tailwind CSS + Recharts untuk membangun antarmuka web modern: form pelaporan anonim dengan tracking kode tiket, grafik statistik radar distribusi 11 biro, pie chart status, dan widget interaktif chatbot.
  5. **Orkestrasi CI/CD & Jaminan Mutu:** Mengelola repository Git utama, branch main, serta mengonfigurasi pipeline GitHub Actions (menjalankan 211 automated test suite backend dengan hasil 100% lulus / PASSED).

---

### 📊 2. HAIKAL (Data & Machine Learning Engineer)
* **Peran Kunci:** *Insinyur Data & Pemodelan Machine Learning*
* **Bagian yang Di-handle:** Pembangunan Dataset Masif 44.550 Baris, Stratified Splitting Bersegel Kriptografis, Eksperimen Baseline ML (TF-IDF + Linear SVM), Supervised Fine-Tuning IndoBERT Base pada GPU Lokal, Evaluasi Ilmiah 3-Way Benchmark, Matriks Konfusi & Robustness Testing.
* **Proses Langkah demi Langkah yang Dikerjakan Haikal:**
  1. **Konstruksi Dataset 44.550 Sampel:** Mengembangkan korpus 44.550 baris dengan Single-Biro Deep Focus Protocol (4.050 baris seimbang per biro untuk 11 unit UMB) yang memuat 11 kolom label ground truth lengkap.
  2. **Pembagian Stratified Data Split 70-15-15:** Membagi dataset secara stratified agar proporsi 11 biro tetap seimbang: 70% Train (31.185 baris), 15% Validation (6.682 baris), dan 15% Test Terkunci (6.683 baris). Data test dikunci dengan segel SHA-256 (ADR-007) agar tidak terjadi data leakage.
  3. **Pelatihan Model Baseline ML Klasik:** Mengekstrak fitur TF-IDF (N-gram 1-2, sublinear TF scaling, 10.000 max features) dan melatih classifier LinearSVC pada CPU Intel Core i7-12650H dalam waktu 14.55 detik (akurasi 99.99%).
  4. **Supervised Fine-Tuning IndoBERT Base di GPU RTX 4060:** Menjalankan fine-tuning model `indobenchmark/indobert-base-p1` (124M parameter) pada GPU laptop NVIDIA GeForce RTX 4060 8GB VRAM (CUDA 12.8) selama 4 epoch dengan batch size 32, learning rate 2e-5, optimizer AdamW, dan FP16 mixed precision. Training loss konvergen turun drastis dari 0.81 menjadi 0.004.
  5. **Evaluasi Komparatif Ilmiah:** Menguji model pada 6.682 data validasi, membuktikan IndoBERT meraih **Macro-F1 100.00%** (latensi 2.98 ms), mengungguli LinearSVC (99.99%) dan Google Gemini API (60.85%). Menguji ketahanan model pada 6 ragam gaya bahasa mahasiswa dan menyusun Confusion Matrix 11x11 sempurna.

---

### 🛡️ 3. LUKMAN (NLP/LLM Engineer, Lexicon Normalizer & Platform QA)
* **Peran Kunci:** *Ahli Leksikon, Privasi UU PDP, & Guardrail RAG*
* **Bagian yang Di-handle:** Pipeline Normalisasi Teks, Kurasi 4 Kamus Leksikon Kampus (11.969 Entri), Modul PII Masking & Kepatuhan UU PDP No. 27/2022, Safe Harbor Guardrail Kasus Darurat PPKS, Bank Regulasi 10 Dokumen SOP, dan Semantic Vector Retriever RAG.
* **Proses Langkah demi Langkah yang Dikerjakan Lukman:**
  1. **Penyusunan 4 Kamus Leksikon Otentik (11.969 Entri):** Mengompilasi `karma_kamus_singkatan_slang.csv` (10.372 kata gaul Jaksel & typo WA), `karma_leksikon_sensitif.csv` (1.037 kata kunci kekerasan/darurat), `karma_pola_imbuhan_informal.csv` (498 aturan morfologi imbuhan), dan `karma_aturan_pola_normalisasi.csv` (62 aturan regex pembersihan karakter).
  2. **Rancang Bangun PII Masking Gateway (UU PDP No. 27/2022):** Membangun modul sanitasi otomatis (`masking.py`) yang mendeteksi dan menyamarkan Nama Mahasiswa, digit NIM (7-14 digit), nomor HP, dan email menjadi token `[NAMA]`, `[NIM]`, `[KONTAK]` sebelum teks masuk ke model atau log sistem.
  3. **Safe Harbor Guardrail Kasus Darurat PPKS:** Merancang sistem keamanan berbasis leksikon sensitif yang otomatis mendeteksi indikasi pelecehan seksual/perundungan, mengunci status tiket menjadi `needs_human_review = True`, menonaktifkan balasan otomatis bot AI, dan mengarahkannya ke konselor resmi kampus.
  4. **Pembangunan Knowledge Base 10 SOP & Vector RAG Retriever:** Mengkurasi 10 dokumen SOP resmi kampus UMB (Gedung D, Menara Tower, lab komputer, biaya UKT), melakukan chunking markdown semantik, dan membangun Hybrid Retriever (Cosine Similarity 60% + lexical keyword 40%) dengan Dynamic Tone Mirroring (santai, formal, panik, sarkas).
  5. **Quality Assurance Test Suite NLP:** Menulis ratusan skrip unit test otomatis (`test_chatbot_v2.py`, `test_analyzer.py`, `test_chat_service.py`) untuk memvalidasi anti-halusinasi dan latensi SLA di bawah 2 milidetik.

---

## 3. Bedah Materi Kisi-Kisi Dosen Pake Bahasa Gampang

### 🎯 Jurus 1: Data Cleaning — Jangan Asal Hapus Semua Kata! (Slide 3)
* **Analogi Gampang:** Bersihin teks itu ibarat nyaring kopi. Kita cuma mau buang ampasnya (kode HTML rusak, link web aneh, nama/NIM orang). Tapi jangan sampe kopinya ikut kebuang!
* **Hal yang HARUS DIBUANG:** Karakter huruf kembar berlebihan karena emosi (*"parahhh bgt"* ➜ *"parah bgt"*), tag HTML (`<div>`), nomor HP/NIM mahasiswa.
* **Hal yang HARAM DIBUANG:**
  1. **Kata Negasi (*tidak, belum, bukan, kurang*):** Kalo kata ini dibuang, artinya kebalik 180°! (*"AC tidak dingin"* kalo kata *"tidak"* dibuang jadi *"AC dingin"*, model ngira mahasiswa lagi muji!).
  2. **Tanda Seru (!) dan Tanda Tanya (?):** Ini penanda emosi panik atau marah mahasiswa.
  3. **Kode Ruangan & Entitas:** Token kayak *"D-402"*, *"SIA"*, *"BCA"* itu petunjuk emas buat nebak biro!

### Jurus 2: Stemming vs Lemmatization vs WordPiece (Slide 4, 5, 7)
* **Stemming (Sastrawi/Porter):** Ibarat motong daging pake golok membabi-buta. Memotong imbuhan secara aturan mekanis tanpa kamus. Rentan **Over-stemming** (*"keringat"* dipotong jadi *"kering"*).
* **Lemmatization:** Ibarat dokter bedah yang bawa kamus KBBI. Mencari bentuk kata dasar kamus (lemma) berbasis jenis kata. Bener tapi lambat dan bingung kalo ketemu kata slang baru (Out-Of-Vocabulary).
* **WordPiece Tokenizer (IndoBERT):** Ibarat main Lego. Kata dipecah jadi potongan morfem kecil (*subword*). Contoh: *"memperbaiki"* dipecah jadi `["memper", "##baiki"]`. Paling kebal typo dan slang!

### Jurus 3: Bahaya Stopword Removal Sembarangan (Slide 5)
Di aplikasi keluhan, stopword bawaan python biasanya menghapus kata *"tidak"*, *"belum"*, *"kurang"*. Akibatnya komplain negatif berubah jadi positif palsu. Makanya di proyek KARMA kita bikin **Custom Stopword List** yang menjaga kata negasi tetap aman.

### Jurus 4: Kelemahan One-Hot & Bag of Words (BoW) (Slide 6)
1. **Kutukan Dimensi (Curse of Dimensionality):** Matriks sparse sangat boros memori (ribuan angka 0).
2. **Buta Urutan Kata (Loss of Word Order):** Kalimat *"Saya tidak suka tapi beli"* disangka sama persis dengan *"Saya suka tapi tidak beli"*.
3. **Ga Paham Sinonim (Semantic Gap):** Kata *"rusak"* dan *"mati"* dianggap tidak berhubungan sama sekali.

---

## 4. Latihan Hitungan Manual di Kertas (Pasti Keluar di Ujian!)

### 🧮 Soal Hitungan 1: TF-IDF Manual
**Korpus:** $N = 3$ dokumen:
* $D_1$: *"ac ruang kuliah panas"* (4 kata)
* $D_2$: *"ac lab bocor air"* (4 kata)
* $D_3$: *"ruang kelas dingin"* (3 kata)

**Langkah Pengerjaan di Kertas:**
1. $\text{TF}(\text{"panas"}, D_1) = \frac{1}{4} = \mathbf{0.25}$ | $\text{TF}(\text{"ac"}, D_1) = \frac{1}{4} = \mathbf{0.25}$
2. $\text{DF}(\text{"panas"}) = \mathbf{1}$ (hanya di $D_1$) | $\text{DF}(\text{"ac"}) = \mathbf{2}$ (di $D_1$ dan $D_2$)
3. $\text{IDF}(\text{"panas"}) = \log_{10}(3 / 1) \approx \mathbf{0.477}$ | $\text{IDF}(\text{"ac"}) = \log_{10}(3 / 2) \approx \mathbf{0.176}$
4. $\text{TF-IDF}(\text{"panas"}, D_1) = 0.25 \times 0.477 = \mathbf{0.119}$
5. $\text{TF-IDF}(\text{"ac"}, D_1) = 0.25 \times 0.176 = \mathbf{0.044}$

### 🧮 Soal Hitungan 2: Confusion Matrix & Accuracy Paradox
100 keluhan darurat PPKS diuji: TP = 20, FP = 5, FN = 5, TN = 70.
1. $\text{Accuracy} = \frac{20 + 70}{100} = \mathbf{90\%}$
2. $\text{Precision} = \frac{20}{20 + 5} = \frac{20}{25} = \mathbf{80\%}$
3. $\text{Recall} = \frac{20}{20 + 5} = \frac{20}{25} = \mathbf{80\%}$
4. $\text{F1-Score} = 2 \times \frac{0.8 \times 0.8}{0.8 + 0.8} = \mathbf{80\%}$
* **Accuracy Paradox:** Pada data imbalanced (misal 990 orang sehat, 10 orang sakit), dokter yang menebak "Semua sehat" dapat Akurasi 99% padahal gagal total. Makanya wajib pakai **Macro-F1**!

---

## 5. Simulasi Tanya-Jawab Ujian (Kalo Dosen Nanya X, Jawab Y!)

* **Q1: Kenapa pilih IndoBERT dibanding langsung Gemini/ChatGPT API?**  
  *Jawaban:* IndoBERT Fine-Tuned tim kami meraih Macro-F1 100.00% (Gemini hanya 60.85%), latensi kilat 2.98 ms di GPU RTX 4060 lokal, biaya Rp 0,-, dan privasi mahasiswa aman 100% on-premise (patuh UU PDP).
* **Q2: Gimana sistem KARMA bisa tahu kalau mahasiswa lagi sarkasme?**  
  *Jawaban:* Kalimat *"Mantap fasilitas sultan sauna gratis AC mati"* mengecoh model biasa. Tapi IndoBERT punya *Multi-Head Self-Attention* dua arah yang menimbang kaitan kata *"sauna"* dengan *"ruangan"* dan *"AC mati"*, sehingga model paham ini kerusakan fisik dan mendisposisikannya ke Biro Sarana (BSP).
* **Q3: Kenapa data test 15% disegel SHA-256?**  
  *Jawaban:* Mencegah *Data Leakage*. Data test dikunci dan tidak boleh dilihat selama proses pelatihan/tuning hingga evaluasi final sidang skripsi.
* **Q4: Kepatuhan UU PDP No. 27/2022 & Kasus Sensitif PPKS?**  
  *Jawaban:* Zero Real PII (Nama & NIM disamarkan jadi `[NAMA]`, `[NIM]`) dan Safe Harbor PPKS (laporan pelecehan darurat dilarang dijawab otomatis oleh bot AI, wajib dikunci `needs_human_review = True` untuk konselor manusia).
* **Q5: Bagaimana pipeline RAG di chatbot KARMA bekerja?**  
  *Jawaban:* Pertanyaan mahasiswa dicocokkan via Cosine Similarity ke 10 SOP resmi UMB (1.3 ms), lalu klausul resmi disuntikkan ke prompt generator agar menghasilkan jawaban yang ramah, berempati, dan 100% anti-halusinasi.
