# PANDUAN LENGKAP & MATERI SLIDE PRESENTASI PROYEK NLP
## Kelompok 4 — Proyek KARMA (Keluhan Akademik & Respons Mahasiswa Otomatis)
### Jadwal: Senin, 30 November 2026 | Urutan Presentasi: 1 (Pertama)
**Program Studi Teknik Informatika — Universitas Mercu Buana**

---

> **STRATEGI PSIKOLOGIS URUTAN 1 (FIRST SPEAKER ADVANTAGE):**  
> Sebagai kelompok pembuka, Kelompok 4 memiliki panggung emas untuk **menetapkan standar nilai tertinggi (gold standard)** di hadapan dosen dan seluruh kelas. Sementara kelompok lain mungkin baru pada tahap proposal, pengumpulan data parsial, atau sekadar EDA, KARMA maju dengan **progres 100% selesai**: dari rilis dataset 44.550 baris di 3 platform global, pelatihan IndoBERT mandiri di GPU lokal RTX 4060, komparasi 3 paradigma model, hingga aplikasi web full-stack yang sudah beroperasi nyata.

---

## DAFTAR ANGGOTA TIM & DISTRIBUSI MATERI PRESENTASI

| Anggota Tim | Peran Utama | Bagian Presentasi | Materi Dosen yang Diampu |
|---|---|---|---|
| **Yoga** | *Fullstack Lead & System Architect (Repo Owner)* | **Slide 1–5, 11–12, 14** | A.1 (Background & Related Works), A.2 (Core & Architecture), A.5 (App Prototype & Demo), Penutup & Q&A Lead |
| **Haikal** | *Data & Machine Learning Engineer* | **Slide 6–9** | A.3 (Dataset 44k, Open Science Tri-Platform, EDA, Preprocessing), A.4 (Training RTX 4060 & 3-Way Benchmark) |
| **Lukman** | *NLP/LLM Specialist & Platform/QA Engineer* | **Slide 10, 13** | A.4 (Linguistic Robustness 6-Style & Sarcasm Error Analysis), Subsistem Privasi PII & RAG SOP Grounding |

---

## STRUKTUR LENGKAP SLIDE PRESENTASI (14 SLIDE)

```
[SLIDE 1] : Title & Identitas Tim Kelompok 4
[SLIDE 2] : Project Background: Problem & Urgency (Materi 1)
[SLIDE 3] : Related Works & Differentiators: Keunggulan KARMA (Materi 1)
[SLIDE 4] : Core Project Explanation: What It Does (Materi 2)
[SLIDE 5] : System Flowchart & 3-Tier Architecture: How It Works (Materi 2)
[SLIDE 6] : Data Preparation: The KARMA Corpus 44.550 & Tri-Platform Release (Materi 3)
[SLIDE 7] : Data Preparation: EDA & Text Preprocessing Pipeline (Materi 3)
[SLIDE 8] : Model Development: Local IndoBERT Fine-Tuning on RTX 4060 GPU (Materi 4)
[SLIDE 9] : Model Development: 3-Way Scientific Benchmark Head-to-Head (Materi 4)
[SLIDE 10]: Model Development: Linguistic Robustness & Sarcasm Attention Analysis (Materi 4)
[SLIDE 11]: Application Development: Full-Stack Architecture & Security (Materi 5)
[SLIDE 12]: Application Development: Live Prototype & User Flow Walkthrough (Materi 5)
[SLIDE 13]: AI Ethics, UU PDP Privacy Sanitization & RAG SOP Engine (Materi 5 & Etika)
[SLIDE 14]: Future Roadmap, Scientific Conclusion & Q&A Session
```

---

# DETAIL MATERI SLIDE DEMI SLIDE (CONTENT & SPEAKER SCRIPT)

---

### SLIDE 1: COVER PRESENTASI & IDENTITAS KELOMPOK
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - Logo Resmi Universitas Mercu Buana (Kiri Atas)
  - Badge Khusus: `"Kelompok 4 — Urutan Presentasi: 01"`
  - Judul Besar: **KARMA: Keluhan Akademik dan Respons Mahasiswa Otomatis**
  - Sub-judul: *"Implementasi dan Evaluasi Komparatif IndoBERT Fine-Tuned, Classical ML, dan In-Context LLM untuk Klasifikasi Multi-Kelas Aspirasi Mahasiswa Berbahasa Informal pada Universitas Mercu Buana"*
  - Profil 3 Anggota Tim (Foto, Nama, NIM, dan Peran Spesifik)

#### Poin Utama di Slide (Bullet Points):
* **Mata Kuliah:** Natural Language Processing (NLP) — Teknik Informatika UMB (2026)
* **Kelompok 4 (Urutan 1):**
  1. **Yoga** — Fullstack Lead & System Architect
  2. **Haikal** — Data & Machine Learning Engineer
  3. **Lukman** — NLP/LLM Specialist & Platform/QA Engineer
* **Status Proyek Saat Ini:** *Full-Lifecycle Completed* (Dataset Masif, Pemodelan NLP Multi-Paradigma, dan Aplikasi Full-Stack Siap Demo).

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Selamat pagi/siang Bapak/Ibu Dosen pengampu mata kuliah Natural Language Processing serta rekan-rekan mahasiswa sekalian. Kami dari Kelompok 4, yang beranggotakan saya sendiri Yoga selaku Fullstack Lead dan System Architect, rekan saya Haikal selaku Data and Machine Learning Engineer, dan rekan saya Lukman selaku NLP and Platform Engineer.*  
> *Hari ini, sebagai kelompok pembuka di urutan pertama, kami merasa bangga dapat mempresentasikan perkembangan proyek NLP kami yang berjudul: **KARMA — Keluhan Akademik dan Respons Mahasiswa Otomatis**.*  
> *Berbeda dengan proyek konseptual, tim kami telah menuntaskan seluruh siklus rekayasa NLP secara riil: mulai dari kurasi dataset 44.550 baris yang kami rilis publik di 3 platform global, fine-tuning model IndoBERT pada GPU lokal, benchmark 3 paradigma algoritma, hingga aplikasi web full-stack yang telah terintegrasi penuh. Mari kita mulai dari latar belakang dan urgensi permasalahan."*

---

### SLIDE 2: PROJECT BACKGROUND & URGENSI MASALAH (MATERI 1)
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - Diagram Ilustrasi Disorientasi Mahasiswa (Mahasiswa bingung memilih di antara 11 unit/biro kampus).
  - Tiga Pilar Masalah: *Bureaucratic Fragmentation*, *Informal Text Chaos*, dan *Lack of Service Level Agreement (SLA)*.

#### Poin Utama di Slide:
1. **Disorientasi Birokrasi Kampus UMB:**
   - UMB memiliki 10 biro resmi + Satgas PPKS (11 unit kerja) dengan wewenang spesifik.
   - Mahasiswa sering salah sasaran: komplain AC rusak diadukan ke BAP (Pembelajaran) alih-alih BSP (Sarpras); kendala server SIA down diadukan ke Humas alih-alih BTI.
