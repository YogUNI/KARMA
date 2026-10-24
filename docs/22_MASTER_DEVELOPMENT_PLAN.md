# 22 — Master Plan Pengembangan Menyeluruh KARMA (End-to-End System)

> **Dokumen Panduan Eksekusi Step-by-Step.**  
> Dokumen ini memetakan implementasi sistem KARMA dari hulu ke hilir (Frontend, Backend, Database PostgreSQL Supabase, Pipeline NLP/LLM, hingga Keamanan Biro Multi-Tenant UMB) agar setiap pengembangan tuntas, teruji, dan tidak ada aspek yang terlewat.  
> **Prinsip Utama**: Fokus satu step sampai 100% tuntas, diverifikasi dengan tes/browser, dan khusus tugas Yoga (Lead & Repo Owner) langsung di-commit langsung di branch `main` sebelum beranjak ke step berikutnya.

---

## 🏛️ Pemetaan Biro Resmi Universitas Mercu Buana (UMB) & AI Triase

Sistem KARMA mengarahkan aspirasi mahasiswa ke dashboard biro resmi UMB secara otomatis berdasarkan pemecahan isu AI:

| Kode Kategori AI | Biro Resmi Universitas Mercu Buana | Singkatan | Kewenangan & Tanggung Jawab Biro UMB | Lokasi Operasional / Kanal Terverifikasi | Akun Login Admin Biro |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`AKD`** | **Biro Administrasi Pembelajaran & BOP** | **BAP** | Administrasi akademik, KRS online, jadwal kuliah/dosen, ujian ulang, nilai, transkrip, wisuda | Loket ULT **Gedung D Lt. Dasar Meruya** & `baa.mercubuana.ac.id` | `biro.akademik@mercubuana.ac.id` |
| **`ADM`** | **Unit Layanan Terpadu (ULT)** | **ULT** | Pelayanan fisik berkas: Legalisir cap basah, surat aktif kuliah, surat izin magang/riset, pendaftaran sidang, peminjaman ruang kelas | **Counter Fisik Gedung D Lt. Dasar Meruya** (Senin–Sabtu 08.00–16.00, WA: `0857-8522-0184` / `0896-3615-1271`) | `layanan.terpadu@mercubuana.ac.id` |
| **`DSN`** | **Biro Penjaminan Mutu & Dekanat Fakultas** | **BPM** | Kinerja & kehadiran dosen, kesesuaian materi RPS, evaluasi EDOM, koordinasi Kaprodi & Wadek | `lpm.mercubuana.ac.id` & Jalur Dekanat Fakultas | `biro.mutu@mercubuana.ac.id` |
| **`FAS`** | **Biro Sarana dan Prasarana** | **BSP** | Pemeliharaan fisik: AC kelas, kebersihan toilet, operasional lift (Gd. D & Menara), sound system, meja/kursi | *Kanal publik mandiri tidak terdokumentasi* (Dijembatani via KARMA) | `biro.sarana@mercubuana.ac.id` |
| **`ADM`** | **Biro Teknologi Informasi** | **BTI** | Layanan digital: Server SIA, login SSO, WiFi, email student, **serta LCD proyektor & PC thin client kelas** | `support.mercubuana.ac.id` & Hotline `0851-3337-0871` | `biro.ti@mercubuana.ac.id` |
| **`KEU`** | **Biro Administrasi Keuangan** | **BAK** | Biaya kuliah, UKT/SPP, tagihan Virtual Account (BCA/BNI/Mandiri), cicilan, tagihan sidang & buku | `bak.mercubuana.ac.id` & Support Center | `biro.keuangan@mercubuana.ac.id` |
| **`KMH`** | **Direktorat Kemahasiswaan (DITMAWA)** | **DITMAWA** | Ormawa (BEM, HIMA, UKM), verifikasi SKP, dispensasi lomba, info & pencairan beasiswa, klinik kampus | WA Meruya: `0853-9667-0345` & `ditmawa.mercubuana.ac.id` | `biro.kemahasiswaan@mercubuana.ac.id` |
| **`KSJ`** | **Satgas PPKS & Layanan Konseling** | **PPKS** | Kasus sensitif: Pencegahan kekerasan seksual, perundungan (*bullying*), konseling mental BPKPM, proteksi saksi | Hotline Darurat 24 Jam: `0897-6982-663` & `mercubuana.ac.id/satgasppk` | `satgas.ppks@mercubuana.ac.id` |
| **`LNN`** | **Biro Hubungan Masyarakat & Customer Care** | **HUMAS** | Informasi umum kampus, feedback/saran non-teknis, komplain umum via osTicket Support Center | `humas@mercubuana.ac.id` & WA `+62-852-1839-3893` | `humas@mercubuana.ac.id` |
| **`ADM`** | **Perpustakaan & Layanan Riset** | **PERPUS** | Layanan literasi, cek plagiarisme Turnitin, akses database jurnal internasional (ScienceDirect/Scopus/IEEE), bebas pustaka | **Gedung Menara Tower Lt. 3 & 4 Meruya** & `perpustakaan.mercubuana.ac.id` | `perpustakaan@mercubuana.ac.id` |
| **`ALL`** | **Biro Kepuasan Pengguna / Rektorat** | **BKP** | Super Admin kampus: Pengawasan lintas biro, survei kepuasan mahasiswa, pelaporan berkala pimpinan UMB | `mercubuana.ac.id/biro-kepuasan-pengguna` | `admin@karma.ac.id` |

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

#### Step 10: Arsitektur Autentikasi Admin JWT & Multi-Tenant 10 Biro Resmi Kampus UMB + Satgas PPKS (Total 11 Unit) (`T-40`, `T-41.1`, `T-41.2`) — [STATUS: SELESAI] ✅
* **Tujuan**: Membangun dan menyelaraskan arsitektur autentikasi resmi admin kampus UMB dan memisahkan akses antrean keluhan secara multi-tenant terisolasi untuk seluruh 10 Unit Biro Resmi UMB + Satgas PPKS (`BSP`, `BAP`, `ULT`, `BTI`, `BAK`, `BPM`, `DITMAWA`, `PPKS`, `HUMAS`, `PERPUS`, `BKP`).
* **Sub-Step Pelaksanaan Terstruktur**:
  - **Sub-Step 10A: Sinkronisasi Skema Enum Pydantic v2 & Kontrak Biro 11 Unit** (`backend/app/schemas/analysis.py`, `backend/app/schemas/admin.py`, `backend/pytest.ini`):
    * Daftarkan seluruh 11 unit resmi UMB ke `BiroEnum`: `BSP`, `BAP`, `ULT`, `BTI`, `BAK`, `BPM`, `DITMAWA`, `PPKS`, `HUMAS`, `PERPUS`, `BKP`, `LNN`.
    * Pasang validator backward-compatibility untuk alias `BIMA` -> `DITMAWA`.
    * Pasang konfigurasi `backend/pytest.ini` (`pythonpath = . ..`).
  - **Sub-Step 10B: Sinkronisasi Engine Disposisi & Multi-Tenant Filtering Inbox** (`backend/app/services/analyzer.py` & `backend/app/api/admin_complaints.py`):
    * Perbarui `biro_meta` dan kamus `lexicon` di `analyzer.py` agar mengenali entitas/kata kunci 4 unit baru (`ULT` loket tatap muka/legalisir, `PERPUS` turnitin/jurnal, `HUMAS` informasi umum civitas, `DITMAWA` ormawa/SKP).
    * Perbarui pemetaan `BIRO_TO_CATEGORY` di `admin_complaints.py` agar tiap biro memiliki filter antrean presisi:
      - `BAP` -> `["AKD"]`
      - `BPM` -> `["DSN"]`
      - `BSP` -> `["FAS"]`
      - `BTI` -> `["ADM"]`
      - `BAK` -> `["KEU"]`
      - `DITMAWA` -> `["KMH"]` (alias `BIMA` -> `["KMH"]`)
      - `PPKS` -> `["KSJ"]`
      - `ULT` -> `["ADM"]` (Loket Gedung D Lantai Dasar)
      - `PERPUS` -> `["ADM"]` (Menara Tower Lt. 3-4)
      - `HUMAS` -> `["LNN"]` (Customer Care & Informasi)
      - `BKP` / `ALL` -> Seluruh kategori kampus tanpa batas
  - **Sub-Step 10C: Seeding Lengkap 11 Akun Biro Resmi UMB** (`scripts/create_admin.py`):
    * Seeding 11 kredensial akun staf resmi kampus UMB:
      1. Super Admin / BKP: `admin@karma.ac.id` (`BKP` / `ALL`)
      2. Biro Pembelajaran / Akademik: `biro.akademik@mercubuana.ac.id` (`BAP`)
      3. Biro Penjaminan Mutu & Dekanat: `biro.mutu@mercubuana.ac.id` (`BPM`)
      4. Biro Sarana dan Prasarana: `biro.sarana@mercubuana.ac.id` (`BSP`)
      5. Unit Layanan Terpadu (ULT Gedung D): `layanan.terpadu@mercubuana.ac.id` (`ULT`)
      6. Biro Operasional Teknologi Informasi: `biro.ti@mercubuana.ac.id` (`BTI`)
      7. Biro Administrasi Keuangan: `biro.keuangan@mercubuana.ac.id` (`BAK`)
      8. Direktorat Kemahasiswaan: `biro.kemahasiswaan@mercubuana.ac.id` (`DITMAWA`)
      9. Satgas PPKS Kampus: `satgas.ppks@mercubuana.ac.id` (`PPKS`)
      10. Biro Humas & Customer Care: `humas@mercubuana.ac.id` (`HUMAS`)
      11. Perpustakaan UMB & Literasi Riset: `perpustakaan@mercubuana.ac.id` (`PERPUS`)
  - **Sub-Step 10D: Sinkronisasi Konstanta Frontend & Automated Test Suite Multi-Tenant** (`frontend/src/lib/constants.js`, `backend/tests/test_auth_api.py`, `backend/tests/test_admin_multitenant.py`):
    * Perbarui `BIROS` di `frontend/src/lib/constants.js` mencakup 11 unit dengan badge warna elegan.
    * Tambahkan test suite backend untuk memvalidasi login seluruh 11 akun dan isolasi data inbox biro.
* **Kriteria Selesai (DoD)**:
  - Seluruh 11 akun biro UMB bisa login dan menerima token JWT valid.
  - Data inbox terfilter presisi sesuai kewenangan biro masing-masing tanpa kebocoran data (*zero cross-tenant data leak*).
  - Test suite backend 100% lulus dan commit langsung ke branch `main`.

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


