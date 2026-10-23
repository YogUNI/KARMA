# 23 — Master Plan Eksekusi NLP: Fine-Tuning IndoBERT, Engine RAG & 3-Way Scientific Benchmark

> **Dokumen Panduan Teknis & Riset Akademis KARMA (Mata Kuliah NLP UMB).**  
> Dokumen ini merinci secara menyeluruh dan berurutan langkah demi langkah pematangan model NLP, pelatihan model lokal IndoBERT pada dedicated GPU laptop developer (NVIDIA RTX 4060 8GB), perancangan engine RAG (*Retrieval-Augmented Generation*) berbasis SOP 11 Biro UMB, hingga pengujian ilmiah komparatif 3 metode (*Baseline vs IndoBERT vs LLM*).

---

## 🧭 Latar Belakang & Landasan Akademis

Menjawab arahan dosen penguji/pembimbing mata kuliah Natural Language Processing:
1. **Pematangan Model Domain UMB:** Proyek ini membuktikan bahwa sistem tidak sekadar memanggil API pihak ketiga (*wrapper API*), melainkan melakukan pematangan domain kampus melalui:
   - **Supervised Fine-Tuning (SFT) Model Lokal:** Melatih *weights* IndoBERT (`indobert-base-p1`) menggunakan 7.350 data keluhan civitas UMB di GPU.
   - **Domain Knowledge Injection & Few-Shot Learning:** Injeksi wewenang 7 biro kampus ke LLM Gemini.
   - **Tuned Model Export:** Menyiapkan format `.jsonl` untuk Google AI Studio Tuned Model.
2. **Penerapan RAG (Retrieval-Augmented Generation):** Mengatasi halusinasi AI pada balasan resmi biro dengan mencocokkan keluhan mahasiswa secara semantik terhadap Buku Pedoman Akademik & SOP Resmi 7 Biro UMB sebelum draf balasan digenerasi.
3. **Komparasi Ilmiah 3 Arah (3-Way Benchmark):** Mengukur secara objektif performa Baseline (TF-IDF), Model Lokal (IndoBERT), dan LLM (Gemini) dari segi akurasi, Macro-F1, ketahanan terhadap slang/typo, latensi, dan efisiensi biaya.

-## 🏛️ Peta Empiris 10 Unit Resmi Biro & Kanal Aspirasi Kampus UMB (Hasil Riset Haikal)