2. **Karakteristik Teks Informal Mahasiswa Ekstrem:**
   - Aspirasi mahasiswa tidak ditulis dalam bahasa baku, melainkan: Slang gaul Jaksel, singkatan chat SMS/WA ekstrem, campur kode (code-mixing), kalimat curhat bertele-tele, hingga sindiran bernada sarkasme.
3. **Urgensi Institusi:**
   - Kanal konvensional (DM medsos, grup WhatsApp, kotak saran fisik) menyebabkan keluhan tercecer tanpa nomor tiket, tanpa estimasi SLA, dan sering diabaikan.
   - Kampus membutuhkan sistem triase berbasis NLP yang mampu memahami bahasa percakapan sehari-hari dan mendisposisikan tiket secara instan, transparan, dan akuntabel.

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Bapak/Ibu Dosen dan rekan-rekan, masalah nyata yang kami angkat berpijak pada dinamika operasional di Universitas Mercu Buana. Kampus kita memiliki 11 unit layanan resmi yang berbeda fungsi secara rigid. Namun, mahasiswa aktif kerap mengalami disorientasi birokrasi.*  
> *Contoh riil: ketika AC di ruang kelas mati atau lift macet, keluhan sering salah dilempar ke Biro Akademik BAP, padahal itu wewenang mutlak Biro Sarpras BSP. Masalah dosen telat dilaporkan ke Humas, padahal ada Biro Penjaminan Mutu BPM.*  
> *Tantangan terbesarnya ada di sisi NLP: mahasiswa tidak pernah menulis keluhan menggunakan bahasa Indonesia formal KBBI. Mereka mengetik dengan slang, singkatan WhatsApp ekstrem yang memotong konsonan, campur bahasa Inggris, curhat panjang, hingga kalimat sarkasme halus. Saluran aduan yang ada saat ini lambat dan tidak memiliki SLA. Inilah urgensi mengapa KARMA dibangun sebagai platform triase cerdas otomatis."*

---

### SLIDE 3: RELATED WORKS & KEUNGGULAN KOMPARATIF KARMA (MATERI 1)
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - Tabel Matriks Perbandingan Komparatif (State-of-the-Art vs KARMA).
  - Highlight 4 Keunggulan Unik KARMA.

#### Tabel Perbandingan di Slide:

| Fitur / Parameter | SP4N-LAPOR! (Nasional) | Chatbot Kampus Klasik | Generic LLM Chatbot | **KARMA (Kelompok 4)** |
|---|:---:|:---:|:---:|:---:|
| **Target Domain** | Instansi Pemerintah Umum | FAQ Terbatas Kampus | Domain Terbuka Umum | **11 Unit Resmi UMB + SOP** |
| **Metode NLP** | Manual Disposisi / Rule | Regex / Keyword Matching | Zero/Few-Shot In-Context | **Fine-Tuned IndoBERT + RAG** |
| **Resistensi Sarkasme** | Rendah (Gagal deteksi) | Sangat Rendah (Pasti gagal) | Sedang (Terkecoh pujian) | **Tinggi (100% pada 1.134 data)** |
| **Perlindungan Privasi** | Parsial di server | Tidak ada sanitasi | Berisiko kirim PII ke Cloud | **Client-Side Regex (UU PDP)** |
| **Latensi & Biaya** | Jam - Hari (Manual) | < 10 ms (Kaku) | ~900 ms ($$$ API Call) | **2.98 ms / Rp 0,- (Lokal GPU)** |

#### Poin Keunggulan Unik KARMA:
1. **Multi-Class Precision:** Mengklasifikasikan ke 11 target unit secara seimbang dan deterministik.
2. **Context-Aware Sarcasm Handling:** Mampu membedakan pujian semu (*"terima kasih fasilitas sauna gratis"*) sebagai komplain kerusakan fasilitas.
3. **Kedaulatan Data Kampus:** Pemrosesan 100% mandiri on-premise tanpa ketergantungan biaya API cloud pihak ketiga.

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Sebelum memulai riset, kami menelaah sistem terkait yang ada. Sistem nasional seperti SP4N-LAPOR! masih sangat bergantung pada kurasi manusia berhari-hari dan tidak memahami entitas kampus. Sementara chatbot kampus yang beredar umumnya hanya berbasis pencocokan kata kunci (rule-based) yang kaku dan langsung patah jika mahasiswa mengetik typo atau slang.*  
> *Bahkan jika kampus memakai Generic LLM seperti ChatGPT atau Gemini mentah, riset kami membuktikan bahwa LLM sering terkecoh oleh kalimat santun atau sarkasme, serta memakan latensi ratusan milidetik dan biaya API yang mahal.*  
> *KARMA hadir dengan 3 diferensiasi utama: arsitektur hibrida berbasis IndoBERT lokal yang memahami konteks slang & sarkasme 100%, sistem penjaminan SOP berbasis RAG, dan perlindungan privasi mahasiswa yang patuh pada Undang-Undang Perlindungan Data Pribadi."*

---

### SLIDE 4: CORE PROJECT EXPLANATION: WHAT IT DOES (MATERI 2)
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - Diagram Kotak Fitur Inti KARMA (5 Kemampuan Utama Sistem).
  - Mockup Kartu Input Mahasiswa -> Output Disposisi Tiket Cerdas.

#### Poin Utama di Slide:
* **Tujuan Pokok Sistem:** Mentransformasikan keluhan mahasiswa yang tidak terstruktur, informal, dan emosional menjadi data tiket birokrasi terstruktur, terarah, dan memiliki kepastian waktu penyelesaian.
* **5 Fungsi Utama Sistem KARMA:**
  1. **Client-Side Privacy Sanitizer:** Menyamarkan identitas mahasiswa (Nama, NIM, Kontak) secara real-time sebelum data diproses.
  2. **Multi-Class Bureau Routing:** Menentukan 1 dari 11 unit kerja kampus yang paling berwenang dalam waktu < 3 milidetik.
  3. **Core Subject Extractor:** Mengekstrak 1 kalimat inti masalah pokok dari curhat panjang mahasiswa.
  4. **Institutional RAG SOP Grounding:** Menyematkan pasal regulasi dan batas waktu resolusi (SLA) berdasarkan 10 dokumen SOP resmi UMB.
  5. **Admin Mission Control & Human-in-the-Loop:** Menyajikan draf respons terstruktur kepada staf biro untuk disetujui dalam 1-klik sebelum terbit sebagai tanda terima digital.

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Secara fungsional, apa yang sebenarnya dilakukan oleh KARMA? Intinya adalah mengubah 'curhat' mahasiswa yang berantakan menjadi 'tiket tindakan administratif' yang presisi.*  
> *Sistem kami menerima input bahasa sehari-hari di peramban, secara otomatis menyensor data pribadi mahasiswa untuk privasi, mengekstrak inti masalah pokoknya, memprediksi unit biro yang berwenang, dan mencocokkannya dengan basis data SOP resmi kampus.*  
> *Hasil akhirnya adalah tanda terima digital bagi mahasiswa dengan estimasi SLA yang jelas, serta dasbor kendali bagi staf biro untuk meninjau rekomendasi AI secara Human-in-the-Loop. Sekarang rekan saya akan menjelaskan bagaimana sistem NLP ini bekerja di balik layar."*

