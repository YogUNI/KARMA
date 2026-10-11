# 22 — Master Plan Pengembangan Menyeluruh KARMA (End-to-End System)

> **Dokumen Panduan Eksekusi Step-by-Step.**  
> Dokumen ini memetakan implementasi sistem KARMA dari hulu ke hilir (Frontend, Backend, Database PostgreSQL, Pipeline NLP/LLM, hingga Keamanan) agar setiap pengembangan tuntas, teruji, dan tidak ada aspek yang terlewat.
> **Prinsip Pengerjaan**: Fokus satu step sampai 100% tuntas, diverifikasi dengan tes/browser, di-commit, baru beranjak ke step berikutnya.

---

## 🗺️ Diagram Arsitektur Sistem Ujung-ke-Ujung

```
[MAHASISWA CIVITAS UMB]
         │
         │ (Input aspirasi santai/slang)
         ▼
 ┌──────────────────────────────────────────────────────────────┐
 │                    FRONTEND LAYER (REACT)                    │
 │  • / : Landing Page Interaktif & Narasi Kampus               │
 │  • /kirim : Form Keluhan (Counter, Sanitasi PII Client-Side) │
 │  • /sukses : Tanda Terima Digital Resmi & QR/Struk Cetak     │
 │  • /status : Lembar Berkas Disposisi Fisik-Digital           │
 │  • /admin/* : Portal Dashboard Triase & Biro Verifikator     │
 └──────────────────────────────┬───────────────────────────────┘
                                │ REST JSON (api.js: Auto-Switch Mock / Real API)
                                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │                    BACKEND LAYER (FASTAPI)                   │
 │                                                              │
 │  1. Rate Limiting & Input Validation (Pydantic v2)           │
 │  2. Ticket Generator (8-char alfanumerik non-ambigu)         │
 │  3. masking.py: Sensor NIM UMB, No HP, Email, Nama Civitas   │
 │  4. llm_provider.py: Abstraksi Gemini/OpenAI + Disk Cache    │
 │  5. analyzer.py: Triase Multi-Kategori (BSP, BAP, BAK, dsb)  │
 │  6. embeddings.py + duplicates.py: Deteksi Duplikat/Mirip    │
 │  7. reply.py: Penyusunan Draf Respons Resmi Biro Kampus      │
 └──────────────────────────────┬───────────────────────────────┘
                                │ SQLAlchemy 2.x + psycopg v3 (Alembic)
                                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │                   DATABASE LAYER (POSTGRESQL)                │
 │  • complaints : Hanya menyimpan teks tersamar (text_masked)  │
 │  • analyses   : Metadata performa LLM, emosi, keyakinan      │
 │  • issues     : Rincian masalah per unit & evidence_span     │
 │  • embeddings : Kolom real[] untuk pencocokan vektor lokal   │
 │  • admins     : Kredensial terenkripsi petugas verifikator   │
 │  • audit_logs : Jejak rekam perubahan & disposisi berkas     │
 └──────────────────────────────────────────────────────────────┘
```

---

## 📌 Daftar Fase & Rincian Step-by-Step

### 🏛️ FASE 1: FRONTEND PERFECTION (Penyelesaian Antarmuka Tanpa Celah)

#### [CURRENT STEP] Step 1: Halaman Sukses Tanda Terima Berkas Resmi (`/sukses`)
* **Tujuan**: Mengubah halaman konfirmasi tiket menjadi **Tanda Terima Digital / Resi Bukti Aspirasi Resmi Universitas Mercu Buana** yang berwibawa, otentik, dan fungsional.
* **Detail Pekerjaan**:
  1. Header resi digital dengan identitas registrasi kampus UMB, tanggal & cap waktu pelaporan.
  2. Komponen kartu tiket monospaced dengan fitur salin 1-klik yang menonjol dan jelas.
  3. Tombol aksi praktis: **Cetak / Simpan Bukti Tanda Terima** (Printable view) dan **Lacak Langsung di Status**.
  4. Ringkasan maklumat privasi: jaminan bahwa NIM, nama, dan kontak telah disanitasi secara ketat oleh sistem.
  5. Navigasi kembali ke beranda atau mengirim aduan baru dengan transisi yang mulus.
* **Kriteria Selesai (DoD)**:
  - Tampilan selaras dengan tema fisik-digital halaman `/status`.
  - Tombol salin dan navigasi berfungsi lancar.
  - Lulus uji browser dan pengujian Vitest.

#### Step 2: Halaman Admin Login & Portal Keamanan (`/admin/login`)
* **Tujuan**: Merestrukturisasi portal masuk petugas kampus dengan keamanan dan estetika institusional UMB.
* **Detail Pekerjaan**:
  1. Desain kartu login bertema *Executive Security Gateway* UMB.
  2. Tombol Quick-Fill akun demo (untuk kemudahan presentasi dosen & evaluasi tim).
  3. Penanganan error login yang jelas dengan pesan ramah pengguna.
  4. Manajemen sesi token JWT di sessionStorage secara aman.
