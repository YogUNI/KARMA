# 22 — Master Plan Pengembangan Menyeluruh KARMA (End-to-End System)

> **Dokumen Panduan Eksekusi Step-by-Step.**  
> Dokumen ini memetakan implementasi sistem KARMA dari hulu ke hilir (Frontend, Backend, Database PostgreSQL Supabase, Pipeline NLP/LLM, hingga Keamanan Biro Multi-Tenant UMB) agar setiap pengembangan tuntas, teruji, dan tidak ada aspek yang terlewat.  
> **Prinsip Utama**: Fokus satu step sampai 100% tuntas, diverifikasi dengan tes/browser, di-commit, baru beranjak ke step berikutnya.

---

## 🏛️ Pemetaan Biro Resmi Universitas Mercu Buana (UMB) & AI Triase

Sistem KARMA mengarahkan aspirasi mahasiswa ke dashboard biro resmi UMB secara otomatis berdasarkan pemecahan isu AI:

| Kode Kategori AI | Biro Resmi Universitas Mercu Buana | Singkatan | Kewenangan & Tanggung Jawab Biro UMB | Akun Login Admin Biro |
| :--- | :--- | :--- | :--- | :--- |
| **`AKD`** | **Biro Pembelajaran** | **BAP** | Administrasi akademik, kalender perkuliahan, jadwal UTS/UAS, KRS, kurikulum, nilai, yudisium, wisuda. | `biro.akademik@mercubuana.ac.id` |
| **`DSN`** | **Biro Penjaminan Mutu & Dekanat Fakultas** | **BPM** | Kinerja & kehadiran dosen, materi ajar, beban tugas kuliah, evaluasi dosen (EDOM). | `biro.mutu@mercubuana.ac.id` |
| **`FAS`** | **Biro Sarana dan Prasarana** | **BSP** | Pemeliharaan fisik kampus: AC kelas, kebersihan toilet/gedung, proyektor, parkiran, kantin, lab komputer. | `biro.sarana@mercubuana.ac.id` |
| **`ADM`** | **Biro Operasional Teknologi Informasi** | **BTI** | Layanan digital: Server SIAKAD (SIA), login SSO, jaringan WiFi kampus, email `@mercubuana.ac.id`. | `biro.ti@mercubuana.ac.id` |
| **`KEU`** | **Biro Administrasi Keuangan** | **BAK** | Biaya kuliah, UKT/SPP, tagihan VA bank, denda, refund, pencairan beasiswa. | `biro.keuangan@mercubuana.ac.id` |
| **`KMH`** | **Biro Kemahasiswaan** | **BIMA** | Ormawa (BEM, HIMA, DPM), izin kegiatan UKM, proposal dana kegiatan, prestasi mahasiswa. | `biro.kemahasiswaan@mercubuana.ac.id` |
| **`KSJ`** | **Satgas PPKS & Layanan Konseling** | **PPKS** | Kasus sensitif: Pencegahan kekerasan seksual, perundungan (*bullying*), diskriminasi, konseling mental. | `satgas.ppks@mercubuana.ac.id` |
| **`ALL`** | **Biro Kepuasan Pengguna / Rektorat** | **BKP** | Super Admin kampus: Pengawasan lintas biro, re-assign tiket, statistik performa penyelesaian komplain. | `admin@karma.ac.id` |

---

## 🗺️ Diagram Arsitektur Sistem Ujung-ke-Ujung

```
[MAHASISWA CIVITAS UMB]
         │ (Kirim curhat/keluhan bahasa bebas)
         ▼
 ┌──────────────────────────────────────────────────────────────┐
 │                    FRONTEND LAYER (REACT)                    │
 │  • / : Landing Page Interaktif & Narasi Aspirasi Kampus      │
 │  • /kirim : Form Keluhan (Real-time Counter, Filter PII)     │
 │  • /sukses : Tanda Terima Digital Resmi UMB & Kode Tiket     │
 │  • /status : Lembar Disposisi & Tracking Real-time           │
 │  • /admin/* : Portal Dashboard Terisolasi per Biro UMB       │
 └──────────────────────────────┬───────────────────────────────┘
                                │ REST JSON API (FastAPI)
                                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │                    BACKEND LAYER (FASTAPI)                   │
 │  1. Input Validation Pydantic v2 & Anti-Spam                 │
 │  2. Ticket Generator (8-char alfanumerik non-ambigu)         │
 │  3. masking.py: Sensor NIM UMB, Nama, Dosen, No HP, Email    │
 │  4. llm_provider.py: Abstraksi Gemini 3.1 Flash + Disk Cache │
 │  5. analyzer.py: Multi-Isu Triase Pydantic (BAP, BSP, dll)   │
 │  6. Auth JWT & Role-Based Biro Access Control                │
 └──────────────────────────────┬───────────────────────────────┘
                                │ SQLAlchemy 2.x (psycopg v3)
                                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │              DATABASE LAYER (POSTGRESQL SUPABASE)            │
 │  • complaints : Teks tersamar, prioritas, status disposisi   │
 │  • analyses   : Hasil parsing LLM, keyakinan, ringkasan     │
 │  • issues     : Multi-isu terpecah per biro UMB & evidence   │
 │  • admins     : Akun kredensial biro (BAP, BSP, BTI, dll)    │
 │  • replies    : Draf & persetujuan balasan resmi biro        │
 │  • audit_logs : Riwayat disposisi berkas dan tindakan admin │
 └──────────────────────────────────────────────────────────────┘
```