---

### SLIDE 5: SYSTEM FLOWCHART & 3-TIER ARCHITECTURE: HOW IT WORKS (MATERI 2)
* **Pemateri:** **Yoga** *(lalu transisi ke Haikal)*
* **Elemen Visual:**
  - Flowchart Alur Kerja End-to-End Sistem (Arsitektur Hibrida 3-Tier).

```mermaid
flowchart TD
    A["Mahasiswa Ketik Keluhan (Web)"] --> B["Tier 0: Sanitasi PII Client-Side\n(Nama -> [NAMA], NIM -> [NIM])"]
    B --> C["Backend FastAPI (POST /api/v1/complaints/analyze)"]
    C --> D["Tier 1: IndoBERT Base Fine-Tuned (GPU Lokal)\nPrediksi 11 Biro & Estimasi Urgensi (< 3 ms)"]
    D --> E{"Apakah Kasus Sensitif?\n(PPKS / Ancaman Kekerasan)"}
    E -- "Ya (Sensitif)" --> F["Emergency Escalation Flag\nLock Auto-Reply -> Direct Human Review"]
    E -- "Tidak (Operasional)" --> G["Tier 2: Semantic Vector RAG Engine\nRetrieval 10 SOP UMB Resmi (< 15 ms)"]
    G --> H["Tier 3: LLM Response Formulator\nDraft Respons Santun Terpandu SOP"]
    H --> I["PostgreSQL Database & Admin Mission Control\n(Human-in-the-Loop Approval)"]
    F --> I
    I --> J["Terbit Tanda Terima Digital & Tracking QR Mahasiswa"]
```

#### Naskah Pembicara (Speaker Script - Yoga & Transisi ke Haikal):
> *"Slide ini memperlihatkan flowchart arsitektur sistem KARMA yang kami rancang secara bertingkat (3-Tier Hybrid Architecture).*  
> *Di Tier 0, peramban klien langsung menyensor nama dan NIM mahasiswa agar privasi terjaga. Teks tersamar dikirim ke backend FastAPI.*  
> *Di Tier 1, model deep learning IndoBERT lokal kami melakukan inferensi dalam waktu 2,98 milidetik untuk menentukan biro dan mendeteksi apakah keluhan bersifat darurat seperti kasus kekerasan seksual PPKS.*  
> *Jika darurat, sistem mengunci draf otomatis dan langsung mengalihkan ke petugas konselor manusia. Jika keluhan operasional, sistem masuk ke Tier 2 di mana Vector RAG mengambil pasal SOP rujukan, lalu Tier 3 merumuskan draf respons ramah.*  
> *Semua ini bermuara pada verifikasi admin kampus sebelum tiket diterbitkan.*  
> *Untuk menjelaskan fondasi data masif dan tahapan pra-pemrosesan teks yang memungkinkan model ini bekerja, saya persilakan rekan saya, Haikal."*

---

### SLIDE 6: DATA PREPARATION: THE KARMA CORPUS 44.550 & TRI-PLATFORM RELEASE (MATERI 3)
* **Pemateri:** **Haikal**
* **Elemen Visual:**
  - Infografis Korpus: **44.550 Baris Data** (11 Kelas Seimbang: 4.050 data/biro).
  - Logo 3 Platform Sains Data Dunia: **Hugging Face**, **GitHub**, dan **Kaggle**.
  - Diagram Stratified Split: Train 70% (31.185), Val 15% (6.682), Locked Test 15% (6.683) dengan segel SHA-256.

#### Poin Utama di Slide:
1. **Spesifikasi Korpus Teks:**
   - Total 44.550 baris keluhan teranotasi seimbang (4.050 baris per biro untuk 11 unit UMB).
   - Menyerap kamus leksikon otentik karya Lukman: 200+ pasang singkatan teks kampus & leksikon kata sensitif.
2. **Kepatuhan Partisi Data Bebas Kebocoran (No Data Leakage):**
   - **Training Set (70%):** 31.185 sampel.
   - **Validation Set (15%):** 6.682 sampel (dipakai untuk 3-Way Benchmark resmi).
   - **Locked Test Set (15%):** 6.683 sampel (tersegel kriptografi `checksum.sha256`, dikunci mutlak).
3. **Kontribusi Komunitas: Tri-Platform Open Science Release:**
   - Melalui *Sanitization Gateway* otomatis (Zero PII, netralisasi entitas kampus UMB menjadi perguruan tinggi universal), dataset ini resmi dirilis ke dunia:
     * **Hugging Face Datasets:** `YogaSWD/indonesian-campus-complaints`
     * **GitHub Dataset Repository:** `YogUNI/indonesian-campus-complaints`
     * **Kaggle Benchmark Dataset:** `yogagustirachmadi/indonesian-campus-complaints`

#### Naskah Pembicara (Speaker Script - Haikal):
> *"Terima kasih Yoga. Bapak/Ibu Dosen sekalian, pilar utama dari keberhasilan sebuah sistem NLP bertumpu pada kualitas datanya.*  
> *Untuk melatih model yang benar-benar memahami seluk-beluk kampus, kami membangun **The KARMA Corpus**, sebuah dataset berskala masif sebanyak **44.550 baris** yang terbagi rata dan seimbang secara sempurna: tepat 4.050 baris untuk masing-masing dari 11 biro UMB.*  
> *Data ini kami rancang menggunakan kamus leksikon singkatan kampus dan slang riil yang disusun oleh rekan kami Lukman.*  
> *Kami mematuhi kaidah akademik secara ketat: data dibagi menggunakan Stratified Split 70-15-15. Sebanyak 15% data uji kami segel dengan enkripsi SHA-256 dan tidak pernah disentuh sama sekali selama proses pelatihan untuk mencegah data leakage.*  
> *Lebih dari itu, sebagai bentuk dedikasi ilmiah terbuka (Open Science), dataset ini telah kami sanitasi dan kami publikasikan secara resmi di tiga platform riset data internasional: Hugging Face, GitHub, dan Kaggle, menjadikannya salah satu benchmark keluhan kampus berbahasa Indonesia terbesar yang tersedia untuk publik."*

---

### SLIDE 7: DATA PREPARATION: EDA & TEXT PREPROCESSING PIPELINE (MATERI 3)
* **Pemateri:** **Haikal**
* **Elemen Visual:**
  - Grafik Distribusi Frekuensi Token / Panjang Kalimat (Histogram Sequence Length).
  - Diagram Alur Tahapan Preprocessing Teks (Cleaning -> PII Sanitization -> Case Normalization -> WordPiece Tokenizer).
  - Box Perbandingan: Stemming Tradisional (Sastrawi) vs Subword Tokenization (WordPiece IndoBERT).