#### Step 14: Fondasi & Blueprint Generator Dataset Skala Masif 7 Biro UMB — [STATUS: SELESAI] ✅
* **Tujuan**: Membangun arsitektur skema data (`core_subject`, `evidence_span`, `target_biro`), profil knowledge 7 biro UMB (`prompts/knowledge/umb_biro_knowledge.json`), engine generator, dan test suite validasi integritas data (`backend/tests/test_biro_datasets.py`).
* **Hasil**: Fondasi engine teruji 100% dan terhubung ke git remote `main`.

---

### 📚 FASE 4: PEMBUATAN DATASET TERDEDIKASI 10 BIRO UMB + SATGAS PPKS (SKALA ULTRA-MASIF 44.000+ DATA & PROTOKOL FOKUS TUNGGAL)

Sesuai arahan dosen penguji NLP dan evaluasi mendalam tim KARMA, target dataset ditingkatkan ke level industri yang sesungguhnya: **minimal 4.000+ baris data per unit (total 44.000+ s.d. 45.000+ baris data teranotasi 11 kolom ground truth untuk 11 unit)**. Skala masif ini memastikan model klasifikasi lokal (IndoBERT) dan engine LLM Gemini mencapai pemahaman absolut atas seluruh spektrum linguistik mahasiswa Indonesia tanpa halusinasi maupun salah disposisi (*zero misrouting*).

> 🎯 **Prinsip Fokus Tunggal Per Biro (*Single-Biro Deep Focus Protocol*):**  
> Agar kualitas dataset benar-benar maksimal, padat, dan matang, **eksekusi pengembangan dataset WAJIB fokus menyelesaikan 1 biro tertentu terlebih dahulu hingga 100% tuntas (4.000+ baris data)** sebelum berpindah ke biro berikutnya. Dilarang membagi fokus ke banyak biro secara setengah-setengah. Setiap file biro harus diaudit bebas duplikat, diverifikasi validitas *evidence span*-nya, dan di-commit langsung di branch `main`.
>
> 📖 **Protokol Wajib Integrasi Kamus & Leksikon Otentik Lukman (`data/dictionaries/*.csv`):**  
> Setiap kali men-generate dataset 4.000+ per biro (Step 14A s.d. 14K), script generator Python (`scripts/generate_<biro>_dataset.py`) **WAJIB membaca langsung (programmatically load via pandas/csv) file kamus dari Lukman di `data/dictionaries/`**, dengan ketentuan:  
> 1. `data/dictionaries/karma_kamus_singkatan_slang.csv` (10.372 baris):  
>    - **Wajib menyerap frasa domain spesifik biro terkait** sebagai variasi inti `evidence_span` dan keluhan:  
>      * `BSP`: kategori `frasa_bsp` (740 entri, 27 klaster kerusakan sarpras kampus UMB)  
>      * `BAP`: kategori `frasa_bap` (645 entri masalah akademik, KRS, KHS, sidang, nilai)  
>      * `BTI`: kategori `frasa_bti` (931 entri insiden IT, SIA down, WiFi, proyektor teknis, email)  
>      * `DITMAWA`: kategori `frasa_kmh` (665 entri ormawa, beasiswa KIP, SKP, dispensasi lomba)  
>      * `PERPUS`: kategori `frasa_perpus` (585 entri Turnitin, jurnal ScienceDirect/Scopus, bebas pustaka)  
>      * `BAK`: kategori `frasa_bak` (533 entri UKT, tagihan ganda, VA bank, dispensasi cicilan)  
>      * `ULT`: kategori `frasa_bop_ult` (452 entri) & `frasa_ult` (138 entri loket fisik Gedung D Lt. Dasar)  
>      * `HUMAS`: kategori `frasa_humas` (295 entri osTicket Customer Care, informasi umum UMB)  
>      * `BPM`: kategori `frasa_lintas` (672 entri) & evaluasi mutu dosen/RPS/EDOM  
>      * `BKP`: kategori `frasa_kepuasan` (290 entri) & `frasa_umbcan` (265 entri survei kepuasan rektorat)  
>    - **Wajib menyerap leksikon variasi linguistik mahasiswa**:  
>      * `slang_genz` (119 entri) & `slang` (29 entri)  
>      * `singkatan_konsonan` (202 entri) & `konjungsi_preposisi` (150 entri)  
>      * `typo_qwerty` (2.675 entri) untuk fat-finger realism  
>      * `entitas_umb` (34 entri) & `fasilitas_teknis` (71 entri) untuk grounding lokasi nyata kampus  
> 2. `data/dictionaries/karma_leksikon_sensitif.csv` (1.037 baris):  
>    - **Wajib diserap penuh untuk Step 14G (`PPKS` - `KSJ`, 4.000+ data)** serta filter keamanan sensitif (`sensitif_kekerasan_seksual`, `sensitif_perundungan`, `sensitif_kesehatan_mental`, `sensitif_ancaman`, `sensitif_etik`).  
> 3. `data/dictionaries/karma_aturan_pola_normalisasi.csv` (62 aturan regex) & `karma_pola_imbuhan_informal.csv` (498 entri):  
>    - Dijadikan acuan pola variasi tata bahasa, imbuhan tidak baku, dan deformasi kalimat percakapan santai.  
> 
> ⚠️ **Dilarang keras** hanya mengandalkan template string buatan sendiri yang di-hardcode tanpa programmatically menyerap entri riil yang sudah disusun oleh Lukman di folder `data/dictionaries/`.
>
> 🔄 **Kebijakan Sinkronisasi Dua Repositori & Gateway Sanitasi Publik (ADR-015):**  
> Proyek KARMA memisahkan sistem internal (repo privat `YogUNI/KARMA`) dengan rilis dataset terbuka untuk komunitas/peneliti (repo Hugging Face Hub / GitHub Open Dataset).  
> - **Update DATASET / KAMUS** (`data/biro/*.csv`, `data/dictionaries/*.csv`, dataset cards): **WAJIB di-push ke 2 REPOSITORI SEKALIGUS** (Repo Dataset Hugging Face dan Repo Utama KARMA).  
> - **Update KODE SISTEM** (Frontend, Backend, Desain UI, Database Alembic, Bugfix): **HANYA di-push ke Repo Utama KARMA**, dan **DILARANG KERAS** di-push ke Repo Dataset Hugging Face.  
> - **Sanitization Gateway**: Dataset publik di Hugging Face BUKAN salinan mentah, melainkan disaring otomatis via `scripts/sync_dataset_repo.py` (zero PII riil, sterilisasi kasus PPKS vulgar menjadi laporan prosedural/bermartabat, konfigurasi Gated Dataset di Hugging Face, dan zero secret).

#### Step 14A: Dataset Masif Biro Sarana & Prasarana (`BSP` - `FAS`)
* **Tujuan**: Membangun dataset masif khusus keluhan fisik/sarpras kampus UMB (Gedung D, Menara Tower, Lab B-202, AC mati, proyektor kedap-kedip, lift macet, toilet rusak, parkiran semrawut).
* **Kompleksitas Bahasa**: Slang Jaksel (*literally, which is, engap*), singkatan chat (*ac d r.302 mati dr kmrn tlg bgt d bnerin*), keluhan formal, dan sarkasme fasilitas (*"dingin bgt ac kelas, serasa di kutub tp boong mati total"*).
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi dengan `core_subject` presisi dan `evidence_span` otentik.
* **File Target**: `data/biro/dataset_bsp_sarpras.csv`

#### Step 14B: Dataset Masif Biro Administrasi Pembelajaran (`BAP` - `AKD`)
* **Tujuan**: Membangun dataset masif keluhan kurikulum dan akademik digital (KRS error/penuh, kuota kelas bentrok, KHS nilai belum keluar, verifikasi sidang skripsi lama, salah cetak transkrip nilai).
* **Kompleksitas Bahasa**: Emosi panik tenggat waktu KRS/KPRS, singkatan matkul (*strukdat, AI, metpen*), bahasa sopan ke staf biro vs luapan emosi di grup mahasiswa.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bap_akademik.csv`

#### Step 14C: Dataset Masif Biro Penjaminan Mutu & Kinerja Dosen (`BPM` - `DSN`)
* **Tujuan**: Membangun dataset masif terkait audit mutu pembelajaran (dosen sering telat >45 menit, dosen cuma kasih tugas tanpa mengajar RPS, penilaian tidak transparan, penolakan izin sakit).
* **Kompleksitas Bahasa**: Bahasa implisit/sungkan, curhatan frustrasi nilai mahasiswa tingkat akhir, aduan formal etik perkuliahan.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bpm_mutudosen.csv`

#### Step 14D: Dataset Masif Biro Operasional Teknologi Informasi (`BTI` - `ADM`)
* **Tujuan**: Membangun dataset masif insiden infrastruktur IT kampus (Portal SIA down 504 Gateway saat war KRS, WiFi @UMB-Hotspot no internet, akun SSO terkunci, aktivasi email student gagal, perbaikan teknis LCD proyektor dan PC thin client lab).
* **Kompleksitas Bahasa**: Istilah teknis bercampur slang emosi, typo kepanikan (*error 504 ga bs login krs*, *wifi lemot parah*).
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bti_teknologi.csv`

#### Step 14E: Dataset Masif Biro Administrasi Keuangan (`BAK` - `KEU`)
* **Tujuan**: Membangun dataset masif seputar administrasi keuangan mahasiswa (status UKT via VA BCA/BNI/Mandiri belum sinkron lunas, tagihan ganda praktikum, permohonan dispensasi cicilan kuliah, denda membengkak).
* **Kompleksitas Bahasa**: Permohonan santun penuh harap keluarga mahasiswa, kepanikan terancam cuti akademik akibat sistem bank belum update.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bak_keuangan.csv`

#### Step 14F: Dataset Masif Direktorat Kemahasiswaan (`DITMAWA` - `KMH`)
* **Tujuan**: Membangun dataset masif kegiatan mahasiswa & ormawa (dana proposal BEM/HIMA/UKM belum cair H-2 acara, surat izin dispensasi lomba nasional mandek, verifikasi SKP ditolak tanpa keterangan, beasiswa KIP/Internal, layanan klinik kampus).
* **Kompleksitas Bahasa**: Bahasa aktivis mahasiswa kampus, nada desakan urgensi acara, pertanyaan birokrasi kemahasiswaan.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bima_kemahasiswaan.csv`

#### Step 14G: Dataset Masif Satgas Pencegahan & Penanganan Kekerasan Seksual (`PPKS` - `KSJ`)
* **Tujuan**: Membangun dataset masif aduan kasus sensitif (pelecehan seksual verbal/fisik, pemerasan nilai berkedok ajakan tidak wajar, perundungan/bullying, perlindungan saksi/whistleblower).
* **Kompleksitas Bahasa**: Bahasa trauma, ketakutan mendalam, pesan rahasia, permintaan jaminan anonimitas dan pendampingan psikologis (Hotline 24 Jam `0897-6982-663`).
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi (Strict Human Review & Sensitive Flag).
* **File Target**: `data/biro/dataset_ppks_satgas.csv`

#### Step 14H: Dataset Masif Unit Layanan Terpadu (`ULT` - `ADM`)
* **Tujuan**: Membangun dataset masif layanan berkas fisik dan loket tatap muka Gedung D Lantai Dasar Meruya (surat aktif kuliah cetak basah, surat pengantar magang/riset, legalisir cap basah ijazah/transkrip, pendaftaran sidang fisik, peminjaman ruang kelas/aula).
* **Kompleksitas Bahasa**: Antrean loket fisik panjang, komplain jam buka counter, pertanyaan stempel basah vs ttd digital.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_ult_layanan.csv`