* **Kriteria Selesai (DoD)**:
  - Form login responsif, validasi email/password akurat, redirect otomatis ke `/admin/inbox`.

#### Step 3: Halaman Detail & Dashboard Verifikasi Biro (`/admin/detail/:id` & `/admin/dashboard`)
* **Tujuan**: Menyempurnakan alur kerja petugas biro dalam memeriksa analisis AI dan memberikan respons resmi.
* **Detail Pekerjaan**:
  1. Perapihan layout 2-kolom pada halaman detail: bukti kutipan aduan (*evidence span*), deteksi sarkasme, dan tingkat emosi mahasiswa.
  2. Editor draf tanggapan resmi biro dengan stempel persetujuan digital.
  3. Visualisasi grafik tren keluhan per biro di Dashboard menggunakan Recharts bertema warna UMB.
* **Kriteria Selesai (DoD)**:
  - Semua aksi edit status, koreksi kategori, dan approve reply tersimpan mulus ke state (Mock & Real).

---

### ⚙️ FASE 2: FONDASI BACKEND & DATABASE POSTGRESQL

#### Step 4: Scaffold Backend FastAPI (`T-14`)
* **Tujuan**: Membangun kerangka aplikasi backend FastAPI yang bersih, terstruktur, dan siap produksi.
* **Detail Pekerjaan**:
  1. Inisialisasi struktur direktori `backend/app/` (`core/`, `api/`, `db/`, `schemas/`, `services/`).
  2. Setup file `requirements.txt` dengan versi terkunci sesuai dokumen `docs/20_TECH_STACK.md`.
  3. Konfigurasi global error handling, logging terstruktur JSON (tanpa membocorkan PII), dan middleware CORS.
* **Kriteria Selesai (DoD)**:
  - Backend berjalan di `http://localhost:8000`, endpoint `GET /api/health` mengembalikan status OK, pengujian pytest awal lulus.

#### Step 5: Setup PostgreSQL, Model SQLAlchemy 2.x & Migrasi Alembic (`T-15`, `docs/04`)
* **Tujuan**: Menghubungkan aplikasi ke basis data relasional PostgreSQL dengan skema yang terversi rapi.
* **Detail Pekerjaan**:
  1. Konfigurasi koneksi SQLAlchemy 2.x deklaratif dengan driver `psycopg` v3.
  2. Pembuatan model tabel: `Complaint`, `Analysis`, `Issue`, `Embedding`, `Admin`, `AuditLog`.
  3. Setup Alembic (`alembic init`) dan pembuatan file migrasi awal `001_initial_schema.py`.
  4. Skrip pembuatan admin default (`scripts/create_admin.py`).
* **Kriteria Selesai (DoD)**:
  - Migrasi `alembic upgrade head` berhasil mengeksekusi seluruh tabel di PostgreSQL lokal tanpa error.

#### Step 6: Modul Privasi & Penyamaran Identitas (`masking.py` - `T-22`)
* **Tujuan**: Memastikan data sensitif mahasiswa disensor secara deterministik sebelum teks disentuh oleh model AI atau disimpan.
* **Detail Pekerjaan**:
  1. Implementasi regex khusus kampus: NIM UMB (format 11 digit: `415...`), Nomor HP Indonesia, Email civitas `@student.mercubuana.ac.id`, dan deteksi nama.
  2. Fungsi murni `mask_complaint(text) -> tuple[str, dict]`.
  3. Pengujian unit mendalam (`tests/test_masking.py`) mencakup variasi teks slang, singkatan, dan kombinasi angka.
* **Kriteria Selesai (DoD)**:
  - Tidak ada data identitas asli yang lolos sensor, 100% tes masking lulus.

---

### 🧠 FASE 3: PIPELINE NLP & INTEGRASI ENDPOINT API

#### Step 7: Lapisan Abstraksi Penyedia LLM & Disk Cache (`llm_provider.py` - `T-23.1`)
* **Tujuan**: Menyediakan gateway tunggal yang stabil untuk memanggil API LLM (Gemini/OpenAI/DeepSeek) hemat biaya dengan disk caching.
* **Detail Pekerjaan**:
  1. Antarmuka terpadu `LLMProvider` dengan dukungan `MockProvider` untuk testing gratis.
  2. Mekanisme disk cache berbasis hash (parameter + prompt + teks) agar panggilan berulang tidak memakan kuota.
  3. Penanganan retry eksponensial saat terjadi rate limit dari penyedia API.
* **Kriteria Selesai (DoD)**:
  - Tes unit dengan `MockProvider` berhasil, cache disk bekerja sesuai spesifikasi `docs/06`.

#### Step 8: Modul Triase Otomatis & Validator Pydantic (`analyzer.py` - `T-24`, `T-25.1`)
* **Tujuan**: Menganalisis teks keluhan tersamar untuk mengekstrak kategori biro, prioritas, sentimen, dan ringkasan.
* **Detail Pekerjaan**:
  1. Integrasi prompt triase `prompts/analyze_v1.txt`.
  2. Validasi ketat format JSON keluaran LLM menggunakan skema Pydantic v2.
  3. Verifikasi kutipan masalah (*evidence span verification*): memastikan kutipan benar-benar ada di teks asli.