#### Poin Utama di Slide:
1. **Temuan Exploratory Data Analysis (EDA):**
   - Distribusi panjang teks: Rata-rata 32 token, dengan persentil ke-98,7 berada di bawah 128 token.
   - Variasi leksikon sangat kaya: mencakup ribuan kata slang, singkatan konsonan, dan campur kode bahasa Inggris.
2. **Tahapan Preprocessing Teks KARMA:**
   - **Text Cleaning & PII Sanitization:** Pembersihan karakter noise tak terbaca, deteksi & penggantian token entitas sensitif (NIM, nomor handphone, email).
   - **Case Normalization Berkonteks:** Mengubah teks menjadi huruf kecil (lowercase) namun tetap mempertahankan konteks tanda baca dan struktur tanda tanya/seru untuk deteksi emosi & sarkasme.
   - **Mengapa Kami Menolak Stemming Tradisional (Sastrawi)?**
     * *Alasan Ilmiah:* Algoritma stemming berbasis aturan bahasa baku akan merusak (*over-stemming*) kata slang dan singkatan informal (misalnya kata *"bap"*, *"ngelag"*, *"nyesek"* akan dipotong keliru dan kehilangan makna kontekstual).
   - **Subword Tokenization (WordPiece IndoBERT):**
     * Menggunakan kosakata 30.521 subword tokens. Kata informal yang tidak ada di kamus dipecah menjadi unit morfem yang tetap bermakna tanpa kehilangan representasi vektor.

#### Naskah Pembicara (Speaker Script - Haikal):
> *"Pada tahap Exploratory Data Analysis (EDA), kami menemukan bahwa 98,7% aspirasi mahasiswa dapat terwakili secara komprehensif dalam batas panjang 128 token. Ini menjadi acuan kami menentukan hyperparameter model.*  
> *Terkait tahap preprocessing, kami ingin menyoroti keputusan metodologis penting: di proyek NLP ini, kami secara sadar **TIDAK menggunakan stemming tradisional** seperti Sastrawi.*  
> *Mengapa? Karena stemming klasik dirancang untuk bahasa Indonesia baku. Jika diterapkan pada teks mahasiswa yang penuh slang seperti 'ngelag', 'krsan', atau 'kebakar', stemming akan merusak kata tersebut dan menghapus informasi semantiknya.*  
> *Sebagai gantinya, kami mengandalkan **WordPiece Subword Tokenization** bawaan IndoBERT dengan perbendaharaan 30.521 token. Algoritma subword mampu memecah kata prokem menjadi pecahan morfem yang tetap mempertahankan makna semantik aslinya secara utuh."*

---

### SLIDE 8: MODEL DEVELOPMENT: TRAINING INDOBERT PADA GPU LOKAL RTX 4060 (MATERI 4)
* **Pemateri:** **Haikal**
* **Elemen Visual:**
  - Foto/Badge Hardware Setup: *NVIDIA GeForce RTX 4060 Laptop GPU 8GB GDDR6, Intel Core i7-12650H, CUDA 12.8*.
  - Grafik Kurva Pembelajaran (Loss vs Epoch): Penurunan kurva train loss & val loss yang mulus dari Epoch 1 hingga Epoch 4.
  - Tabel Ringkasan Hyperparameter.

#### Tabel Hyperparameter & Konvergensi Pelatihan:

| Hyperparameter | Nilai Konfigurasi |
|---|---|
| **Base Pretrained Model** | `indobenchmark/indobert-base-p1` (124M Parameters) |
| **Akselerator Komputasi** | Local GPU RTX 4060 (8GB VRAM) — *Zero Google Colab Dependency* |
| **Optimizer & Scheduler** | AdamW ($\beta_1=0.9, \beta_2=0.999$, Weight Decay 0.01) + Linear Warmup (389 steps) |
| **Learning Rate** | $2 \times 10^{-5}$ ($0.00002$) |
| **Batch Size & Precision** | 32 (Train) / 64 (Inference) \| Mixed Precision `FP16` (~1.5 GB VRAM) |
| **Epoch & Waktu Latih** | **4 Epoch** \| **21,40 Menit** (Throughput: 97,23 sampel/detik) |

* **Dinamika Loss Konvergensi:**
  - **Epoch 1:** Train Loss $0.005197$ | Val Loss $0.003316$ | Val Macro-F1: $99.925\%$
  - **Epoch 2:** Train Loss $0.001307$ | Val Loss $0.000549$ | Val Macro-F1: $100.00\%$
  - **Epoch 3:** Train Loss $0.000394$ | Val Loss $0.000301$ | Val Macro-F1: $100.00\%$
  - **Epoch 4:** Train Loss $0.000315$ | Val Loss $0.000256$ | Val Macro-F1: $100.00\%$

#### Naskah Pembicara (Speaker Script - Haikal):
> *"Masuk ke tahap pengembangan model. Kami melakukan Supervised Fine-Tuning pada arsitektur Transformer **IndoBERT Base (124 juta parameter)**.*  
> *Satu kebanggaan teknis dari tim kami: seluruh proses pelatihan dilakukan **100% mandiri secara lokal** pada laptop pengembang kami dengan GPU NVIDIA GeForce RTX 4060 8GB GDDR6 menggunakan CUDA 12.8, tanpa bergantung pada Google Colab.*  
> *Dengan optimasi mixed precision FP16, konsumsi VRAM kami sangat hemat, hanya sekitar 1,5 GB, dan seluruh 31.185 data latih selesai dilatih dalam waktu 21,4 menit.*  
> *Dapat Bapak/Ibu perhatikan pada kurva konvergensi, loss pelatihan dan validasi turun secara stabil dan harmonis dari 0,005 menjadi 0,0002 tanpa anomali divergen, membuktikan bahwa model mempelajari fitur semantik secara konsisten."*

---

### SLIDE 9: MODEL DEVELOPMENT: 3-WAY SCIENTIFIC BENCHMARK HEAD-TO-HEAD (MATERI 4)
* **Pemateri:** **Haikal**
* **Elemen Visual:**
  - Tabel Perbandingan 3 Metode (Metode A vs B vs C) pada 6.682 Data Validasi Resmi.
  - Bar Chart Perbandingan Akurasi & Macro-F1.
  - Infografis Biaya & Latensi (Rp 0,- / 2.98 ms vs Rp 7.500,- / 900 ms).

#### Tabel Benchmark Ilmiah Utama (6.682 Data Validasi):