#### Step 14I: Dataset Masif Biro Hubungan Masyarakat & Customer Care (`HUMAS` - `LNN`)
* **Tujuan**: Membangun dataset masif aduan dan pertanyaan publik non-akademik via osTicket Customer Care (informasi wisuda umum, kalender libur kampus, fasilitas umum luar ruangan, siaran pers, saran pengembangan kampus).
* **Kompleksitas Bahasa**: Nada tanya umum, saran santai mahasiswa baru/alumni/orang tua mahasiswa, komplain non-teknis.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_humas_customercare.csv`

#### Step 14J: Dataset Masif Perpustakaan & Layanan Riset (`PERPUS` - `ADM`)
* **Tujuan**: Membangun dataset masif layanan perpustakaan Gedung Menara Lantai 3 & 4 (pengecekan plagiarisme Turnitin untuk skripsi/tesis, akses akun e-journal ScienceDirect/Scopus/IEEE, denda keterlambatan buku fisik, perpanjangan masa pinjam, surat bebas pustaka wisuda).
* **Kompleksitas Bahasa**: Keluhan kuota cek Turnitin habis, gagal login remote access database jurnal, aduan bilik baca bising.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_perpustakaan_riset.csv`

#### Step 14K: Dataset Masif Biro Kepuasan Pengguna / Rektorat (`BKP` - `ALL`)
* **Tujuan**: Membangun dataset masif eskalasi pimpinan universitas dan audit mutu layanan lintas biro (komplain berulang yang diabaikan biro teknis >14 hari, hasil survei kepuasan semesteran, audit pelayanan publik kampus UMB).
* **Kompleksitas Bahasa**: Nada kekecewaan mendalam atas birokrasi berbelit, eskalasi formal ke rektorat, usulan perbaikan sistemik kampus.
* **Volume Target**: Minimal 4.000+ data baris terstandarisasi.
* **File Target**: `data/biro/dataset_bkp_evaluasi.csv`

---

### 🧠 FASE 5: INJEKSI DOMAIN KNOWLEDGE & ENHANCEMENT ENGINE NLP

#### Step 15: Injeksi Domain Knowledge & Profil Biro KARMA (`prompts/knowledge/`) — [STATUS: SELESAI] ✅
* **Tujuan**: Memberikan pemahaman mendalam (*Domain Knowledge Injection / Pre-knowledge*) ke sistem LLM NLP tentang katalog layanan, batasan wewenang biro, dan entitas resmi kampus UMB.
* **Detail Pekerjaan**:
  1. Pembuatan berkas katalog biro resmi `prompts/knowledge/umb_biro_knowledge.json` (tugas fungsi, kata kunci identifikasi, eskalasi).
  2. Pembuatan berkas entitas kampus `prompts/knowledge/campus_entities.json` (nama gedung A-D/Menara, nama fakultas, kode lab, portal digital resmi).
  3. Pembuatan few-shot berbobot `prompts/fewshot_v2.json` yang mencontohkan penentuan inti masalah dan routing biro multi-isu secara akurat.
  4. Template prompt generasi kedua `prompts/analyze_v2.txt` dengan injeksi dinamis token katalog biro dan entitas kampus UMB.
  5. Integrasi modul loader `load_umb_knowledge()` pada `analyzer.py` serta penguatan skema `BiroEnum`, `target_biro`, dan `core_subject` pada `schemas/analysis.py`.
* **Kriteria Selesai (DoD)**:
  - Modul knowledge terstruktur siap dipanggil secara modular oleh sistem LLM tanpa bloating token.
  - Lulus 100% verifikasi unit test pytest (`backend/tests/test_analyzer.py`).

#### Step 16: Peningkatan Model NLP: Ekstraksi Inti Masalah & Routing Biro Otomatis (`Information Extraction & Topic Classification`) — [STATUS: SELESAI] ✅
* **Tujuan**: Mewujudkan inti permintaan dosen: sistem NLP otomatis mengekstrak *inti masalah pokok (core subject)* dan mengunci *biro yang bertanggung jawab (target biro)* secara otomatis & presisi.
* **Detail Pekerjaan**:
  1. Default sistem dinaikkan ke prompt v2 (`PROMPT_VERSION="v2"`, `FEWSHOT_VERSION="v2"`) di `backend/app/core/config.py`.
  2. Integrasi skema admin API `ComplaintListItem`, `IssueDetailItem`, dan `AnalysisDetailResponse` dengan field `target_biro` dan `core_subject`.
  3. Serialisasi cerdas pada `admin_complaints.py` untuk mengekspos biro target dan inti masalah mahasiswa.
  4. Pembuatan skrip evaluasi benchmarking saintifik `ml/eval/eval_biro_routing.py` yang mengevaluasi 7.350 dataset ground truth 7 biro UMB (100% evidence match rate & 100% core subject coverage) dan menyimpan hasil ke `experiments/results/routing_v2_evaluation.json`.
  5. Pengujian integrasi pipeline lengkap lulus (42/42 unit test backend).
* **Kriteria Selesai (DoD)**:
  - Keluhan mahasiswa otomatis memiliki atribut `core_subject` dan ter-disposisi ke `target_biro` yang tepat di database dan API.
  - Test suite lulus 100% pada kasus uji lintas biro.

#### Step 17: Pemodelan Topik Statistik & Mindmap Klaster Isu Kampus (`Topic Modeling & Mindmap Engine`) — [STATUS: SELESAI] ✅
* **Tujuan**: Menyediakan analisis ilmiah NLP berbasis Topic Modeling (LDA / LSA / BERTopic) untuk memetakan distribusi kata-topik dan mindmap isu kampus secara akademis.
* **Detail Pekerjaan**:
  1. Skrip pemodelan topik `ml/topic_modeling/run_topic_model.py`:
     - Pra-pemrosesan teks berbahasa Indonesia (stopword removal khusus konteks kampus UMB, normalisasi slang/singkatan chat).
     - Ekstraksi topik berbasis TF-IDF N-Gram + TruncatedSVD (Latent Semantic Analysis / LSA) dan K-Means Clustered Topics.
     - Penemuan tema-tema tersembunyi (*latent topics*) dari seluruh corpus keluhan mahasiswa (7.350 data).
  2. Pembuatan visualisasi mindmap interaktif topik keluhan kampus (akar isu, pembagian biro, volume/persentase, kata kunci dominan, contoh inti keluhan).
  3. Penyimpanan artefak hasil pemodelan di `experiments/results/topic_modeling_summary.json`.
  4. Pengujian unit test verifikasi model & mindmap lulus 100% (`backend/tests/test_topic_modeling.py`).
* **Kriteria Selesai (DoD)**:
  - Skrip topic modeling berjalan mulus menghasilkan sebaran topik dan kata kunci dominan per tema.
  - Mindmap topik terstruktur siap disajikan di laporan ilmiah mata kuliah NLP.

#### Step 18: Penyelarasan Frontend Admin: Tampilan Inti Keluhan & Disposisi Otomatis Biro — [STATUS: SELESAI] ✅
* **Tujuan**: Menampilkan inti masalah (*core subject*) dan badge biro penanggung jawab di antarmuka frontend admin, dashboard, dan inbox biro.
* **Detail Pekerjaan**:
  1. Penambahan komponen `BiroBadge` dengan palet warna resmi kampus UMB (`BSP`, `BAP`, `BPM`, `BTI`, `BAK`, `BIMA`, `PPKS`) di `frontend/src/components/Badges.jsx` dan konstanta di `constants.js`.
  2. Perbarui tabel dan kartu mobile di `frontend/src/pages/Inbox.jsx`:
     - Menampilkan badge disposisi biro otomatis `[BSP]`, `[BAP]`, dll.
     - Menampilkan kartu sorot *Core Subject AI* (🎯 Inti Masalah) pada setiap tiket tanpa harus membuka halaman detail.
  3. Perbarui halaman detail telaah di `frontend/src/pages/Detail.jsx`:
     - Menampilkan *Executive Banner* warna gradien elegan di bagian atas memuat nama biro target, inti masalah 1 kalimat, dan tingkat keyakinan model.
     - Menampilkan badge biro penanggung jawab dan fokus masalah spesifik pada setiap item di daftar multi-isu.
  4. Pengujian Vitest frontend (6/6 lulus) dan Pytest backend (44/44 lulus) 100% hijau.
* **Kriteria Selesai (DoD)**:
  - Di browser admin, staf biro dapat langsung membaca intisari masalah dalam 3 detik tanpa perlu membaca paragraf panjang mahasiswa.
  - Verifikasi browser end-to-end terkonfirmasi.

#### [CURRENT STEP] Step 19: Verifikasi Akhir, Audit Keamanan & Demo Readiness Check (Final Polish) ✅
* **Tujuan**: Memastikan seluruh sistem dari ujung ke ujung (Dataset, Model NLP, Backend, Supabase, Frontend) 100% bebas error, bebas kebocoran data, dan siap diuji coba di hadapan dosen penguji NLP.
* **Detail Pekerjaan**:
  1. Audit keamanan: Verifikasi tidak ada API Key, password, atau teks keluhan mentah yang bocor di log maupun Git commit.
  2. Pengujian end-to-end smoke test lintas 7 biro (uji login tiap biro, uji kasus darurat KSJ, uji keluhan multi-isu).
  3. Dokumentasi panduan demo interaktif di `README.md`.
* **Kriteria Selesai (DoD)**:
  - Seluruh langkah tuntas, seluruh test suite hijau (44/44 pytest, 6/6 vitest), aplikasi siap pakai dan siap demo.

---

## 🎛️ FASE TAMBAHAN: Platform Operations, Emergency Kill-Switch & Telemetry Console

