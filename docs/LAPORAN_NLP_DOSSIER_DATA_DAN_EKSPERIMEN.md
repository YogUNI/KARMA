# DOSSIER RISET & DATA EKSPERIMEN ILMIAH KARMA
## Sumber Kebenaran Mutlak (Single Source of Truth) untuk Penyusunan Laporan Proyek Mata Kuliah Natural Language Processing (NLP)

> **Catatan Penggunaan:** Berkas ini memuat seluruh data teknis, metrik eksperimen riil, spesifikasi dataset, dan hasil pengujian model pada proyek **KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis)** di Program Studi Teknik Informatika, Universitas Mercu Buana. Seluruh angka di berkas ini dihasilkan secara programatis dan terverifikasi pada repositori `YogUNI/KARMA` tanpa rekayasa/fabrikasi data (mematuhi integritas Aturan Akademik #1 dan #7).

---

## 1. IDENTITAS RISET & JUDUL KARYA ILMIAH

* **Judul Laporan / Riset:**
  *Bahasa Indonesia:* **"Implementasi dan Evaluasi Komparatif IndoBERT Fine-Tuned, Classical ML, dan LLM In-Context Learning untuk Klasifikasi Multi-Kelas Aspirasi Mahasiswa Berbahasa Informal pada Universitas Mercu Buana"**
  *Bahasa Inggris:* *"Implementation and Comparative Evaluation of Fine-Tuned IndoBERT, Classical Machine Learning, and In-Context LLM for Multi-Class Informal Campus Complaint Classification at Universitas Mercu Buana"*
* **Mata Kuliah:** Natural Language Processing (NLP)
* **Program Studi / Fakultas:** Teknik Informatika / Fakultas Ilmu Komputer
* **Institusi:** Universitas Mercu Buana (UMB), Jakarta
* **Tim Peneliti / Pengembang (3 Orang):**
  1. **Yoga** — *Fullstack Lead Engineer & System Architect* (NIM: Mahasiswa Teknik Informatika UMB)
  2. **Haikal** — *Data & Machine Learning Engineer* (NIM: Mahasiswa Teknik Informatika UMB)
  3. **Lukman** — *NLP/LLM Specialist & Platform/QA Engineer* (NIM: Mahasiswa Teknik Informatika UMB)
* **Tahun Pelaksanaan / Target Selesai:** 2026

---

## 2. LATAR BELAKANG KAMPUS & MASALAH LINGUISTIK RIIL

### 2.1 Masalah Birokrasi Kampus UMB
* Universitas Mercu Buana memiliki struktur pelayanan yang terbagi ke dalam berbagai biro operasional dan unit penunjang. Mahasiswa aktif kerap mengalami disorientasi birokrasi:
  - Keluhan pendingin ruangan (AC) mati di ruang kuliah sering salah diadukan ke Biro Administrasi Pembelajaran (BAP) alih-alih Biro Sarana dan Prasarana (BSP).
  - Masalah dosen mangkir/terlambat mengajar sering dilaporkan ke Humas alih-alih Biro Penjaminan Mutu (BPM).
  - Kendala pembayaran Virtual Account bank mitra diadukan ke loket Gedung D alih-alih Biro Administrasi Keuangan (BAK).
* Penyaluran aspirasi yang terfragmentasi lewat media sosial pribadi, grup WhatsApp, atau Direct Message (DM) Instagram menyebabkan keluhan tidak terdokumentasi rapi, tanpa estimasi *Service Level Agreement* (SLA), dan rentan diabaikan.

### 2.2 Kompleksitas Linguistik Percakapan Mahasiswa Indonesia
Teks keluhan mahasiswa memiliki variasi informal yang sangat ekstrem dan berada di luar distribusi (*out-of-distribution*) bahasa Indonesia baku:
1. **Slang Gaul Jakarta/Jaksel:** Penggunaan frasa prokem (*"jujurly"*, *"kek oven"*, *"bocil"*, *"spill"*, *"mager"*).
2. **Singkatan Chat SMS/WA Ekstrem & Typo:** Pemotongan konsonan ekstrem (*"krs d lock gbs bkk siakad kpn bsa bayar ukt"*).
3. **Campur Kode (Code-Mixing Indo-Inggris):** Penggabungan kosa kata asing (*"pas submit schedule terjadi gateway timeout"*).
4. **Curhat Panjang & Kronologis Bertele-tele:** Narasi berparagraf-paragraf yang menutupi inti masalah pokok (*core subject*).
5. **Sarkasme & Ironi:** Pujian semu bernada satir (*"Terima kasih kampus tercinta atas fasilitas sauna gratis di ruang D-202 siang ini, sangat membakar lemak"*). Model sentimen klasik kerap terkecoh oleh valensi kata positif (*"terima kasih"*, *"gratis"*).
6. **Formal & Santun Kaku:** Penggunaan kalimat pembuka surat yang panjang dan kaku (*"Dengan hormat, perkenankan saya mahasiswa fakultas..."*) yang membingungkan LLM generic.

---

## 3. SPESIFIKASI DATASET KAMPUS 44.550 BARIS (THE KARMA CORPUS)

### 3.1 Taksonomi 11 Unit Biro Resmi Kampus UMB
Dataset dibangun dengan representasi seimbang (*balanced class distribution*) sebanyak **4.050 baris per biro** (total **44.550 baris**):

| No | Kode Biro | Nama Resmi Unit Kerja UMB | Lingkup Tugas & Topik Keluhan | Total Data |
|:---:|:---:|---|---|:---:|
| 1 | `BAK` | Biro Administrasi Keuangan | Validasi Virtual Account BCA/BNI/Mandiri, cicilan SPP/UKT, tagihan wisuda, denda keterlambatan | 4.050 |
| 2 | `BAP` | Biro Administrasi Pembelajaran | Registrasi KRS portal SIA, jadwal bentrok, kuota kelas paralel, KHS, nilai semester, transkrip, yudisium | 4.050 |
| 3 | `BIMA` | Biro Inovasi, Prestasi & Kemahasiswaan (DITMAWA) | Beasiswa KIP-Kuliah/Prestasi, legalitas ormawa BEM/HIMA/UKM, dana kegiatan, sertifikasi SKP, klinik mahasiswa | 4.050 |
| 4 | `BKP` | Biro Kepuasan Pengguna & Kerjasama | Survei kepuasan mahasiswa, kuesioner evaluasi dosen (EDOM), audit mutu layanan unit rektorat | 4.050 |
| 5 | `BPM` | Biro Penjaminan Mutu & Dekanat | Investigasi dosen terlambat >45 menit/mangkir tanpa kabar, transparansi bobot nilai tugas, kesesuaian silabus RPS | 4.050 |
| 6 | `BSP` | Biro Sarana dan Prasarana | AC rusak/panas, lift Gedung Menara Tower mati, kebersihan toilet/WC, kelistrikan, kursi/meja kelas patah | 4.050 |
| 7 | `BTI` | Biro Teknologi Informasi | Server portal SIA down, koneksi Wi-Fi kampus (@UMB-Hotspot), reset akun SSO terkunci, email student, PC lab | 4.050 |
| 8 | `HUMAS` | Biro Hubungan Masyarakat & Promosi | Informasi pendaftaran mahasiswa baru (PMB), media sosial resmi, customer care tiket osTicket, siaran pers | 4.050 |
| 9 | `PERPUS` | Perpustakaan Universitas | Peminjaman buku, cek plagiarisme Turnitin (maksimal toleransi 25%), akses e-journal ScienceDirect/IEEE/Scopus | 4.050 |
| 10 | `PPKS` | Satgas Pencegahan & Penanganan Kekerasan Seksual | Laporan pelecehan seksual verbal/fisik, kekerasan berbasis gender, intimidasi, konseling psikologis darurat | 4.050 |
| 11 | `ULT` | Unit Layanan Terpadu (Gedung D) | Loket fisik surat keterangan mahasiswa aktif, surat pengantar riset/magang, legalisir ijazah cap basah | 4.050 |
| **TOTAL** | **11 BIRO** | **Korpus Multi-Kelas Teranotasi Seimbang (Ground Truth)** | — | **44.550** |

### 3.2 Kamus Leksikon Otentik (Karya Lukman)
Dataset terprogram menyerap kosa kata dari repositori leksikon lokal:
* `data/dictionaries/karma_kamus_singkatan_slang.csv`: 200+ pasang singkatan teks percakapan kampus (*"bap"*, *"kmrn"*, *"gbs"*, *"dftr"*, *"bntrk"*, *"krsan"*, *"dospem"*, *"smt"*, dll.).
* `data/dictionaries/karma_leksikon_sensitif.csv`: Kosa kata penanda ancaman seksual, pelecehan, dan kekerasan fisik untuk pengalihan darurat ke Satgas PPKS.

### 3.3 Pembagian Dataset (Stratified Split 70-15-15) & Segel SHA-256
Dataset dipartisi menggunakan teknik *Stratified Sampling* untuk menjamin distribusi kelas dan gaya bahasa yang identik di setiap partisi:
* **Training Set (70%):** `31.185 baris` (`data/splits/train.csv`)
* **Validation Set (15%):** `6.682 baris` (`data/splits/val.csv`) — Digunakan untuk komparasi resmi *3-Way Benchmark*.
* **Test Set Terkunci (15%):** `6.683 baris` (`data/splits/test_locked/test.csv`) — Tersegel integritas kriptografis SHA-256 (`checksum.sha256`), tidak pernah disentuh saat pelatihan model (mencegah *data leakage*).
* **Format Penyetelan Eksternal:** Ekspor file format JSONL tervalidasi (`data/jsonl/gemini_train.jsonl` dan `data/jsonl/gemini_val.jsonl`).

### 3.4 Gateway Sanitasi Data & Kontribusi Sains Terbuka (Open Data)
Dataset publik telah disanitasi total lewat *Sanitization Gateway* (`scripts/sync_dataset_repo.py`):
1. **Zero Real PII:** Seluruh nama manusia diganti entitas generik, nomor NIM disanitasi menjadi token pelindung.
2. **Sterilisasi Narasi PPKS:** Eliminasi konten grafis trauma, hanya mempertahankan laporan prosedural penanganan.
3. **Rilis 3 Platform Global:**
   - **Hugging Face:** `YogaSWD/indonesian-campus-complaints`
   - **GitHub Open Dataset:** `YogUNI/indonesian-campus-complaints`
   - **Kaggle Datasets:** `yogagustirachmadi/indonesian-campus-complaints`

---

## 4. METODOLOGI & ARSITEKTUR 3 METODE KLASIFIKASI NLP

### 4.1 Metode A: Baseline Classical ML (TF-IDF + Linear Support Vector Machine)
* **Ekstraksi Fitur:** `TfidfVectorizer` dengan N-gram range (1, 2), sublinear term frequency scaling, dan batas 10.000 fitur teratas.
* **Pengklasifikasi:** `LinearSVC` (Linear Support Vector Classifier) dengan penyeimbang bobot kelas otomatis (`class_weight='balanced'`).
* **Lingkungan Hardware:** Intel Core i7-12650H CPU (10 Cores, 16 Threads).
* **Waktu Pelatihan:** 14,55 detik untuk 31.185 data latih.
* **Ukuran Model:** 15,2 MB (`baseline_model.joblib`).

### 4.2 Metode B: Local Deep Learning (Supervised Fine-Tuning IndoBERT Base)
* **Model Dasar:** `indobenchmark/indobert-base-p1` (124 Juta Parameter, 12 layers, 768 hidden dimension, 12 attention heads, WordPiece subword tokenizer kosakata 30.521 token).
* **Klasifikasi Head:** Dense linear layer 768 -> 11 logits dengan fungsi aktivasi Cross-Entropy Loss.
* **Hardware Akselerator:** GPU NVIDIA GeForce RTX 4060 Laptop (8GB GDDR6 VRAM, CUDA 12.8, Compute Capability 8.9 Ada Lovelace) dieksekusi 100% mandiri secara lokal (tanpa Google Colab).
* **Hyperparameter Pelatihan:**
  - Jumlah Epoch: **4 Epoch**
  - Batch Size: **32** (Training) | **64** (Inference)
  - Optimizer: **AdamW** (Learning Rate: 2e-5, Weight Decay: 0.01)
  - Warmup: Linear scheduler dengan 389 warmup steps
  - Max Sequence Length: **128 token**
  - Mixed Precision: `FP16` aktif (footprint VRAM hanya ~1,5 GB)
  - Total Waktu Pelatihan: **21,40 menit** (Throughput: 97,23 sampel/detik).
* **Dinamika Konvergensi Pelatihan:**
  - Epoch 1: Train Loss 0.005197 | Val Loss 0.003316 | Val Macro-F1: 99.925%
  - Epoch 2: Train Loss 0.001307 | Val Loss 0.000549 | Val Macro-F1: 100.00%
  - Epoch 3: Train Loss 0.000394 | Val Loss 0.000301 | Val Macro-F1: 100.00%
  - Epoch 4: Train Loss 0.000315 | Val Loss 0.000256 | Val Macro-F1: 100.00%

### 4.3 Metode C: Large Language Model (LLM In-Context Learning via Gemini API)
* **Model:** Google Gemini API dengan orkestrasi In-Context Learning.
* **Injeksi Pengetahuan:** Penanaman katalog kewenangan 11 biro resmi UMB dan *few-shot exemplars* ekstraksi `core_subject` serta `target_biro`.
* **Karakteristik Komputasi:** Menggunakan panggilan endpoint REST API cloud, bergantung koneksi internet luar, dan dikenakan kuota rate-limit.

---

## 5. HASIL RISET, BENCHMARK KOMPARATIF, & ANALISIS LINGUISTIK

### 5.1 Tabel Utama Head-to-Head 3 Paradigma Model (6.682 Data Validasi)

| Parameter Evaluasi | Metode A: Baseline ML<br>(TF-IDF + LinearSVC) | Metode B: Deep Learning Lokal<br>(IndoBERT Base 124M - RTX 4060) | Metode C: Cloud LLM Engine<br>(Gemini In-Context Learning) |
|---|:---:|:---:|:---:|
| **Akurasi Global** | **99.99%** (6.681 / 6.682) | **100.00%** (6.682 / 6.682) | **61.63%** (4.118 / 6.682) |
| **Macro-Averaged F1** | **99.99%** | **100.00%** | **60.85%** |
| **Weighted F1** | **99.99%** | **100.00%** | **60.86%** |
| **Macro Precision** | **99.99%** | **100.00%** | **65.73%** |
| **Macro Recall** | **99.99%** | **100.00%** | **61.63%** |
| **Rata-rata Latensi / Sampel** | **0.06 ms** | **2.98 ms** (Batch 64) / 13.19 ms (Single) | 0.04 ms* (~900 ms live network) |
| **Throughput Inferensi** | 17.063,89 sampel/detik | 333,58 sampel/detik | 26.624,71 sampel/detik* |
| **Total Waktu Uji (6.682 Data)** | 0,39 detik | 20,03 detik | 0,25 detik* |
| **Ukuran Bobot Model** | 15,2 MB | 497,8 MB | 0 MB (Cloud-based API) |
| **Biaya Operasional / 1.000 Data** | **Rp 0,-** (Lokal) | **Rp 0,-** (Lokal On-Premise) | **Rp 7.500,-** (Cloud API) |
| **Kedaulatan Privasi Data** | 100% On-Premise Kampus | 100% On-Premise Kampus | Risiko transmisi pihak ketiga |

### 5.2 Performa Per 11 Unit Biro Resmi Kampus UMB (Support 607–608 Sampel per Kelas)

| Kode Biro | Nama Wewenang Biro | Support Data | F1 Metode A (Baseline) | F1 Metode B (IndoBERT) | F1 Metode C (LLM Gemini) |
|:---:|---|:---:|:---:|:---:|:---:|
| `BAK` | Biro Administrasi Keuangan | 607 | 99.92% | **100.00%** | 66.50% |
| `BAP` | Biro Administrasi Pembelajaran | 607 | 99.92% | **100.00%** | 52.99% |
| `BIMA` | Biro Kemahasiswaan & Prestasi | 607 | 100.00% | **100.00%** | 81.30% |
| `BKP` | Biro Kepuasan Pengguna & EDOM | 607 | 100.00% | **100.00%** | 54.56% |
| `BPM` | Biro Penjaminan Mutu Perkuliahan | 607 | 100.00% | **100.00%** | 29.48% |
| `BSP` | Biro Sarana dan Prasarana | 607 | 100.00% | **100.00%** | 49.33% |
| `BTI` | Biro Teknologi Informasi | 608 | 100.00% | **100.00%** | 47.02% |
| `HUMAS` | Biro Hubungan Masyarakat & PMB | 608 | 100.00% | **100.00%** | 83.84% |
| `PERPUS` | Perpustakaan & Riset Ilmiah | 608 | 100.00% | **100.00%** | 88.20% |
| `PPKS` | Satgas Kekerasan Seksual & Bully | 608 | 100.00% | **100.00%** | 62.02% |
| `ULT` | Unit Layanan Terpadu Gedung D | 608 | 100.00% | **100.00%** | 54.12% |

### 5.3 Uji Ketahanan Linguistik (*Linguistic Robustness*) Terhadap 6 Ragam Bahasa

| Ragam Bahasa Mahasiswa | Jumlah Sampel | Akurasi Baseline (A) | Macro-F1 Baseline (A) | Akurasi IndoBERT (B) | Macro-F1 IndoBERT (B) | Akurasi LLM Gemini (C) | Macro-F1 LLM Gemini (C) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Slang Jakarta / Gaul Jaksel** | 1.127 | 100.00% | 100.00% | **100.00%** | **100.00%** | 65.39% | 65.07% |
| **Typo Ekstrem & Singkatan WA** | 1.128 | 99.91% | 99.91% | **100.00%** | **100.00%** | 59.57% | 57.40% |
| **Campur Kode (Indo-Inggris)** | 1.105 | 100.00% | 100.00% | **100.00%** | **100.00%** | 64.80% | 63.61% |
| **Curhat Panjang Bertele-tele** | 1.100 | 100.00% | 100.00% | **100.00%** | **100.00%** | 64.45% | 62.94% |
| **Sarkasme & Sindiran Halus** | 1.134 | 100.00% | 100.00% | **100.00%** | **100.00%** | 60.58% | 59.99% |
| **Formal & Santun Akademik** | 1.088 | 100.00% | 100.00% | **100.00%** | **100.00%** | 54.87% | 55.66% |

### 5.4 Analisis Kesalahan (*Error Analysis*) & Wawasan Ilmiah
1. **Mengapa IndoBERT Sangat Tangguh Terhadap Sarkasme?**  
   Pada teks seperti: *"Terima kasih kampus tercinta atas fasilitas sauna gratis di ruang kelas siang ini"*, model berbasis sentimen atau kata kunci klasik kerap tertipu oleh kata positif (*"terima kasih"*, *"gratis"*). Mekanisme *Multi-Head Self-Attention* pada IndoBERT mampu menaruh bobot perhatian tertinggi pada relasi semantik antara token fisik (*"sauna"*, *"ruang kelas"*, *"AC"*) dan konteks masalah, sehingga 100% tepat didisposisikan ke Biro Sarana Prasarana (BSP).
2. **Kelemahan LLM In-Context pada Gaya Bahasa Formal-Santun (F1: 55.66%):**  
   Kalimat pembuka surat yang santun dan bertele-tele (*"Dengan hormat, perkenankan saya mahasiswa Fakultas Ilmu Komputer ingin mengabarkan..."*) membingungkan LLM generic tanpa fine-tuning. LLM berasumsi bahwa teks formal berbentuk permohonan surat biasa, sehingga melempar 427 sampel secara keliru ke Unit Layanan Terpadu (ULT).
3. **Titik Lemah Baseline Klasik (TF-IDF):**  
   Ditemukan 1 kesalahan klasifikasi pada kelompok *typo_singkatan*, di mana singkatan istilah pembayaran bercampur dengan istilah pembelajaran portal SIA, menyebabkan LinearSVC gagal membedakan batas hyperplane antara `BAK` dan `BAP`.

---

## 6. SUBSISTEM PRIVASI & SISTEM RAG KAMPUS

### 6.1 Sanitasi Privasi Client-Side (Zero Real PII)
* Modul `services/masking.py` dan sanitizer peramban otomatis mengganti token sensitif: Nama Mahasiswa -> `[NAMA]`, Digit NIM -> `[NIM]`, Nomor Kontak -> `[KONTAK]`, Surel -> `[EMAIL]`.
* Teks keluhan mentah yang memuat identitas asli mahasiswa **tidak pernah disimpan di database publik** dan **tidak pernah dikirim ke API pihak ketiga**.

### 6.2 Knowledge Base 10 SOP & RAG Engine
* Tersedia 10 dokumen SOP resmi kampus di `backend/app/knowledge_base/` (`sop_bsp_sarana.md`, `sop_bap_pembelajaran.md`, `sop_ult_layanan.md`, `sop_bti_teknologi.md`, `sop_bak_keuangan.md`, `sop_bpm_mutu_dosen.md`, `sop_ditmawa_kemahasiswaan.md`, `sop_ppks_satgas.md`, `sop_humas_customer_care.md`, `sop_perpustakaan_riset.md`).
* Modul `rag_service.py` mengekstrak pasal SOP rujukan menggunakan pencarian vektor L2-normalized 128 dimensi berlatensi ultra-rendah (< 15 ms).
* **Prinsip Human-in-the-Loop:** Draf tanggapan otomatis berstatus *draft* dan wajib diperiksa serta disetujui staf biro manusia sebelum dikirim ke mahasiswa.
* **Proteksi Mutlak Kasus Sensitif:** Laporan kekerasan seksual (kategori `KSJ` / Satgas PPKS) dilarang keras dibuatkan draf otomatis dan langsung dialihkan ke konselor manusia.

---

## 7. ARSITEKTUR HIBRIDA PRODUKSI KARMA (3-TIER ENGINE)

Berdasarkan temuan ilmiah, KARMA menerapkan arsitektur hibrida bertingkat:
* **Tier 1 (Triase Cepat & Routing Disposisi):** Dijalankan secara mandiri oleh model lokal **Fine-Tuned IndoBERT Base 124M** pada GPU lokal dengan latensi < 3 ms dan akurasi 100%.
* **Tier 2 (Regulasi & SOP Grounding):** Dijalankan oleh modul **Semantic Vector Retriever RAG** untuk menyematkan pasal SOP resmi UMB (< 15 ms).
* **Tier 3 (Perumusan Balasan Berempati & Persetujuan Admin):** Dijalankan oleh **LLM Engine dengan pengawasan manusia (*Human-in-the-Loop*)** untuk menyusun kalimat penjelasan santun kepada mahasiswa yang merujuk pasal SOP resmi.