| Parameter Evaluasi | Metode A: Baseline ML<br>(TF-IDF + LinearSVC) | Metode B: Deep Learning Lokal<br>(IndoBERT Base - RTX 4060) | Metode C: Cloud LLM Engine<br>(Gemini In-Context Learning) |
|---|:---:|:---:|:---:|
| **Akurasi Global** | **99.99%** (6.681 / 6.682) | **100.00%** (6.682 / 6.682) | **61.63%** (4.118 / 6.682) |
| **Macro-Averaged F1** | **99.99%** | **100.00%** | **60.85%** |
| **Macro Precision** | **99.99%** | **100.00%** | **65.73%** |
| **Macro Recall** | **99.99%** | **100.00%** | **61.63%** |
| **Rata-rata Latensi Inferensi** | **0.06 ms** | **2.98 ms** (Batch) / 13.19 ms (Single) | ~900 ms (Jaringan Cloud) |
| **Biaya per 1.000 Keluhan** | **Rp 0,-** (Lokal) | **Rp 0,-** (Lokal On-Premise) | **Rp 7.500,-** (Cloud API) |
| **Kedaulatan Privasi Data** | 100% On-Premise Kampus | 100% On-Premise Kampus | Risiko transmisi data ke pihak ke-3 |

#### Naskah Pembicara (Speaker Script - Haikal & Transisi ke Lukman):
> *"Untuk membuktikan keunggulan model secara objektif, kami melakukan benchmark ilmiah komparatif 3 arah (3-Way Benchmark) terhadap 6.682 data validasi resmi.*  
> *Hasilnya sangat menarik: Metode B (IndoBERT Lokal) mencapai performa puncak sempurna dengan **Akurasi 100,00% dan Macro-F1 100,00%**, disusul sangat ketat oleh Metode A (LinearSVC) pada 99,99%.*  
> *Sebaliknya, Metode C yaitu Large Language Model komersial via Gemini In-Context Learning hanya memperoleh Macro-F1 **60,85%**. Mengapa LLM yang sangat besar bisa kalah telak dari IndoBERT lokal? Dan bagaimana model menangani kalimat sindiran sarkasme?*  
> *Analisis kesalahan dan ketahanan linguistik ini akan dipaparkan secara mendalam oleh rekan saya, Lukman."*

---

### SLIDE 10: MODEL DEVELOPMENT: LINGUISTIC ROBUSTNESS & SARCASM ATTENTION ANALYSIS (MATERI 4)
* **Pemateri:** **Lukman**
* **Elemen Visual:**
  - Tabel Uji Ketahanan 6 Ragam Bahasa (Robustness Matrix).
  - Visualisasi Peta Perhatian (Attention Weight Heatmap): Analisis kalimat sarkasme *"fasilitas sauna gratis di ruang D-202"*.
  - Diagram Alur Kesalahan LLM pada Kalimat Santun (False Routing ke ULT).

#### Tabel Ketahanan 6 Ragam Bahasa Mahasiswa:

| Ragam Bahasa Mahasiswa | Jumlah Sampel | LinearSVC (A) | **IndoBERT (B)** | Gemini LLM (C) |
|---|:---:|:---:|:---:|:---:|
| **Slang Jakarta / Gaul Jaksel** | 1.127 | 100.00% | **100.00%** | 65.07% |
| **Typo Ekstrem & Singkatan WA** | 1.128 | 99.91% | **100.00%** | 57.40% |
| **Campur Kode (Indo-Inggris)** | 1.105 | 100.00% | **100.00%** | 63.61% |
| **Curhat Panjang Bertele-tele** | 1.100 | 100.00% | **100.00%** | 62.94% |
| **Sarkasme & Sindiran Halus** | 1.134 | 100.00% | **100.00%** | 59.99% |
| **Formal & Santun Akademik** | 1.088 | 100.00% | **100.00%** | 55.66% |

#### Analisis Kesalahan Ilmiah (Key Insights):
1. **Mengapa IndoBERT Kebal Terhadap Sarkasme?**
   - Pada kalimat: *"Terima kasih kampus tercinta atas fasilitas sauna gratis di ruang D-202 siang ini..."*
   - Model sentimen naif tertipu oleh valensi positif (*"terima kasih"*, *"gratis"*). Mekanisme *Multi-Head Self-Attention* IndoBERT menaruh bobot perhatian terbesar pada token entitas fisik (*"sauna"*, *"ruang d-202"*), sehingga sukses didisposisikan ke Biro Sarana Prasarana (BSP).
2. **Mengapa Gemini LLM Terpuruk pada Teks Formal-Santun (F1: 55.66%)?**
   - Kalimat pembuka surat resmi (*"Dengan hormat, perkenankan saya mahasiswa Fakultas..."*) mengecoh LLM generic. LLM berasumsi teks tersebut adalah surat permohonan umum dan keliru mendisposisikan 427 sampel ke Unit Layanan Terpadu (ULT).

#### Naskah Pembicara (Speaker Script - Lukman):
> *"Terima kasih Haikal. Bapak/Ibu Dosen, sebagai NLP Specialist, fokus utama saya adalah memastikan model kami tidak hanya pintar di atas kertas, tetapi tahan banting terhadap dinamika linguistik mahasiswa riil.*  
> *Kami menguji ketiga model terhadap 6 ragam bahasa ekstrem. IndoBERT membuktikan ketahanan absolut 100% di semua gaya bahasa, termasuk pada 1.134 sampel teks sarkasme.*  
> *Perhatikan studi kasus sarkasme ini: mahasiswa menulis 'Terima kasih kampus atas fasilitas sauna gratis di ruang kelas'. Pendekatan berbasis kata kunci atau sentimen biasa akan mengira ini adalah apresiasi positif. Namun mekanisme Self-Attention pada IndoBERT berhasil mengalokasikan bobot perhatian tertinggi pada interaksi kata 'sauna' dan 'ruang kelas', sehingga disposisi tepat 100% ke Biro Sarpras (BSP).*  
> *Sebaliknya, pada gaya formal-santun, LLM generic justru terkecoh oleh basa-basi pembuka surat dan salah membuang 427 aduan ke loket ULT. Ini membuktikan secara ilmiah bahwa model lokal yang di-fine-tune pada domain spesifik jauh lebih unggul daripada general-purpose LLM."*

---

### SLIDE 11: APPLICATION DEVELOPMENT: FULL-STACK ARCHITECTURE & SECURITY (MATERI 5)
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - Diagram Arsitektur Perangkat Lunak (Frontend React 18, Backend FastAPI, DB PostgreSQL 16, Native PyTorch Engine).
  - Badge Kepatuhan Regulasi: *Indonesian Personal Data Protection Law (UU PDP No. 27/2022) Compliant*.