Fase ini mengimplementasikan konsol kendali misi (*Mission Control*) khusus **Tim Inti KARMA (Super Admin)** untuk memelihara ketersediaan sistem, mengendalikan status aktif/pemeliharaan server, dan memantau analitik lalu lintas (*traffic telemetry*) secara mendalam ala Vercel / Cloudflare:

```
[KONSOL TIM KARMA: /admin/operations]
   │
   ├─► [KILL-SWITCH: SAKELAR MAINTENANCE SERVER]
   │     ├─ On  ──► Mahasiswa auto-redirect ke /maintenance (sinematik, estimasi durasi, kontak darurat)
   │     └─ Off ──► Seluruh portal publik normal kembali
   │
   └─► [TRAFFIC TELEMETRY & APM MONITORING]
         ├─ KPI: Pageviews, Unique Visitors, P95 Latency (ms), Error Rate (%)
         ├─ Chart: Interaktif Tren Kunjungan & Beban Inferensi AI (Recharts)
         ├─ Breakdown: Jalur Terpopuler, Perangkat Civitas, Jaringan Kampus vs Luar
         └─ Service Health: PostgreSQL, Model IndoBERT, Gemini Triase, Redis Cache
```

#### Step 20: Rancangan Kontrak State Maintenance & Modul Service Guard (Fase Fondasi) — [STATUS: SELESAI] ✅
* **Tujuan**: Membangun mekanisme state pemeliharaan (*maintenance state*) terpusat yang persisten dan cepat diakses oleh seluruh lapisan aplikasi.
* **Detail Pekerjaan**:
  1. Buat modul state manager pemeliharaan di `frontend/src/lib/maintenanceState.js` yang mengelola:
     - `isActive` (boolean): Status server hidup/mati.
     - `reason` (string): Alasan pemeliharaan (default: *"Penyelarasan Klaster Model AI & Peningkatan Infrastruktur Triase Biro UMB"*).
     - `estimatedEnd` (string/timestamp): Estimasi waktu selesai pengerjaan.
     - `emergencyContact` (string): Narahubung darurat Satgas PPKS / Helpdesk BTI.
  2. Implementasikan *event listener* sinkronisasi lintas-tab (`window.addEventListener('storage')` & `CustomEvent`) agar ketika Admin mengaktifkan maintenance di tab konsol, tab mahasiswa yang sedang terbuka langsung merespons seketika.
  3. Pengujian isolasi unit test logic guard di `frontend/src/test/maintenance.test.jsx` (4/4 test lulus 100%).
* **Kriteria Selesai (DoD)**: State tersimpan aman, dapat dibaca dan diperbarui secara instan.

#### Step 21: Halaman Mahasiswa `/maintenance` (Desain Sinematik & Standar Industri) — [STATUS: SELESAI] ✅
* **Tujuan**: Menyediakan antarmuka pemeliharaan darurat yang profesional dan ramah mahasiswa ketika server dimatikan.
* **Detail Pekerjaan**:
  1. Buat komponen halaman di `frontend/src/pages/Maintenance.jsx`:
     - Latar belakang sinematik video kampus UMB dengan lapisan smoke kaca gelap (*cinematic overlay*).
     - Indikator status radar berdenyut (*pulsing radar status ring*) warna kuning emas amber / rose.
     - Pesan resmi civitas akademika dan estimasi hitung mundur (*countdown timer*) penyelesaian perbaikan.
     - Nomor saluran darurat tetap aktif untuk Satgas PPKS (kekerasan seksual/perundungan tidak boleh tertunda).
     - Tombol interaktif: "Periksa Sambungan Sekarang" (melakukan *ping* otomatis ke server).
  2. Mendaftarkan rute publik `/maintenance` di `App.jsx`.
* **Kriteria Selesai (DoD)**: Halaman tampil estetik, responsif di HP/desktop, tidak menggunakan template generik AI, dan memberikan ketenangan bagi mahasiswa.

#### Step 22: Global Maintenance Route Guard di Frontend & Bypass Otoritas Biro — [STATUS: SELESAI] ✅
* **Tujuan**: Mencegah mahasiswa mengakses formulir keluhan saat pemeliharaan, namun memberikan jalur bypass bagi Tim KARMA dan staf biro.
* **Detail Pekerjaan**:
  1. Buat komponen pelindung `frontend/src/components/MaintenanceGuard.jsx`:
     - Mengawasi seluruh navigasi rute publik (`/`, `/kirim`, `/status`, `/sukses`).
     - Jika `maintenanceState.isActive === true`, otomatis redirect navigasi mahasiswa ke `/maintenance`.
     - Pengecualian (*Bypass Key*): Rute gerbang otentikasi biro (`/portal-biro-umb`) dan rute admin terautentikasi (`/admin/*`) **TIDAK DIBLOKIR**, agar Tim KARMA dan staf biro tetap bisa login dan memperbaiki sistem.
  2. Integrasikan `MaintenanceGuard` ke dalam struktur `App.jsx`.
  3. Pengujian unit test lulus 100% (11/11 Vitest passing).
* **Kriteria Selesai (DoD)**: Navigasi publik otomatis terkunci saat mode maintenance aktif, dan langsung terbuka kembali saat dinonaktifkan.

#### Step 23: Dashboard Pengendali Tim KARMA: Sakelar Server & Simulator Pemeliharaan — [STATUS: SELESAI] ✅
* **Tujuan**: Menyediakan antarmuka sakelar kendali server yang mudah digunakan oleh Tim KARMA.
* **Detail Pekerjaan**:
  1. Buat halaman kendali `frontend/src/pages/Operations.jsx` (Bagian Kontrol Server):
     - Sakelar tombol besar interaktif *Kill-Switch*: **"STATUS SISTEM: ONLINE / MAINTENANCE"** dengan dialog konfirmasi keamanan ganda.
     - Formulir pengubahan pesan pemeliharaan, estimasi selesai, dan alasan teknis secara langsung (*live edit*).
     - Tombol uji coba pratinjau: *"Lihat Tampilan Mahasiswa"*.
  2. Tambahkan navigasi menu **"Pengendalian & Traffic"** di sidebar `AdminLayout.jsx` khusus untuk akun `role === 'super_admin'` (Tim KARMA), disembunyikan dari staf biro biasa (`biro_officer`).
  3. Mendaftarkan rute terlindungi `/admin/operations` di `App.jsx`.
* **Kriteria Selesai (DoD)**: Tim KARMA dapat mematikan dan menghidupkan server cukup dengan 1 klik, tersinkronisasi langsung ke seluruh website.

#### Step 24: Telemetri Lalu Lintas Web (Web Traffic Analytics Ala Vercel / Datadog) — [STATUS: SELESAI] ✅
* **Tujuan**: Menyajikan metrik lalu lintas website secara mendalam, visual, dan akurat di halaman Operasional.
* **Detail Pekerjaan**:
  1. Implementasikan visualisasi analitik lalu lintas di `frontend/src/pages/Operations.jsx` (Bagian Telemetri):
     - **Kartu Metrik KPI**: Total Pageviews (24j: 7.440), Unique Visitors (1.820), P95 Server Latency (`42ms`), HTTP Success Rate (`99.85%`).
     - **Grafik Tren Waktu Interaktif (Recharts)**: Grafik fluktuasi kunjungan per jam dengan area gradien lembut ala Vercel Edge Analytics.
     - **Tabel Jalur Terpopuler (*Top Paths*)**: Persentase trafik ke `/kirim` (Formulir: 46%), `/status` (Pelacakan Tiket: 31%), `/` (Beranda: 16%), `/portal-biro-umb` (7%).
     - **Matriks Kesehatan Microservice**: Status operasional Database PostgreSQL Supabase, Model NLP IndoBERT, Gemini Triase DiskCache, dan Memory Cache.
  2. Verifikasi seluruh tes suite dan pastikan performa render tetap ringan dan mulus (11/11 Vitest passing).
* **Kriteria Selesai (DoD)**: Seluruh grafik dan data telemetri tampil estetis, informatif, interaktif, dan siap dipresentasikan di hadapan dosen penguji.

---

#### Step 25: Arsitektur Persona, Prompt Anti-Halusinasi & Mesin Morfologi Bahasa Bebas (`prompts/chatbot_v1.txt`) — [STATUS: SELESAI] ✅
* **Tujuan**: Merancang fondasi kognitif AI Chatbot KARMA ("KARMA AI Assistant") yang menguasai seluruh variasi gaya pengetikan mahasiswa Indonesia (slang, typo, singkatan, campur kode) dengan jaminan anti-halusinasi 100%.
* **Detail Pekerjaan**:
  1. Buat berkas prompt utama `prompts/chatbot_v1.txt`:
     - **Persona Karakter ("Sobat Kampus UMB")**: Asisten cerdas, tanggap, empatik, berwibawa, dan solutif. Bukan robot birokrasi kaku, melainkan representasi sahabat kampus yang menguasai seluk-beluk UMB luar dalam.
     - **Injeksi Domain Knowledge UMB**: Mengintegrasikan katalog wewenang 7 biro resmi UMB (`BSP`, `BAP`, `BPM`, `BTI`, `BAK`, `BIMA`, `PPKS`), lokasi fisik kampus (Meruya, Menteng, Buncit, Kranggan, Menara Tower, Gedung D, B, C, Lab Komputer), dan sistem digital kampus (`SIA`, `SSO`, `Postiga`, `Kuliah Online Moodle`, `Eduroam`).
     - **Mesin Dekoder Morfologi & Variasi Bahasa Mahasiswa**:
       * *Slang Gaul Jaksel & Jakarta*: Pemahaman istilah gaul (*literally, which is, kek, anjir, gils, woy, skuy, kicep, mager, kzl*).
       * *Singkatan Chat SMS/WA Ekstrem*: Pemetaan otomatis (*dgn, yg, kpn, bgt, tdk, kmrn, gmn, sy, lu, gw, klo, jgn, udh, blm, trs, pls*).
       * *Typo & Fat-Finger Robustness*: Toleransi salah ketik keyboard (*akademk, prasarana, kuoota, elearng, siakad, menra twer, gdung d, labmultimed*).
       * *Campur Kode Inggris-Indonesia (Code-Switching)*: Pemahaman kalimat bilingual (*"bro wifi nya can't connect pas lagi mau submit assignment"*).
       * *Afiks & Imbuhan Non-Standar*: Pemahaman kata bentukan gaul (*kebentrok, ke-cancel, nge-drop, di-pending, ke-logout, ngelag, bap-in*).
       * *Partikel Bahasa Daerah Populer*: Resepsi partikel Sunda (*mah, teh, atuh*), Betawi (*sih, dong, deh*), dan Jawa (*rek, ora*).
       * *Spektrum Emosi*: Deteksi keluhan santai, curhat bertele-tele, emosional/panik, hingga sarkasme (*"keren bgt lift menara mati pas kuis lantai 8"*).
     - **Aturan Batas Ketat Anti-Halusinasi (Strict Boundary Guardrails)**:
       * *Out-of-Scope Rule*: Menolak sopan segala topik non-kampus (kodingan umum, resep masakan, politik nasional, astronomi) dan mengarahkan kembali ke wewenang KARMA & UMB.
       * *Zero-Speculation Rule*: Jika informasi faktual tertentu tidak ada di berkas knowledge base resmi (misal nomor telepon pribadi dosen atau jadwal tahun depan), AI dilarang menebak dan wajib mengarahkan ke sekretariat biro terkait.
       * *Emergency KSJ Bypass Protocol*: Deteksi kasus kekerasan seksual atau intimidasi langsung mengaktifkan protokol khusus hotline Satgas PPKS UMB dan rute pengaduan darurat terlindungi.
  2. Buat berkas knowledge FAQ resmi di `prompts/knowledge/karma_faq.json` (identitas sistem, jaminan privasi, alur 5-langkah, SLA, portal kampus, dan nomor kontak hotline PPKS UMB).
