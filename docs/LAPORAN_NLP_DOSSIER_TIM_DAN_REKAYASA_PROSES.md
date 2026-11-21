# DOSSIER TIM, REKAYASA PROSES, & MANAJEMEN SISTEM KARMA
## Panduan Pembagian Kerja Tim (Yoga, Haikal, Lukman), Alur Rekayasa, & Keputusan Arsitektur

> **Catatan Penggunaan:** Berkas ini memuat dokumentasi proses rekayasa perangkat lunak, pembagian tanggung jawab kerja tim tiga orang mahasiswa Teknik Informatika Universitas Mercu Buana, linimasa pengerjaan proyek (*development sprint*), dan justifikasi keputusan arsitektural (ADR) untuk naskah Laporan Mata Kuliah Natural Language Processing (NLP).

---

## 1. PEMBAGIAN PERAN & TANGGUNG JAWAB TIM (3 ORANG)

Proyek KARMA dikerjakan secara kolaboratif oleh tiga mahasiswa Teknik Informatika Universitas Mercu Buana dengan pembagian domain keahlian yang tegas (*Separation of Concerns*):

### 1.1 Yoga — Fullstack Lead Engineer, Repo Owner, & System Architect
* **Peran Utama:** Pemimpin Proyek, Arsitek Sistem Full-Stack, dan Pemilik Repositori (*Repo Owner*).
* **Tanggung Jawab Spesifik & Kontribusi Nyata:**
  1. **Desain Arsitektur Sistem Produksi:** Merancang arsitektur hibrida 3-tier yang mengintegrasikan lapisan frontend interaktif, backend asinkron berkecepatan tinggi, basis data relasional PostgreSQL, dan model inferensi machine learning.
  2. **Pengembangan Backend RESTful API:** Membangun seluruh endpoint API menggunakan **FastAPI** (Python 3.11+) dengan validasi skema ketat **Pydantic v2**, autentikasi token **JWT**, middleware CORS, dan proteksi *Rate Limiter*.
  3. **Pengembangan Frontend Web Interaktif:** Membangun antarmuka pengguna berbasis **React 18**, **Vite**, dan **Tailwind CSS**, mencakup Formulir Pengaduan Publik, Pelacakan Resi Tiket Digital Resmi dengan Stempel Elektronik UMB, serta Dashboard Analitik Mission Control Administrator.
  4. **Pematangan Mobile-First UX/UI (App-Like Experience):** Merancang dan mengimplementasikan *Ergonomic Floating Bottom Dock*, *Horizontal Swipe Rail*, eliminasi kebocoran scrollbar (*zero horizontal scroll leak*), dan penataan visual ramah jempol pada perangkat seluler.
  5. **Infrastruktur & CI/CD Pipeline:** Mengonfigurasi otomatisasi pengujian integrasi pada **GitHub Actions** (linting via Ruff, pengujian Pytest, pengujian Vitest, dan audit keamanan), migrasi database dengan **Alembic**, serta manajemen cabang utama (*main branch review & release*).