* **Kriteria Selesai (DoD)**:
  - Analyzer mengembalikan struktur data valid dan otomatis memberi bendera `needs_human_review=true` bila format gagal.

#### Step 9: Endpoint Publik API (`T-39`)
* **Tujuan**: Menyediakan endpoint publik untuk pengiriman aspirasi mahasiswa dan pelacakan status tiket.
* **Detail Pekerjaan**:
  1. `POST /api/complaints`: Validasi panjang teks, generator tiket 8-karakter unik, masking, pemicu analisis AI, dan penyimpanan data ke DB.
  2. `GET /api/complaints/{ticket_code}/status`: Menampilkan ringkasan status berkas, disposisi biro, dan tanggapan resmi yang sudah disetujui.
* **Kriteria Selesai (DoD)**:
  - Endpoint dapat diakses oleh frontend, respons JSON sesuai kontrak `docs/05`.

#### Step 10: Endpoint Admin API & Autentikasi JWT (`T-40`, `T-41`)
* **Tujuan**: Menyediakan API terlindungi untuk manajemen dan disposisi aspirasi oleh admin biro kampus.
* **Detail Pekerjaan**:
  1. `POST /api/auth/login`: Verifikasi password bcrypt dan penerbitan JWT access token.
  2. `GET /api/admin/complaints`: Daftar keluhan dengan filter lengkap (status, prioritas, kategori) dan paginasi.
  3. `PATCH /api/admin/complaints/{id}` & `POST /api/admin/complaints/{id}/reply`: Pembaruan status dan persetujuan balasan resmi.
* **Kriteria Selesai (DoD)**:
  - Proteksi endpoint dengan dependency FastAPI `get_current_admin`, audit log tercatat setiap ada perubahan.

---

### 🚀 FASE 4: INTEGRASI PENUH & PENGUJIAN END-TO-END

#### Step 11: Jembatan Frontend (Seamless Auto-Switching Mock ↔ Real API)
* **Tujuan**: Menghubungkan frontend React secara langsung dengan backend FastAPI tanpa mematikan fitur fallback demo.
* **Detail Pekerjaan**:
  1. Modifikasi `frontend/src/lib/api.js` agar membaca variabel lingkungan `VITE_USE_MOCK` atau melakukan auto-fallback jika backend tidak aktif.
  2. Validasi pertukaran data riil: Kirim dari browser -> Backend memproses -> Database menyimpan -> Terbaca di portal status.
* **Kriteria Selesai (DoD)**:
  - Alur ujung ke ujung bekerja mulus baik saat backend aktif maupun saat offline mode demo.

#### Step 12: Pengujian Asap Menyeluruh (End-to-End Smoke Test) & Polish
* **Tujuan**: Memastikan seluruh sistem siap diperagakan tanpa bug, visual patah, atau celah keamanan.
* **Detail Pekerjaan**:
  1. Pengujian skenario mahasiswa mengirim aduan anonim hingga menerima tanggapan selesai.
  2. Pengujian skenario admin meninjau keluhan sensitif (KSJ) dan mencegah auto-reply.
  3. Pemeriksaan konsistensi tipografi, warna, dan responsivitas mobile di seluruh halaman.
* **Kriteria Selesai (DoD)**:
  - Seluruh rangkaian tes lulus, sistem siap untuk presentasi dan evaluasi mata kuliah NLP.

---

## 🚦 Status Pengerjaan Saat Ini

| Step | Deskripsi | Status | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Step 1** | **Halaman Sukses Tanda Terima Berkas Resmi (`/sukses`)** | **Selesai (Done)** ✅ | Yoga (Fullstack Lead) |
| **Step 2** | **Halaman Admin Login & Portal Keamanan (`/admin/login`)** | **Selesai (Done)** ✅ | Yoga |
| **Step 3** | **Halaman Detail & Dashboard Verifikasi Biro** | **Selesai (Done)** ✅ | Yoga |
| **Step 4** | **Scaffold Backend FastAPI (`T-14`)** | **Siap Dikerjakan** 🚀 | Lukman / Yoga |
| Step 5 | Database PostgreSQL, SQLAlchemy 2 & Alembic (`T-15`) | Todo | Lukman |
| Step 6 | Modul Privasi & Penyamaran Identitas (`masking.py`) | Todo | Lukman |
| Step 7 | Penyedia LLM & Disk Cache (`llm_provider.py`) | Todo | Lukman |
| Step 8 | Modul Triase & Validator Pydantic (`analyzer.py`) | Todo | Lukman |
| Step 9 | Endpoint Publik API (`POST /complaints`, `GET /status`) | Todo | Yoga |
| Step 10 | Endpoint Admin API & Auth JWT | Todo | Yoga |
| Step 11 | Jembatan Frontend (Mock ↔ Real API) | Todo | Yoga |
| Step 12 | Pengujian Menyeluruh End-to-End & Polish | Todo | All |
