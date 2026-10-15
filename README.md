# KARMA — Keluhan Akademik dan Respons Mahasiswa Otomatis

<div align="center">

<img src="frontend/public/logo_umb_official.png" alt="Universitas Mercu Buana Logo" width="120" style="margin-bottom: 12px;"/>

# 🏛️ KARMA (Universitas Mercu Buana)
### *Sistem Triase Cerdas & Disposisi Aspirasi Mahasiswa Berbasis Multi-Stage NLP & LLM Domain-Adapted*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 18](https://img.shields.io/badge/React-18.3-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-6.0-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Google Gemini API](https://img.shields.io/badge/Google%20Gemini-1.5%20%7C%202.0-8E75C2?style=for-the-badge&logo=google-gemini&logoColor=white)](https://ai.google.dev/)
[![IndoBERT](https://img.shields.io/badge/Model-IndoBERT%20Base-FFA000?style=for-the-badge&logo=huggingface&logoColor=white)](https://huggingface.co/indobenchmark/indobert-base-uncased)
[![Pytest](https://img.shields.io/badge/Backend%20Tests-56%2F56%20Passed-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Vitest](https://img.shields.io/badge/Frontend%20Tests-11%2F11%20Passed-brightgreen?style=for-the-badge&logo=vitest&logoColor=white)](https://vitest.dev/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

<br/>

**Proyek Riset Tugas Besar Mata Kuliah Natural Language Processing (NLP)**  
*Program Studi Teknik Informatika — Fakultas Ilmu Komputer, Universitas Mercu Buana*  
**Tim Pengembang**: Yoga (Lead) • Haikal (ML/Data) • Lukman (NLP/Platform)

[Fitur Utama](#-fitur-utama--keunggulan) • [Arsitektur Sistem](#-arsitektur-sistem--pipeline-nlp) • [Taksonomi 7 Biro](#-taksonomi-7-biro-resmi-umb) • [Dataset 7.350 Baris](#-dataset-masif-7350-keluhan) • [Panduan Setup](#-panduan-setup-lokal-cepat) • [Tim Pengembang](#-tim-pengembang)

---

</div>

<br/>

## 🌟 Cuplikan Antarmuka (Showcase Preview)

<div align="center">

### 1. Landing Page Interaktif & Portal Aspirasi Mahasiswa
*Menerima bahasa santai, slang Jakarta/Jaksel, singkatan chat, dan campur kode — otomatis menerbitkan Lembar Disposisi Triase Kampus resmi.*

<img src="assets/screenshots/karma_landing_page.png" alt="KARMA Landing Page" width="95%" style="border-radius: 12px; box-shadow: 0 12px 36px rgba(0,0,0,0.15); margin-bottom: 24px;"/>

<br/>

### 2. Sobat KARMA AI Assistant (Typewriter Streaming & Light Modern Glass)
*Chatbot cerdas dengan persona ramah sobat kampus, efek ketikan mengalir real-time, zero-knowledge PII masking, dan chip navigasi biro.*

<img src="assets/screenshots/karma_chat_assistant.png" alt="KARMA AI Assistant" width="95%" style="border-radius: 12px; box-shadow: 0 12px 36px rgba(0,0,0,0.15); margin-bottom: 24px;"/>

<br/>

### 3. Mission Control Dashboard Biro & Telemetri Platform
*Portal operasional multi-tenant terisolasi per biro UMB, telemetri lalu lintas web ala Datadog/Vercel, serta kontrol sakelar server (Kill-Switch Maintenance).*

<img src="assets/screenshots/karma_admin_triage.jpg" alt="KARMA Mission Control Triage" width="95%" style="border-radius: 12px; box-shadow: 0 12px 36px rgba(0,0,0,0.15);"/>

</div>

<br/>

---

## 📖 Latar Belakang & Nilai Ilmiah (Academic Context)

Keluhan mahasiswa di lingkungan perguruan tinggi kerap kali disampaikan melalui kanal tidak resmi dengan gaya bahasa yang **sangat informal, emosional, sarat singkatan chat (SMS/WA), slang Jaksel/Jakarta, typo berat, hingga campur kode bahasa Inggris**. Akibatnya:

1. **Birokrasi Kampus Lambat**: Admin biro harus membaca ratusan pesan secara manual untuk menentukan siapa yang berwenang menindaklanjuti.
2. **Keluhan Kritis Tertimbun**: Isu darurat (seperti pelecehan seksual atau fasilitas rusak yang membahayakan) tertumpuk di bawah keluhan administratif biasa.
3. **Model NLP Tradisional Gagal**: Rule-based classifier dan model bag-of-words kaku sangat rentan salah rute ketika dihadapkan pada bahasa prokem dan sarkasme.

### 🎯 Solusi KARMA
**KARMA** hadir sebagai platform cerdas ujung-ke-ujung yang mematangkan pemrosesan bahasa alami melalui **Multi-Stage NLP Architecture**:
- **Zero-Knowledge Privacy Masker**: Menyensor data pribadi (NIM, Nama, Dosen, No HP, Email) secara deterministik sebelum teks menyentuh model AI.
- **Ekstraksi Inti Masalah (*Core Subject Extraction*)**: Merangkum esensi keluhan ke dalam 1 kalimat padat dan faktual.
- **Tri-Method Scientific Comparison**: Membandingkan secara ilmiah performa **TF-IDF + Classifier Baseline**, **Supervised Fine-Tuning IndoBERT (`indobert-base-uncased`)**, serta **LLM Google Gemini API** yang diinjeksi katalog wewenang 7 biro UMB.
- **Unsupervised Topic Modeling**: Menganalisis klaster isu laten kampus menggunakan N-Gram, LSA, dan BERTopic untuk menghasilkan visualisasi mindmap akademis bagi pengambil kebijakan universitas.

---

## 🏛️ Taksonomi 7 Biro Resmi Universitas Mercu Buana

Sistem KARMA secara presisi mendisposisikan aspirasi civitas akademika ke **7 biro penanggung jawab resmi UMB**:

| Kode | Biro Resmi Universitas Mercu Buana | Wewenang & Lingkup Penanganan | Contoh Aspirasi Mahasiswa |
| :---: | :--- | :--- | :--- |
| **`BSP`** | **Biro Sarana dan Prasarana** | Pemeliharaan fasilitas fisik: AC mati, toilet kotor, proyektor rusak, lift macet, fasilitas parkir, kebersihan gedung. | *"AC di ruang D-202 Kampus Meruya mati netes air, gerah banget pas kuliah."* |
| **`BAP`** | **Biro Administrasi Pembelajaran** | Layanan akademik, jadwal bentrok, kuota kelas KRS habis, kalender ujian (UTS/UAS), nilai belum keluar, yudisium/wisuda. | *"Jadwal kuliah Basis Data bentrok sama RPL di portal SIA, tolong bukain kelas baru."* |
| **`BPM`** | **Biro Penjaminan Mutu & Dekanat** | Kualitas & mutu belajar-mengajar: Kinerja dosen, dosen tidak hadir tanpa kabar, materi tugas di luar silabus, transparansi nilai. | *"Dosen matkul Kalkulus gak pernah masuk kelas tapi tiba-tiba ngasih tugas seabrek."* |
| **`BTI`** | **Biro Teknologi Informasi** | Infrastruktur digital: Server SIAKAD down saat war KRS, Wi-Fi kampus tidak bisa konek, lupa password SSO, kendala email UMB. | *"Server SIA UMB down 502 bad gateway pas jam pemilihan KRS semester baru."* |
| **`BAK`** | **Biro Administrasi Keuangan** | Keuangan mahasiswa: Validasi pembayaran UKT/SPP virtual account bank, denda keterlambatan, pengajuan cicilan, beasiswa. | *"Udah transfer UKT via virtual account tapi status bayar di sistem belum lunas."* |
| **`BIMA`** | **Biro Kemahasiswaan & Alumni** | Organisasi mahasiswa: Izin kegiatan UKM/BEM/HIMA, proposal pendanaan acara, dispensasi lomba akademik/non-akademik. | *"Pengajuan proposal dana kegiatan turnamen futsal BEM belum ada kabar dari biro."* |
| **`PPKS`** | **Satgas Pencegahan & Penanganan KS** | **Kasus Sensitif & Darurat**: Pelecehan seksual, kekerasan seksual verbal/fisik, perundungan (*bullying*), diskriminasi kampus. | *(Langsung dialihkan ke jalur darurat; 100% penanganan konseling manusia).* |

> 🛡️ **KSJ & Sensitive Case Safe Harbor**: Kasus berkategori `KSJ` atau terdeteksi sensitif **tidak pernah dibuatkan balasan otomatis oleh AI** dan secara wajib ditandai `needs_human_review = True` untuk ditangani langsung oleh konselor Satgas PPKS UMB.

---

## 🗺️ Arsitektur Sistem & Pipeline NLP

```mermaid
flowchart TD
    subgraph MAHASISWA["Civitas Akademika UMB"]
        A[Input Keluhan Bahasa Bebas / Slang] --> B[Sobat KARMA Chatbot / Form Aspirasi]
    end

    subgraph SECURITY["Lapisan Keamanan & Privasi"]
        B --> C["services/masking.py (Zero-Knowledge Masker)"]
        C -->|Deteksi Regex + NER| D["Sensor NIM, Nama, Dosen (DOSEN_n), No HP, Email"]
    end

    subgraph NLP_ENGINE["Multi-Stage NLP & Inference Engine"]
        D --> E{Triase & Klasifikasi Cerdas}
        E -->|Metode 1: Baseline| F["TF-IDF + Logistic Regression / SVM"]
        E -->|Metode 2: SFT Lokal| G["IndoBERT Fine-Tuned (indobert-base-uncased)"]
        E -->|Metode 3: LLM Engine| H["Google Gemini API + Domain Knowledge Injection"]
        
        H --> I["Pydantic v2 Strict Structured Parser"]
        I --> J["Ekstraksi Core Subject (1 Kalimat)"]
        I --> K["Penentuan Target Biro (7 Biro UMB)"]
        I --> L["Estimasi Urgensi (Rendah/Sedang/Tinggi) & Sentimen"]
        I --> M["Deteksi Kasus Sensitif (PPKS Safe Harbor)"]
    end

    subgraph STORAGE["Database Layer (PostgreSQL)"]
        J & K & L & M --> N[(PostgreSQL DB via SQLAlchemy 2.x)]
        N --> O["complaints (Teks Tersamar + Hash Tiket)"]
        N --> P["analyses (Hasil Prediksi & Evidences)"]
        N --> Q["audit_logs & telemetri"]
    end

    subgraph ADMIN_OPS["Mission Control & Biro Portal"]
        N --> R[Multi-Tenant Dashboard per Biro]
        R --> S[Lembar Disposisi Digital Resmi UMB]
        R --> T[Active Learning Feedback / Admin Correction]
        R --> U[Topic Modeling Mindmap & Analytics]
    end
```

---

## ✨ Fitur Utama & Keunggulan

### 1. 🤖 Sobat KARMA AI Assistant (Widget Chat Cerdas)
- **Typewriter Streaming Real-Time**: Animasi pengetikan mengalir adaptif (~16ms per token) layaknya berdialog dengan ChatGPT atau Claude.
- **Aestetika Light Modern Glass**: Desain *frosted glass* (`bg-white/95 backdrop-blur-2xl`) berpadu dengan palet warna resmi UMB (Navy `#1e3a8a`, Amber Emas `#f59e0b`, dan Slate).
- **Persona Sobat Kampus**: Menghindari format kaku `### heading`; menggunakan 2–3 paragraf hangat (60–120 kata) yang solutif dan empatik.
- **Biro Routing & Action Chips**: Memberikan kartu pintas disposisi (*"Lapor Fasilitas ke BSP"*, *"Cek Status Tiket"*) dan rekomendasi pertanyaan lanjutan.
- **Ephemeral Session Security**: Riwayat obrolan direset otomatis setiap halaman di-refresh untuk menjamin kerahasiaan civitas di komputer umum kampus.

### 2. 📋 Lembar Disposisi Triase Kampus Otomatis
- **Penerbitan Kode Tiket 8-Karakter Unik**: Contoh `#B4N8K19L` untuk pelacakan transparan tanpa mewajibkan mahasiswa membuat akun login.
- **Instruksi Penanganan Biro**: AI merumuskan poin instruksi lapangan teknis untuk biro penanggung jawab UMB.
- **Tracking Real-time Status**: Mulai dari `Diajukan` ➜ `Diverifikasi Biro` ➜ `Ditindaklanjuti` ➜ `Selesai`.

### 3. 🛡️ Modul Penyamaran Identitas (*Zero-Knowledge Masking*)
- Seluruh teks mentah diproses lokal melalui `services/masking.py` sebelum dikirim ke API pihak ketiga.
- Mengubah entitas sensitif secara deterministik:
  - `NIM 41521010099` ➜ `[NIM_1]`
  - `Pak Bambang S.T.` ➜ `[DOSEN_1]`
  - `081299887766` ➜ `[NO_HP_1]`
  - `yoga@gmail.com` ➜ `[EMAIL_1]`

### 4. 🎛️ Mission Control Dashboard & Telemetri Platform
- **Multi-Tenant Biro Login**: Kredensial khusus untuk masing-masing biro (`biro.sarana@mercubuana.ac.id`, `biro.akademik@mercubuana.ac.id`, dll).
- **Koreksi Admin (*Active Learning Loop*)**: Admin biro dapat mengoreksi target biro atau urgensi hasil analisis AI, tersimpan otomatis untuk audit dataset.
- **Kill-Switch Server Maintenance**: Sakelar darurat pemeliharaan server dengan sinkronisasi instan via SSE/Polling dan bypass otentikasi biro.
- **Telemetri Lalu Lintas Web**: Monitoring metrik latensi, volume request, error rate, dan distribusi kategori ala Datadog/Vercel.

---

## 📊 Dataset Masif (7.350 Keluhan Berlabel Resmi)

Sebagai pilar utama mata kuliah NLP, KARMA memiliki dataset skala masif sebesar **7.350 keluhan berlabel** yang terdistribusi seimbang di 7 biro UMB:

| Berkas Dataset | Biro UMB | Jumlah Baris | Ragam Bahasa yang Dicakup |
| :--- | :---: | :---: | :--- |
| `data/biro/dataset_bsp_sarpras.csv` | **BSP** | 1.050 baris | AC mati, proyektor buram, toilet bocor, lift mati, parkir semrawut |
| `data/biro/dataset_bap_pembelajaran.csv` | **BAP** | 1.050 baris | Kuota kelas penuh, jadwal bentrok di SIA, nilai KHS belum update |
| `data/biro/dataset_bpm_mutu_dosen.csv` | **BPM** | 1.050 baris | Dosen telat/absen, materi kuliah tidak jelas, tugas tidak proporsional |
| `data/biro/dataset_bti_teknologi_informasi.csv` | **BTI** | 1.050 baris | SIAKAD down, server error 502, Wi-Fi lambat, SSO tidak bisa login |
| `data/biro/dataset_bak_keuangan.csv` | **BAK** | 1.050 baris | Tagihan UKT belum sinkron, virtual account error, permohonan cicilan |
| `data/biro/dataset_bima_kemahasiswaan.csv` | **BIMA** | 1.050 baris | Proposal kegiatan UKM, legalitas HIMA, beasiswa, dispensasi lomba |
| `data/biro/dataset_ppks_satgas.csv` | **PPKS** | 1.050 baris | Pelecehan seksual verbal/fisik, catcalling, kekerasan, bullying |
| **Total Keseluruhan** | **7 Biro** | **7.350 baris** | **100% Berlabel & Beranotasi Multi-Atribut** |

---

## 🛠️ Tech Stack & Ekosistem Teknologi

| Layer | Teknologi Utama | Kegunaan |
| :--- | :--- | :--- |
| **Frontend** | React 18, Vite, Tailwind CSS, Recharts | UI responsif, visualisasi telemetri, glassmorphism, SPA routing |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2 | RESTful API berkinerja tinggi, validasi skema ketat, rate limiting |
| **Database** | PostgreSQL 15+, SQLAlchemy 2.x, Alembic | Relational DB, pooling koneksi via `psycopg` v3, migrasi terkelola |
| **LLM & Prompting** | Google Gemini API (1.5 Flash / 2.0 Flash Lite) | In-context reasoning, zero/few-shot extraction, conversational AI |
| **Local NLP / ML** | IndoBERT (`indobert-base-uncased`), PyTorch | Supervised Fine-Tuning klasifikasi teks multi-kelas lokal |
| **Baseline & Utils** | Scikit-Learn, Pandas, NLTK, Sentence-Transformers | TF-IDF baseline, clustering semantik, ekstraksi N-Gram & LSA |
| **Quality & Tests** | Pytest, Vitest, Testing Library, Ruff, Black | Unit testing, integration testing, mocking LLM, audit linting |

---

## 📁 Struktur Direktori Repositori

```plaintext
KARMA/
├── backend/                        # REST API FastAPI & Service NLP
│   ├── app/
│   │   ├── api/                    # Router: /complaints, /chat, /admin, /auth
│   │   ├── core/                   # Konfigurasi Pydantic Settings & Keamanan
│   │   ├── db/                     # Sesi SQLAlchemy & Model Database Deklaratif
│   │   ├── schemas/                # Skema Pydantic v2 Input/Output
│   │   └── services/               # Masking, LLM Provider, Analyzer, Chat Service
│   ├── tests/                      # 56 Test Suite Pytest (Semua Mocked)
│   └── alembic/                    # Skrip Migrasi Skema Database
├── frontend/                       # Web Client Single Page Application (React)
│   ├── src/
│   │   ├── components/             # ChatBotWidget, AdminTriage, Navbar, Footer
│   │   ├── pages/                  # Home, Form Kirim, Cek Status, Admin Dashboard
│   │   ├── lib/                    # API Bridge, Markdown Parser, Telemetry Tracker
│   │   └── styles/                 # Tailwind CSS & Custom Animation Tokens
│   └── src/test/                   # 11 Test Suite Vitest
├── data/
│   ├── biro/                       # 7.350 Baris Dataset Resmi 7 Biro UMB (.csv)
│   ├── raw/                        # Penyimpanan data mentah awal
│   └── splits/                     # Pembagian train, val, dan test
├── ml/
│   ├── baseline/                   # Pipeline TF-IDF + Classifier Baseline
│   ├── indobert/                   # Skrip SFT PyTorch / HuggingFace Transformers
│   └── utils/                      # Evaluasi Macro-F1, Confusion Matrix, Kappa
├── prompts/                        # System Prompt v1/v2, Few-shot Exemplars JSON
├── docs/                           # Dokumentasi Komprehensif Arsitektur & Proyek
└── assets/                         # Asset Screenshot & Identitas Visual
```

---

## 🚀 Panduan Setup Lokal Cepat

### Prasyarat
- **Python**: Versi `3.11` atau lebih baru
- **Node.js**: Versi `18.x` atau `20.x` (LTS)
- **PostgreSQL**: Docker Engine atau layanan PostgreSQL (Supabase / Neon / Lokal)
- **Git**

### 1. Kloning Repositori
```bash
git clone https://github.com/YogUNI/KARMA.git
cd KARMA
```

### 2. Setup Backend (FastAPI)
```bash
cd backend

# Buat virtual environment
python -m venv venv

# Aktivasi virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1
# (Atau di Linux/macOS: source venv/bin/activate)

# Pasang dependensi
pip install -r requirements.txt

# Salin konfigurasi environment
cp .env.example .env
# Edit .env dan masukkan DATABASE_URL serta GEMINI_API_KEY Anda

# Jalankan migrasi database
alembic upgrade head

# Jalankan server FastAPI
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
> Server backend akan berjalan di `http://127.0.0.1:8000` (Dokumentasi API Swagger interaktif tersedia di `/docs`).

### 3. Setup Frontend (React + Vite)
Buka terminal baru:
```bash
cd frontend

# Pasang dependensi npm
npm install

# Jalankan server pengembangan Vite
npm run dev
```
> Aplikasi web frontend akan aktif di `http://localhost:4040` (atau port default Vite).

### 4. Inisialisasi Akun Admin Biro
Untuk mengisi akun admin seluruh biro UMB ke dalam database:
```bash
# Jalankan skrip pembuat admin (idempoten)
python scripts/create_admin.py
```
Akun siap pakai:
- **Super Admin**: `admin@karma.ac.id` (Password: `AdminKarma2026!`)
- **Admin Sarpras (BSP)**: `biro.sarana@mercubuana.ac.id` (Password: `BiroSarana2026!`)
- **Admin Akademik (BAP)**: `biro.akademik@mercubuana.ac.id` (Password: `BiroAkademik2026!`)

---

## 🧪 Pengujian & Jaminan Mutu (*Quality Assurance*)

KARMA menerapkan standar pengujian ketat di mana setiap modul diuji menggunakan unit testing otomatis:

### Menjalankan Test Backend (Pytest)
```bash
cd backend
python -m pytest tests/ -v
```
> *Hasil*: **56 passed** (Termasuk pengujian chat API, masking PII, analyzer, rate limiter, dan auth). Semua panggilan LLM di-mock sesuai standar pengujian.

### Menjalankan Test Frontend (Vitest)
```bash
cd frontend
npm test -- --run
```
> *Hasil*: **11 passed** (Termasuk pengujian rendering home page, bridge API, dan state manager maintenance).

---

## 👥 Tim Pengembang (Development Team)

Proyek ini dibangun dengan penuh dedikasi oleh mahasiswa **Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana**:

<table align="center">
  <tr>
    <td align="center" width="33%">
      <img src="frontend/public/karma-bot.png" width="90" style="border-radius: 50%; margin-bottom: 8px;"/><br/>
      <b>Yoga</b><br/>
      <sub><b>Fullstack Lead & Repo Owner</b></sub><br/>
      <small>Arsitektur Sistem, Backend API, Frontend React, Integrasi Gemini LLM, Typewriter Engine, Desain UI/UX</small>
    </td>
    <td align="center" width="33%">
      <img src="frontend/public/karma-bot.png" width="90" style="border-radius: 50%; margin-bottom: 8px;"/><br/>
      <b>Haikal</b><br/>
      <sub><b>Data & Machine Learning Engineer</b></sub><br/>
      <small>Koleksi & Pelabelan Dataset 7.350 Baris, Baseline TF-IDF, IndoBERT Fine-Tuning, Evaluasi Macro-F1</small>
    </td>
    <td align="center" width="33%">
      <img src="frontend/public/karma-bot.png" width="90" style="border-radius: 50%; margin-bottom: 8px;"/><br/>
      <b>Lukman</b><br/>
      <sub><b>NLP/LLM & Platform/QA Engineer</b></sub><br/>
      <small>Pipeline Masking PII, Domain Knowledge Injection, Prompt Engineering, Skema Database & CI/Security</small>
    </td>
  </tr>
</table>

---

## 📜 Lisensi & Etika Privasi

- **Lisensi**: Proyek ini dirilis di bawah lisensi [MIT](LICENSE).
- **Etika Privasi**: KARMA tidak pernah menyimpan data identitas mentah mahasiswa ke basis data publik maupun meneruskannya ke penyedia model bahasa pihak ketiga.
- **Batasan Akademis**: Proyek ini dikembangkan dalam rangka Tugas Besar Mata Kuliah Natural Language Processing Universitas Mercu Buana Tahun Akademik 2026.

<div align="center">
  <br/>
  <b>Dibuat dengan ❤️ dan dedikasi oleh Mahasiswa Universitas Mercu Buana</b><br/>
  <i>"Mercu Buana Bisa Lebih Baik, Tanpa Ragu & Tanpa Takut."</i>
</div>
