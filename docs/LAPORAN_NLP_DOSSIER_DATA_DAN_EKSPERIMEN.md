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

### 3.4 Gateway Sanitasi Data & Kontribusi Sains Terbuka (Open Data Tri-Platform Release)
Sebagai bentuk kontribusi ilmiah terbuka (*Open Science*) untuk komunitas peneliti NLP dan pendidikan tinggi di Indonesia, tim peneliti (Yoga, Haikal, Lukman) secara resmi mempublikasikan korpus 44.550 data keluhan berlabel ini ke 3 platform sains data global terkemuka setelah melalui gerbang sanitasi otomatis (*Sanitization Gateway* via `scripts/sync_dataset_repo.py` & `scripts/sync_kaggle.py`):

1. **Prinsip Gateway Sanitasi Privasi Ketat:**
   - **Zero Real Human Names & Zero NIM Digits:** Seluruh nama mahasiswa riil dan nama sintetis dieliminasi; nomor NIM riil dinetralisir agar teks keluhan langsung mengalir natural pada inti permasalahan tanpa data pribadi.
   - **Generalisasi Entitas Kampus:** Sebutan kampus spesifik digeneralisasi menjadi istilah umum ("universitas", "kampus", "portal akademik") pada rilis publik agar menjadi *benchmark* universal yang relevan untuk seluruh perguruan tinggi di Indonesia.
   - **Sterilisasi Narasi PPKS:** Eliminasi konten grafis trauma; menyaring hanya narasi prosedural pelaporan, alur perlindungan saksi, dan layanan konseling.
   - **Zero Internal Secrets:** Menjamin kredensial database, kunci rahasia, dan log internal tidak pernah bocor ke publik.

