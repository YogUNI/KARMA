# 23 — Master Plan Eksekusi NLP: Fine-Tuning IndoBERT, Engine RAG & 3-Way Scientific Benchmark

> **Dokumen Panduan Teknis & Riset Akademis KARMA (Mata Kuliah NLP UMB).**  
> Dokumen ini merinci secara menyeluruh dan berurutan langkah demi langkah pematangan model NLP, pelatihan model lokal IndoBERT di Google Colab, perancangan engine RAG (*Retrieval-Augmented Generation*) berbasis SOP 7 Biro UMB, hingga pengujian ilmiah komparatif 3 metode (*Baseline vs IndoBERT vs LLM*).

---

## 🧭 Latar Belakang & Landasan Akademis

Menjawab arahan dosen penguji/pembimbing mata kuliah Natural Language Processing:
1. **Pematangan Model Domain UMB:** Proyek ini membuktikan bahwa sistem tidak sekadar memanggil API pihak ketiga (*wrapper API*), melainkan melakukan pematangan domain kampus melalui:
   - **Supervised Fine-Tuning (SFT) Model Lokal:** Melatih *weights* IndoBERT (`indobert-base-p1`) menggunakan 7.350 data keluhan civitas UMB di GPU.
   - **Domain Knowledge Injection & Few-Shot Learning:** Injeksi wewenang 7 biro kampus ke LLM Gemini.
   - **Tuned Model Export:** Menyiapkan format `.jsonl` untuk Google AI Studio Tuned Model.
2. **Penerapan RAG (Retrieval-Augmented Generation):** Mengatasi halusinasi AI pada balasan resmi biro dengan mencocokkan keluhan mahasiswa secara semantik terhadap Buku Pedoman Akademik & SOP Resmi 7 Biro UMB sebelum draf balasan digenerasi.
3. **Komparasi Ilmiah 3 Arah (3-Way Benchmark):** Mengukur secara objektif performa Baseline (TF-IDF), Model Lokal (IndoBERT), dan LLM (Gemini) dari segi akurasi, Macro-F1, ketahanan terhadap slang/typo, latensi, dan efisiensi biaya.

---

## 🏛️ Peta Empiris Biro & Kanal Aspirasi UMB (Hasil Riset Haikal per 15 Oktober 2026)