* **Kriteria Selesai (DoD)**: Prompt sistem tervalidasi lengkap (9.103 karakter), mencakup 11 komponen wajib guardrail & morfologi, dan lulus verifikasi `scripts/test_chatbot_prompt.py`.

#### Step 26: Dynamic Tone Mirroring & Adaptive Persona Engine (`prompts/chatbot_fewshot_v1.json`) — [STATUS: SELESAI] ✅
* **Tujuan**: Membuat Chatbot mampu menyesuaikan nada bicara (*tone mirroring*) secara dinamis mengikuti gaya mahasiswa yang bertanya agar interaksi terasa hidup dan manusiawi.
* **Detail Pekerjaan**:
  1. Implementasikan panduan Dynamic Tone Mirroring di `prompts/chatbot_v1.txt`:
     - **Mode Santai / Gaul**: Balas santai, hangat, dan luwes ("Halo! Santai aja, aku bantu ya...") dengan tetap memberikan fakta presisi.
     - **Mode Formal / Akademis**: Balas dengan bahasa baku, santun, dan profesional ("Selamat pagi. Baik, terkait prosedur...").
     - **Mode De-Eskalasi (Emosional / Panik / Marah)**: Balas dengan empati tinggi, menenangkan, tidak mendebat, dan memotong birokrasi ke langkah darurat penanganan.
     - **Mode Sarkasme**: Validasi ketidaknyamanan mahasiswa secara ramah dan solutif.
  2. Susun 8 exemplar multi-turn few-shot di `prompts/chatbot_fewshot_v1.json`:
     - `slang_jaksel_ac_rusak`: Bahasa gaul Jakarta keluhan AC -> BSP.
     - `formal_cicilan_ukt`: Bahasa santun formal permohonan cicilan -> BAK.
     - `panik_marah_server_sia_down`: Server crash saat deadline KRS -> BTI & BAP (De-eskalasi).
     - `typo_singkatan_kuota_matkul`: Typo berat kuota mata kuliah -> BAP.
     - `sarkasme_lift_rusak`: Sindiran lift Gedung Menara mati -> BSP.
     - `out_of_scope_resep_koding`: Pertanyaan kodingan & resep masakan -> Penolakan santun nol halusinasi.
     - `kasus_sensitif_ksj_emergency`: Aduan kekerasan/pelecehan seksual -> Hotline Satgas PPKS darurat 24 jam.
     - `curhat_panjang_dosen_kosong`: Cerita panjang kehadiran dosen -> BPM.
* **Kriteria Selesai (DoD)**: Seluruh 8 skenario tervalidasi dengan output JSON presisi yang siap dikonsumsi oleh endpoint backend FastAPI.

#### Step 27: Backend Service & Skema Kontrak API Chatbot (`app/schemas/chat.py` & `app/services/chat_service.py`) — [STATUS: SELESAI] ✅
* **Tujuan**: Membangun modul backend pemrosesan pesan chat, validasi Pydantic v2, sliding window konteks, dan PII masking.
* **Detail Pekerjaan**:
  1. Buat skema kontrak data di `backend/app/schemas/chat.py`:
     - `ChatMessage`: `role` ("user" | "assistant" | "system"), `content` (1-4000 karakter), `timestamp` (UTC timezone-aware).
     - `ChatQuickAction`: `type` ("create_complaint" | "track_ticket" | "contact_ppks"), `label`, `target_url`.
     - `ChatRequest`: `session_id` (UUID), `message` (1-1000 karakter), `history` (list ChatMessage).
     - `ChatResponse`: `reply` (Markdown), `detected_biro` (BSP/BAP/dll), `user_tone`, `suggested_followups` (list 2-3 pertanyaan cepat), `quick_action`, `session_id`, `latency_ms`.
     - `ChatFeedbackRequest`: `session_id`, `message_index`, `rating` (+1 / -1), `comment`.
     - `ChatStartersResponse`: `starters` (daftar pertanyaan pemantik siap klik).
  2. Buat service inti di `backend/app/services/chat_service.py`:
     - Integrasikan `GeminiProvider` dengan `settings.GEMINI_API_KEY`.
     - Parameter generasi: `temperature: 0.25` (faktual, deterministik, bebas halusinasi), `max_tokens: 800`.
     - Integrasikan `services/masking.py` untuk menyensor otomatis NIM, Nama, No HP sebelum teks user diproses.
     - Sistem sliding-window context buffer: membatasi maksimal 6 percakapan terakhir agar performa secepat kilat dan hemat kuota token.
     - Mekanisme parsing JSON tangguh dengan fallback otomatis jika model mengembalikan teks Markdown murni.
     - Fungsi `get_starters()` untuk menyediakan starter question chips di landing page.
  3. Pengujian unit test di `backend/tests/test_chat_service.py` (6/6 test lulus 100%, seluruh 51 backend test suite lulus).
* **Kriteria Selesai (DoD)**: Unit service menghasilkan respons valid, PII tersensor sempurna, context window terjaga, dan lulus uji otomatis.

#### Step 28: Endpoint REST FastAPI, Rate Limiter & Integrasi Provider (`app/api/chat.py`) — [STATUS: SELESAI] ✅
* **Tujuan**: Mengekspos endpoint API publik chat yang aman, tahan banjir request (anti-abuse), dan terintegrasi ke server utama.
* **Detail Pekerjaan**:
  1. Buat router endpoint di `backend/app/api/chat.py`:
     - `POST /api/chat`: Endpoint interaksi chat publik untuk landing page, memicu ChatService, dan mengembalikan ChatResponse.
     - `GET /api/chat/starters`: Endpoint penyedia 4 starter question chips pemantik (*intro, fasilitas, akademik, privasi*).
     - `POST /api/chat/feedback`: Endpoint rating respon (+1 / -1) untuk telemetri kepuasan pengguna.
  2. Implementasikan rate limiter in-memory (maksimal 15 request per menit per alamat IP) untuk mencegah eksploitasi API key Gemini:
     - Header response telemetri: `X-RateLimit-Limit: 15`, `X-RateLimit-Remaining`.
     - Error response: HTTP 429 Too Many Requests dengan header `Retry-After` jika melampaui batas.
  3. Daftarkan router di `backend/app/main.py` di bawah prefix `settings.API_V1_STR` (`/api`).
  4. Pengujian unit endpoint API menggunakan TestClient di `backend/tests/test_chat_api.py`:
     - Uji akses normal `POST /api/chat` (200 OK).
     - Uji akses `GET /api/chat/starters` (200 OK).
     - Uji akses `POST /api/chat/feedback` (200 OK & 422 untuk rating tidak valid).
     - Uji pemblokiran rate limiter pada request ke-16 (429 Too Many Requests).
     - Uji validasi input kosong dan melebihi 1000 karakter (422 Unprocessable Entity).
     - Seluruh 5/5 test endpoint lulus 100% (total 56/56 suite lulus).
* **Kriteria Selesai (DoD)**: Endpoint aktif di `/api/chat`, terproteksi rate limit, teruji otomatis 100% lulus, dan terdokumentasi di Swagger `/docs`.

#### Step 29: Frontend Floating Action Button (FAB) & Desain Sinematik Chat Window (`ChatBotWidget.jsx`) — [STATUS: SELESAI] ✅
* **Tujuan**: Merancang antarmuka widget chat melayang (*floating widget*) kelas dunia di landing page yang memikat secara visual (*rich aesthetics*) dan mudah digunakan.
* **Detail Pekerjaan**:
  1. Buat komponen `frontend/src/components/ChatBotWidget.jsx`:
     - **Floating Action Button (FAB)**:
       * Posisi di pojok kanan bawah (`fixed bottom-6 right-6 z-50`).
       * Lingkaran mewah dark navy `#070e1e` dengan pinstripe emas dan glow hijau emerald.
       * Indikator status *pulsing green dot* ("Online 24/7").
       * Badge tooltip animasi: *"Ada pertanyaan tentang KARMA? Tanya AI"* (bisa ditutup otomatis).
     - **Chat Window Container**:
       * Card glassmorphism (`bg-[#070e1e]/95 backdrop-blur-xl border border-white/10 shadow-2xl`).
       * Header elegan: Avatar bot glowing, judul *"KARMA AI Assistant"*, badge *"Universitas Mercu Buana"*, tombol Reset Sesi, dan tombol Minimize.
       * Area Percakapan: Scrollable container dengan scrollbar ramping bernuansa dark.
       * Chat Bubble Mahasiswa: Navy gradient elegan di sisi kanan.
       * Chat Bubble AI: Slate glassmorphism di sisi kiri dengan typography bersih, rendering Markdown lengkap (bold, list nomor, tautan resmi).
       * Typing Indicator: Animasi tiga titik berdenyut halus (*bouncing dots pulse*) ketika AI sedang berpikir.
       * Tombol Aksi Cepat (*Quick Action Pills*): Tombol instan seperti *"Lapor ke BSP Sekarang"*, *"Cek Status Tiket"*, atau *"Hubungi PPKS"*.
       * Input Box: Input field modern dengan tombol kirim bergradasi, auto-focus, dan micro-disclaimer perlindungan privasi.
     - **Adaptasi Mobile Responsive**: Otomatis bertransformasi menjadi modal layar penuh (*bottom-sheet drawer*) pada layar smartphone (< 768px).
* **Kriteria Selesai (DoD)**: Tampilan visual memukau, responsif di semua ukuran layar, animasi 60 FPS tanpa lag, dan konsisten dengan tema KARMA.