---

## 📌 Daftar Fase & Rincian Step-by-Step

### 🏛️ FASE 1: FRONTEND DESIGN & REFINEMENT (SELESAI ✅)
* **Step 1: Halaman Sukses Tanda Terima Berkas Resmi (`/sukses`)** ✅ [DONE]
* **Step 2: Halaman Admin Login & Portal Keamanan (`/admin/login`)** ✅ [DONE]
* **Step 3: Halaman Detail & Dashboard Verifikasi Biro (`/admin/keluhan/:id`)** ✅ [DONE]

---

### ⚙️ FASE 2: FONDASI BACKEND, DATABASE & PENYAMARAN (SELESAI ✅)
* **Step 4: Scaffold Backend FastAPI (`T-14`)** ✅ [DONE]
  - Kerangka FastAPI, CORS, health endpoint `GET /api/health`, Pydantic Settings v2, 100% test lulus.
* **Step 5: Setup Database PostgreSQL Supabase & Model SQLAlchemy 2.x (`T-15`)** ✅ [DONE]
  - Terhubung ke Supabase pooler AWS Singapore via `psycopg` v3.
  - 8 Model tabel SQLAlchemy deklaratif tercipta dan termigrasi via Alembic.
* **Step 6: Modul Privasi & Penyamaran Identitas PII (`masking.py` - `T-22`)** ✅ [DONE]
  - Sensor deterministik NIM (≥8 digit), Nomor HP, Email, Nama Mahasiswa, dan Gelar Dosen (`DOSEN_n`).
  - Lulus 150 kasus uji dataset sintetis (akurasi 100%).

---

### 🧠 FASE 3: PIPELINE NLP & ENDPOINT API

#### Step 7: Lapisan Abstraksi Penyedia LLM & Disk Cache (`llm_provider.py` - `T-23.1`) ✅ [DONE]
* **Tujuan**: Membangun gateway tunggal LLM berkecepatan tinggi, hemat kuota via Disk Cache SHA-256, dan mendukung MockProvider serta Google Gemini.
* **Hasil**: Disk Cache di `.cache/llm/`, klien Google Gemini REST API v1beta terintegrasi, 12/12 unit test lulus.

#### Step 8: Modul Triase Otomatis & Validator Pydantic (`analyzer.py` - `T-24`, `T-25.1`, `T-25.2`) ✅ [DONE]
* **Tujuan**: Menganalisis teks tersamar untuk mengekstrak multi-isu biro, prioritas, sentimen, ringkasan, dan verifikasi kutipan bukti (*evidence span*).
* **Hasil**: Validasi Pydantic v2 ketat, aturan pengaman kasus `KSJ` otomatis `needs_human_review=True`, live test Gemini 3.1 Flash Lite sukses sempurna.

#### Step 9: Endpoint Publik Aspirasi & Persistensi Supabase (`T-39`, `T-38.1`) ✅ [DONE]
* **Tujuan**: Menyediakan API publik untuk submit aspirasi mahasiswa dan tracking status tiket.
* **Hasil**: `POST /api/complaints` (menghasilkan tiket 8-karakter unik, memicu masking, AI triase, dan simpan record ke Supabase), `GET /api/complaints/{ticket_code}/status`, live data pertama berhasil masuk ke Supabase.