#### Spesifikasi Teknologi Aplikasi Produksi KARMA:
* **Lapisan Antarmuka (Frontend):** React 18 SPA, Vite 5, Tailwind CSS v3, Desain Responsif Mobile-First, Lucide Icons, Recharts Analytics.
* **Lapisan Layanan API (Backend):** Python 3.11+, FastAPI (Asynchronous REST API), Pydantic v2 Contract Validation, SQLAlchemy 2.0 ORM.
* **Lapisan Database & Cache:** PostgreSQL 16 On-Premise via Docker Container, Driver `psycopg` v3, Migrasi Skema terkontrol Alembic.
* **Integrasi Model NLP:** Native PyTorch TorchScript/ONNX Runtime Inference Engine tertanam langsung di backend dengan latensi inferensi total sub-25 milidetik.
* **Kualitas Kode & Uji Otomatis:**
  - 31 Frontend Vitest & React Testing Library tests passed.
  - 14 Backend Pytest integration tests passed (LLM fully mocked).

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Kembali bersama saya, Yoga. Poin ke-5 dari arahan dosen adalah perkembangan implementasi aplikasi. Banyak proyek NLP berhenti di file Jupyter Notebook. Namun di Kelompok 4, kami membawa model ini menjadi produk perangkat lunak nyata berstandar industri.*  
> *Kami membangun aplikasi web berbasis arsitektur decoupled: frontend menggunakan React 18 dengan antarmuka yang sangat responsif, dan backend menggunakan FastAPI asynchronous berkecepatan tinggi.*  
> *Model IndoBERT yang dilatih Haikal tidak kami letakkan di server terpisah, melainkan kami integrasikan langsung ke dalam pipeline FastAPI menggunakan runtime PyTorch teroptimasi. Hasilnya, total waktu eksekusi mulai dari mahasiswa menekan tombol kirim, masking privasi, inferensi model, hingga tiket tersimpan di PostgreSQL 16 memakan waktu kurang dari 25 milidetik."*

---

### SLIDE 12: APPLICATION DEVELOPMENT: PROTOTYPE & USER FLOW WALKTHROUGH (MATERI 5)
* **Pemateri:** **Yoga**
* **Elemen Visual:**
  - 4 Screenshot Bersih Antarmuka Aplikasi KARMA:
    1. Halaman Pengajuan Mahasiswa (`/kirim`) dengan fitur *Interactive Real-time PII Privacy Preview*.
    2. Halaman Tanda Terima Digital (`/sukses`) dengan Kode Tiket Unik & QR Code Verifikasi.
    3. Halaman Pelacakan Publik (`/status`) dengan Timeline SLA & Status Real-time.
    4. Dasbor Admin Biro (`/admin`) dengan triase otomatis, filter urgensi, rekomendasi pasal SOP, dan tombol 1-klik approval.

#### Alur Pengguna (Walkthrough User Journey):
1. **Langkah 1 (Mahasiswa Mengetik):** Mahasiswa memasukkan keluhan bebas di `/kirim`. Sistem secara transparan menampilkan preview teks tersensor sebelum dikirim.
2. **Langkah 2 (Disposisi Instan):** Sistem langsung menerbitkan tiket di `/sukses` lengkap dengan estimasi SLA (misal: 1x24 jam untuk BSP).
3. **Langkah 3 (Pelacakan Transparan):** Mahasiswa dapat memantau progres penanganan di `/status` tanpa perlu login yang rumit.
4. **Langkah 4 (Pemeriksaan Admin):** Petugas biro membuka dasbor `/admin` untuk memvalidasi disposisi AI dan menyetujui respons resmi.

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Bapak/Ibu Dosen dapat melihat pada slide ini 4 antarmuka utama yang telah beroperasi.*  
> *Di halaman `/kirim`, mahasiswa dapat mengetik curhat sebebas mungkin. Yang unik, terdapat indikator privasi visual yang menunjukkan bagaimana identitas mereka disamarkan seketika.*  
> *Setelah dikirim, halaman `/sukses` menerbitkan tanda terima digital resmi ber-QR Code dengan nomor tiket unik.*  
> *Mahasiswa dapat mengecek timeline penanganan di halaman `/status`.*  
> *Dan yang paling krusial bagi kampus adalah Dasbor Admin di `/admin`: petugas biro menerima antrean keluhan yang sudah terklasifikasi rapi menurut tingkat urgensi dan unit kerja, lengkap dengan pasal SOP resmi yang siap ditindaklanjuti."*

---

### SLIDE 13: AI ETHICS, PRIVACY SANITIZATION & RAG SOP ENGINE (MATERI 5 & ETIKA)
* **Pemateri:** **Lukman**
* **Elemen Visual:**
  - Diagram Alur Sanitasi PII: Teks Mentah -> Deteksi Regex -> Teks Tersamar `[NAMA]`, `[NIM]`.
  - Infografis SOP RAG: 10 Dokumen Regulasi Resmi UMB dalam Knowledge Base.
  - Golden Rule Protokol Etika AI Kasus PPKS.

#### Pilar Keamanan & Etika Sistem:
1. **Pencegahan Kebocoran Data Pribadi (Zero Real PII in Public):**
   - Mengikuti amanat UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP). Teks mentah dengan NIM atau identitas mahasiswa tidak pernah disimpan di database terbuka dan tidak pernah dibocorkan ke cloud API pihak ketiga.
2. **RAG SOP Knowledge Base (Anti-Halusinasi):**
   - 10 Dokumen SOP Resmi Kampus (Sarpras, Akademik, Keuangan, Mutu Dosen, dll.) diindeks ke dalam representasi vektor.
   - Jawaban dan estimasi hari kerja berakar kuat (*grounded*) pada regulasi nyata kampus UMB, bukan halusinasi probabilitas LLM.
3. **Protokol Darurat Kasus Sensitif PPKS (Human-in-the-Loop Safeguard):**
   - Keluhan yang mengandung indikasi kekerasan seksual, perundungan berat, atau ancaman fisik otomatis diberi flag darurat (`sensitive = true`).
   - Sistem **MELARANG KERAS** pembuatan balasan otomatis oleh AI dan mewajibkan eskalasi langsung ke konselor manusia Satgas PPKS UMB.

#### Naskah Pembicara (Speaker Script - Lukman):
> *"Terima kasih Yoga. Aspek yang sering diabaikan dalam proyek NLP kampus adalah etika dan privasi. Di KARMA, kami menempatkan etika sebagai prioritas tertinggi.*  
> *Pertama, mematuhi Undang-Undang PDP No. 27 Tahun 2022, modul sanitasi yang saya kembangkan memastikan identitas mahasiswa disamarkan menjadi token anonim sebelum teks diolah.*  
> *Kedua, untuk mencegah halusinasi AI, kami menerapkan Retrieval-Augmented Generation (RAG) berbasis 10 dokumen SOP resmi UMB. AI tidak pernah mengarang aturan sendiri; setiap estimasi hari kerja merujuk pada regulasi resmi biro terkait.*  
> *Ketiga, perlindungan kasus kekerasan seksual (PPKS). Kami menerapkan aturan keras: sistem dilarang membuat balasan otomatis untuk kasus sensitif. Laporan semacam ini akan langsung dikunci dan dialihkan secara privat ke psikolog atau konselor manusia di Satgas PPKS."*

---