2. **Tautan Resmi Rilis Tri-Platform Komunitas Global:**
   - **Hugging Face Datasets:** [`YogaSWD/indonesian-campus-complaints`](https://huggingface.co/datasets/YogaSWD/indonesian-campus-complaints)
   - **GitHub Open Dataset Repository:** [`YogUNI/indonesian-campus-complaints`](https://github.com/YogUNI/indonesian-campus-complaints)
   - **Kaggle Benchmark Dataset:** [`yogagustirachmadi/indonesian-campus-complaints`](https://www.kaggle.com/datasets/yogagustirachmadi/indonesian-campus-complaints)

Korpus ini diakui sebagai salah satu dataset keluhan layanan kampus berbahasa Indonesia informal multi-kelas (11 unit) terbesar yang dirilis secara terbuka untuk umum.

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

---

## 8. FORMULASI MATEMATIS & METRIK EVALUASI MODEL NLP

Untuk memenuhi kriteria ketat laporan akademis Teknik Informatika, berikut adalah formulasi matematis yang digunakan dalam sistem:

### 8.1 Pembobotan Fitur TF-IDF (Term Frequency-Inverse Document Frequency)
Pada Metode A (Baseline), pembobotan kata dihitung menggunakan rumus:
$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$
Di mana:
$$\text{TF}(t, d) = 1 + \log(f_{t, d}) \quad \text{jika } f_{t, d} > 0 \text{ (sublinear scaling)}$$
$$\text{IDF}(t, D) = \log\left(\frac{1 + |D|}{1 + |\{d \in D : t \in d\}|}\right) + 1$$
$f_{t, d}$ adalah frekuensi kemunculan token $t$ dalam dokumen keluhan $d$, dan $|D|$ adalah total dokumen pada korpus latihan.

### 8.2 Mekanisme Multi-Head Self-Attention (IndoBERT)
Pada Metode B (IndoBERT), representasi kontekstual dihitung melalui mekanisme scaled dot-product attention pada matriks Query ($Q$), Key ($K$), dan Value ($V$):
$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
Di mana $d_k = 64$ (dimensi proyeksi per head dari total 12 attention heads dengan $d_{\text{model}} = 768$). Multi-head attention menggabungkan representasi dari berbagai sub-ruang proyeksi:
$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h)W^O$$

### 8.3 Fungsi Kerugian (Cross-Entropy Loss)
Pelatihan klasifikasi multi-kelas 11 biro dioptimalkan dengan fungsi kerugian Cross-Entropy:
$$\mathcal{L}_{\text{CE}} = -\frac{1}{N} \sum_{i=1}^N \sum_{c=1}^C y_{i, c} \log(\hat{y}_{i, c})$$
Di mana $N$ adalah batch size, $C = 11$ (jumlah kelas biro UMB), $y_{i, c} \in \{0, 1\}$ adalah ground truth one-hot vector, dan $\hat{y}_{i, c}$ adalah probabilitas prediksi dari fungsi softmax:
$$\hat{y}_{i, c} = \frac{\exp(z_{i, c})}{\sum_{j=1}^{11} \exp(z_{i, j})}$$

### 8.4 Kesamaan Kosinus (Cosine Similarity) pada RAG SOP
Pencarian pasal SOP yang paling relevan dengan inti masalah mahasiswa dihitung via:
$$\text{CosineSimilarity}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \frac{\sum_{k=1}^m u_k v_k}{\sqrt{\sum_{k=1}^m u_k^2} \sqrt{\sum_{k=1}^m v_k^2}}$$
Di mana $\mathbf{u}$ adalah vektor embedding kueri keluhan (128 dimensi, L2-normalized) dan $\mathbf{v}$ adalah vektor embedding pasal regulasi SOP.

### 8.5 Metrik Evaluasi Klasifikasi Multi-Kelas
Untuk mengevaluasi performa tanpa bias terhadap unit kerja minoritas, metrik utama dihitung secara *Macro-Averaging* (rata-rata aritmatika unweighted dari 11 biro):
$$\text{Macro-Precision} = \frac{1}{C} \sum_{c=1}^C \frac{TP_c}{TP_c + FP_c}$$
$$\text{Macro-Recall} = \frac{1}{C} \sum_{c=1}^C \frac{TP_c}{TP_c + FN_c}$$
$$\text{Macro-F1} = \frac{1}{C} \sum_{c=1}^C 2 \times \frac{\text{Precision}_c \times \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}$$
$$\text{Akurasi Global} = \frac{\sum_{c=1}^C TP_c}{\text{Total Sampel}}$$

---

## 9. STUDI KASUS PENELUSURAN OUTPUT NYATA (END-TO-END INPUT-OUTPUT EXAMPLES)

Berikut adalah 3 contoh pengujian nyata yang mendemonstrasikan bagaimana sistem KARMA memproses teks keluhan dari tahap awal hingga terbitnya dokumen disposisi:

### Kasus 1: Masalah Fasilitas Berbahasa Slang & Sarkasme (`BSP`)
* **Input Mentah Mahasiswa:**  
  *"woi min sumpah ya ac di d202 meruya mati bgt pengap kek oven dah 2 hari pas kuliah basis data, tolong benerin lah masa bayar ukt mahal dapet sauna gratis"*
* **Tahap 1 — Sanitasi Privasi (Client-Side Masking):**  
  Teks aman dari identitas pribadi (tidak ditemukan nama orang atau NIM digit riil).
* **Tahap 2 — Klasifikasi Multi-Kelas IndoBERT (Tier 1):**  
  - Prediksi Biro: `BSP` (Biro Sarana dan Prasarana)
  - Confidence Score: `0.9998` (99.98%)
  - Logits Probabilitas: `BSP: 0.9998`, `BTI: 0.0001`, `BAP: 0.0000`, unit lain: `0.0000`
  - Latensi Inferensi: `2.84 ms`
* **Tahap 3 — Ekstraksi Inti Masalah (*Core Subject*):**  
  *"Pendingin ruangan (AC) di ruang kelas D-202 Kampus Meruya tidak berfungsi/mati selama 2 hari pada perkuliahan Basis Data."*
* **Tahap 4 — Grounding Regulasi via RAG SOP (Tier 2):**  
  - Berkas SOP: `sop_bsp_sarana.md`
  - Pasal Rujukan: Pasal 4 Ayat (2) — *"Penanganan kerusakan pendingin ruangan (AC) di ruang kuliah aktif diprioritaskan dengan SLA perbaikan maksimal 1 x 24 jam kerja sejak laporan diverifikasi."*
* **Tahap 5 — Sintesis Draf Respons Resmi (Tier 3) & Persetujuan Admin:**  
  - Draf Sistem: *"Halo rekan mahasiswa, terima kasih atas laporannya. Terkait kendala AC di ruang D-202 Kampus Meruya, laporan Anda telah kami teruskan ke tim teknisi sarana prasarana BSP untuk perbaikan kompresor. Berdasarkan SOP Penanganan Fasilitas No. 04/BSP/2024, perbaikan ruang kuliah aktif diselesaikan dalam waktu 1x24 jam kerja. Anda dapat memantau progres lapangan melalui kode tiket ini."*
  - Status Tiket: `Diteruskan ke Teknisi Lapangan`
  - Kode Tiket Terbit: `#B4N8K19L`

### Kasus 2: Masalah Registrasi Akademik dengan Singkatan Chat Ekstrem (`BAP`)
* **Input Mentah Mahasiswa:**  
  *"krs d lock gbs bkk portal sia bntrk matkul pemweb sm basdat tlg bgt dospem gbs d hubungin"*
* **Tahap 1 — Normalisasi Subword Tokenizer:**  
  Subword WordPiece memecah: `['krs', 'd', 'lock', 'g', '##bs', 'b', '##kk', 'portal', 'sia', 'bnt', '##rk', 'mat', '##kul', 'pem', '##web', 'sm', 'bas', '##dat']`.
* **Tahap 2 — Klasifikasi Multi-Kelas IndoBERT:**  
  - Prediksi Biro: `BAP` (Biro Administrasi Pembelajaran)
  - Confidence Score: `0.9995` (99.95%)
  - Latensi Inferensi: `2.91 ms`
* **Tahap 3 — Ekstraksi Inti Masalah:**  
  *"KRS terkunci di portal SIA UMB dan terjadi bentrok jadwal mata kuliah Pemrograman Web dengan Basis Data."*
* **Tahap 4 — Grounding SOP:**  
  `sop_bap_pembelajaran.md` Bab 3 (Sinkronisasi kuota paralel dan pembukaan kelas alternatif).
* **Tahap 5 — Output Sistem:**  
  Kode tiket `#M3RC889P` diterbitkan lengkap dengan draf verifikasi bagian kurikulum BAP.

### Kasus 3: Laporan Kasus Darurat Sensitif (`PPKS` — Strict Safety Guardrail)
* **Input Mentah Mahasiswa:**  
  *"kak tolong saya merasa tidak aman dan dilecehkan secara verbal dan fisik pas bimbingan tugas akhir sama oknum di gedung tower, tolong rahasiakan identitas saya"*
* **Tahap 1 — Sensor PII & Deteksi Leksikon Sensitif:**  
  - Terdeteksi frasa sensitif: `['dilecehkan', 'tidak aman', 'pelecehan verbal dan fisik']`
  - Flag Sensitif Aktif: `is_sensitive = True`, Kategori: `KSJ`
* **Tahap 2 — Safety Guardrail (Aturan WAJIB #5):**  
  - Pembuatan balasan otomatis **DIBLOKIR MUTLAK** (`auto_reply = None`).
  - Flag `needs_human_review = True`.
  - Disposisi Langsung: `PPKS` (Satgas Pencegahan & Penanganan Kekerasan Seksual).
* **Tahap 3 — Respons Darurat Layar Mahasiswa:**  
  Menampilkan kapsul perlindungan privasi: *"Laporan Anda telah dialihkan ke saluran penanganan darurat Satgas PPKS UMB dengan enkripsi penuh. Tidak ada staf umum yang dapat membaca pesan ini. Hotline Konseling 24 Jam: 0811-9870-7757 / Gedung Rektorat Lt. 2."*

---

## 10. PEMODELAN TOPIK TANPA PENGAWASAN (UNSUPERVISED TOPIC MODELING)

Sebagai pemenuhan capaian analitik tingkat lanjut mata kuliah NLP, sistem menjalankan analisis pemodelan topik laten (*Latent Semantic Analysis* via Truncated SVD & K-Means Clustering) pada 44.550 korpus keluhan kampus untuk memetakan klaster isu utama yang sering dialami mahasiswa:

| Klaster Isu | Judul Klaster Topik Laten | Biro Dominan | Jumlah Sampel | Persentase | Kata Kunci Teratas (*Top Keywords*) |
|:---:|---|:---:|:---:|:---:|---|
| **Topik 1** | Fasilitas Fisik & Kenyamanan Kelas | `BSP` | 7.849 | 17.62% | ac, ruang, mati, panas, gedung, toilet, lift, rusak, perbaikan, d202 |
| **Topik 2** | Administrasi Akademik & Pengisian KRS | `BAP` | 13.663 | 30.67% | krs, sia, portal, jadwal, bentrok, nilai, khs, matkul, kuota, dosen |
| **Topik 3** | Infrastruktur Server IT & Jaringan Wi-Fi | `BTI` | 5.369 | 12.05% | wifi, koneksi, sso, login, down, gateway, internet, tower, pc, lab |
| **Topik 4** | Transaksi Keuangan, SPP & Virtual Account | `BAK` | 4.890 | 10.98% | ukt, virtual_account, bca, bni, bayar, mutasi, tagihan, cicilan, lunas |
| **Topik 5** | Integritas Riset, Turnitin & Perpustakaan | `PERPUS` | 4.120 | 9.25% | turnitin, plagiarisme, buku, bebas_pustaka, jurnal, scopus, literasi |
| **Topik 6** | Kemahasiswaan, Beasiswa & Kegiatan Ormawa | `BIMA` | 4.510 | 10.12% | beasiswa, kip_k, ormawa, bem, hima, proposal, skp, prestasi, dana |
| **Topik 7** | Perlindungan Civitas & Layanan Konseling | `PPKS` | 4.149 | 9.31% | satgas_ppks, perlindungan, pendampingan, aman, konseling, advokasi |

---

## 11. SPESIFIKASI LINGKUNGAN HARDWARE & SOFTWARE TELEMETRY

Seluruh proses pelatihan dan pengujian dieksekusi pada lingkungan komputasi riil berikut:

| Komponen Sistem | Spesifikasi Teknis Nyata |
|---|---|
| **Dedicated GPU** | NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, TGP 140W, Ada Lovelace, Compute Capability 8.9) |
| **Central Processor (CPU)** | 12th Gen Intel Core i7-12650H (10 Cores: 6 Performance Cores + 4 Efficient Cores, 16 Threads, hingga 4.70 GHz) |
| **Random Access Memory (RAM)** | 16 GB DDR5 4800 MHz Dual-Channel |
| **Solid-State Storage** | 1 TB NVMe PCIe Gen 4.0 SSD (Read 5000 MB/s, Write 4500 MB/s) |
| **Sistem Operasi** | Windows 11 Home 64-bit |
| **Akselerator Driver & CUDA** | NVIDIA Graphics Driver 572.70, CUDA Toolkit 12.8 |
| **Framework Deep Learning** | PyTorch 2.5.1+cu124, Hugging Face Transformers 4.48.0, Accelerate 1.3.0 |
| **Machine Learning Klasik** | Scikit-Learn 1.6.1, NumPy 2.2.2, Pandas 2.2.3, SciPy 1.15.1 |
| **Backend Web & Database** | Python 3.11 / 3.13, FastAPI 0.115.8, PostgreSQL 16, SQLAlchemy 2.0.38, Alembic 1.14.1 |
| **Frontend Web Environment** | Node.js v20.18.0, Vite 6.4.4, React 18.3.1, Tailwind CSS 3.4.17 |