Berdasarkan riset mendalam pada berkas pendukung resmi [docs/references/Biro_Kemahasiswaan_dan_Peta_Kanal_Aspirasi_Biro_UMB.pdf](file:///c:/Users/Axioo%20Pongo/KARMA/docs/references/Biro_Kemahasiswaan_dan_Peta_Kanal_Aspirasi_Biro_UMB.pdf), sistem KARMA mengadopsi struktur operasional kampus UMB Jakarta yang telah diverifikasi secara empiris:

### 1. Peta 10 Unit Resmi Kampus UMB (Poin 2 & Poin 4 Dokumen Riset)

| No | Unit Resmi UMB | Kode KARMA | Cakupan Wewenang Terverifikasi | Kanal Resmi & Lokasi Fisik |
|:---:|---|:---:|---|---|
| 1 | **BAP** (Biro Administrasi Pembelajaran) | `AKD` | KRS online, wisuda, surat aktif/lulus, ijazah, transkrip, status mahasiswa, verifikasi SIA | `baa.mercubuana.ac.id`, email `pelayanan.bap@mercubuana.ac.id`, WA BAP: `0851-8315-3369` |
| 2 | **BOP & ULT** (Unit Layanan Terpadu) | `AKD` / `ADM` | Info & pinjam ruang kelas, jadwal kuliah & dosen, ujian ulang; ULT urus surat pengantar, surat aktif, bimbingan, sidang | Loket Fisik **Gedung D Lt. Dasar Meruya** (Senin-Sabtu 08.00-16.00), `ult.mercubuana.ac.id`, WA: `0857-8522-0184`, Telp: `+62 21 5840812` |
| 3 | **BAK** (Biro Administrasi Keuangan) | `KEU` | Tagihan kuliah, biaya semester, UKT/SPP, Virtual Account (BCA/BNI/Mandiri), cicilan, tagihan sidang & buku | `bak.mercubuana.ac.id`, info melalui Support Center |
| 4 | **BTI** (Biro Teknologi Informasi) | `ADM` | Akun email student, SIA, SSO, FastLearning, jaringan WiFi, **LCD proyektor dan PC thin client kelas** | `support.mercubuana.ac.id`, Hotline: `0851-3337-0871` *(Catatan: Proyektor & PC thin client kelas ditangani BTI, bukan BSP)* |
| 5 | **BSP** (Biro Sarana dan Prasarana) | `FAS` | Pengelolaan fisik kampus: AC ruang kelas/aula, operasional lift (Gd. D & Menara), kebersihan toilet, lampu, kursi/meja, sound system kelas | *Kanal publik mandiri tidak terdokumentasi di web resmi UMB* (Menjadi justifikasi ilmiah utama urgensi KARMA) |
| 6 | **BPM & Fakultas** (Penjaminan Mutu) | `DSN` | Kinerja & kehadiran dosen, materi ajar RPS, rubrik nilai tidak adil, evaluasi EDOM, koordinasi Kaprodi & Wakil Dekan | `lpm.mercubuana.ac.id`, jalur struktural fakultas |
| 7 | **DITMAWA** (Direktorat Kemahasiswaan / Birmawa) | `KMH` | Izin ormawa (BEM/HIMA/UKM), LPJ, proposal dana, SKP, dispensasi lomba, beasiswa (KIP/Prestasi), jas almamater, klinik kampus | `ditmawa.mercubuana.ac.id`, WA Meruya: `0853-9667-0345`, WA Cabang: `0821-1219-2279`, Klinik: `0812-9930-0496` |
| 8 | **Satgas PPKS UMB** | `KSJ` | Penanganan kekerasan fisik, pelecehan seksual, perundungan (*bullying*), diskriminasi, perlindungan identitas saksi | `mercubuana.ac.id/satgasppk`, Hotline Darurat 24 Jam: `0897-6982-663` *(Pencegahan & konseling bersama BPKPM)* |
| 9 | **Biro Humas & Customer Care** | `LNN` | Informasi publik, siaran pers, media sosial, saran/masukan umum, penanganan topik *Customer Care Lain-lain* di osTicket | `support.mercubuana.ac.id`, email `humas@mercubuana.ac.id`, WA: `+62-852-1839-3893` |
| 10 | **Biro Kepuasan Pengguna / Rektorat** | `ALL` | Pengawasan lintas biro, survei kepuasan mahasiswa berkala, pelaporan kepuasan pemangku kepentingan ke Rektorat | `mercubuana.ac.id/biro-kepuasan-pengguna` (Dashboard Super Admin KARMA) |

### 2. Batasan Wewenang Kritis (*Disambiguation Boundaries*) untuk NLP & RAG
Berdasarkan dokumen Haikal, terdapat aturan pemisahan tegas antar-biro yang wajib diterapkan pada prompt LLM, generator dataset, dan pengujian model:
1. **Fasilitas Ruang Kelas (BSP vs BTI):**
   - Masalah AC mati/bocor, lampu redup, kursi/meja rusak, toilet bau, lift macet, atau sound system berdengung ➡️ **BSP (`FAS`)**.
   - Masalah LCD proyektor tidak nyala/layar biru dan PC thin client kelas tidak bisa login ➡️ **BTI (`ADM`)** (karena tim teknisi BTI yang mengelola perangkat komputasi kelas).
2. **Administrasi vs Akademik (BAP vs ULT):**
   - Layanan pengurusan KRS, perubahan nilai KHS, wisuda, transkrip, status cuti/aktif ➡️ **BAP (`AKD`)**.
   - Permohonan fisik surat pengantar, legalisir cap basah, dan surat keterangan aktif tatap muka ➡️ **Loket ULT Gedung D Lantai Dasar Meruya (`ADM`)**.
3. **Keuangan vs Kemahasiswaan (BAK vs BIMA):**
   - Tagihan SPP, kendala nomor Virtual Account, denda keterlambatan, penangguhan cicilan ➡️ **BAK (`KEU`)**.
   - Informasi beasiswa baru, verifikasi berkas KIP-K, dan pencairan bantuan beasiswa ➡️ **BIMA (`KMH`)**.
4. **Kasus Sensitif vs Konseling Biasa (PPKS vs BIMA):**
   - Kasus kekerasan seksual, pelecehan verbal/fisik, catcalling, pemerasan seksual, perundungan fisik ➡️ **Satgas PPKS (`KSJ`)** *(Otomatis memicu `needs_human_review=true` dan tidak pernah dibalas otomatis)*.
   - Bimbingan konseling akademik ringan, stres tugas akhir, pengembangan minat/bakat ➡️ **Biro Kemahasiswaan Bagian Pengembangan Karakter (BPKPM)**.
5. **Wewenang Terlarang Biro Kemahasiswaan:**
   - Statuta UMB 2018 secara eksplisit menyatakan bahwa **Biro Kemahasiswaan TIDAK BERWENANG memutus masalah nilai akademik (ke BAP/Fakultas) atau tagihan biaya kuliah (ke BAK)**.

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
│  (Klasifikasi 7 Biro & Core Subject)│     │  (Pencarian SOP & Draf Balasan)     │
├─────────────────────────────────────┤     ├─────────────────────────────────────┤
│ 1. Baseline: TF-IDF + Linear SVM    │     │ 1. Bank Dokumen: SOP 7 Biro UMB     │
│ 2. SFT: IndoBERT (Colab GPU)        │     │ 2. Semantic Vector Retriever        │
│ 3. LLM: Gemini In-Context Learning  │     │ 3. Generator Balasan Berbasis Regulasi│
└──────────────────┬──────────────────┘     └──────────────────┬──────────────────┘
                   │                                           │
                   └─────────────────────┬─────────────────────┘
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                         OUTPUT & AKSI BIRO DI ADMIN                              │
│  • Disposisi Otomatis ke Biro Tepat (BAP, BSP, BTI, BAK, BPM, BIMA, PPKS)        │
│  • Ringkasan Inti Masalah (Core Subject 1 Kalimat Padat)                         │
│  • Draf Balasan Resmi Mengutip Pasal SOP UMB (Siap Di-review Petugas Biro)       │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📋 Roadmap Master: 5 Fase Eksekusi Menyeluruh

> ⚡ **Protokol Git Khusus Yoga (Lead & Repo Owner):**  
> Sesuai wewenang kepemilikan repositori di `AGENTS.md` dan `docs/19`, khusus pada setiap sesi pengerjaan bersama Yoga, **setiap step yang selesai dikerjakan dan terverifikasi lolos pengujian (pytest / vitest / linter) WAJIB LANGSUNG DI-COMMIT DI BRANCH `main`** (`git add . && git commit -m "..."`). Tidak perlu membuat branch perantara ataupun Pull Request untuk tugas Yoga.

---

### 📦 FASE 1: Dataset Engineering, Stratified Split & Standardisasi Format (CSV & JSONL)

Tujuan: Memastikan fondasi data bersih, bebas data leakage, seimbang antar biro, dan siap dikonsumsi oleh algoritma ML tradisional, PyTorch, maupun fine-tuning LLM.

#### Step 1.1: Finalisasi & Audit Kuantitas Dataset 7 Biro (`data/biro/*.csv`)
* **Tujuan**: Menuntaskan seluruh generator dataset agar tiap biro memiliki tepat 1.050 baris data realistis (Total: 7.350 data).
* **Rincian Pekerjaan**:
  1. Periksa kelengkapan file dataset:
     - `data/biro/bsp_sarana_prasarana.csv` (1.050 baris)
     - `data/biro/bap_pembelajaran.csv` (1.050 baris)
     - `data/biro/bpm_penjaminan_mutu.csv` (1.050 baris)
     - `data/biro/bti_teknologi_informasi.csv` (1.050 baris)
     - `data/biro/bak_administrasi_keuangan.csv` (1.050 baris) — *finalisasi generator `scripts/generate_bak_dataset.py`*
     - `data/biro/bima_kemahasiswaan.csv` (1.050 baris)
     - `data/biro/ppks_satgas.csv` (1.050 baris) — *finalisasi generator `scripts/generate_ppks_dataset.py`*
  2. Audit skema kolom CSV: `text`, `biro`, `category_code`, `urgency`, `sentiment`, `style_tag` (slang, typo, formal, polite, sarcasm).
* **Kriteria Selesai (DoD)**: 7 file CSV lengkap di `data/biro/`, total 7.350 baris, zero missing values.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add data/biro/ scripts/ && git commit -m "data: audit dan finalisasi 7.350 dataset 7 biro UMB (Step 1.1)"`

#### Step 1.2: Stratified Data Splitting Ilmiah (`scripts/split_dataset.py`)
* **Tujuan**: Membagi data secara adil (*stratified*) berdasarkan target biro dan gaya bahasa tanpa kebocoran data.
* **Rincian Pekerjaan**:
  1. Buat skrip `scripts/split_dataset.py` menggunakan `scikit-learn` (`train_test_split` stratified on `biro`):
     - **Train Set (70% - ~5.145 data)**: Disimpan di `data/splits/train.csv` (untuk pelatihan TF-IDF dan IndoBERT).
     - **Validation Set (15% - ~1.102 data)**: Disimpan di `data/splits/val.csv` (untuk tuning hyperparameter, pemilihan threshold, evaluasi prompt).
     - **Test Set Locked (15% - ~1.103 data)**: Disimpan di `data/splits/test_locked/test.csv` (DIKUNCI, hanya dievaluasi sekali di akhir dengan flag `--final`).
  2. Verifikasi proporsi per biro di tiap split tetap seimbang 1:1:1:1:1:1:1 (~150 data per biro di validation set).
* **Kriteria Selesai (DoD)**: File `train.csv`, `val.csv`, dan `test.csv` terbentuk, distribusi kelas terverifikasi lewat unit test.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add scripts/split_dataset.py data/splits/ && git commit -m "feat(data): implementasi stratified split 70-15-15 7 biro UMB (Step 1.2)"`

#### Step 1.3: Generator Dataset Fine-Tuning LLM (`scripts/export_jsonl.py`)
* **Tujuan**: Menghasilkan file `.jsonl` standar industri untuk fine-tuning Gemini via Google AI Studio atau Llama SFT.
* **Rincian Pekerjaan**:
  1. Buat skrip `scripts/export_jsonl.py`:
     - Konversi pasangan `text` -> JSON target triase (`{"target_biro": "...", "urgency": "...", "core_subject": "..."}`).
     - Hasilkan `data/jsonl/gemini_train.jsonl` dan `data/jsonl/gemini_val.jsonl`.
  2. Validasi format JSONL agar sesuai dengan spesifikasi Google AI Studio Tuning.
* **Kriteria Selesai (DoD)**: File `.jsonl` tervalidasi tanpa syntax error JSON.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add scripts/export_jsonl.py data/jsonl/ && git commit -m "feat(data): ekspor dataset JSONL untuk Gemini tuning (Step 1.3)"`

---

### 🤖 FASE 2: Pelatihan & Pematangan Model NLP Lokal (IndoBERT & Baseline TF-IDF)

Tujuan: Melatih model Machine Learning lokal dan Deep Learning IndoBERT di GPU Google Colab untuk membuktikan kemampuan klasifikasi independen tanpa ketergantungan API pihak ketiga.

#### Step 2.1: Baseline Klasik (Metode A - TF-IDF + Linear SVM & Naive Bayes)
* **Tujuan**: Membangun model pembanding standar (*traditional NLP baseline*).
* **Rincian Pekerjaan**:
  1. Buat modul di `ml/baseline/train_baseline.py`:
     - Pra-proses teks: Case folding, pembersihan tanda baca (mempertahankan karakter kunci), tokenisasi.
     - Ekstraksi fitur: `TfidfVectorizer` (N-gram 1-2, sublinear TF, max_features=10.000).
     - Model: `LinearSVC` dan `LogisticRegression(class_weight='balanced')`.
  2. Evaluasi pada `data/splits/val.csv`:
     - Hitung Macro-F1, Precision, Recall per biro.
     - Simpan metrik ke `experiments/results/baseline_val.json`.
* **Kriteria Selesai (DoD)**: Baseline selesai dalam < 10 detik di CPU, hasil terekam di JSON.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/baseline/ experiments/results/baseline_val.json && git commit -m "feat(ml): implementasi dan evaluasi baseline TF-IDF Linear SVM (Step 2.1)"`

#### Step 2.2: Modul Arsitektur Training IndoBERT (`ml/indobert/train.py`)
* **Tujuan**: Menulis skrip training PyTorch + Hugging Face Transformers untuk Fine-Tuning model BERT bahasa Indonesia.
* **Rincian Pekerjaan**:
  1. Base checkpoint: `indobenchmark/indobert-base-p1` (atau `indolem/indobert-base-uncased`).
  2. Arsitektur: `AutoModelForSequenceClassification` dengan kepala 7 kelas biro UMB.
  3. Konfigurasi Training:
     - Learning Rate: `2e-5` (dengan linear warmup & cosine decay).
     - Batch Size: 16 atau 32.
     - Max Token Length: 128 (mencakup 98% panjang keluhan mahasiswa).
     - Optimizer: AdamW (`weight_decay=0.01`).
     - Loss: Cross-Entropy Loss (atau BCE with logits).
     - Epochs: 4–5 epoch dengan `EarlyStopping` (patience=2 berbasis Validation Macro-F1).
  4. Simpan checkpoint terbaik berdasarkan Validation Macro-F1.
* **Kriteria Selesai (DoD)**: Skrip `train.py` modular, mendukung multi-seed (`seed=42, 123, 999`), dan siap dipanggil via CLI/Notebook.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/indobert/train.py ml/indobert/ && git commit -m "feat(ml): modul skrip training fine-tuning IndoBERT UMB (Step 2.2)"`

#### Step 2.3: Google Colab GPU Notebook (`notebooks/indobert_colab.ipynb`)
* **Tujuan**: Menyediakan notebook 1-klik yang mudah dijalankan di Google Colab (GPU T4 gratis) oleh tim (Yoga / Haikal).
* **Rincian Pekerjaan**:
  1. Buat notebook interaktif `notebooks/indobert_colab.ipynb`:
     - Cell 1: Cek ketersediaan GPU (`nvidia-smi`).
     - Cell 2: Install dependencies (`transformers`, `torch`, `accelerate`, `evaluate`).
     - Cell 3: Mount Google Drive & clone / copy dataset KARMA.
     - Cell 4: Eksekusi training `ml/indobert/train.py`.
     - Cell 5: Plot kurva Training Loss vs Validation Loss & Macro-F1 per epoch.
     - Cell 6: Ekspor bobot model (`karma_indobert_biro.pt`) ke Google Drive dan simpan metrik ke `experiments/results/indobert_val.json`.
* **Kriteria Selesai (DoD)**: Notebook selesai dieksekusi di Colab T4 dalam waktu 15–20 menit, Macro-F1 validasi tercatat resmi.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add notebooks/indobert_colab.ipynb experiments/results/indobert_val.json && git commit -m "feat(ml): notebook Colab GPU T4 training IndoBERT UMB (Step 2.3)"`

#### Step 2.4: Wrapper Inference Lokal (`ml/indobert/predict.py`)
* **Tujuan**: Menghubungkan model IndoBERT yang sudah dilatih agar bisa memprediksi teks keluhan baru secara lokal.
* **Rincian Pekerjaan**:
  1. Buat fungsi `predict_biro(text: str) -> dict` di `ml/indobert/predict.py`.
  2. Return: `predicted_biro`, `confidence_score` (softmax probability), dan `distribution` probabilitas ke 7 biro.
* **Kriteria Selesai (DoD)**: Model lokal dapat memprediksi teks keluhan dalam waktu < 40ms per kalimat di CPU.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add ml/indobert/predict.py tests/ && git commit -m "feat(ml): wrapper inferensi lokal IndoBERT biro UMB (Step 2.4)"`

---

### 📚 FASE 3: Pembangunan Engine RAG (Retrieval-Augmented Generation) & Knowledge Base Biro UMB

Tujuan: Mengintegrasikan bank regulasi resmi kampus UMB agar sistem dapat menghasilkan draf respons biro yang 100% faktual, menyebutkan nama gedung/loket/SOP, dan bebas halusinasi.

#### Step 3.1: Bank Pengetahuan Resmi SOP Biro UMB (`backend/app/knowledge_base/`)
* **Tujuan**: Menghimpun dokumen regulasi, alur layanan, nomor kontak resmi, dan SOP operasional kampus UMB berdasarkan riset empiris Haikal.
* **Rincian Pekerjaan**:
  1. Buat struktur berkas di `backend/app/knowledge_base/`:
     - `sop_bap_pembelajaran.md`: Alur permohonan buka lock KRS, dispensasi kehadiran ujian, alur yudisium, koreksi nilai KHS; didukung loket fisik Unit Layanan Terpadu (ULT) Gedung D Lantai Dasar Meruya (Senin–Sabtu 08.00–16.00, WA 0857-8522-0184, 0896-3615-1271, Telp 021-5840812).
     - `sop_bsp_sarana.md`: Alur penanganan kerusakan AC kelas/aula, perbaikan lift Gedung D & Menara Tower, sanitasi toilet kampus, lampu koridor, kursi/meja rusak, dan sound system ruang kuliah.
     - `sop_bti_teknologi.md`: Alur reset password akun SIAKAD, panduan login WiFi kampus (@UMB-Hotspot), aktivasi email `@student.mercubuana.ac.id`, hotline 0851-3337-0871, perbaikan teknis LCD proyektor dan PC thin client ruang kelas.
     - `sop_bak_keuangan.md`: Alur pengajuan dispensasi cicilan SPP/UKT, kendala nomor Virtual Account (BCA/BNI/Mandiri), batas penagihan per semester, pembukaan tagihan sidang, wisuda, dan buku akademik.
     - `sop_bpm_mutu_dosen.md`: Prosedur tindak lanjut Evaluasi Dosen oleh Mahasiswa (EDOM), pelaporan dosen mangkir/tidak sesuai RPS, koordinasi mutu bersama Kaprodi dan Wakil Dekan Fakultas.
     - `sop_bima_kemahasiswaan.md`: Prosedur izin kegiatan ormawa (BEM/HIMA/UKM), pengajuan proposal dana & LPJ, verifikasi Satuan Kredit Prestasi (SKP), dispensasi lomba, seleksi beasiswa KIP/Prestasi, pembagian jas almamater, layanan klinik kampus (0812-9930-0496), WA Meruya 0853-9667-0345.
     - `sop_ppks_satgas.md`: Alur pelaporan kekerasan seksual, pelecehan verbal/fisik, perundungan (*bullying*), jaminan kerahasiaan identitas saksi/pelapor, hotline darurat 24 jam (0897-6982-663), pendampingan psikologis bersama BPKPM.
     - `sop_humas_customer_care.md`: Penanganan aspirasi umum civitas (kategori `LNN`), osTicket Feedback & Keluhan Non-Etik (`support.mercubuana.ac.id`, WA +62-852-1839-3893).
* **Kriteria Selesai (DoD)**: 8 dokumen SOP Markdown lengkap di `backend/app/knowledge_base/`, mencantumkan nama gedung, jam loket layanan, nomor kontak resmi, dan dasar aturan kampus.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add backend/app/knowledge_base/ && git commit -m "docs(rag): bank SOP resmi 8 unit UMB dan regulasi kampus (Step 3.1)"`

#### Step 3.2: Chunking & Semantic Vector Retriever (`backend/app/services/rag_service.py`)
* **Tujuan**: Memecah dokumen SOP menjadi potongan semantik dan membangun mesin pencari berbasis kedekatan vektor.
* **Rincian Pekerjaan**:
  1. Implementasi Chunking: Memecah dokumen Markdown menjadi bagian 150–250 kata dengan overlap 30 kata (mempertahankan judul bab & pasal).
  2. Vector Retriever:
     - Gunakan representasi vektor (bisa via `sentence-transformers` lokal / model embedding cepat).
     - Fungsi `retrieve_relevant_sop(complaint_text: str, target_biro: str, top_k: int = 2) -> list[str]`:
       * Memfilter pencarian hanya pada SOP biro yang bersangkutan (agar tidak tertukar).
       * Menghitung kemiripan Cosine Similarity.
       * Mengembalikan 2 potongan pasal/alur SOP yang paling relevan.
* **Kriteria Selesai (DoD)**: Retriever mampu mengembalikan pasal SOP yang tepat untuk keluhan mahasiswa dalam < 50ms.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add backend/app/services/rag_service.py tests/ && git commit -m "feat(rag): chunking dan semantic vector retriever SOP biro UMB (Step 3.2)"`

#### Step 3.3: Injeksi RAG ke Engine Draf Balasan Biro (`backend/app/services/reply.py`)
* **Tujuan**: Menyisipkan potongan SOP yang ditemukan ke dalam prompt LLM generator balasan biro.
* **Rincian Pekerjaan**:
  1. Modifikasi prompt `reply.py` dengan konteks tambahan:
     ```
     [DOKUMEN RUJUKAN RESMI UMB]
     {retrieved_sop_context}
     
     TUGAS: Buat draft balasan resmi petugas biro {target_biro} yang santun, solutif, 
     dan secara eksplisit merujuk alur atau pasal di atas. 
     Jangan menjanjikan hal di luar SOP!
     ```
  2. Validasi keluaran: Pastikan draf balasan memuat:
     - Salam resmi & ucapan terima kasih atas laporan.
     - Alur solusi konkret (misal: "Silakan mengisi formulir F-03 di Loket BAK Gd. Rektorat Lt. 1").
     - Estimasi waktu tindak lanjut (SLA biro).
* **Kriteria Selesai (DoD)**: Draf balasan biro yang dihasilkan terbukti merujuk dokumen SOP resmi dan tidak mengandung halusinasi nomor ruang/gedung.
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add backend/app/services/reply.py prompts/ && git commit -m "feat(rag): integrasi SOP rujukan ke engine draf balasan resmi biro (Step 3.3)"`

#### Step 3.4: Endpoint REST API RAG Balasan Biro (`POST /api/admin/complaints/{id}/generate-rag-reply`)
* **Tujuan**: Menyediakan endpoint bagi antarmuka admin untuk memicu generasi balasan berbasis RAG.
* **Rincian Pekerjaan**:
  - Ambil teks keluhan tersamar dari database -> jalankan RAG Service -> panggil LLM -> simpan draft ke tabel `replies` (status: `draft`, butuh persetujuan admin).
* **Kriteria Selesai (DoD)**: Endpoint terdaftar di FastAPI, teruji via unit test pytest (mock LLM).
* **Alur Git & Commit (Khusus Yoga)**: Selesai & lolos verifikasi -> langsung commit di branch `main`:  
  `git add backend/app/api/admin_complaints.py tests/ && git commit -m "feat(api): endpoint REST RAG generator draf balasan biro (Step 3.4)"`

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
| **Haikal** | Data & ML Engineer | • Finalisasi dataset 7 biro UMB (`data/biro/*.csv`) & stratified split data<br>• Pelatihan Baseline TF-IDF & Fine-Tuning IndoBERT di Google Colab GPU<br>• Eksekusi skrip benchmark, uji ketahanan slang/typo, dan pembuatan Confusion Matrix | Bekerja di branch fitur (`feat/T-xx`), commit lokal, buka PR ke `main` untuk direview oleh Yoga. |
| **Lukman** | NLP/LLM & Platform Engineer | • Penyusunan bank SOP 7 biro UMB (`backend/app/knowledge_base/`)<br>• Implementasi Vector Retriever & Engine RAG di `rag_service.py`<br>• Ekspor dataset `.jsonl` untuk opsi Gemini Tuned Model & pengujian prompt balasan resmi | Bekerja di branch fitur (`feat/T-xx`), commit lokal, buka PR ke `main` untuk direview oleh Yoga. |

> **Prinsip Eksekusi Yoga (Repo Owner):** Khusus pekerjaan yang dieksekusi bersama Yoga, setiap step yang telah terverifikasi tuntas dan lulus tes (pytest/vitest) **langsung di-commit langsung di branch `main`**.

---

## 🎯 Definisi Selesai (Definition of Ready for Presentation)

Proyek dinyatakan **100% Siap Ujian/Presentasi Dosen** apabila:
1. [ ] Seluruh dataset 7 biro lengkap 7.350 baris dan ter-split (Train/Val/Test).
2. [ ] IndoBERT selesai di-fine-tune di Google Colab dengan bobot model dan log validasi tersimpan.
3. [ ] Engine RAG aktif di backend dan mampu menghasilkan draf balasan biro berbasis SOP UMB nyata.
4. [ ] Angka evaluasi ilmiah 3 metode (TF-IDF vs IndoBERT vs Gemini) tercatat resmi di `experiments/results/`.
5. [ ] Halaman demo `/admin/evaluasi` dan `/admin/keluhan/:id` dapat didemokan secara interaktif dan lancar tanpa crash.