### 1.2 Haikal — Data & Machine Learning Engineer
* **Peran Utama:** Spesialis Kurasi Data, Pelatihan Model Lokal, dan Evaluasi Tolok Ukur Ilmiah (*Benchmark*).
* **Tanggung Jawab Spesifik & Kontribusi Nyata:**
  1. **Kurasi & Pematangan Dataset Masif 11 Biro:** Mengelola pengumpulan, pembersihan, dan standarisasi korpus 44.550 baris data berlabel teranotasi 11 kolom *ground truth* (4.050 baris per biro UMB).
  2. **Partisi Data Ilmiah & Segel Kriptografis (ADR-007):** Mengeksekusi pembagian dataset berstrata (*Stratified Split*) 70% Train (31.185 baris), 15% Val (6.682 baris), dan 15% Test terkunci (6.683 baris) serta mengunci integritasnya dengan *checksum* SHA-256 untuk menjamin nol kebocoran data uji (*zero test data leakage*).
  3. **Pelatihan Baseline Classical ML:** Merancang dan melatih model pembanding berbasis *TF-IDF Vectorizer* dan *Linear Support Vector Classifier (LinearSVC)* pada CPU Intel Core i7.
  4. **Supervised Fine-Tuning IndoBERT pada GPU RTX 4060:** Melakukan fine-tuning model *IndoBERT Base 124M Parameter* (`indobenchmark/indobert-base-p1`) secara mandiri pada hardware laptop developer GPU NVIDIA RTX 4060 (8GB VRAM) dengan akselerasi FP16 selama 4 epoch hingga mencapai konvergensi sempurna (Validation Loss 0.000256, F1 100.00%).
  5. **Pengujian Head-to-Head 3-Way Benchmark:** Menjalankan komparasi performa objektif antara Baseline vs IndoBERT vs LLM Gemini pada 6.682 sampel validasi dan mendokumentasikan distribusi metrik akurasi, Macro-F1, latensi, dan throughput.

### 1.3 Lukman — NLP/LLM Specialist & Platform/QA Engineer
* **Peran Utama:** Spesialis Rekayasa Prompt, Pengetahuan Domain Linguistik Kampus, Privasi, dan Knowledge Base SOP.
* **Tanggung Jawab Spesifik & Kontribusi Nyata:**
  1. **Penyusunan Kamus Leksikon Slang & Singkatan Otentik:** Menyusun korpus kamus kustom 200+ pasang singkatan ekstrem percakapan mahasiswa (*"bap"*, *"kmrn"*, *"gbs"*, *"krsan"*) dan slang Jakarta/Jaksel (*"jujurly"*, *"kek oven"*) yang diserap ke generator dataset.
  2. **Sistem Privasi & Sanitasi Identitas (PII Masking):** Merancang modul `masking.py` dan leksikon penanda privasi yang secara otomatis menyamarkan Nama, Nomor Induk Mahasiswa (NIM), nomor telepon, dan email mahasiswa sebelum teks dianalisis, menjamin 100% anonimitas civitas akademika.
  3. **Knowledge Base Regulasi & RAG SOP Engine:** Mengompilasi 10 dokumen SOP resmi biro kampus UMB (`backend/app/knowledge_base/`) dan membangun modul *Semantic Vector Retriever RAG* berkecepatan tinggi (< 15 ms) untuk menyematkan pasal rujukan pada draf tanggapan biro.
  4. **Prompt Engineering & Chatbot Engine v2:** Mendesain prompt persona asisten resmi *Sobat Kampus UMB*, menerapkan teknik *dynamic tone mirroring* (menyesuaikan empati pada nada panik, sarkas, atau formal), serta sistem *fallback semantic* berdaya tahan tinggi saat offline.
  5. **Analisis Kesalahan (*Error Analysis*) & Uji Sarkasme:** Menganalisis pola kegagalan model, membuktikan kekebalan IndoBERT terhadap sarkasme semu, dan menguji ketahanan linguistik pada 6 variasi ragam gaya bahasa.

---

## 2. METODOLOGI REKAYASA PERANGKAT LUNAK & ALUR KERJA GIT

### 2.1 Git Workflow & Kolaborasi Terstruktur
Proyek dikembangkan menggunakan standar industri *Trunk-Based / Feature-Branch Workflow*:
* **Cabang Utama (`main`):** Cabang produksi yang selalu berstatus stabil (*deployable*). Seluruh perubahan wajib melalui pengujian otomatis sebelum di-merge.
* **Cabang Fitur (`feat/T-xx-nama`):** Haikal dan Lukman bekerja pada cabang fitur masing-masing, melakukan commit lokal terstruktur, dan mengajukan *Pull Request* (PR) kepada Yoga selaku Repo Owner.
* **Kewenangan Lead & Owner (Yoga):** Yoga bertindak sebagai *reviewer* kode tunggal yang memeriksa kualitas kode, menjalankan *test suite*, dan melakukan merge serta *git push* ke cabang `main`.