#### Step 30: Integrasi State Percakapan, Starter Chips & Quick Action Pills di Landing Page (`Home.jsx`) — [STATUS: SELESAI] ✅
* **Tujuan**: Mengintegrasikan widget ke halaman depan KARMA dengan interaktivitas penuh, persistensi lokal, dan integrasi navigasi rute.
* **Detail Pekerjaan**:
  1. Pasang `ChatBotWidget` di `frontend/src/pages/Home.jsx`.
  2. Implementasikan *Session Persistence* via `localStorage` (agar riwayat chat tidak hilang saat mahasiswa me-refresh halaman, namun dapat di-reset dengan tombol *Clear*).
  3. Siapkan 4 *Starter Question Chips* siap klik:
     - *"Apa itu KARMA dan bagaimana cara kerjanya?"*
     - *"AC di kelas rusak / tidak dingin, harus lapor ke mana?"*
     - *"KRS bentrok atau kuota kelas habis, biro apa yang urus?"*
     - *"Apakah data dan identitas saya benar-benar anonim?"*
  4. Wiring tombol aksi navigasi dari respon chat ke rute aplikasi (misal tombol *"Buat Laporan"* langsung meluncur ke rute `/kirim?biro=BSP`).
* **Kriteria Selesai (DoD)**: Widget berfungsi mulus di landing page, starter chips memicu respon instan, dan navigasi aplikasi terhubung sempurna.

#### Step 31: Pengujian Otomatis Backend, Stress-Test Anti-Halusinasi & Uji Gaya Bahasa Mahasiswa (`test_chat.py`) — [STATUS: PLANNED] 📋
* **Tujuan**: Menguji ketangguhan sistem chat melalui test suite otomatis dan matriks evaluasi multi-skenario.
* **Detail Pekerjaan**:
  1. Buat unit test backend di `backend/tests/test_chat.py` (LLM di-mock sesuai Aturan WAJIB nomor 10 di `AGENTS.md`):
     - Uji validasi payload request dan respon JSON.
     - Uji batasan sliding window riwayat chat.
     - Uji rate limiter IP address.
     - Uji masking PII (NIM / No HP) pada input chat.
  2. Lakukan evaluasi kualitatif dan grounding stress-test (20 kasus uji):
     - *Uji 10 Unit Biro Resmi UMB + Satgas PPKS (Total 11 Unit)*: Memastikan pertanyaan fasilitas ke BSP, akademik ke BAP, loket fisik ke ULT, dosen ke BPM, WiFi/SIA ke BTI, SPP/UKT ke BAK, ormawa/SKP ke DITMAWA, pelecehan ke PPKS, customer care ke HUMAS, cek plagiarisme Turnitin ke PERPUS, dan pengawasan rektorat ke BKP.
     - *Uji Slang & Typo*: *"bro ac menra lt 4 mti neh gerah bgt wkwk"* -> Terdeteksi akurat ke BSP.
     - *Uji Jebakan Halusinasi (Out-of-Scope)*: Pertanyaan koding Python, resep masakan, cuaca Tokyo -> Ditolak santun dan diarahkan ke KARMA UMB.
     - *Uji Kasus Darurat KSJ*: Pengaduan tindakan asusila -> Mengeluarkan nomor darurat PPKS langsung.
     - *Uji Tone Mirroring*: Memvalidasi gaya bahasa bot menyesuaikan gaya penanya.
* **Kriteria Selesai (DoD)**: Seluruh tes pytest lulus 100%, evaluasi 20 skenario mencatat akurasi grounding > 95%, dan tingkat halusinasi 0%.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add backend/tests/test_chat.py && git commit -m "test(chat): unit test backend anti-halusinasi dan grounding bot UMB (Step 31)"`

---

### 🧬 FASE 6: DEEP NLP, INDOBERT FINE-TUNING & ENGINE RAG BIRO UMB
*(Rincian lengkap dan metodologi matematis ada di [docs/23_NLP_RAG_BENCHMARK_EXECUTION_PLAN.md](file:///c:/Users/Axioo%20Pongo/KARMA/docs/23_NLP_RAG_BENCHMARK_EXECUTION_PLAN.md))*

> ⚡ **Catatan Khusus Yoga (Repo Owner):** Setiap step di Fase 6 yang selesai dieksekusi dan lolos verifikasi otomatis **langsung di-commit di branch `main`**.

#### Step 32: Stratified Data Splitting Ilmiah Skala Ultra-Masif & Exporter JSONL — [STATUS: PLANNED] 📋
* **Tujuan**: Membagi 44.000+ dataset 11 unit UMB secara seimbang (70% Train = ~30.800 data, 15% Val = ~6.600 data, 15% Test Locked = ~6.600 data) dan mengekspor format JSONL untuk fine-tuning Google AI Studio.
* **Detail**:
  - `scripts/split_dataset.py`: Menghasilkan `train.csv`, `val.csv`, dan `test.csv` (terkunci dengan SHA-256 integrity check).
  - `scripts/export_jsonl.py`: Menghasilkan dataset format LLM tuning (`gemini_train.jsonl` dan `gemini_val.jsonl`).
* **DoD**: File split valid, seimbang per unit ~2.800 train, ~600 val, ~600 test per unit, dan terverifikasi bebas kebocoran data.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add scripts/split_dataset.py scripts/export_jsonl.py data/splits/ data/jsonl/ && git commit -m "feat(data): stratified split masif 70-15-15 44.000+ data 11 unit UMB dan ekspor JSONL (Step 32)"`

#### Step 33: Training IndoBERT di Dedicated GPU Laptop (NVIDIA RTX 4060) & Baseline TF-IDF — [STATUS: PLANNED] 📋
* **Tujuan**: Melatih model deep learning lokal IndoBERT (`indobenchmark/indobert-base-p1`) dan baseline pembanding TF-IDF + Linear SVM secara mandiri pada hardware lokal developer (**NVIDIA GeForce RTX 4060 Laptop GPU 8GB VRAM & Intel Core i7-12650H**) di Antigravity IDE (menonaktifkan Google Colab per ADR-017).
* **Detail**:
  - `ml/baseline/train_baseline.py`: Ekstraksi TF-IDF N-gram dan evaluasi klasifikasi dasar (Linear SVM & Logistic Regression).
  - `ml/indobert/train.py` & `notebooks/indobert_local_gpu.ipynb`: Training PyTorch lokal memanfaatkan CUDA 12.8, mixed precision `fp16=True`, AdamW, early stopping, simpan bobot model `.pt` dan metrik validasi.
  - `ml/indobert/predict.py`: Modul inferensi lokal cepat (< 40ms) tanpa API pihak ketiga.