Berdasarkan riset mendalam pada berkas pendukung resmi [docs/references/Biro_Kemahasiswaan_dan_Peta_Kanal_Aspirasi_Biro_UMB.pdf](file:///c:/Users/Axioo%20Pongo/KARMA/docs/references/Biro_Kemahasiswaan_dan_Peta_Kanal_Aspirasi_Biro_UMB.pdf), sistem KARMA mengadopsi struktur operasional kampus Universitas Mercu Buana (UMB) Jakarta yang telah diverifikasi secara empiris:

### 1. Peta 10 Unit Resmi Kampus UMB + Satgas PPKS (Total 11 Unit)

| No | Unit Resmi Kampus UMB | Kode Biro | Kode Kategori | Cakupan Wewenang Terverifikasi | Kanal Resmi & Lokasi Operasional |
|:---:|---|:---:|:---:|---|---|
| 1 | **Biro Sarana dan Prasarana** | `BSP` | `FAS` | AC ruang kelas/aula, operasional lift (Gd. D & Menara), kebersihan toilet, lampu, kursi/meja, sound system kelas | *Kanal publik mandiri tidak terdokumentasi di web resmi UMB* (Menjadi justifikasi ilmiah utama urgensi KARMA) |
| 2 | **Biro Administrasi Pembelajaran** | `BAP` | `AKD` | KRS online di SIA, bentrok jadwal kuliah, kuota kelas habis, nilai KHS, transkrip, yudisium & wisuda | `baa.mercubuana.ac.id`, email `pelayanan.bap@mercubuana.ac.id`, WA BAP: `0851-8315-3369` |
| 3 | **Biro Operasional Perkuliahan & Unit Layanan Terpadu (ULT)** | `ULT` | `ADM` | Surat pengantar riset/magang, surat aktif kuliah tatap muka, legalisir ijazah/transkrip cap basah, info ruang bimbingan/sidang skripsi, peminjaman ruang kelas/aula ujian | Loket Fisik **Gedung D Lt. Dasar Meruya** (Senin-Sabtu 08.00-16.00 WIB), `ult.mercubuana.ac.id`, WA: `0857-8522-0184`, Telp: `+62 21 5840812` |
| 4 | **Biro Administrasi Keuangan** | `BAK` | `KEU` | Tagihan kuliah, biaya semester, UKT/SPP, Virtual Account (BCA/BNI/Mandiri), cicilan, denda keterlambatan, tagihan sidang & buku | `bak.mercubuana.ac.id`, info melalui Support Center |
| 5 | **Biro Teknologi Informasi** | `BTI` | `ADM` | Akun email student, SIA, SSO, FastLearning, jaringan WiFi @UMB-Hotspot, **LCD proyektor dan PC thin client kelas** | `support.mercubuana.ac.id`, Hotline: `0851-3337-0871` *(Catatan: Proyektor & PC thin client kelas dikelola teknisi BTI, bukan BSP)* |
| 6 | **Biro Penjaminan Mutu & Fakultas** | `BPM` | `DSN` | Kinerja & kehadiran dosen (telat >45 menit, mangkir), materi ajar silabus RPS, rubrik nilai tidak adil, evaluasi EDOM, koordinasi Kaprodi & Dekanat | `lpm.mercubuana.ac.id`, jalur struktural dekanat fakultas |
| 7 | **Direktorat Kemahasiswaan** | `DITMAWA` | `KMH` | Izin ormawa (BEM/HIMA/UKM), LPJ, proposal dana, SKP, dispensasi lomba nasional, beasiswa (KIP/Prestasi), jas almamater, klinik kampus | `ditmawa.mercubuana.ac.id`, WA Meruya: `0853-9667-0345`, WA Cabang: `0821-1219-2279`, Klinik: `0812-9930-0496` |
| 8 | **Satgas PPKS UMB** | `PPKS` | `KSJ` | Penanganan kekerasan fisik, pelecehan seksual, perundungan (*bullying*), diskriminasi, perlindungan identitas saksi/korban | `mercubuana.ac.id/satgasppk`, Hotline Darurat 24 Jam: `0897-6982-663` *(Pencegahan & konseling bersama BPKPM)* |
| 9 | **Biro Humas & Customer Care** | `HUMAS` | `LNN` | Informasi publik universitas, siaran pers, media sosial resmi (@birohumas.umb), penanganan tiket *Customer Care Lain-lain* di osTicket Support Center | `support.mercubuana.ac.id`, email `humas@mercubuana.ac.id`, WA: `+62-852-1839-3893` |
| 10 | **Perpustakaan UMB & Literasi Riset** | `PERPUS` | `ADM` | Akses e-journal internasional (ScienceDirect/Scopus/IEEE), cek plagiarisme Turnitin skripsi/tesis, surat bebas pustaka syarat wisuda, perpanjangan buku | Gedung Menara Tower Lt. 3 & Lt. 4 Kampus Meruya, `perpustakaan.mercubuana.ac.id`, email `perpustakaan@mercubuana.ac.id` |
| 11 | **Biro Kepuasan Pengguna / Rektorat** | `BKP` | `ALL` | Pengawasan mutu lintas biro, survei kepuasan mahasiswa berkala, pelaporan kepuasan pemangku kepentingan ke Rektorat, tindak lanjut lambat pimpinan | `mercubuana.ac.id/biro-kepuasan-pengguna` (Portal Konsol Super Admin KARMA) |

### 2. Batasan Wewenang Kritis (*Disambiguation Boundaries*) untuk NLP & RAG
Berdasarkan dokumen Haikal, terdapat aturan pemisahan tegas antar-biro yang wajib diterapkan pada prompt LLM, generator dataset masif, dan pengujian model:
1. **Fasilitas Ruang Kelas (BSP vs BTI):**
   - Masalah AC mati/bocor, lampu redup, kursi/meja rusak, toilet bau, lift macet, atau sound system berdengung ➡️ **BSP (`FAS`)**.
   - Masalah LCD proyektor tidak nyala/layar biru dan PC thin client kelas tidak bisa login ➡️ **BTI (`ADM`)** (karena tim teknisi BTI yang mengelola perangkat komputasi kelas).
2. **Administrasi Fisik vs Akademik Kurikulum (ULT vs BAP):**
   - Layanan pengurusan KRS online, perubahan nilai KHS, wisuda, transkrip, status cuti/aktif di sistem SIA ➡️ **BAP (`AKD`)**.
   - Permohonan fisik surat pengantar magang/riset, legalisir ijazah cap basah tatap muka, dan surat keterangan aktif kuliah fisik ➡️ **Loket ULT Gedung D Lantai Dasar Meruya (`ADM`)**.
3. **Keuangan vs Kemahasiswaan (BAK vs DITMAWA):**
   - Tagihan SPP, kendala nomor Virtual Account, denda keterlambatan, penangguhan cicilan ➡️ **BAK (`KEU`)**.
   - Informasi beasiswa baru, verifikasi berkas KIP-K, dan pencairan bantuan beasiswa ➡️ **DITMAWA (`KMH`)**.
4. **Kasus Sensitif vs Konseling Biasa (PPKS vs DITMAWA):**
   - Kasus kekerasan seksual, pelecehan verbal/fisik, catcalling, pemerasan seksual, perundungan fisik ➡️ **Satgas PPKS (`KSJ`)** *(Otomatis memicu `needs_human_review=true` dan tidak pernah dibalas otomatis)*.
   - Bimbingan konseling akademik ringan, stres tugas akhir, pengembangan minat/bakat ➡️ **Biro Kemahasiswaan Bagian Pengembangan Karakter (BPKPM)**.
5. **Wewenang Terlarang Direktorat Kemahasiswaan (DITMAWA):**
   - Statuta UMB 2018 secara eksplisit menyatakan bahwa **Direktorat Kemahasiswaan TIDAK BERWENANG memutus masalah nilai akademik (ke BAP/Fakultas) atau tagihan biaya kuliah (ke BAK)**.
6. **Layanan Riset/Perpustakaan vs Sarana Umum (PERPUS vs BSP):**
   - Cek plagiarisme Turnitin, akses database jurnal internasional, surat bebas pustaka wisuda ➡️ **Perpustakaan UMB (`PERPUS`)**.
7. **Pengaduan Non-Teknis vs Biro Teknis (HUMAS vs Biro Spesifik):**
   - Pertanyaan umum civitas, saran non-struktural, komplain osTicket non-teknis ➡️ **Biro Humas (`HUMAS`)**.

---atau tagihan biaya kuliah (ke BAK)**.

---

## 🗺️ Diagram Arsitektur NLP & RAG KARMA

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                           INPUT: ASPIRASI MAHASISWA                              │
│         (Bahasa bebas: Slang Jaksel, Singkatan WA, Typo, Campur Kode, Formal)    │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                   TAHAP 0: PRIVACY FILTER & SENSOR PII                           │
│        services/masking.py -> Menyensor NIM, Nama, No HP, Email, Dosen           │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │ (Teks Tersamar)
                   ┌─────────────────────┴─────────────────────┐
                   ▼                                           ▼
┌─────────────────────────────────────┐     ┌─────────────────────────────────────┐
│    PIPELINE TRIASE & DISPOSISI      │     │         PIPELINE ENGINE RAG         │
│(Klasifikasi 11 Unit UMB & Core Subj)│     │  (Pencarian SOP & Draf Balasan)     │
├─────────────────────────────────────┤     ├─────────────────────────────────────┤
│ 1. Baseline: TF-IDF + Linear SVM    │     │ 1. Bank Dokumen: SOP 11 Unit UMB    │
│ 2. SFT: IndoBERT (Local RTX 4060 GPU)│    │ 2. Semantic Vector Retriever        │
│ 3. LLM: Gemini In-Context Learning  │     │ 3. Generator Balasan Berbasis Regulasi│
└──────────────────┬──────────────────┘     └──────────────────┬──────────────────┘
                   │                                           │
                   └─────────────────────┬─────────────────────┘
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                         OUTPUT & AKSI BIRO DI ADMIN                              │
│  • Disposisi Otomatis ke 11 Unit (BSP, BAP, ULT, BTI, BAK, BPM, DITMAWA, PPKS...) │
│  • Ringkasan Inti Masalah (Core Subject 1 Kalimat Padat)                         │
│  • Draf Balasan Resmi Mengutip Pasal SOP UMB (Siap Di-review Petugas Biro)       │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📋 Roadmap Master: 5 Fase Eksekusi Menyeluruh

> ⚡ **Protokol Git Khusus Yoga (Lead & Repo Owner):**  
> Sesuai wewenang kepemilikan repositori di `AGENTS.md` dan `docs/19`, khusus pada setiap sesi pengerjaan bersama Yoga, **setiap step yang selesai dikerjakan dan terverifikasi lolos pengujian (pytest / vitest / linter) WAJIB LANGSUNG DI-COMMIT DI BRANCH `main`** (`git add . && git commit -m "..."`). Tidak perlu membuat branch perantara ataupun Pull Request untuk tugas Yoga.

---

### 📦 FASE 1: Dataset Engineering Skala Ultra-Masif 10 Unit Resmi UMB + Satgas PPKS (Target 44.000+ Data), Stratified Split & Format JSONL

Tujuan: Membangun dataset skala ultra-masif (target: **4.000+ baris data per biro, total 44.000+ s.d. 45.000+ baris data berkualitas tinggi**) mencakup seluruh 10 Unit Resmi Kampus UMB + Satgas PPKS dengan matriks ragam bahasa mahasiswa yang sangat kaya, bebas kebocoran (*zero data leakage*), seimbang, dan siap melatih algoritma Machine Learning klasik, Deep Learning IndoBERT, hingga Supervised Fine-Tuning LLM.

> 🎯 **Prinsip Fokus Tunggal Per Biro (*Single-Biro Deep Focus Protocol*):**  
> Untuk menjaga standar kualitas tinggi dan kedalaman linguistik tiap domain, **eksekusi pengembangan dataset biro wajib difokuskan pada 1 biro tertentu terlebih dahulu hingga 100% tuntas (4.000+ baris)** sebelum berpindah ke unit berikutnya. Dilarang membagi fokus setengah-setengah. Setiap file unit wajib diaudit bebas duplikat, diverifikasi validitas *evidence span*-nya, dan di-commit langsung di branch `main`.
>
> 📖 **Protokol Wajib Integrasi Kamus & Leksikon Otentik Lukman (`data/dictionaries/*.csv`):**  
> Seluruh generator dataset biro (`scripts/generate_<biro>_dataset.py`) **WAJIB membaca langsung (programmatically load) file kamus dari Lukman di `data/dictionaries/`** (`karma_kamus_singkatan_slang.csv` untuk frasa spesifik biro, leksikon slang, singkatan, dan typo; `karma_leksikon_sensitif.csv` untuk PPKS/kasus sensitif; serta aturan normalisasi dan imbuhan informal). Dilarang keras hanya mengandalkan template string hardcoded.

#### Step 1.1: Finalisasi & Generator Dataset Skala Ultra-Masif 10 Unit Resmi UMB + Satgas PPKS (`data/biro/*.csv`)
* **Tujuan**: Menjawab arahan dosen pembimbing NLP dan keputusan Yoga (Repo Owner) bahwa untuk pematangan model tingkat industri yang sesungguhnya, sistem KARMA memperluas kuantitas menjadi **skala ultra-masif (minimal 4.000+ baris per unit, total 44.000+ s.d. 45.000+ data beranotasi lengkap 11 kolom ground truth)** di 11 unit agar model NLP dan LLM memiliki ketahanan 100% (*zero misrouting*) terhadap variasi bahasa mahasiswa yang sangat bebas.
* **Daftar 11 Berkas Dataset Terdedikasi di `data/biro/`**:
  1. `data/biro/dataset_bsp_sarpras.csv` (`BSP` - `FAS`, 4.000+ baris): AC ruang kelas/aula bocor/mati, operasional lift Gd. D & Menara, sanitasi toilet, sound system kelas, kursi/meja rusak, lampu padam.
  2. `data/biro/dataset_bap_akademik.csv` (`BAP` - `AKD`, 4.000+ baris): Pengisian KRS online di portal SIA, jadwal bentrok, kuota kelas habis, nilai KHS belum keluar, transkrip nilai, yudisium & wisuda.
  3. `data/biro/dataset_ult_layanan.csv` (`ULT` - `ADM`, 4.000+ baris): **Loket Fisik Gedung D Lantai Dasar Meruya** (surat keterangan aktif kuliah tatap muka, surat pengantar magang/riset, legalisir ijazah cap basah, pendaftaran bimbingan skripsi & sidang tatap muka, peminjaman ruang kuliah/aula ujian).
  4. `data/biro/dataset_bti_teknologi.csv` (`BTI` - `ADM`, 4.000+ baris): Server SIA error 504 gateway time-out, akun SSO terkunci, WiFi @UMB-Hotspot no internet, aktivasi email student, **serta perbaikan teknis LCD Proyektor & PC thin client kelas**.
  5. `data/biro/dataset_bak_keuangan.csv` (`BAK` - `KEU`, 4.000+ baris): Tagihan UKT/SPP, kendala nomor Virtual Account (BCA/BNI/Mandiri), permohonan dispensasi cicilan kuliah, tagihan ganda praktikum/SKS, denda keterlambatan membengkak.
  6. `data/biro/dataset_bpm_mutudosen.csv` (`BPM` - `DSN`, 4.000+ baris): Kinerja & kehadiran dosen (telat >45 menit, mangkir/tidak masuk), materi tidak sesuai silabus RPS, transparansi rubrik nilai tugas/ujian, evaluasi EDOM.
  7. `data/biro/dataset_bima_kemahasiswaan.csv` (`DITMAWA` - `KMH`, 4.000+ baris): Organisasi mahasiswa (BEM/HIMA/UKM), proposal dana & LPJ, verifikasi Satuan Kredit Prestasi (SKP), dispensasi lomba nasional, info/pencairan beasiswa KIP/Prestasi, klinik kampus.
  8. `data/biro/dataset_ppks_satgas.csv` (`PPKS` - `KSJ`, 4.000+ baris): Laporan kekerasan seksual, pelecehan verbal/fisik, catcalling, intimidasi pemerasan nilai, perundungan (*bullying*), trauma psikologis, proteksi saksi.
  9. `data/biro/dataset_humas_customercare.csv` (`HUMAS` - `LNN`, 4.000+ baris): Layanan osTicket Support Center topik umum/Customer Care lain-lain, keterbukaan informasi universitas, siaran pers, saran/masukan umum civitas kampus.
  10. `data/biro/dataset_perpustakaan_riset.csv` (`PERPUS` - `ADM`, 4.000+ baris): Layanan Gedung Menara Tower Lt. 3-4, cek plagiarisme Turnitin skripsi/tesis, akses e-journal internasional (ScienceDirect/Scopus/IEEE), surat bebas pustaka syarat wisuda, perpanjangan buku.
  11. `data/biro/dataset_bkp_evaluasi.csv` (`BKP` - `ALL`, 4.000+ baris): Evaluasi mutu pelayanan pimpinan rektorat, komplain keterlambatan tindak lanjut lintas biro, survei kepuasan mahasiswa berkala, pelaporan pimpinan.
* **Matriks Sebaran Linguistik Mahasiswa (Distribusi 100% Realistis)**:
  - **25% Slang Jaksel & Bahasa Gaul Mahasiswa**: (*literally, which is, jujurly, salty, fomo, toxic, spill the tea, drop out, gercep, kicep, mager, engap*)
  - **25% Singkatan Chat WA/SMS Ekstrem & Typo Fat-Finger**: (*dgn, yg, kpn, bgt, kmrn, sdh, blm, tkt, tlg, sm, kyk, ac d r302 mati tlg bgt d bnerin min*)
  - **20% Santun Formal & Birokratis**: (*Kepada Yth. Kepala Biro..., Sehubungan dengan kendala..., Bersama surat permohonan ini kami sampaikan...*)
  - **15% Emosional, Panik & Curhat Panjang Bertele-tele**: (*Cerita panjang dari awal bangun pagi, macet di jalan, frustrasi antre loket, panik deadline terancam gagal sidang*)
  - **15% Sarkasme Pedas, Campur Kode Inggris & Partikel Daerah**: (*"Makasih UMB atas fasilitas sauna gratis di ruang 402", partikel Sunda: mah/teh/atuh, Betawi: sih/dong/deh, Jawa: rek/ora*)
* **11 Kolom Standar Anotasi Ground Truth Tanpa Missing Values**:
  1. `id`: ID unik terstandar (contoh: `BSP-0001`, `ULT-0001`, `HUMAS-0001`).
  2. `text_raw`: Teks keluhan asli mahasiswa dengan ragam bahasa bebas (masih memuat PII bila ada).
  3. `text_masked`: Teks tersensor deterministik via masking engine (`[NAMA]`, `[NIM]`, `[DOSEN_1]`, `[NO_HP]`).
  4. `biro`: Kode biro penanggung jawab utama (11 unit: `BSP`, `BAP`, `ULT`, `BTI`, `BAK`, `BPM`, `DITMAWA`, `PPKS`, `HUMAS`, `PERPUS`, `BKP`).
  5. `category_code`: Kode taksonomi resmi (`FAS`, `AKD`, `ADM`, `KEU`, `DSN`, `KMH`, `KSJ`, `LNN`, `ALL`).
  6. `core_subject`: Inti masalah pokok 1 kalimat padat, solutif & terstruktur.
  7. `entities`: JSON metadata entitas fisik & sistem kampus UMB (`{"lokasi": "Gedung D Lt. 3", "ruang": "D-302", "matkul": "Kecerdasan Buatan"}`).
  8. `evidence_span`: Kutipan bukti kalimat eksak di dalam teks keluhan mahasiswa.
  9. `urgency`: Tingkat urgensi penanganan (`Tinggi`, `Sedang`, `Rendah`).
  10. `sentiment`: Spektrum emosi pelapor (`panik_marah`, `cemas_berharap`, `kecewa_kesal`, `frustrasi`, `netral`).
  11. `style_tag`: Klasifikasi ragam bahasa (`slang_jakarta`, `typo_singkatan`, `formal_santun`, `curhat_panjang`, `sarkasme`, `campur_kode`).
* **Kriteria Selesai (DoD)**: 11 file CSV lengkap di `data/biro/`, volume per unit ≥ 4.000 baris data (total 44.000+ baris), zero missing values, skema 11 kolom tervalidasi.
* **Alur Git & Commit (Khusus Yoga)**: Setiap 1 biro tuntas diverifikasi -> langsung commit di branch `main`:  
  `git add data/biro/dataset_<nama_biro>.csv && git commit -m "feat(dataset): dataset masif 4.000+ data biro <nama_biro> (Step 1.1)"`

> 🎯 **Protokol Eksekusi Sub-Langkah Mikro Terisolasi (Single-Task Deep Focus Protocol - ADR-016):**  
> Mengingat skala dataset yang sangat besar (44.550 baris data dari 11 biro) dan dampaknya yang krusial terhadap integritas bobot model IndoBERT serta Gemini Tuned Model, proses data splitting dan ekspor tuning **DIPECAH MENJADI 5 SUB-LANGKAH MIKRO TERPISAH (Step 15A s.d. 15E)**. Setiap sub-langkah wajib diaudit, diverifikasi secara matematis, dan dinyatakan lulus sebelum beralih ke sub-langkah berikutnya.

#### Step 15A: Audit Konsolidasi 44.550 Data Pra-Split & Profiling Matriks 11 Biro
* **Tujuan**: Memastikan kesehatan, konsistensi skema 11 kolom ground truth, dan ketiadaan nilai null di seluruh 11 file biro (`data/biro/*.csv`, tepat 4.050 baris per biro, total 44.550 baris data unik) sebelum proses partisi.
* **Rincian Pekerjaan**:
  1. Buat skrip audit `scripts/consolidate_datasets.py` yang membaca seluruh berkas di `data/biro/`.
  2. Verifikasi 11 kolom wajib: `id`, `text_raw`, `text_masked`, `target_biro`, `topic_category`, `core_subject`, `entities_json`, `evidence_span`, `priority`, `emotion`, `linguistic_style`.
  3. Hitung dan simpan profil matriks komprehensif ke `data/splits/dataset_profile.json` (distribusi per biro, distribusi 6 gaya bahasa, distribusi prioritas, dan verifikasi zero ID collision lintas biro).
* **DoD**: File `data/splits/dataset_profile.json` terbentuk, 44.550 data terverifikasi 100% konsisten tanpa null.

#### Step 15B: Algoritma Stratified Split Ilmiah 70% Train, 15% Val, 15% Test & Audit Zero-Leakage (`scripts/split_dataset.py`)
* **Tujuan**: Membagi 44.550 data secara seimbang (*stratified*) berdasarkan target biro/unit dan ragam bahasa mahasiswa dengan seed tetap `random_state=42` yang dapat direproduksi (*fully reproducible*).
* **Rincian Pekerjaan**:
  1. Buat skrip `scripts/split_dataset.py` menggunakan `scikit-learn` (`train_test_split` stratified berbobot `target_biro` + `linguistic_style`):
     - **Train Set (70% - 31.185 baris)**: Disimpan di `data/splits/train.csv` (tepat 2.835 data per biro untuk training IndoBERT & baseline TF-IDF).
     - **Validation Set (15% - 6.682 baris)**: Disimpan di `data/splits/val.csv` (607-608 data per biro untuk tuning hyperparameter & evaluasi prompt).
     - **Test Set Locked (15% - 6.683 baris)**: Disimpan di `data/splits/test_locked/test.csv` (607-608 data per biro, DIKUNCI KETAT untuk evaluasi akhir).
  2. **Audit Matematis Zero-Leakage**:
     $$\text{Train} \cap \text{Val} = \emptyset, \quad \text{Train} \cap \text{Test} = \emptyset, \quad \text{Val} \cap \text{Test} = \emptyset$$
     Memverifikasi tidak ada teks keluhan yang sama atau ID yang tumpang tindih lintas split.
* **DoD**: File `train.csv`, `val.csv`, dan `test.csv` terbentuk, proporsi 11 biro seimbang sempurna, dan audit zero-leakage lulus 100%.

#### Step 15C: Penyegelan Kriptografis SHA-256 Data Uji, Proteksi Read-Only & Ratifikasi ADR-007
* **Tujuan**: Mengunci dataset uji sesuai **Aturan Wajib #1 di `AGENTS.md`** agar tidak dapat dimodifikasi atau dibaca sebelum evaluasi final.
* **Rincian Pekerjaan**:
  1. Hitung sidik jari kriptografis **SHA-256** dari `data/splits/test_locked/test.csv`.
  2. Simpan checksum di `data/splits/test_locked/checksum.sha256`.
  3. Kunci hak akses berkas menjadi *read-only*.
  4. Ratifikasi nilai hash SHA-256 secara resmi di `docs/15_DECISIONS_AND_GLOSSARY.md` pada klausul **ADR-007**.
* **DoD**: Checksum tersimpan, file test berstatus read-only, dan ADR-007 terisi resmi.

#### Step 15D: Engine Ekspor JSONL Google AI Studio & SFT Tuning (`scripts/export_jsonl.py`)
* **Tujuan**: Mengonversi dataset latih dan validasi masif menjadi format `.jsonl` standar industri untuk fine-tuning Gemini via Google AI Studio atau Llama SFT.
* **Rincian Pekerjaan**:
  1. Buat skrip `scripts/export_jsonl.py`.
  2. Ekspor pasangan `input_text` (teks tersamar) dan `output_text` (JSON analisis 11 kolom triase padat):
     - `data/jsonl/gemini_train.jsonl` (31.185 baris data)
     - `data/jsonl/gemini_val.jsonl` (6.682 baris data)
  3. Validasi sintaksis JSON baris-per-baris (*syntax validation*) untuk menjamin kesesuaian dengan Google AI Studio Tuning API.
* **DoD**: Dua file `.jsonl` terbentuk rapi, parseable 100% tanpa error format.

#### Step 15E: Automated Pytest Suite, Dual-Repo Sync & Git Commit
* **Tujuan**: Verifikasi pengujian otomatis ujung-ke-ujung dan sinkronisasi rilis publik ke dua repositori (ADR-015).
* **Rincian Pekerjaan**:
  1. Buat test suite backend `backend/tests/test_dataset_splits.py` (memvalidasi volume 44.550 data, proporsi kelas, zero duplicate, dan validitas JSONL).
  2. Jalankan seluruh suite tes backend (110+ pytest passing) dan frontend (25 vitest passing).
  3. Jalankan `scripts/sync_dataset_repo.py` untuk menyinkronkan data splits dan JSONL ke Hugging Face Hub (`YogaSWD/indonesian-campus-complaints`) dan GitHub Open Dataset.
  4. Perbarui `docs/PROGRESS.md` dan commit langsung ke branch `main` repositori privat KARMA.
* **DoD**: Seluruh pengujian lulus 100%, dataset tersinkron ke Hugging Face & GitHub, Git clean.

---

### 🤖 FASE 2: Pelatihan & Pematangan Model NLP Lokal (IndoBERT & Baseline TF-IDF)

> ⚡ **Ketetapan Hardware & Lingkungan Eksekusi (ADR-017):**  
> Seluruh pelatihan Machine Learning dan Deep Learning dieksekusi **secara mandiri pada hardware lokal developer (Axioo Pongo) via Antigravity IDE**, memaksimalkan **NVIDIA GeForce RTX 4060 Laptop GPU (8GB VRAM, Tensor Cores Ada Lovelace, CUDA 12.8)** dan prosesor **12th Gen Intel Core i7-12650H (10 Cores, 16 Threads)**. Google Colab dinonaktifkan sebagai ketergantungan utama dan hanya berstatus opsi cadangan darurat (*fallback*).

Tujuan: Melatih model Machine Learning lokal dan Deep Learning IndoBERT pada GPU RTX 4060 lokal untuk membuktikan kemampuan klasifikasi independen tanpa ketergantungan API pihak ketiga.

#### Step 2.1: Baseline Klasik (Metode A - TF-IDF + Linear SVM & Naive Bayes)
* **Tujuan**: Membangun model pembanding standar (*traditional NLP baseline*) menggunakan CPU Intel Core i7-12650H lokal.
* **Rincian Pekerjaan**:
  1. Buat modul di `ml/baseline/train_baseline.py`:
     - Pra-proses teks: Case folding, pembersihan tanda baca (mempertahankan karakter kunci), tokenisasi.
     - Ekstraksi fitur: `TfidfVectorizer` (N-gram 1-2, sublinear TF, max_features=10.000).
     - Model: `LinearSVC` dan `LogisticRegression(class_weight='balanced')`.
  2. Evaluasi pada `data/splits/val.csv`:
     - Hitung Macro-F1, Precision, Recall per biro.
     - Simpan metrik ke `experiments/results/baseline_val.json`.
* **Kriteria Selesai (DoD)**: Baseline selesai dalam < 10 detik di CPU lokal, hasil terekam di JSON.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/baseline/ experiments/results/baseline_val.json && git commit -m "feat(ml): implementasi dan evaluasi baseline TF-IDF Linear SVM (Step 2.1)"`

#### Step 2.2: Modul Arsitektur Training IndoBERT (`ml/indobert/train.py`)
* **Tujuan**: Menulis skrip training PyTorch + Hugging Face Transformers untuk Fine-Tuning model BERT bahasa Indonesia pada GPU RTX 4060 (`cuda:0`).
* **Rincian Pekerjaan**:
  1. Base checkpoint: `indobenchmark/indobert-base-p1` (atau `indolem/indobert-base-uncased`).
  2. Arsitektur: `AutoModelForSequenceClassification` dengan kepala 11 kelas biro UMB.
  3. Konfigurasi Training Lokal:
     - Target Device: `cuda:0` (NVIDIA GeForce RTX 4060 8GB).
     - Mixed Precision: `fp16=True` (memanfaatkan Tensor Cores Ada Lovelace).
     - Learning Rate: `2e-5` (dengan linear warmup & cosine decay).
     - Batch Size: 16 atau 32.
     - Max Token Length: 128 (mencakup 98% panjang keluhan mahasiswa).
     - Optimizer: AdamW (`weight_decay=0.01`).
     - Loss: Cross-Entropy Loss.
     - Epochs: 4–5 epoch dengan `EarlyStopping` (patience=2 berbasis Validation Macro-F1).
  4. Simpan checkpoint terbaik berdasarkan Validation Macro-F1 ke `ml/indobert/weights/`.
* **Kriteria Selesai (DoD)**: Skrip `train.py` modular, mendukung multi-seed (`seed=42, 123, 999`), dan siap dipanggil langsung via CLI Antigravity IDE atau Notebook lokal.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/indobert/train.py ml/indobert/ && git commit -m "feat(ml): modul skrip training fine-tuning IndoBERT UMB (Step 2.2)"`

#### Step 2.3: Notebook Pelatihan GPU Lokal Antigravity IDE (`notebooks/indobert_local_gpu.ipynb`)
* **Tujuan**: Menyediakan notebook interaktif 1-klik yang dijalankan langsung di Antigravity IDE memanfaatkan GPU NVIDIA GeForce RTX 4060 lokal.
* **Rincian Pekerjaan**:
  1. Buat notebook interaktif `notebooks/indobert_local_gpu.ipynb`:
     - Cell 1: Verifikasi GPU RTX 4060 lokal & PyTorch CUDA environment (`torch.cuda.get_device_name(0)`).
     - Cell 2: Muat dataset `train.csv` (31.185 baris) dan `val.csv` (6.682 baris) langsung dari NVMe lokal.
     - Cell 3: Eksekusi training IndoBERT dengan PyTorch Hugging Face Trainer (`fp16=True`).
     - Cell 4: Plot visualisasi kurva Training Loss vs Validation Loss & Macro-F1 per epoch.
     - Cell 5: Ekspor bobot model (`karma_indobert_biro.pt`) dan catat metrik resmi ke `experiments/results/indobert_val.json`.
* **Kriteria Selesai (DoD)**: Notebook selesai dieksekusi di GPU RTX 4060 lokal tanpa timeout, Macro-F1 validasi tercatat resmi.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add notebooks/indobert_local_gpu.ipynb experiments/results/indobert_val.json && git commit -m "feat(ml): notebook training IndoBERT GPU RTX 4060 lokal (Step 2.3)"`

#### Step 2.4: Wrapper Inference Lokal (`ml/indobert/predict.py`)
* **Tujuan**: Menghubungkan model IndoBERT yang sudah dilatih agar bisa memprediksi teks keluhan baru secara lokal di sistem backend.
* **Rincian Pekerjaan**:
  1. Buat fungsi `predict_biro(text: str) -> dict` di `ml/indobert/predict.py`.
  2. Return: `predicted_biro`, `confidence_score` (softmax probability), dan distribusi probabilitas ke 11 biro UMB.
* **Kriteria Selesai (DoD)**: Model lokal dapat memprediksi teks keluhan dalam waktu < 20ms per kalimat di GPU RTX 4060 atau < 50ms di CPU.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/indobert/predict.py tests/ && git commit -m "feat(ml): wrapper inferensi lokal IndoBERT biro UMB (Step 2.4)"`


---

### 📚 FASE 3: Pembangunan Engine RAG (Retrieval-Augmented Generation) & Knowledge Base Biro UMB — [STATUS: SELESAI] ✅

Tujuan: Mengintegrasikan bank regulasi resmi kampus UMB agar sistem dapat menghasilkan draf respons biro yang 100% faktual, menyebutkan nama gedung/loket/SOP, dan bebas halusinasi, serta mewajibkan persetujuan manusia (*human in the loop*) sebelum dikirim.

#### Step 3.1: Bank Pengetahuan Resmi SOP 10 Unit Biro Kampus UMB (`backend/app/knowledge_base/*.md`) — [STATUS: SELESAI] ✅
* **Tujuan**: Menghimpun dokumen regulasi, alur layanan, nomor kontak resmi, dan SOP operasional kampus UMB berdasarkan riset empiris Haikal.
* **Rincian Pelaksanaan Terstruktur**:
  1. Struktur berkas lengkap di `backend/app/knowledge_base/`:
     - `sop_bsp_sarana.md`: Sarana dan Prasarana (AC rusak/bocor, operasional lift Menara Tower & Gedung D, sanitasi toilet, kebersihan, listrik, kursi/meja kelas, SLA penanganan 1x24 jam).
     - `sop_bap_pembelajaran.md`: Administrasi Pembelajaran (KRS online di SIA, jadwal bentrok, kuota kelas habis, nilai KHS, transkrip, yudisium & wisuda, kalender akademik UMB).
     - `sop_ult_layanan.md`: Unit Layanan Terpadu Gedung D Lantai Dasar Meruya (surat aktif kuliah fisik, surat pengantar magang/riset, legalisir ijazah/transkrip cap basah, pendaftaran sidang fisik, loket tatap muka Senin–Sabtu 08.00–16.00 WIB, WA 0857-8522-0184).
     - `sop_bti_teknologi.md`: Biro Teknologi Informasi (reset password SIA/SSO, WiFi @UMB-Hotspot, aktivasi email student, hotline 0851-3337-0871, perbaikan LCD proyektor dan PC thin client kelas).
     - `sop_bak_keuangan.md`: Biro Administrasi Keuangan (tagihan UKT/SPP, verifikasi Virtual Account bank BCA/BNI/Mandiri, permohonan dispensasi cicilan kuliah, tagihan wisuda).
     - `sop_bpm_mutu_dosen.md`: Penjaminan Mutu & Dekanat (kehadiran dosen telat >45 menit/mangkir, silabus RPS, transparansi nilai ujian, investigasi EDOM, koordinasi Kaprodi & Dekanat).
     - `sop_ditmawa_kemahasiswaan.md`: Direktorat Kemahasiswaan (legalitas ormawa BEM/HIMA/UKM, proposal dana & LPJ, verifikasi SKP, beasiswa KIP-K/Prestasi, dispensasi lomba, klinik kampus 0812-9930-0496).
     - `sop_ppks_satgas.md`: Satgas PPKS (kekerasan seksual, pelecehan verbal/fisik, perundungan/bullying, jaminan kerahasiaan pelapor/saksi, Hotline Darurat 24 Jam 0897-6982-663, pendampingan BPKPM).
     - `sop_humas_customer_care.md`: Biro Humas & Customer Care (informasi umum universitas, siaran pers, penanganan tiket osTicket keluhan non-struktural, WA +62-852-1839-3893).
     - `sop_perpustakaan_riset.md`: Perpustakaan Menara Tower Lt. 3-4 (cek Turnitin skripsi/tesis maks 25%, database jurnal internasional ScienceDirect/Scopus/IEEE, surat bebas pustaka wisuda).
* **Kriteria Selesai (DoD)**: 10 dokumen SOP Markdown lengkap dan terstandardisasi tersimpan di `backend/app/knowledge_base/`.

#### Step 3.2: Chunking & Semantic Vector Retriever (`backend/app/services/rag_service.py`) — [STATUS: SELESAI] ✅
* **Tujuan**: Memecah dokumen SOP menjadi segmen semantik dan membangun mesin pencari berbasis kedekatan vektor yang terisolasi per biro.
* **Rincian Pelaksanaan Terstruktur**:
  1. **Semantic Chunking**: Memecah dokumen Markdown menjadi segmen 100–350 kata berbasis hierarki judul `#` dan `##`, mempertahankan konteks unit biro (`biro`), nama SOP (`sop_name`), dan sub-bab (`section_title`).
  2. **Deterministic Fast Vector Retriever**: Menggunakan representasi embedding deterministik L2-normalized 128-dim (`compute_text_embedding`) dan Cosine Similarity:
     - Tidak memerlukan koneksi API eksternal atau dependensi GPU berat.
     - Latensi inferensi ultra-cepat (< 15ms per kueri).
  3. **Multi-Tenant Bureau Filtering**: Pencarian diisolasi ketat hanya pada berkas SOP milik `target_biro` (keluhan fasilitas hanya mengambil SOP BSP, keluhan akademik hanya mengambil SOP BAP).
  4. **Singleton In-Memory Caching**: Seluruh dokumen SOP di-parse dan di-cache dalam memori saat pemanggilan pertama (`_SOP_CACHE`), menghindari pembacaan I/O disk berulang.
  5. **Fungsi Utama**:
     - `load_all_sop_chunks(kb_dir=None) -> list[SOPChunk]`
     - `retrieve_relevant_sop(complaint_text: str, target_biro: str, top_k: int = 2) -> list[SOPChunk]`
     - `format_sop_context_for_prompt(chunks: list[SOPChunk]) -> str`
* **Kriteria Selesai (DoD)**: Retriever mampu mengembalikan pasal SOP yang tepat untuk keluhan mahasiswa dalam latensi < 15ms (SLA: < 50ms).

#### Step 3.3: Injeksi RAG ke Engine Draf Balasan Biro (`backend/app/services/reply.py`) — [STATUS: SELESAI] ✅
* **Tujuan**: Menyisipkan potongan SOP yang ditemukan ke dalam prompt LLM generator balasan biro dengan guardrail anti-halusinasi dan penolakan kasus sensitif.
* **Rincian Pelaksanaan Terstruktur**:
  1. **Fungsi**: `generate_rag_reply_draft(complaint_text, target_biro, summary, issues_detail, is_sensitive, provider, top_k_sop=2)`.
  2. **Injeksi Konteks Regulasi**: Menyelipkan blok `[DOKUMEN REGULASI RESMI UMB (SOP KAMPUS)]` ke prompt draf balasan LLM.
  3. **Guardrail Anti-Halusinasi & Anti Over-Promising**: LLM diinstruksikan eksplisit menyebutkan nama gedung, loket, kontak resmi, dan batas waktu penanganan (SLA) sesuai SOP.
  4. **Proteksi Kasus Sensitif Mutlak (Aturan WAJIB 5 AGENTS.md)**: Kasus dengan flag `is_sensitive=True` atau kategori `KSJ` ditolak secara mutlak (`None, "SENSITIVE_CASE_REQUIRES_HUMAN_HANDLING"`), tanpa generasi otomatis.
  5. **Fallback Graceful**: Jika potongan SOP tidak tersedia, beralih secara aman ke template draf empati standar biro.
* **Kriteria Selesai (DoD)**: Draf balasan biro merujuk SOP resmi tanpa halusinasi, dan kasus sensitif terbukti menolak generasi otomatis.

#### Step 3.4: Endpoint REST API RAG Balasan Biro & Automated Test Suite (`backend/app/api/admin_complaints.py`, `backend/tests/test_rag_service.py`) — [STATUS: SELESAI] ✅
* **Tujuan**: Menyediakan endpoint API admin untuk memicu pembuatan draf balasan berbasis regulasi SOP dan automated test suite komprehensif.
* **Rincian Pelaksanaan Terstruktur**:
  1. **Endpoint REST API**:
     - `POST /api/admin/complaints/{id}/generate-rag-reply`: Menghasilkan draf tanggapan resmi berbasis RAG dan menyimpannya ke tabel `replies` dengan status `draft`.
     - `POST /api/admin/complaints/{id}/reply-draft`: Diperbarui dengan flag `use_rag: bool = True` dan field `retrieved_sop` pada skema respons `ReplyDraftResponse`.
  2. **Skema Kontrak API (`backend/app/schemas/admin.py`)**:
     - `RAGReplyResponse`: `complaint_id`, `draft_reply`, `suggested_action`, `target_biro`, `retrieved_sop`, `is_draft`, `message`.
  3. **Automated Test Suite (`backend/tests/test_rag_service.py`)**:
     - 9 unit test komprehensif menguji parsing 10 SOP, akurasi retrieval semantik untuk 3 biro sampel (BSP, ULT, PERPUS), isolasi multi-tenant, latensi < 50ms, formatting prompt, penolakan kasus sensitif KSJ, dan integrasi Mock LLM.
     - Hasil: 9/9 lulus 100%. Total backend test suite: 71/71 tests passing.
* **Kriteria Selesai (DoD)**: Endpoint terintegrasi, draf berstatus menunggu persetujuan admin manusia, dan 100% tes pytest backend lulus.

---

### 📊 FASE 4: 3-Way Scientific Benchmark & Analisis Ilmiah NLP (Untuk Bab 4 & 5 Laporan)

Tujuan: Menjalankan komparasi eksperimental komprehensif untuk menjawab pertanyaan riset (Research Questions) laporan tugas akhir: *"Apakah LLM benar-benar lebih unggul dari model lokal IndoBERT dan baseline TF-IDF pada teks keluhan kampus Indonesia?"*

#### Step 4.1: Skrip Evaluasi Terpadu (`ml/eval/run_benchmark.py`)
* **Tujuan**: Menjalankan evaluasi serentak pada `data/splits/val.csv` untuk 3 metode:
  1. **Metode A**: Baseline TF-IDF + Linear SVM.
  2. **Metode B**: Fine-Tuned IndoBERT lokal.
  3. **Metode C**: LLM Gemini 1.5/3.1 (Zero-Shot & Few-Shot Prompting).
* **Rincian Pekerjaan**:
  - Ukur metrik untuk setiap metode:
    * **Akurasi Klasifikasi (Accuracy)**
    * **Macro-Averaged Precision, Recall, & F1-Score** (karena mengevaluasi keadilan performa di 7 biro)
    * **Weighted F1-Score**
    * **Rata-rata Latensi Inferensi per Sampel (milidetik)**
    * **Estimasi Biaya per 1.000 Keluhan (Rupiah / Token API)**
  - Ekspor seluruh angka ke `experiments/results/benchmark_summary.json`.
* **Kriteria Selesai (DoD)**: Tabel komparasi 3 metode terbentuk secara otomatis dari data nyata (tanpa angka karangan).
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/eval/run_benchmark.py experiments/results/benchmark_summary.json && git commit -m "feat(eval): skrip benchmark komparatif 3 metode NLP UMB (Step 4.1)"`

#### Step 4.2: Uji Ketahanan Gaya Bahasa & Gangguan (Perturbation & Robustness Test)
* **Tujuan**: Menganalisis ketangguhan model terhadap variasi bahasa Indonesia sehari-hari.
* **Rincian Pekerjaan**:
  - Pecah evaluasi validation set berdasarkan subset kolom `style_tag`:
    1. Subset **Slang Jaksel & Gaul** (contoh: *"jujurly ac di lt 3 kek oven"*).
    2. Subset **Singkatan Ekstrem SMS/WA** (contoh: *"krs d lock gbs bkk siakad"*).
    3. Subset **Typo Parah** (contoh: *"ruamgan kels 402 lmapunya mtai"*).
    4. Subset **Formal & Santun** (contoh: *"Selamat pagi Bapak/Ibu pengelola sarana..."*).
    5. Subset **Sarkasme** (contoh: *"Terima kasih UMB atas fasilitas sauna gratis di ruang 201"*).
  - Bandingkan F1-Score masing-masing metode di tiap kelompok gaya.
* **Kriteria Selesai (DoD)**: Tercipta tabel temuan ilmiah: gaya mana yang paling menjatuhkan akurasi baseline TF-IDF vs IndoBERT vs LLM.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/eval/ experiments/results/robustness_style_evaluation.json && git commit -m "feat(eval): pengujian ketahanan gaya bahasa slang typo dan sarkasme (Step 4.2)"`

#### Step 4.3: Confusion Matrix & Analisis Kesalahan (Error Analysis)
* **Tujuan**: Mengidentifikasi titik lemah model dan pasangan biro yang sering tertukar (*inter-biro confusion*).
* **Rincian Pekerjaan**:
  1. Hasilkan Confusion Matrix 7x7 biro UMB dan ekspor grafik visualnya ke `experiments/results/confusion_matrix.png`.
  2. Dokumentasikan analisis kasus salah klasifikasi (*false positive / false negative*):
     - Mengapa keluhan UKT vs Beasiswa sering tertukar antara **BAK** dan **BIMA**?
     - Mengapa keluhan SIAKAD down vs Nilai belum keluar tertukar antara **BTI** dan **BAP**?
* **Kriteria Selesai (DoD)**: Laporan analisis kesalahan tertulis rapi di `experiments/results/error_analysis.md`.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/eval/ experiments/results/confusion_matrix.png experiments/results/error_analysis.md && git commit -m "feat(eval): visualisasi confusion matrix dan analisis kesalahan model (Step 4.3)"`

---

### 🖥️ FASE 5: Integrasi UI Admin, Halaman Visualisasi Evaluasi, dan Persiapan Sidang/Demo

Tujuan: Menampilkan kecerdasan NLP, RAG, dan hasil riset secara elegan di aplikasi web KARMA agar siap dipresentasikan di hadapan dosen penguji.

#### Step 5.1: Integrasi RAG di Antarmuka Detail Keluhan Admin (`ComplaintDetail.jsx`)
* **Tujuan**: Memfasilitasi petugas biro untuk memanfaatkan RAG dalam menyelesaikan tiket aspirasi mahasiswa.
* **Rincian Pekerjaan**:
  1. Tambahkan kartu **"Rujukan Dokumen Resmi UMB (RAG Knowledge Base)"** di halaman detail keluhan:
     - Menampilkan kutipan pasal SOP yang ditemukan oleh sistem.
     - Badge sumber: *"Buku Pedoman Akademik 2024 / SOP BAP No. 03"*.
  2. Tambahkan tombol interaktif: **"✨ Generate Draf Balasan via RAG"**:
     - Mengisi textarea editor balasan dengan draf resmi yang sudah merujuk pasal SOP.
     - Petugas biro dapat mengedit draf sebelum menekan tombol **"Setujui & Publikasikan"**.
* **Kriteria Selesai (DoD)**: Petugas biro dapat mengklik tombol, draf RAG muncul dalam hitungan detik, dan balasan tersimpan ke database.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add frontend/src/pages/ComplaintDetail.jsx frontend/src/lib/ && git commit -m "feat(ui): integrasi kartu rujukan SOP RAG dan tombol draf balasan di ComplaintDetail (Step 5.1)"`

#### Step 5.2: Halaman Visualisasi Riset NLP di Admin (`ModelEvaluation.jsx` - Rute `/admin/evaluasi`)
* **Tujuan**: Menyediakan dashboard showcase khusus bagi dosen penguji untuk melihat metrik eksperimen NLP secara interaktif.
* **Rincian Pekerjaan**:
  1. Buat halaman `frontend/src/pages/ModelEvaluation.jsx`:
     - **Kartu Ringkasan Benchmark**: Perbandingan Macro-F1 Baseline (TF-IDF), IndoBERT, dan Gemini.
     - **Grafik Batang Performa per Gaya Bahasa**: Menampilkan perbandingan ketahanan slang, typo, formal, sarkasme via Recharts.
     - **Heatmap Interaktif Confusion Matrix 7 Biro**: Menampilkan distribusi prediksi biro.
     - **Sandbox Simulator Slang Mahasiswa (Live Testing Playground)**:
       * Form input teks bebas: Dosen dapat mengetik keluhan bahasa gaul apa saja.
       * Sistem menampilkan komparasi prediksi langsung: Hasil prediksi Baseline vs IndoBERT vs Gemini secara berdampingan (*side-by-side*).
* **Kriteria Selesai (DoD)**: Halaman `/admin/evaluasi` aktif, responsif, dan siap menjadi senjata utama presentasi/demo.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add frontend/src/pages/ModelEvaluation.jsx frontend/src/App.jsx && git commit -m "feat(ui): dashboard visualisasi riset NLP dan live testing playground di /admin/evaluasi (Step 5.2)"`

#### Step 5.3: Halaman Mindmap Klaster Isu Kampus (`Clusters.jsx`)
* **Tujuan**: Memvisualisasikan hasil *Unsupervised Topic Modeling* (LSA/LDA/BERTopic) untuk analisis isu makro civitas kampus.
* **Rincian Pekerjaan**:
  - Menampilkan kartu-kartu klaster keluhan (misal: "Klaster Lift Gedung Tower Rusak", "Klaster Lambat KRS SIA", "Klaster AC Bocor Lt. 4").
  - Menampilkan ringkasan isu, kata kunci dominan (*top keywords*), dan daftar tiket terkait.
* **Kriteria Selesai (DoD)**: Klaster terhubung ke database dan tersaji dalam tata letak visual modern.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add frontend/src/pages/Clusters.jsx frontend/src/components/ && git commit -m "feat(ui): visualisasi mindmap klaster isu civitas kampus di Clusters.jsx (Step 5.3)"`

#### Step 5.4: Penyusunan Berkas Laporan Akhir (Bab 3, 4, 5) & Slide Presentasi
* **Tujuan**: Mengumpulkan seluruh artefak visual, tabel angka, dan arsitektur untuk dimasukkan ke laporan tugas akhir.
* **Rincian Pekerjaan**:
  - Salin tabel hasil dari `experiments/results/benchmark_summary.json` ke Bab 4.
  - Salin diagram alur sistem dan arsitektur RAG ke Bab 3.
  - Dokumentasikan kesimpulan dan saran riset di Bab 5.
* **Kriteria Selesai (DoD)**: Draf laporan tugas akhir lengkap dengan angka hasil uji empiris nyata.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add docs/ reports/ && git commit -m "docs: kompilasi artefak evaluasi riset NLP untuk bab 3-5 laporan tugas akhir (Step 5.4)"`

---

## 📅 Matriks Pembagian Tugas Tim & Alur Git

| Anggota Tim | Peran Utama | Tanggung Jawab Utama dalam Roadmap Ini | Kebijakan Git & Commit |
|---|---|---|---|
| **Yoga** | Fullstack Lead & Repo Owner | • Penggabungan & integrasi endpoint RAG ke antarmuka admin (`ComplaintDetail.jsx`)<br>• Pembangunan halaman showcase riset NLP (`/admin/evaluasi`) & playground interaktif<br>• Manajemen branch `main` & koordinasi pengujian ujung-ke-ujung | **Langsung Commit di Branch `main`:** Setiap step yang selesai dan lolos tes otomatis langsung di-commit ke branch `main` tanpa perlu PR perantara. |
| **Haikal** | Data & ML Engineer | • Finalisasi dataset 11 biro UMB (`data/biro/*.csv`) & stratified split data<br>• Pelatihan Baseline TF-IDF & Fine-Tuning IndoBERT di GPU Laptop Lokal (NVIDIA RTX 4060)<br>• Eksekusi skrip benchmark, uji ketahanan slang/typo, dan pembuatan Confusion Matrix | Bekerja di branch fitur (`feat/T-xx`), commit lokal, buka PR ke `main` untuk direview oleh Yoga. |
| **Lukman** | NLP/LLM & Platform Engineer | • Penyusunan bank SOP 11 biro UMB (`backend/app/knowledge_base/`)<br>• Implementasi Vector Retriever & Engine RAG di `rag_service.py`<br>• Ekspor dataset `.jsonl` untuk opsi Gemini Tuned Model & pengujian prompt balasan resmi | Bekerja di branch fitur (`feat/T-xx`), commit lokal, buka PR ke `main` untuk direview oleh Yoga. |

> **Prinsip Eksekusi Yoga (Repo Owner):** Khusus pekerjaan yang dieksekusi bersama Yoga, setiap step yang telah terverifikasi tuntas dan lulus tes (pytest/vitest) **langsung di-commit langsung di branch `main`**.

---

## 🎯 Definisi Selesai (Definition of Ready for Presentation)

Proyek dinyatakan **100% Siap Ujian/Presentasi Dosen** apabila:
1. [ ] Seluruh dataset 11 biro lengkap 44.550 baris dan ter-split (Train/Val/Test).
2. [ ] IndoBERT selesai di-fine-tune di GPU Lokal Laptop (RTX 4060) dengan bobot model dan log validasi tersimpan.
3. [ ] Engine RAG aktif di backend dan mampu menghasilkan draf balasan biro berbasis SOP UMB nyata.
4. [ ] Angka evaluasi ilmiah 3 metode (TF-IDF vs IndoBERT vs Gemini) tercatat resmi di `experiments/results/`.
5. [ ] Halaman demo `/admin/evaluasi` dan `/admin/keluhan/:id` dapat didemokan secara interaktif dan lancar tanpa crash.