### 2.2 Quality Gates & Definition of Done (DoD)
Setiap penambahan fitur atau model wajib memenuhi kriteria gerbang kualitas (*Quality Gates*):
1. **Zero Test Data Leakage:** Dilarang keras menyentuh berkas `data/splits/test_locked/test.csv`.
2. **Zero Fabricated Numbers:** Seluruh angka di laporan wajib berasal dari berkas output `experiments/results/`.
3. **Automated Testing 100% Pass:** Seluruh unit test backend (**Pytest**) dan frontend (**Vitest**) wajib lulus tanpa error.
4. **Mocked LLM in Tests:** Seluruh panggilan API LLM wajib di-mock saat pengetesan otomatis untuk menghemat biaya dan menjamin determinisme.
5. **Linting & Code Formatting:** Lulus linter `ruff check backend/app` dan build produksi frontend `npm run build`.

---

## 3. LINIMASA PENGEMBANGAN SISTEM (SPRINT 1 – SPRINT 6)

* **Sprint 1 — Fondasi Domain & Taksonomi Kampus (Minggu 1–2):**
  - Pemetaan wewenang resmi 11 unit/biro Universitas Mercu Buana.
  - Penyusunan kamus leksikon slang, singkatan chat, dan leksikon sensitif PPKS oleh Lukman.
  - Perancangan skema basis data PostgreSQL (`users`, `complaints`, `replies`, `audit_logs`) oleh Yoga.