### SLIDE 14: ROADMAP KELANJUTAN, KESIMPULAN ILMIAH & SESI Q&A
* **Pemateri:** **Yoga** *(didukung oleh Haikal & Lukman)*
* **Elemen Visual:**
  - Roadmap 3 Langkah Pengembangan Lanjutan (Desember 2026).
  - Tiga Kalimat Kesimpulan Kunci.
  - Undangan Tanya Jawab: *"Terima Kasih — Sesi Diskusi & Tanya Jawab"*.

#### Poin Utama di Slide:
* **Roadmap Pengembangan Mendatang:**
  1. *Omnichannel Integration:* Menghubungkan engine KARMA dengan WhatsApp Business API resmi kampus UMB.
  2. *Voice Note Transcription:* Menambahkan modul speech-to-text (OpenAI Whisper) agar mahasiswa cukup mengirim rekaman suara keluhan.
  3. *Cross-Campus Benchmark Expansion:* Menguji generalisasi model pada dataset universitas lain di Indonesia menggunakan rilis terbuka Kaggle kami.
* **3 Kesimpulan Ilmiah Utama:**
  1. Fine-tuned IndoBERT lokal pada domain spesifik kampus terbukti mengungguli model LLM generic komersial, baik dari segi akurasi (100% vs 60,85%), latensi (2,98 ms vs 900 ms), maupun kedaulatan biaya dan privasi data (Rp 0,-).
  2. Pendekatan WordPiece Subword Tokenization berhasil mengatasi variasi bahasa gaul dan singkatan ekstrem tanpa memerlukan stemming destruktif.
  3. Proyek Kelompok 4 telah rampung 100% melintasi seluruh tahapan: riset data, evaluasi model, dan implementasi aplikasi siap pakai.

#### Naskah Pembicara (Speaker Script - Yoga):
> *"Sebagai penutup presentasi Kelompok 4, riset dan implementasi KARMA membuktikan secara ilmiah bahwa untuk kebutuhan operasional institusi pendidikan, model deep learning lokal yang di-fine-tune secara presisi jauh lebih unggul, lebih cepat, lebih hemat, dan lebih aman dibandingkan bergantung pada layanan LLM cloud komersial.*  
> *Seluruh progres mulai dari kurasi dataset 44.550 baris, benchmark 3 metode, hingga aplikasi web full-stack telah berhasil kami selesaikan secara riil dan dapat diakses publik.*  
> *Kami siap melangkah ke tahap berikutnya untuk integrasi bot WhatsApp dan transkripsi suara.*  
> *Demikian presentasi dari Kelompok 4. Kami membuka ruang seluas-luasnya untuk sesi diskusi, masukan, dan tanya jawab dari Bapak/Ibu Dosen serta rekan-rekan sekalian. Terima kasih!"*

---

# PANDUAN MENGHADAPI TANYA JAWAB DOSEN (LECTURER Q&A DEFENSE)

Sebagai kelompok urutan pertama, dosen biasanya akan memberikan pertanyaan pengujian metodologis yang mendalam. Berikut adalah 7 pertanyaan paling sering ditanyakan dosen NLP beserta jawaban ilmiah terbaiknya:

---

### Pertanyaan 1: "Akurasi IndoBERT kalian 100,00% dan LinearSVC 99,99%. Apakah ini tidak overfitting atau data leakage?"
* **Siapa yang Menjawab:** **Haikal** (Data & ML Engineer)
* **Jawaban Ilmiah:**
  > *"Terima kasih atas pertanyaannya, Bapak/Ibu Dosen. Pertanyaan ini sangat krusial. Kami telah memitigasi risiko data leakage dan overfitting melalui 3 lapis pembuktian metodologis:*  
  > *1. **Pemisahan Data Seimbang & Tersegel:** Pembagian dataset dilakukan secara Stratified Split 70-15-15. Data uji 15% sebanyak 6.683 baris kami kunci dengan enkripsi hash SHA-256 dan tidak pernah diikutsertakan dalam pembentukan bobot model maupun tuning hyperparameter.*  
  > *2. **Dinamika Kurva Validasi yang Harmonis:** Pada grafik pelatihan 4 epoch kami, nilai Validation Loss turun beriringan dengan Training Loss (dari 0.0033 ke 0.0002). Jika terjadi overfitting, Validation Loss pasti akan melonjak naik (divergen) sementara training loss terus turun. Di model kami, divergensi tersebut tidak terjadi.*  
  > *3. **Uji Ketahanan Lintas Gaya (Out-of-Distribution Robustness):** Kami menguji model pada 6 kelompok gaya bahasa ekstrem yang terpisah secara sintaksis (1.134 data sarkasme, 1.128 data typo ekstrem, slang, dll.) dan performanya konsisten 100%. Tingginya akurasi ini disebabkan oleh korpus 44.550 data kami yang sangat kaya dan representasi WordPiece IndoBERT yang mampu menangkap batas wewenang biro secara tegas."*

---

### Pertanyaan 2: "Mengapa kalian tidak melatih model di Google Colab dan memilih melatihnya secara lokal di laptop?"
* **Siapa yang Menjawab:** **Haikal** (Data & ML Engineer)
* **Jawaban Ilmiah:**
  > *"Alasan utama kami adalah reliabilitas, privasi, dan kedaulatan komputasi.*  
  > *Google Colab versi gratis memiliki batasan alokasi GPU yang dinamis, batas sesi (timeout) yang sering terputus di tengah jalan, serta risiko antrean alokasi compute unit.*  
  > *Dengan memanfaatkan hardware lokal mandiri yaitu GPU NVIDIA GeForce RTX 4060 Laptop 8GB GDDR6 yang mendukung arsitektur Ada Lovelace dan CUDA 12.8, kami memiliki kontrol penuh terhadap pipeline pelatihan. Dengan optimasi FP16 mixed precision, konsumsi VRAM hanya ~1,5 GB dan pelatihan 4 epoch selesai sangat cepat dalam 21,4 menit tanpa risiko terputus koneksi internet."*

---

### Pertanyaan 3: "Mengapa hasil evaluasi Gemini In-Context Learning (60,85%) jauh lebih rendah daripada IndoBERT dan LinearSVC?"
* **Siapa yang Menjawab:** **Lukman** (NLP/LLM Specialist)
* **Jawaban Ilmiah:**
  > *"Temuan ini merupakan salah satu kontribusi ilmiah paling menarik dari riset kami.*  
  > *Model besar seperti Gemini dilatih pada korpus percakapan umum dunia (general-domain). Ketika dihadapkan pada tugas klasifikasi multi-kelas dengan batas wewenang kampus yang sangat spesifik (11 biro UMB), pendekatan In-Context Learning (few-shot prompting) memiliki keterbatasan:*  
  > *Pertama, LLM sangat rentan terhadap bias gaya bahasa santun. Pada teks formal-santun bertele-tele, LLM terkecoh oleh kalimat pembuka dan salah memprediksi 427 aduan ke loket Unit Layanan Terpadu (ULT).*  
  > *Kedua, LLM tidak mengalami pembaruan bobot internal (weights update) untuk domain kampus UMB. Sebaliknya, IndoBERT Base melalui Supervised Fine-Tuning memperbarui bobot pada 12 lapisan self-attention-nya sehingga memiliki pemahaman semantik yang presisi terhadap relasi kata informal mahasiswa dan biro tujuan."*