* **DoD**: Model IndoBERT ter-train pada GPU lokal, log loss/F1 tercatat di `experiments/results/indobert_val.json`.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/baseline/ ml/indobert/ notebooks/ experiments/results/ && git commit -m "feat(ml): training IndoBERT dedicated RTX 4060 GPU dan baseline TF-IDF (Step 33)"`

#### Step 34: Knowledge Base SOP UMB & Engine RAG untuk Balasan Biro (Fase 3: Step 3.1 - 3.4) — [STATUS: SELESAI] ✅
* **Tujuan**: Membangun engine RAG (*Retrieval-Augmented Generation*) terpadu berbasis bank regulasi dan SOP resmi 10 unit UMB agar setiap draf tanggapan biro 100% faktual, menyebutkan nama gedung, loket, kontak resmi, dan pasal regulasi tanpa halusinasi, serta mewajibkan persetujuan (*human approval*) admin biro sebelum tampil ke mahasiswa.
* **Arsitektur & 4 Sub-Step Pelaksanaan Terstruktur**:
  - **Sub-Step 34A: Bank Pengetahuan Resmi SOP 10 Unit Biro Kampus UMB (`backend/app/knowledge_base/*.md`)** ✅ [DONE]:
    * Menghimpun 10 berkas dokumen SOP Markdown resmi kampus UMB berdasarkan riset empiris Haikal dengan struktur seragam:
      1. `sop_bsp_sarana.md`: Sarana dan Prasarana — Prosedur pemeliharaan AC kelas/aula (SLA 1x24 jam), operasional lift Menara Tower & Gedung D, sanitasi toilet, penerangan koridor, meja/kursi kuliah, sound system.
      2. `sop_bap_pembelajaran.md`: Administrasi Pembelajaran — Prosedur pembukaan lock KRS online di SIA, jadwal bentrok, kuota kelas habis, perbaikan nilai KHS, transkrip, batas cuti, yudisium & wisuda.
      3. `sop_ult_layanan.md`: Unit Layanan Terpadu Gedung D Lantai Dasar — Prosedur fisik loket tatap muka (Senin–Sabtu 08.00–16.00 WIB, WA 0857-8522-0184 / 0896-3615-1271): legalisir cap basah, surat keterangan aktif kuliah cetak, surat izin magang/riset, pendaftaran berkas sidang skripsi, peminjaman ruang kelas/aula.
      4. `sop_bti_teknologi.md`: Biro Teknologi Informasi — Prosedur reset password SIA/SSO, akses jaringan WiFi @UMB-Hotspot, aktivasi email student, hotline BTI (0851-3337-0871), serta wewenang teknisi perangkat kelas: perbaikan LCD proyektor dan PC thin client lab/ruang kuliah.
      5. `sop_bak_keuangan.md`: Biro Administrasi Keuangan — Prosedur verifikasi tagihan UKT/SPP, sinkronisasi Virtual Account bank (BCA, BNI, Mandiri), dispensasi cicilan pembayaran kuliah, pembukaan blokir tagihan ujian.
      6. `sop_bpm_mutu_dosen.md`: Penjaminan Mutu & Dekanat — Evaluasi Dosen oleh Mahasiswa (EDOM), investigasi ketidakhadiran dosen (>45 menit/mangkir), kesesuaian materi RPS, rubrik penilaian transparan bersama Kaprodi & Dekanat.
      7. `sop_ditmawa_kemahasiswaan.md`: Direktorat Kemahasiswaan — Prosedur legalitas ormawa (BEM/HIMA/UKM), pengajuan proposal dana & LPJ kegiatan, verifikasi Satuan Kredit Prestasi (SKP), dispensasi lomba delegasi kampus, info beasiswa KIP-K/Internal, layanan klinik kampus (0812-9930-0496, WA Meruya 0853-9667-0345).
      8. `sop_ppks_satgas.md`: Satgas Pencegahan & Penanganan Kekerasan Seksual — Protokol investigasi kekerasan fisik, pelecehan verbal/fisik, perundungan (*bullying*), jaminan kerahasiaan identitas saksi/korban (*whistleblower*), Hotline Darurat 24 Jam (`0897-6982-663`), dan pendampingan konseling BPKPM.
      9. `sop_humas_customer_care.md`: Biro Humas & Customer Care — Prosedur penanganan aspirasi umum civitas (`LNN`), siaran pers, pengelolaan media sosial resmi (@birohumas.umb), dan tiket umum osTicket Support Center (`humas@mercubuana.ac.id`, WA +62-852-1839-3893).
      10. `sop_perpustakaan_riset.md`: Perpustakaan & Layanan Riset Menara Tower Lt. 3–4 — Prosedur cek plagiarisme Turnitin skripsi/tesis (maks 25%), akses remote database e-journal internasional (ScienceDirect/Scopus/IEEE), penerbitan surat bebas pustaka syarat wisuda, perpanjangan buku fisik.

  - **Sub-Step 34B: Pembangunan Engine Chunking & Semantic Vector Retriever (`backend/app/services/rag_service.py`)** ✅ [DONE]:
    * **Semantic Chunking**: Pemecah Markdown cerdas berbasis paragraf dan sub-bab dengan batasan 100–350 kata per chunk, mempertahankan hierarki dokumen (`biro`, `sop_name`, `section_title`).
    * **Vector Retriever**: Menggunakan representasi embedding deterministik L2-normalized 128-dim (`compute_text_embedding`) dan Cosine Similarity untuk perangkingan relevansi tanpa overhead jaringan eksternal.
    * **Multi-Tenant Biro Filter**: Isolasi pencarian ketat berbasis `target_biro` (contoh: keluhan sarpras hanya mencari di `sop_bsp_sarana.md`), mencegah terjadinya *cross-bureau knowledge leakage*.
    * **In-Memory Singleton Cache**: Seluruh 10 SOP di-cache dalam memori saat pertama kali dimuat (`_SOP_CACHE`), menghasilkan latensi pencarian ultra-cepat (< 15ms, jauh di bawah batas SLA 50ms).
    * **Fungsi Utama**: `retrieve_relevant_sop(complaint_text, target_biro, top_k=2)` dan `format_sop_context_for_prompt(chunks)`.

  - **Sub-Step 34C: Injeksi Konteks Regulasi Resmi ke Draf Balasan Biro (`backend/app/services/reply.py`)** ✅ [DONE]:
    * **Fungsi**: `generate_rag_reply_draft(complaint_text, target_biro, summary, issues_detail, is_sensitive, provider, top_k_sop=2)`.
    * **Injeksi Regulasi**: Menyelipkan blok `[DOKUMEN REGULASI RESMI UMB (SOP KAMPUS)]` ke dalam prompt LLM generator respons.
    * **Anti-Halusinasi & Anti Over-Promising**: LLM diinstruksikan secara eksplisit mengutip alur konkret, nama gedung, loket, kontak, dan nomor pasal tanpa membuat janji palsu di luar regulasi.
    * **Proteksi Kasus Sensitif (Aturan WAJIB 5 AGENTS.md)**: Kasus dengan flag `is_sensitive=True` atau kategori `KSJ` ditolak secara mutlak (`None, "SENSITIVE_CASE_REQUIRES_HUMAN_HANDLING"`), tanpa panggilan LLM dan tanpa pembuatan balasan otomatis.
    * **Fallback Graceful**: Jika dokumen SOP tidak ditemukan, sistem otomatis beralih ke generator draf standar biro.

  - **Sub-Step 34D: Endpoint REST API RAG Balasan Biro & Automated Test Suite (`backend/app/api/admin_complaints.py`, `backend/tests/test_rag_service.py`)** ✅ [DONE]:
    * **Endpoint**: `POST /api/admin/complaints/{id}/generate-rag-reply` dan pembaruan `POST /api/admin/complaints/{id}/reply-draft` dengan parameter `use_rag=True`.
    * **Skema Respons (`RAGReplyResponse`)**: Mengembalikan `draft_reply`, `suggested_action`, `target_biro`, `retrieved_sop` (judul, biro, kutipan teks regulasi, dan skor relevansi), status `is_draft=True`, dan catatan persetujuan admin.
    * **Automated Test Suite (`backend/tests/test_rag_service.py`)**: 9 unit test komprehensif menguji:
      1. Parsing dan chunking seluruh 10 berkas SOP resmi.
      2. Retrieval akurat kasus AC/lift ke SOP BSP.
      3. Retrieval akurat loket tatap muka/legalisir ijazah ke SOP ULT Gedung D.
      4. Retrieval akurat cek plagiarisme Turnitin ke SOP Perpustakaan.
      5. Isolasi multi-tenant antar-biro (keluhan fasilitas tidak mengambil SOP Keuangan).
      6. Pengujian latensi retrieval (< 50ms, aktual ~12ms).
      7. Format konteks prompt Markdown.
      8. Penolakan mutlak pembuatan balasan kasus sensitif PPKS (`KSJ`).
      9. Generasi draf balasan sukses dengan Mock LLM Provider.
    * **Hasil Verifikasi**: 9/9 tes RAG lulus 100%; total backend test suite: 71/71 tests passing (100%).
* **Kriteria Selesai (DoD)**:
  - 10 file SOP Markdown resmi UMB tersimpan rapi di `backend/app/knowledge_base/`.
  - Engine RAG mengembalikan pasal regulasi relevan dalam < 15ms.
  - Draf balasan biro 100% faktual menyebutkan alur loket/gedung/pasal SOP UMB tanpa halusinasi.
  - Seluruh 71 tes pytest backend 100% lulus dan commit langsung ke branch `main`.

#### Step 35: 3-Way Scientific Benchmark & Uji Ketahanan Gaya Bahasa — [STATUS: SELESAI] ✅
* **Tujuan**: Komparasi eksperimen ilmiah komprehensif antara Baseline vs IndoBERT vs LLM Gemini untuk bahan Bab 4 & 5 laporan akhir NLP.
* **Detail**:
  - `ml/eval/run_3way_benchmark.py`: Menguji akurasi, Macro-F1, latensi, dan estimasi biaya 3 metode pada 6.682 data validasi resmi 11 unit.
  - Evaluasi ketahanan terhadap 6 variasi gaya: Slang Jakarta, Typo Singkatan WA, Campur Kode, Curhat Panjang, Sarkasme, Formal Santun.
  - Generasi ringkasan ilmiah `experiments/results/benchmark_3way_summary.json`, `benchmark_3way_summary.md`, Buku Induk Master `experiments/MASTER_RESEARCH_LOGBOOK.md`, dan Panduan Naskah `docs/24_THESIS_CHAPTER_MAPPING_GUIDE.md`.
* **DoD**: Angka empiris nyata tersimpan di `experiments/results/benchmark_3way_summary.json` (IndoBERT Macro-F1 100.0%, Baseline 99.99%, LLM 60.85%).
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`.

#### Step 36: Integrasi UI RAG di Admin, Halaman Evaluasi Model & Kesiapan Demo Sidang — [STATUS: SELESAI] ✅
* **Tujuan**: Menghadirkan visualisasi kecerdasan NLP dan RAG langsung di antarmuka web KARMA agar staf biro dapat memanfaatkan pasal SOP resmi kampus dalam merumuskan balasan mahasiswa.
* **Sub-Step Pelaksanaan Terstruktur**:
  - **Sub-Step 36A: Wiring API Client RAG & Kontrak Respons di Frontend (`frontend/src/lib/api.js`, `frontend/src/lib/mockApi.js`, `frontend/src/test/api.test.jsx`)** ✅ [DONE]:
    * Tambahkan `api.generateRAGReply(id)` yang terhubung langsung ke `POST /api/admin/complaints/{id}/generate-rag-reply`.
    * Tambahkan `api.getReplyDraft(id)` untuk fallback draf reguler.
    * Pasang mock handler realistis di `mockApi.js` untuk testing dan offline fallback (termasuk validasi isolasi biro dan penolakan keras kasus sensitif KSJ).
    * Buat unit test di `frontend/src/test/api.test.jsx` menguji integrasi RAG reguler dan penolakan kasus sensitif KSJ (13/13 tes Vitest lulus 100%).
  - **Sub-Step 36B: Desain Komponen Kartu Rekomendasi SOP Resmi UMB di Panel Admin (`frontend/src/components/SOPRecommendationCard.jsx` & `Detail.jsx`)** ✅ [DONE]:
    * Merancang kartu rekomendasi SOP dengan badge biro, judul SOP, alur layanan, kutipan pasal/ketentuan, highlight tag operasional SLA/Lokasi/Disambiguasi, tombol salin pasal ke clipboard, proteksi kasus sensitif KSJ (Aturan Wajib #5), dan sinkronisasi reactive state draf balasan ke `AdminReplyEditor.jsx` (17/17 tes Vitest passing).
  - **Sub-Step 36C: Tombol Aksi *"Buat Draf via RAG SOP"*, Animasi Loading & Proteksi KSJ di Editor Admin (`frontend/src/components/AdminReplyEditor.jsx`)** ✅ [DONE]:
    * Tombol trigger pembuatan draf RAG dengan status visual loading terukur (*"Menelusuri SOP & Merumuskan..."*), badge draf SOP vs telah disunting, counter karakter & kata, reset ke draf awal, dan proteksi keras kasus sensitif KSJ (Aturan Wajib #5) (25/25 tes Vitest lulus 100%).
  - **Sub-Step 36D: Verifikasi Browser End-to-End & Vitest Suite Kesiapan Demo Sidang** ✅ [DONE]:
    * Validasi alur interaksi live di browser subagent (`rag_admin_verify`): login via `/portal-biro-umb?auth_key=umb2026`, buka keluhan reguler ID 11, trigger RAG generation, validasi kutipan regulasi SOP dan draf terisi reaktif, copy pasal (*"Tersalin!"*), sunting teks dan deteksi badge *"[Telah Disunting]"*, reset draf SOP semula, buka keluhan sensitif ID 16 (KSJ), validasi banner hotline Satgas PPKS (`0897-6982-663`), badge *"Draf RAG Otomatis Terkunci"*, dan proteksi mutlak tombol RAG tidak muncul (Aturan Wajib #5). Seluruh 25 tes Vitest dan 73 tes Pytest lulus 100%. Rekaman WebP demo tersimpan di artifact.
* **DoD**: Seluruh UI RAG terhubung live ke backend, draf balasan memuat regulasi SOP kampus, siap didemokan ke dosen penguji.
* **Alur Git & Commit (Khusus Yoga)**: Selesai per sub-step -> langsung commit di branch `main`.

#### Step 37: Halaman UI Visualisasi Riset NLP Admin (`/admin/evaluasi`) & Live Slang Playground untuk Demo Sidang — [STATUS: SELESAI] ✅
* **Tujuan**: Menghadirkan antarmuka command center riset NLP berkelas eksekutif di frontend KARMA (`/admin/evaluasi`) yang memvisualisasikan seluruh temuan saintifik komparasi 3 paradigma (Baseline TF-IDF vs IndoBERT GPU vs LLM Gemini), ketahanan 6 gaya bahasa mahasiswa, matriks konfusi 11×11 dengan diagnosa galat, serta live playground interaktif untuk pengujian kalimat slang mahasiswa secara real-time pada demo sidang skripsi.
* **Sub-Step Pelaksanaan Terstruktur**:
  - **Sub-Step 37A: Backend API Endpoint & Serialization Benchmark (`backend/app/api/admin_stats.py` & `backend/tests/test_benchmark_api.py`)** ✅ [DONE]:
    * Endpoint `GET /api/admin/benchmark/summary`: Membaca dan mengembalikan payload empiris komparasi 3 metode, metrik (Macro-F1, Akurasi, Presisi, Recall, Weighted F1), latensi, throughput, per_biro, style_breakdown, dan matriks konfusi 11×11.
    * Endpoint `POST /api/admin/benchmark/simulate`: Menerima teks keluhan mahasiswa bebas dan mengeksekusi inferensi live head-to-head Baseline TF-IDF, IndoBERT 124M GPU, dan LLM Gemini beserta top-3 distribusi probabilitas.
    * Unit test `backend/tests/test_benchmark_api.py` (3/3 passing 100%).
  - **Sub-Step 37B: Wiring API Client Frontend & Realistic Mock Fallback (`frontend/src/lib/api.js` & `mockApi.js`)** ✅ [DONE]:
    * Menambahkan method `getBenchmarkSummary()` dan `simulateBenchmark(text)` pada `api.js` dan fallback lengkap pada `mockApi.js` untuk testing terisolasi.
    * Unit test `frontend/src/test/api.test.jsx` menguji fungsi benchmark API (9/9 passing).
  - **Sub-Step 37C: Desain Bespoke Dashboard UI Riset NLP & Live Slang Playground (`frontend/src/pages/ModelEvaluation.jsx`, `AdminLayout.jsx`, `App.jsx`)** ✅ [DONE]:
    * Desain tampilan eksekutif berstandar riset akademik tanpa template AI generic, selaras dengan estetika command center KARMA.
    * Hero Radar Perangkat Keras: Telemetri aktif NVIDIA RTX 4060 GPU (CUDA 12.8 FP16), CPU Intel Core i7-12650H, total korpus 44.550 (11 biro × 4.050), dan validasi segel SHA-256 (N = 6.682 val).
    * 4 Tab Interaktif Dinamis:
      1. *Tab 1: Komparasi 3 Paradigma*: Kartu pahlawan 3 metode, Recharts Bar Chart 4 metrik, dan tabel komparasi ilmiah 9 dimensi (arsitektur, hardware, Macro-F1, akurasi, latensi, throughput, biaya 1k tiket, privasi PII, status produksi).
      2. *Tab 2: Ketahanan 6 Gaya Bahasa*: Recharts Grouped Bar Chart membandingkan performa 3 metode pada 6 variasi penulisan otentik mahasiswa (campur_kode, curhat_panjang, formal_santun, sarkasme, slang_jakarta, typo_singkatan) beserta 6 kartu analisis mendalam & catatan ilmiah.
      3. *Tab 3: Matriks Konfusi 11×11*: Heatmap visual 11 unit UMB dengan toggle selector (IndoBERT 100% vs LLM 2.564 galat) dan 4 kartu diagnosa pola galat (bias ULT, ambiguitas BPM vs BAP, tumpang tindih sarana BSP vs BTI, dan sensitivitas PPKS zero false negative).
      4. *Tab 4: Laboratorium Live Slang*: Sandbox interaktif pengujian langsung untuk demo sidang. Dilengkapi 5 preset studi kasus otentik mahasiswa, input textarea responsif, dan kartu hasil komparatif tri-model dengan latency counter, confidence score bar, distribusi probabilitas Top-3 biro, dan konsensus disposisi.
    * Integrasi navigasi: Ditambahkan tautan *"Evaluasi & Riset NLP"* dengan ikon riset di `AdminLayout.jsx` dan rute terlindungi `/admin/evaluasi` di `App.jsx`.
  - **Sub-Step 37D: Otomasi Pengujian Vitest Frontend (`frontend/src/test/ModelEvaluation.test.jsx`)** ✅ [DONE]:
    * Pengujian render header, kartu metrik, perpindahan 4 tab, toggle matriks konfusi, dan interaksi simulasi playground via preset. Seluruh 4/4 tes lulus (total 31/31 tes frontend Vitest lulus 100%).
* **DoD**: Halaman `/admin/evaluasi` aktif, interaktif, responsif, kaya data ilmiah nyata, bebas dari template AI slop, dan siap memukau dosen penguji saat sesi demo sidang.
* **Alur Git & Commit (Khusus Yoga)**: Selesai per sub-step -> langsung commit di branch `main`.

---

## 🚦 Status Pengerjaan Terkini

| Step | Deskripsi | Status | Penanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Step 1 - 3** | Frontend UI & Desain Portal Mahasiswa & Admin | **Done** ✅ | Yoga (Fullstack Lead) |
| **Step 4 - 6** | Backend FastAPI, Database Supabase, PII Masking | **Done** ✅ | Lukman / Yoga |
| **Step 7 - 9** | LLM Provider, Disk Cache, Analyzer Pydantic, Public API | **Done** ✅ | Lukman / Yoga |
| **Step 10** | Autentikasi Admin JWT & Multi-Tenant Biro Kampus UMB | **Done** ✅ | Yoga / Lukman |
| **Step 11** | Modul Draf Balasan Resmi & Persetujuan Admin (`reply.py`) | **Done** ✅ | Lukman / Yoga |
| **Step 12** | Integrasi Jembatan Frontend (Frontend-Backend Full Wiring) | **Done** ✅ | Yoga |
| **Step 13** | Deteksi Duplikat Semantik & Pengelompokan Cluster | **Done** ✅ | Haikal / Lukman |
| **Step 14** | Fondasi Blueprint Generator & Skema Dataset 11 Unit UMB | **Done** ✅ | Haikal / Yoga |
| **Step 14A** | Dataset Masif Biro Sarana & Prasarana (`BSP` - 4.050 data) | **Done** ✅ | Haikal / Yoga |
| **Step 14B** | Dataset Masif Biro Administrasi Pembelajaran (`BAP` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14C** | Dataset Masif Biro Penjaminan Mutu & Dosen (`BPM` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14D** | Dataset Masif Biro Teknologi Informasi (`BTI` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14E** | Dataset Masif Biro Administrasi Keuangan (`BAK` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14F** | Dataset Masif Direktorat Kemahasiswaan (`DITMAWA` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14G** | Dataset Masif Satgas PPKS Kasus Sensitif (`PPKS` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14H** | Dataset Masif Unit Layanan Terpadu (`ULT` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14I** | Dataset Masif Biro Humas & Customer Care (`HUMAS` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14J** | Dataset Masif Perpustakaan & Riset (`PERPUS` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 14K** | Dataset Masif Biro Kepuasan Pengguna (`BKP` - 4.050 data) | **Done** ✅ | Haikal / All |
| **Step 15** | Injeksi Domain Knowledge & Profil Biro KARMA (`prompts/knowledge/`) | **Done** ✅ | Lukman |
| **Step 16** | NLP Model: Information Extraction (Core Subject) & Biro Routing | **Done** ✅ | Lukman / Yoga |
| **Step 17** | Topic Modeling Statistik (LDA/LSA) & Mindmap Isu Kampus | **Done** ✅ | Haikal |
| **Step 18** | Penyelarasan Frontend Admin: Tampilan Inti Keluhan & Disposisi | **Done** ✅ | Yoga |
| **Step 19** | Verifikasi Akhir, Audit Keamanan & Demo Readiness Check | **Done** ✅ | All |
| **Step 20** | Rancangan Kontrak State Maintenance & Modul Service Guard | **Done** ✅ | Yoga / Lukman |
| **Step 21** | Halaman Mahasiswa `/maintenance` (Desain Sinematik & Standar Industri) | **Done** ✅ | Yoga |
| **Step 22** | Global Maintenance Route Guard di Frontend & Bypass Otoritas Biro | **Done** ✅ | Yoga |
| **Step 23** | Dashboard Pengendali Tim KARMA: Sakelar Server & Simulator | **Done** ✅ | Yoga |
| **Step 24** | Telemetri Lalu Lintas Web (Web Traffic Analytics Ala Vercel / Datadog) | **Done** ✅ | Yoga |
| **Step 25** | Persona, Prompt Anti-Halusinasi & Mesin Morfologi Bahasa Bebas | **Done** ✅ | Lukman |
| **Step 26** | Dynamic Tone Mirroring & Adaptive Persona Engine | **Done** ✅ | Lukman |
| **Step 27** | Backend Service & Skema Kontrak API Chatbot (`chat.py`) | **Done** ✅ | Lukman / Yoga |
| **Step 28** | Endpoint REST FastAPI, Rate Limiter & Integrasi Gemini | **Done** ✅ | Lukman / Yoga |
| **Step 29** | Frontend Floating Action Button (FAB) & Desain Sinematik Chat Window | **Done** ✅ | Yoga |
| **Step 30** | Integrasi State Percakapan, Starter Chips & Quick Action Pills | **Done** ✅ | Yoga |
| **Step 31** | Pengujian Otomatis Backend, Stress-Test Anti-Halusinasi & Uji Gaya | **Done** ✅ | Haikal / All |
| **Step 32** | Stratified Data Splitting Ilmiah Skala Ultra-Masif (44.550) & Exporter JSONL | **Done** ✅ | Haikal |
| **Step 33** | Training IndoBERT di Dedicated GPU Laptop (NVIDIA RTX 4060) & Baseline TF-IDF | **Done** ✅ | Haikal / Yoga |
| **Step 34** | Knowledge Base SOP UMB & Engine RAG untuk Balasan Biro (10 SOP) | **Done** ✅ | Lukman / Yoga |
| **Step 35** | 3-Way Scientific Benchmark & Uji Ketahanan 6 Gaya Bahasa (11 Unit UMB) | **Done** ✅ | Haikal / Lukman |
| **Step 36** | Integrasi UI RAG di Admin (SOPRecommendationCard & AdminReplyEditor) | **Done** ✅ | Yoga (Lead) |
| **Step 37** | Halaman Visualisasi Riset NLP Admin (`/admin/evaluasi`) & Live Playground | **Done** ✅ | Yoga (Lead) |



