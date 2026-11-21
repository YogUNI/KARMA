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
* **Sprint 2 — Sintesis & Kurasi Dataset 44.550 Baris (Minggu 3–4):**
  - Pembangunan dataset masif 44.550 baris berimbang 11 biro UMB oleh Haikal.
  - Penerapan *Stratified Split* 70-15-15 dan penyegelan kriptografis SHA-256.
  - Sinkronisasi sanitasi data publik ke Hugging Face, GitHub, dan Kaggle.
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