* **Sprint 2 — Sintesis & Kurasi Dataset 44.550 Baris serta Rilis Open Science Tri-Platform (Minggu 3–4):**
  - Pembangunan dataset masif 44.550 baris berimbang 11 biro UMB oleh Haikal.
  - Penerapan *Stratified Split* 70-15-15 dan penyegelan kriptografis SHA-256.
  - **Inisiatif Rilis Dataset Bersama Tim (Yoga, Haikal, Lukman):**
    * Haikal memastikan keseimbangan kelas dan integritas split dataset.
    * Lukman merumuskan aturan penyaringan privasi *Zero-PII* dan sterilisasi narasi trauma PPKS.
    * Yoga membangun pipeline otomasi sinkronisasi (`sync_dataset_repo.py` & `sync_kaggle.py`) dan mempublikasikannya secara resmi ke 3 platform global:
      1. **Hugging Face Datasets:** [`YogaSWD/indonesian-campus-complaints`](https://huggingface.co/datasets/YogaSWD/indonesian-campus-complaints)
      2. **GitHub Open Dataset:** [`YogUNI/indonesian-campus-complaints`](https://github.com/YogUNI/indonesian-campus-complaints)
      3. **Kaggle Datasets:** [`yogagustirachmadi/indonesian-campus-complaints`](https://www.kaggle.com/datasets/yogagustirachmadi/indonesian-campus-complaints)
* **Sprint 3 — Eksperimen Baseline ML & Fine-Tuning IndoBERT (Minggu 5–6):**
  - Pelatihan Classical ML Baseline (TF-IDF + LinearSVC) oleh Haikal.
  - Supervised Fine-Tuning model lokal IndoBERT Base 124M pada GPU NVIDIA RTX 4060 selama 4 epoch hingga mencapai akurasi 100% dan Macro-F1 100%.
  - Pembangunan modul inferensi *Singleton* GPU berlatensi < 3 ms oleh Haikal & Yoga.
* **Sprint 4 — Knowledge Base SOP & Engine RAG (Minggu 7–8):**
  - Digitalisasi 10 dokumen SOP resmi kampus UMB ke format Markdown terstruktur oleh Lukman.
  - Pembangunan mesin pencarian vektor kosinus semantik RAG (< 15 ms) oleh Lukman & Yoga.
  - Penerapan prinsip *Human-in-the-Loop* dan penguncian balasan otomatis pada kasus PPKS.
* **Sprint 5 — Evaluasi 3-Way Benchmark & Analisis Ketahanan (Minggu 9–10):**
  - Eksekusi pengujian komparatif serentak 6.682 sampel (Baseline vs IndoBERT vs LLM Gemini).
  - Pengujian ketahanan linguistik terhadap 6 ragam gaya bahasa informal mahasiswa.
  - Pembuatan laporan konsolidasi metrik ilmiah dan visualisasi Confusion Matrix 11×11.
* **Sprint 6 — Pematangan Full-Stack UI/UX, Mobile Dock, & Production Readiness (Minggu 11–12):**
  - Penyelesaian antarmuka web responsif React 18, dashboard biro, dan resi tanda terima tiket resmi berstempel UMB oleh Yoga.
  - Implementasi *Ergonomic Mobile Bottom Dock* dan *Swipeable Chip Rail* ramah jempol.
  - Pembersihan *dead code*, verifikasi 31 tes Vitest, dan uji beban latensi sistem.

---

## 4. ANALISIS TRADE-OFF KELAYAKAN IMPLEMENTASI KAMPUS

| Dimensi Analisis | Solusi A: Cloud LLM Saja (Gemini API) | Solusi B: Local IndoBERT Saja | Solusi KARMA: Hibrida 3-Tier (IndoBERT + RAG + LLM) |
|---|---|---|---|
| **Akurasi Disposisi** | Rendah (61.63% — rentan salah lempar biro) | **Sempurna (100.00% pada 11 biro)** | **Sempurna (100.00% dipandu IndoBERT)** |
| **Ketahanan Slang/Typo** | Rendah (57–65% pada teks informal) | **Sempurna (100.00% pada 6 gaya bahasa)** | **Sempurna (100.00% berkat WordPiece lokal)** |
| **Latensi Triase Tiket** | Lambat (600–1.800 ms via network cloud) | **Sangat Cepat (2.98 ms di GPU RTX 4060)** | **Sangat Cepat (< 15 ms untuk triase & RAG)** |
| **Biaya Operasional (TCO)** | Tinggi (~Rp 7.500 per 1.000 panggilan API) | **Rp 0,- (Gratis tanpa kuota API)** | **Sangat Rendah (LLM hanya dipakai saat admin minta draf balasan)** |
| **Kepatuhan UU PDP No. 27/2022** | Rawan (Teks aduan terkirim ke server cloud) | **100% Aman (Data tidak pernah keluar kampus)** | **100% Aman (PII disanitasi lokal di browser sebelum transmisi)** |
| **Kemandirian Jaringan** | Lumpuh total jika internet kampus terputus | **Tetap bekerja 100% secara offline** | **Triase tetap jalan offline; RAG tetap aktif lokal** |

---

## 5. FITUR-FITUR UTAMA APLIKASI WEB KARMA

1. **Formulir Pengaduan Mahasiswa Terbuka (Public Submission Portal):**
   - Mendukung bahasa percakapan informal, singkatan, dan slang tanpa syarat format baku.
   - Fitur *Client-side PII Sanitization Indicator* yang memberi rasa aman kepada mahasiswa.
   - Mode pengiriman Anonim (rekomendasi bawaan) tanpa kewajiban memiliki akun.
2. **Surat Bukti Registrasi & Tanda Terima Digital Resmi (Digital Academic Receipt):**
   - Dilengkapi kop surat resmi Yayasan Menara Bhakti - Universitas Mercu Buana.
   - Penerbitan Kode Tiket Pelacakan Unik 8-Karakter (contoh: `#B4N8K19L`).
   - Stempel dinas resmi elektronik KARMA UMB dan kode QR hash verifikasi UU ITE.
   - Fitur cetak ramah kertas dokumen A4 (*window.print* styling).
3. **Pusat Pelacakan Berkas Mandiri (Self-Service Ticket Tracking):**
   - Mahasiswa dapat memantau lembar disposisi, biro penanggung jawab, dan catatan tindak lanjut secara real-time cukup dengan memasukkan 8 kode tiket tanpa login SSO.
4. **Mission Control Admin Biro & Rektorat (Multi-Tenant Management Console):**
   - Akses berjenjang: *Super Admin* (rektorat/ALL) dan *Admin Biro Spesifik* (BAK, BAP, BSP, dll.).
   - Antrean tiket terurut cerdas (*Priority Queue*): Kasus prioritas tinggi dan berkas sensitif otomatis menempati posisi teratas.
   - Tombol rekomendasi disposisi AI IndoBERT lengkap dengan probabilitas keyakinan (*confidence score*).
   - Integrasi tombol *"Rancang Balasan via RAG"*: Otomatis memanggil kutipan pasal SOP resmi kampus.
5. **Halaman Laboratorium Evaluasi Riset NLP & Playground Interaktif:**
   - Visualisasi Confusion Matrix 11×11.
   - Uji coba langsung teks keluhan slang secara real-time (*Live Slang Simulation*).
   - Telemetri hardware nyata: status CUDA, GPU NVIDIA RTX 4060, dan pemakaian memori VRAM.

---

## 6. DETAIL OUTPUT NYATA & USER JOURNEY APLIKASI WEB KARMA

Berikut adalah rincian fungsional dan artefak output visual dari setiap halaman sistem yang siap ditampilkan pada laporan:

### 6.1 Halaman Pengaduan Mahasiswa (`/kirim`)
* **Tampilan:** Header institusional resmi Universitas Mercu Buana, banner kontekstual kampus Meruya/Menteng/Pejaten, pilihan contoh cepat keluhan, kartu input teks, dan toggle opsi anonimitas.
* **Alur Pengguna:**
  1. Mahasiswa mengetik kendala dengan bahasa bebas (misal: *"ac d202 mati min"*).
  2. Sistem peramban menampilkan badge hijau *"Sistem Masking Privasi Aktif"*.
  3. Mahasiswa menekan *"Kirim Aspirasi Mahasiswa UMB"*.
  4. Backend menjalankan inferensi IndoBERT (< 3 ms), menyimpan record di PostgreSQL, dan menerbitkan kode tiket acak 8 karakter.

### 6.2 Halaman Surat Bukti Registrasi & Tanda Terima Resmi (`/sukses`)
* **Tampilan:** Dokumen kop surat dinas resmi Yayasan Menara Bhakti - Universitas Mercu Buana dengan double-rule border, nomor registrasi berkas (`KARMA/UMB-REG/2026/X/...`), kode tiket pelacakan utama (contoh: `#B4N8K19L`), tabel parameter administratif, klausul penjaminan hak akademik pelapor (Permendikbudristek No. 30/2021), kode QR verifikasi keamanan hash, dan stempel basah dinas resmi berwarna nila (*indigo*).
* **Fitur Tambahan:**
  - Tombol Salin Kode Tiket ke clipboard ponsel/laptop.
  - Tombol Cetak Resi Dokumen Resmi A4 (`window.print`).
  - Tautan instan menuju pusat pelacakan status.

### 6.3 Halaman Pelacakan Mandiri Status Berkas (`/status`)
* **Tampilan:** Visual kupon fisik bertakik (*notch ticket coupon*) dengan watermark UMB, kotak input 8-karakter kode tiket, dan sampel kode cepat.
* **Output:** Lembar disposisi berkas triase resmi yang menampilkan:
  - Unit biro penanggung jawab resmi kampus UMB.
  - Ringkasan pokok aduan hasil ekstraksi NLP.
  - Tanggal masuk dan status tindak lanjut (misal: *"Diteruskan ke Teknisi Lapangan"*).
  - Catatan resmi dan paraf pejabat biro.

### 6.4 Halaman Mission Control Administrator Biro (`/admin/inbox`)
* **Tampilan:** Tabel berkas triase enterprise dengan filter status berkas, filter prioritas (Tinggi, Sedang, Rendah), filter kategori biro, toggle *"Hanya Sensitif (PPKS)"*, dan toggle *"Butuh Verifikasi Manual"*.
* **Fitur Disposisi & Tanggapan:**
  - Admin biro membuka detail tiket keluhan.
  - Tampil rekomendasi AI IndoBERT (Confidence 99.98%).
  - Admin menekan tombol *"Rancang Balasan via RAG"*: Sistem mengambil pasal rujukan dari 10 SOP kampus dan merumuskan draf respons sopan berempati.
  - Admin meninjau draf balasan (*Human-in-the-Loop*), mengedit jika perlu, dan menekan *"Setujui & Publikasikan Tanggapan"*.

### 6.5 Halaman Riset Evaluasi Model & Live Playground (`/admin/model-evaluation`)
* **Tampilan:**
  - Header riset ilmiah dan telemetri hardware GPU RTX 4060, Intel Core i7, dan CUDA 12.8.
  - Tab 1: **Tabel Head-to-Head 3-Way Benchmark** (Baseline vs IndoBERT vs LLM Gemini).
  - Tab 2: **Ketahanan 6 Gaya Bahasa Mahasiswa** (Grafik batang komparasi Macro-F1).
  - Tab 3: **Matriks Konfusi Interaktif 11×11** (Heatmap diagonal sempurna IndoBERT 100% vs scatter LLM).
  - Tab 4: **Live Slang Playground**: Form interaktif di mana penguji/dosen dapat mengetik kalimat slang baru secara bebas dan melihat langsung prediksi biro, probabilitas softmax, serta latensi inferensi millisecond secara live.

---

## 7. MATRIKS TANGGUNG JAWAB TIM (RACI MATRIX)

| Modul & Komponen Kerja Proyek | Yoga (Lead) | Haikal (ML/Data) | Lukman (NLP/QA) |
|---|:---:|:---:|:---:|
| **Arsitektur Sistem & Desain REST API** | **Accountable & Responsible** | Consulted | Consulted |
| **Pembangunan Frontend Web React 18 & Mobile UX** | **Accountable & Responsible** | Informed | Informed |
| **Kurasi & Pelabelan Dataset 44.550 Baris** | Consulted | **Accountable & Responsible** | Consulted |
| **Kamus Leksikon Slang & Singkatan (200+ pasang)** | Informed | Consulted | **Accountable & Responsible** |
| **Pelatihan Baseline ML (TF-IDF + LinearSVC)** | Informed | **Accountable & Responsible** | Consulted |
| **Supervised Fine-Tuning IndoBERT di RTX 4060** | Consulted | **Accountable & Responsible** | Consulted |
| **Sistem Sanitasi Privasi Client-Side PII Masking** | Responsible | Informed | **Accountable & Responsible** |
| **Pembangunan Knowledge Base 10 SOP & RAG Engine** | Responsible | Informed | **Accountable & Responsible** |
| **Pengujian 3-Way Benchmark (6.682 Data Validasi)** | Consulted | **Accountable & Responsible** | Consulted |
| **Analisis Kesalahan Linguistik & Uji Sarkasme** | Informed | Consulted | **Accountable & Responsible** |
| **CI/CD GitHub Actions & Database Migrations** | **Accountable & Responsible** | Informed | Informed |
| **Penyusunan Naskah Laporan Ilmiah & Visualisasi** | **Responsible (Bab 1, 3, 4)** | **Responsible (Bab 3, 4, 5)** | **Responsible (Bab 2, 3, 4)** |

*Keterangan: R = Responsible (Pelaksana), A = Accountable (Penanggung Jawab Utama), C = Consulted (Konsultan Teknis), I = Informed (Penerima Informasi).*