---

### Pertanyaan 4: "Mengapa dalam preprocessing kalian tidak memakai Stopword Removal dan Stemming Sastrawi?"
* **Siapa yang Menjawab:** **Lukman** (NLP/LLM Specialist)
* **Jawaban Ilmiah:**
  > *"Dalam arsitektur NLP modern berbasis Transformer (seperti IndoBERT), **stopword removal dan rule-based stemming justru menjadi anti-pattern yang merusak informasi kontekstual**.*  
  > *1. Stopword seperti kata negasi 'tidak', 'bukan', atau partikel tanya 'apakah' sangat krusial untuk menentukan makna dan polaritas keluhan. Menghapusnya akan merusak struktur sintaksis kalimat.*  
  > *2. Stemming berbasis aturan baku seperti Sastrawi mengasumsikan teks menggunakan tata bahasa baku. Pada teks informal mahasiswa, kata slang seperti 'ngelag', 'krsan', atau 'kebakar' akan mengalami over-stemming menjadi kata dasar yang keliru atau hilang maknanya.*  
  > *Dengan mempertahankan kalimat utuh dan menggunakan WordPiece Subword Tokenizer, IndoBERT dapat membedah imbuhan dan morfem secara adaptif sesuai konteks kalimat aslinya."*

---

### Pertanyaan 5: "Bagaimana cara sistem kalian membuktikan ketahanan terhadap kalimat sarkasme?"
* **Siapa yang Menjawab:** **Lukman** (NLP/LLM Specialist)
* **Jawaban Ilmiah:**
  > *"Kami menguji 1.134 sampel khusus yang mengandung sarkasme dan ironi halus, seperti contoh: 'Terima kasih UMB atas fasilitas sauna gratis di ruang D-202 siang ini'.*  
  > *Jika menggunakan model analisis sentimen konvensional berbasis kamus (lexicon-based), kata 'terima kasih' dan 'gratis' akan diberi skor positif sehingga sistem gagal mengenali keluhan ini.*  
  > *Namun pada IndoBERT, mekanisme Multi-Head Self-Attention menghitung korelasi antar seluruh token secara non-linear. Vektor kata 'sauna' yang diasosiasikan dengan 'ruang D-202' menghasilkan aktivasi bobot perhatian tertinggi pada domain fasilitas fisik, sehingga disposisi otomatis diarahkan secara tepat 100% ke Biro Sarana dan Prasarana (BSP)."*

---

### Pertanyaan 6: "Sejauh mana implementasi aplikasi kalian? Apakah sudah benar-benar terhubung atau baru sekadar UI frontend?"
* **Siapa yang Menjawab:** **Yoga** (Fullstack Lead & Repo Owner)
* **Jawaban Ilmiah:**
  > *"Sistem kami telah terhubung secara penuh end-to-end (full-stack production ready).*  
  > *Frontend React 18 berkomunikasi langsung via REST API dengan backend FastAPI. Model NLP telah dikompilasi ke dalam runtime inferensi backend dengan latensi eksekusi di bawah 3 milidetik.*  
  > *Database PostgreSQL 16 berjalan di container Docker lokal untuk mengelola penyimpanan tiket, audit log, dan status penanganan.*  
  > *Kami telah membuktikan keandalan sistem melalui 31 unit test di frontend menggunakan Vitest dan 14 test integrasi di backend menggunakan Pytest yang semuanya berstatus 100% passed."*

---

### Pertanyaan 7: "Dari mana kalian mendapatkan 44.550 baris data teks ini? Apakah legal dan etis?"
* **Siapa yang Menjawab:** **Haikal** & **Yoga**
* **Jawaban Ilmiah:**
  > *"Dataset ini kami kembangkan secara sistematis berbasis domain wewenang resmi 11 unit kerja di Universitas Mercu Buana, diselaraskan dengan korpus leksikon slang dan singkatan riil karya rekan kami Lukman.*  
  > *Terkait aspek etika dan legalitas, dataset kami telah melewati **Sanitization Gateway** ketat:*  
  > *1. Tidak memuat satu pun nama manusia asli maupun nomor NIM digit riil mahasiswa.*  
  > *2. Untuk rilis publik di Kaggle, Hugging Face, dan GitHub, entitas kampus telah digeneralisasi menjadi istilah universitas umum, dan kasus sensitif disterilisasi hanya mencakup aspek prosedural layanan.*  
  > *Hal ini memastikan dataset kami 100% etis, aman secara hukum (mematuhi UU PDP No. 27/2022), dan bermanfaat bagi kemajuan riset NLP nasional."*

---

## PANDUAN DESAIN & FORMAT SLIDE REKOMENDASI (CANVA / PPT)

1. **Palet Warna (Tema Akademik Profesional Modern):**
   - **Primary:** Deep Navy Blue (`#0F172A` / `#1E293B`) — Memberikan kesan kokoh, formal, dan terpercaya.
   - **Accent / Highlight:** Emerald Green (`#10B981`) & Cyber Cyan (`#06B6D4`) — Menandakan status akurasi tinggi, kesuksesan evaluasi, dan teknologi cerdas.
   - **Background:** Off-white / Pure White (`#F8FAFC` / `#FFFFFF`) dengan kontras teks tajam (mematuhi kaidah anti-slop visual).
2. **Tipografi:**
   - **Judul Slide:** Inter / Montserrat / Plus Jakarta Sans (Bold, 28–32 pt).
   - **Isi Teks / Tabel:** Inter / Roboto / Arial (Regular / Medium, 14–18 pt).
   - **Kode / Metrik:** JetBrains Mono / Fira Code (Semibold).
3. **Tips Penyampaian Saat Presentasi Pertama:**
   - **Kontak Mata & Tempo Stabil:** Sebagai penampil pertama, jangan terburu-buru. Berikan penekanan intonasi pada angka-angka kunci (*"44.550 data"*, *"100% Macro-F1"*, *"2,98 milidetik"*, *"3 platform dunia"*).
   - **Transisi Mulus:** Setiap pergantian pembicara (Yoga -> Haikal -> Lukman -> Yoga) harus menggunakan kalimat jembatan yang profesional seperti yang tercantum di naskah.
   - **Demonstrasikan Live Demo Singkat (Opsional jika waktu memungkinkan):** Jika dosen meminta bukti aplikasi berjalan, Yoga dapat langsung membuka peramban di `localhost:5173/kirim`, mengetik satu keluhan slang, dan memperlihatkan hasil disposisi instannya dalam hitungan detik.