#### [CURRENT STEP] Step 10: Autentikasi Admin JWT & Multi-Tenant Biro Kampus (`T-40`, `T-41.1`, `T-41.2`) 🚀
* **Tujuan**: Menyediakan portal autentikasi resmi admin kampus UMB dan memisahkan akses antrean keluhan berdasarkan biro masing-masing (`BAP`, `BSP`, `BTI`, `BAK`, `BIMA`, `PPKS`, `ALL`).
* **Detail Pekerjaan**:
  1. Skrip Seeding Akun Seluruh Biro UMB (`scripts/create_admin.py`):
     - Super Admin / BKP (`admin@karma.ac.id`)
     - Biro Pembelajaran / Akademik (`biro.akademik@mercubuana.ac.id`)
     - Biro Sarana Prasarana (`biro.sarana@mercubuana.ac.id`)
     - Biro Teknologi Informasi (`biro.ti@mercubuana.ac.id`)
     - Biro Administrasi Keuangan (`biro.keuangan@mercubuana.ac.id`)
     - Biro Kemahasiswaan (`biro.kemahasiswaan@mercubuana.ac.id`)
     - Satgas PPKS Kasus Sensitif (`satgas.ppks@mercubuana.ac.id`)
  2. `POST /api/auth/login`: Verifikasi password bcrypt (atau argon2) dan penerbitan token JWT HS256 dengan payload `sub`, `email`, `role`, dan `biro`.
  3. Dependency Keamanan FastAPI `get_current_admin`: Memvalidasi Authorization Bearer JWT pada setiap endpoint admin.
  4. `GET /api/admin/complaints`: Menampilkan daftar keluhan dengan filtering otomatis:
     - Jika admin biro (misal: `BSP`), hanya tampilkan keluhan yang memiliki isu kategori fasilitas `FAS`.
     - Jika Super Admin (`ALL`), tampilkan seluruh keluhan kampus.
     - Mendukung filter status (`baru`, `diproses`, `selesai`), prioritas, pencarian kata kunci (`q`), dan paginasi.
  5. `GET /api/admin/complaints/{id}`: Menampilkan detail lengkap keluhan, hasil bedah AI, multi-isu, entitas, dan riwayat balasan.
  6. `PATCH /api/admin/complaints/{id}`: Update status penanganan tiket dan disposisi antar biro.
* **Kriteria Selesai (DoD)**:
  - Seluruh akun biro UMB bisa login dan menerima token JWT valid.
  - Data inbox terfilter presisi sesuai kewenangan biro masing-masing.
  - Unit test auth dan admin inbox lulus 100%.

#### Step 11: Modul Draf Balasan Resmi & Persetujuan Admin (`reply.py` - `T-36.1`, `T-41.3`) — [STATUS: SELESAI] ✅
* **Tujuan**: Membantu biro menyusun draf tanggapan empatik secara otomatis dan mewajibkan persetujuan (*approval*) manusia sebelum tampil ke mahasiswa.
* **Detail Pekerjaan**:
  1. Integrasi prompt draf balasan `prompts/reply_v1.txt` (hanya untuk keluhan non-sensitif).
  2. Pengaman ketat: Keluhan dengan flag `sensitive=True` dilarang membuat draf otomatis (HTTP 409).
  3. `POST /api/admin/complaints/{id}/reply-draft`: Menghasilkan draf respons resmi berdasarkan ringkasan masalah.
  4. `POST /api/admin/complaints/{id}/reply`: Admin menyunting dan menyetujui balasan final (`approved_at`, `approved_by`).
  5. Status keluhan otomatis terupdate menjadi `selesai` atau `diproses` setelah balasan disetujui.
* **Kriteria Selesai (DoD)**:
  - Balasan hanya dapat dilihat di portal mahasiswa jika sudah diberi stempel persetujuan admin (Terverifikasi di Supabase & API).
  - Kasus sensitif terbukti menolak pembuatan draf otomatis (409 Conflict code: `SENSITIVE_NO_AUTOREPLY`).
  - 35/35 tes Pytest lulus 100%. Live LLM Gemini flash-lite berhasil menghasilkan rekomendasi resmi dan disimpan ke DB.


#### Step 12: Integrasi Jembatan Frontend (Frontend-Backend Full Wiring) — [STATUS: SELESAI] ✅
* **Tujuan**: Menghubungkan seluruh antarmuka React di browser secara langsung dengan API backend FastAPI.
* **Detail Pekerjaan**:
  1. Konfigurasi `frontend/src/lib/api.js` untuk memanggil endpoint riil FastAPI `http://localhost:8000/api` dan Vite Proxy `/api`.
  2. Sinkronisasi halaman kirim keluhan (`/kirim` ➡️ `POST /api/complaints`).
  3. Sinkronisasi halaman pelacakan status (`/status` ➡️ `GET /api/complaints/{ticket_code}/status`).
  4. Sinkronisasi portal admin (`/admin/login` & `/admin/inbox` ➡️ JWT login & filtered complaints list).
  5. Penyediaan fallback graceful jika server offline tanpa memutus pengalaman pengguna.
* **Kriteria Selesai (DoD)**:
  - Pengujian alur utuh via browser: kirim aspirasi dari form web -> AI menganalisis -> data diarahkan ke halaman sukses tiket unik (`F88VP7MZ`) -> dicek di halaman pelacakan status secara presisi.
  - Vitest test suite 6/6 lulus (100%).
  - Uji live browser subagent terverifikasi penuh dan rekaman WebP tersimpan.


#### Step 13: Deteksi Duplikat Semantik & Pengelompokan Cluster (`embeddings.py` & `duplicates.py` - `T-34`, `T-35`) — [STATUS: SELESAI] ✅
* **Tujuan**: Mencegah penumpukan keluhan berulang dengan mengelompokkan masalah serupa ke dalam klaster isu kampus.
* **Detail Pekerjaan**:
  1. Ekstraksi vektor embedding teks keluhan menggunakan n-gram hashing L2-normalized (`embeddings.py`) tanpa dependensi berat.
  2. Perhitungan cosine similarity terhadap keluhan yang sedang terbuka (`duplicates.py`).
  3. Pengelompokan inkremental ke tabel `clusters` dan `cluster_members` di database Supabase.
  4. Integrasi endpoint `GET /api/admin/clusters` dan keterkaitan `similar_complaints` di halaman detail keluhan.
* **Kriteria Selesai (DoD)**:
  - Keluhan yang memiliki maksud sama (keluhan AC Lab B-202) berhasil ditautkan sebagai duplikat/mirip dengan skor kemiripan presisi.
  - Klaster isu otomatis terbentuk dan tersimpan di tabel `clusters` & `cluster_members` Supabase live.
  - 38/38 tes Pytest lulus 100%.


#### Step 14: Verifikasi Akhir, Audit Keamanan & Demo Readiness Check
* **Tujuan**: Memastikan aplikasi 100% bebas bug, data privat terlindungi, dan siap dipresentasikan di hadapan dosen penguji NLP.
* **Detail Pekerjaan**:
  1. Audit keamanan: Verifikasi tidak ada API Key, password, atau teks keluhan mentah yang bocor di log maupun Git commit.
  2. Pengujian end-to-end smoke test lintas biro (uji login tiap biro, uji kasus darurat KSJ, uji keluhan multi-isu).
  3. Dokumentasi panduan demo interaktif di `README.md`.
* **Kriteria Selesai (DoD)**:
  - Semua 14 langkah tuntas, seluruh test suite hijau, aplikasi siap pakai dan siap demo.

---

## 🚦 Status Pengerjaan Saat Ini

| Step | Deskripsi | Status | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Step 1** | Halaman Sukses Tanda Terima Berkas Resmi (`/sukses`) | **Done** ✅ | Yoga (Fullstack Lead) |
| **Step 2** | Halaman Admin Login & Portal Keamanan (`/admin/login`) | **Done** ✅ | Yoga |
| **Step 3** | Halaman Detail & Dashboard Verifikasi Biro | **Done** ✅ | Yoga |
| **Step 4** | Scaffold Backend FastAPI (`T-14`) | **Done** ✅ | Lukman / Yoga |
| **Step 5** | Database PostgreSQL Supabase, SQLAlchemy 2 & Alembic (`T-15`) | **Done** ✅ | Lukman |
| **Step 6** | Modul Privasi & Penyamaran Identitas (`masking.py` - `T-22`) | **Done** ✅ | Lukman |
| **Step 7** | Abstraksi LLM Provider & Disk Cache (`llm_provider.py` - `T-23.1`) | **Done** ✅ | Lukman |
| **Step 8** | Triase Otomatis & Validator Pydantic (`analyzer.py` - `T-24`, `T-25`) | **Done** ✅ | Lukman |
| **Step 9** | Endpoint Publik Aspirasi & Persistensi Supabase (`T-39`, `T-38.1`) | **Done** ✅ | Yoga |
| **Step 10** | Autentikasi Admin JWT & Multi-Tenant Biro Kampus UMB | **Done** ✅ | Yoga / Lukman |
| **Step 11** | **Modul Draf Balasan Resmi & Persetujuan Admin (`reply.py`)** | **Sedang Dikerjakan (Next)** 🚀 | Lukman / Yoga |
| **Step 12** | Integrasi Jembatan Frontend (Frontend-Backend Full Wiring) | Todo | Yoga |
| **Step 13** | Deteksi Duplikat Semantik & Pengelompokan Cluster | Todo | Haikal / Lukman |
| **Step 14** | Verifikasi Akhir, Audit Keamanan & Demo Readiness Check | Todo | All |
