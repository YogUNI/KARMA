# 15 — Catatan Keputusan (ADR) dan Glosarium

## Bagian A — Catatan keputusan (ADR)

Format: `ADR-nnn · tanggal · status (diusulkan/diterima/diganti) · keputusan · alasan · konsekuensi`. Tambahkan di bawah, jangan menghapus yang lama (jika diganti, tandai "diganti oleh ADR-xxx").

### ADR-001 · 2026-10 · diterima · Pakai LLM via API, tidak melatih dari nol
- Alasan: arahan dosen membebaskan metode; waktu dan sumber daya terbatas.
- Konsekuensi: nilai NLP ada di pipeline, evaluasi, dan analisis, bukan di pelatihan LLM. IndoBERT di-fine-tune sebagai pembanding.

### ADR-002 · 2026-10 · diterima · Taksonomi 8 kategori + multi-label
- Kategori: AKD, DSN, FAS, KEU, ADM, KMH, KSJ, LNN. KSJ sensitif.
- Konsekuensi: perubahan taksonomi = pelabelan ulang; jangan ubah setelah T-11 dimulai.

### ADR-003 · 2026-10 · diterima · Data uji hanya real, dikunci, dipakai sekali
- Alasan: mencegah kebocoran dan skor palsu.

### ADR-004 · 2026-10 · diterima · Web saja, tanpa aplikasi mobile
- Alasan: 3 orang, ±10 minggu.

### ADR-005 · 2026-10 · diterima · Teks tersamar saja yang disimpan dan dikirim ke LLM
- Alasan: privasi.

### ADR-006 · 2026-10 · diterima · Manusia menyetujui semua balasan; kasus sensitif tanpa draf otomatis

### ADR-009 · 2026-10 · diterima · Basis data: PostgreSQL (bukan SQLite)
- Konteks: awalnya SQLite untuk dev dan PostgreSQL opsional.
- Keputusan: PostgreSQL 16+ di semua lingkungan (dev, tes, demo/deploy). Lokal lewat `docker-compose.yml` (hanya DB) atau instalasi native. Database `karma` dan `karma_test`. SQLAlchemy 2.x + `psycopg` v3, Alembic. Embedding disimpan `real[]`, kemiripan dihitung di Python; pgvector di luar cakupan.
- Alasan: keputusan tim; lebih dekat ke lingkungan nyata; `jsonb`, constraint, dan transaksi; satu jenis database di semua tahap.
- Konsekuensi: tes butuh PostgreSQL menyala; tugas baru T-57; pengaman `_test` pada tes; operasi destruktif pada `karma` hanya oleh manusia.
- Dokumen terdampak: `03`, `04`, `10`, `11`, `12`, `13`, `14`, `AGENTS.md`, rules, `docker-compose.yml`, `.env.example`.

### ADR-010 · 2026-10 · diterima · Roadmap v2: milestone, kapasitas, dan pemecahan tugas
- Konteks: roadmap awal belum menguji kapasitas, bebannya timpang, frontend baru di minggu 8, dan tugas besar belum dipecah.
- Keputusan: roadmap v2 (`docs/14`) dengan 9 epik, 114 tugas (20 paket dipecah jadi sub-tugas), estimasi jam manusia, kapasitas asumsi 10 jam/orang/minggu, milestone M0-M7 dengan gerbang kualitas (`docs/18`), vertical slice lebih awal (M2, minggu 6), frontend memakai mock API sejak minggu 3, dan rencana cadangan beserta urutan pemotongan lingkup.
- Alasan: menghindari integrasi di akhir, menyeimbangkan beban, dan membuat kemajuan terukur.
- Konsekuensi: kapasitas dan tanggal masih asumsi; perbarui setelah T-04 dan setelah minggu 1 (ukur jam sungguhan).
- Dokumen terdampak: `14`, `18`, `PROGRESS.md`, `16`.

### ADR-011 · 2026-10 · diterima · Peran tim dan alur Git
- Keputusan: Yoga = Fullstack Lead (aplikasi); Haikal = Data dan ML Engineer; Lukman = NLP/LLM Engineer + Platform/QA. Folder punya pemilik (`.github/CODEOWNERS`). Kontrak berubah hanya lewat PR berlabel `kontrak` yang disetujui bertiga.
- Git: tidak ada push langsung ke `main`. Cabang pendek `feat/T-xx-nama` → PR → CI hijau → Squash merge (merge sendiri boleh untuk area sendiri). Hanya Lukman membuat revisi migrasi Alembic. Agen hanya commit lokal; manusia yang push.
- Alasan: tiga orang dan tiga agen menulis ke satu repo; `main` yang rusak menghentikan semua; data/rahasia yang masuk Git sulit ditarik.
- Dokumen terdampak: `19`, `12`, `AGENTS.md`, `16`, `14`, `18`, `.github/`.

### ADR-007 · 2026-10-23 · diterima · Penyegelan Kriptografis Data Uji & Nilai Ambang Evaluasi
- Hash SHA-256 `test.csv` (6.683 baris teranotasi 11 kolom): `2febf653aa1b87c24d6dc6262f897630c69cc4f7d4587f87e8c76c8ce7aa01c9` (disegel resmi pada Step 15C melalui `scripts/lock_test_set.py` dengan atribut OS *Read-Only* dan verifikasi `scripts/verify_test_lock.py` sesuai Aturan Wajib #1 `AGENTS.md`).
- `CONFIDENCE_THRESHOLD`: TBD (dari tuning val)
- `DUP_THRESHOLD_HIGH/LOW`: TBD (dari tuning val)
- Konfigurasi beku untuk evaluasi akhir (prompt, k, penyedia, model, tanggal): TBD (T-32)


### ADR-008 · TBD · diusulkan · Penyedia LLM utama dan cadangan
- Isi setelah T-03 dan T-31 (nama model dan tanggal tercatat).

### ADR-012 · 2026-10-16 · diterima · Standardisasi Peta Biro, Batas Wewenang, dan Kanal Resmi UMB Berdasarkan Riset Empiris Haikal
- Konteks: Riset dokumen resmi UMB per 15 Oktober 2026 (`docs/references/Biro_Kemahasiswaan_dan_Peta_Kanal_Aspirasi_Biro_UMB.pdf`) memetakan 10 unit resmi UMB dengan kanal terverifikasi, wewenang formal Ditmawa, dan loket fisik operasional kampus Meruya.
- Keputusan:
  1. Menyelaraskan taksonomi 8 kategori KARMA ke unit operasional resmi UMB: `AKD` (BAP & BOP/ULT), `DSN` (BPM & Dekanat Fakultas), `FAS` (BSP & BTI untuk proyektor kelas), `KEU` (BAK), `ADM` (BTI & Loket ULT Gedung D), `KMH` (Biro Kemahasiswaan), `KSJ` (Satgas PPKS & BPKPM), `LNN` (Biro Humas/osTicket).
  2. Menerapkan *disambiguation boundary*: LCD proyektor dan PC thin client kelas ditangani BTI (bukan BSP); permohonan surat fisik dilayani loket ULT Gedung D Lt. Dasar Meruya (Senin-Sabtu 08.00-16.00); Biro Kemahasiswaan dilarang memutus masalah nilai akademik (BAP/Fakultas) atau tagihan UKT (BAK); kasus pelecehan/kekerasan seksual selalu dialihkan ke Satgas PPKS (hotline darurat `0897-6982-663`).
  3. Memasukkan data kontak terverifikasi, nomor WA, dan jam loket fisik resmi UMB ke dalam bank pengetahuan RAG (`backend/app/knowledge_base/`) dan knowledge prompt.
- Alasan: Menjamin respons AI terbebas dari halusinasi dan mencerminkan struktur birokrasi kampus UMB yang 100% nyata.
- Konsekuensi: Prompt analizer, prompt reply, dataset generator, dan knowledge base RAG disinkronkan dengan data empiris ini.
- Dokumen terdampak: `docs/22`, `docs/23`, `prompts/knowledge/umb_biro_knowledge.json`, `docs/PROGRESS.md`.

### ADR-013 · 2026-10-16 · diterima · Ekspansi Skala Ultra-Masif Dataset 10 Unit Resmi UMB + Satgas PPKS (Target 4.000+ Data Per Unit, Total 44.000+) & Protokol Fokus Tunggal Per Biro
- Konteks: Arahan dosen penguji NLP dan evaluasi tim KARMA menegaskan bahwa untuk menciptakan model NLP dan engine LLM produksi yang benar-benar matang, tajam, dan 100% akurat tanpa salah disposisi (*zero misrouting*), volume data per unit perlu ditingkatkan secara masif ke tingkat **minimal 4.000+ baris data per unit** (total 44.000+ baris data untuk 11 unit). Selain itu, untuk menjaga kedalaman dan kualitas anotasi, pengembangan tidak boleh dilakukan secara terburu-buru serentak, melainkan harus fokus menyelesaikan 1 biro tertentu terlebih dahulu secara matang dan tuntas.
- Keputusan:
  1. Memperluas kuantitas dataset 11 unit kampus UMB di `data/biro/*.csv` menjadi **minimal 4.000+ data baris per unit**, menghasilkan total **44.000 s.d. 45.000+ baris data** teranotasi lengkap 11 kolom ground truth.
  2. Menerapkan **Prinsip Fokus Tunggal Per Biro (*Single-Biro Deep Focus Protocol*)**: Eksekusi pengembangan dataset biro wajib dikerjakan satu per satu secara terisolasi hingga benar-benar maksimal, matang, dan tuntas (Step 14A `BSP` tuntas 4.000+ data -> diverifikasi & di-commit -> beranjak ke Step 14B `BAP`, dst).
  3. Menerapkan proporsi distribusi linguistik seimbang di setiap file (25% Slang Jaksel/Gen Z, 25% Singkatan WA/SMS & Typo, 20% Formal Santun, 15% Emosional/Panik/Curhat Panjang, 15% Sarkasme/Campur Kode/Partikel Daerah).
  4. Menetapkan skema stratified split skala ultra-masif: **70% Train (~30.800 data)**, **15% Validation (~6.600 data)**, dan **15% Test Locked (~6.600 data ber-SHA256)**.
- Alasan: Menjamin model klasifikasi lokal IndoBERT memiliki sampel representatif yang sangat kaya untuk tiap klaster topik biro, menguji variasi prompt LLM Gemini pada skala ribuan tanpa bias, serta menjamin kualitas ground truth karena setiap biro dirawat dan dimatangkan secara mendalam satu per satu.
- Konsekuensi: Kebutuhan kapasitas penyimpanan dataset meningkat (format CSV terkompresi bersih), generator dataset dirancang modular per biro, waktu fine-tuning IndoBERT pada GPU lokal laptop RTX 4060 diestimasi efisien ~15-20 menit per epoch (ADR-017), dan akurasi model diproyeksikan melampaui 98%.
- Dokumen terdampak: `docs/07`, `docs/15`, `docs/22`, `docs/23`, `docs/PROGRESS.md`, `AGENTS.md`.

### ADR-014 · 2026-10-16 · diterima · Wajib Penyerapan Kamus & Leksikon Otentik Lukman (data/dictionaries/*.csv) dalam Generator Dataset Biro
- Konteks: Folder `data/dictionaries/` telah memuat 4 berkas leksikon komprehensif karya Lukman (10.372 baris `karma_kamus_singkatan_slang.csv`, 1.037 baris `karma_leksikon_sensitif.csv`, 62 pola `karma_aturan_pola_normalisasi.csv`, dan 498 pola `karma_pola_imbuhan_informal.csv`). Agar dataset keluhan mahasiswa per biro (4.000+ data per unit) tidak repetitif dan mencerminkan kosakata riil mahasiswa kampus UMB, generator dataset dilarang hanya mengandalkan template string buatan sendiri.
- Keputusan:
  1. Seluruh generator dataset biro (`scripts/generate_<biro>_dataset.py`) **WAJIB membaca dan menyerap secara programatis (via pandas/csv)** data dari `data/dictionaries/karma_kamus_singkatan_slang.csv` berdasarkan pemetaan kategori domain biro masing-masing (`frasa_bsp`: 740, `frasa_bap`: 645, `frasa_bti`: 931, `frasa_kmh`: 665, `frasa_perpus`: 585, `frasa_bak`: 533, `frasa_bop_ult`: 452 & `frasa_ult`: 138, `frasa_humas`: 295, `frasa_lintas`: 672, `frasa_kepuasan`: 290 & `frasa_umbcan`: 265).
  2. Mengintegrasikan leksikon gaya bahasa (`slang_genz`, `singkatan_konsonan`, `typo_qwerty`, `entitas_umb`) dan aturan imbuhan/normalisasi Lukman ke dalam variasi teks keluhan.
  3. Mengintegrasikan `karma_leksikon_sensitif.csv` secara penuh untuk dataset `PPKS` (`KSJ`) dan filter kasus sensitif/etik.
  4. Unit test `backend/tests/test_biro_datasets.py` memverifikasi kehadiran frasa kamus Lukman di dalam dataset yang dihasilkan.
- Alasan: Menjamin integritas ilmiah, mencegah data artifisial yang terisolasi dari riset tim, dan memaksimalkan pemanfaatan aset leksikon 10.300+ entri yang telah dibangun dengan teliti.
- Konsekuensi: Script generator dataset per biro mengimpor `pandas`/`csv` dan membaca file kamus secara dinamis sebelum membentuk baris data.
- Dokumen terdampak: `docs/07`, `docs/15`, `docs/22`, `docs/23`, `docs/PROGRESS.md`, `AGENTS.md`.

### ADR-015 · 2026-10-23 · diterima · Strategi Sinkronisasi Dua Repositori (Dual-Repo Sync Policy: Private Fullstack KARMA vs Open-Source Dataset Hugging Face)
- Konteks: Dataset aspirasi 11 biro UMB (44.000+ data teranotasi 11 kolom ground truth) dan kamus leksikon Lukman (10.372 baris) memiliki nilai ilmiah tinggi bagi komunitas riset NLP Bahasa Indonesia. Tim memutuskan memisahkan repositori internal aplikasi dengan repositori distribusi dataset terbuka ke platform Hugging Face Hub / GitHub Open Dataset.
- Keputusan:
  1. Menetapkan arsitektur dua repository:
     - **Repo 1 (`YogUNI/KARMA`, Private)**: Seluruh source code sistem produksi (Frontend, Backend, Database Alembic, Engine LLM/NLP, Docker, internal docs).
     - **Repo 2 (Hugging Face Hub / GitHub Open Dataset, Public)**: Khusus distribusi data publik terkurasi non-sensitif (`data/biro/*.csv`), leksikon kamus Lukman (`data/dictionaries/*.csv`), format JSONL/Parquet, dan dokumentasi *Dataset Card*.
  2. Menerapkan aturan sinkronisasi terkunci:
     - Setiap pembaruan yang berkaitan dengan **DATASET / KAMUS** WAJIB di-sync dan di-push ke **KEDUA REPOSITORI** (Repo Dataset Hugging Face dan Repo Utama KARMA).
     - Setiap pembaruan yang berkaitan dengan **KODE / SISTEM** (FE, BE, UI, Database, Bugfix, Config) **HANYA** di-push ke Repo Utama KARMA (`YogUNI/KARMA`), dan **DILARANG KERAS** di-push ke Repo Dataset.
  3. Menerapkan gerbang sanitasi otomatis (*Sanitization & Filtering Gateway* via `scripts/sync_dataset_repo.py`):
     - Data publik di Hugging Face BUKAN salinan mentah internal; seluruh data wajib lolos filter sterilisasi PII (zero NIM, nama, no HP, email riil mahasiswa).
     - Kasus sangat sensitif PPKS disterilkan dari teks vulgar/grafis dan diarahkan ke laporan prosedural/kebijakan umum kampus, serta dikonfigurasi sebagai Gated Dataset di Hugging Face.
     - Kredensial database, API key, file `.env`, dan log tiket riil mahasiswa dilarang keras bocor ke repo publik.
- Alasan: Memaksimalkan kontribusi ilmiah tim ke ekosistem AI/NLP terbuka tanpa mengorbankan keamanan sistem, privasi mahasiswa, dan integritas kode internal.
- Konsekuensi: Penyediaan skrip otomatisasi sinkronisasi dataset (`scripts/sync_dataset_repo.py`) yang memvalidasi filter sebelum commit & push ke Hugging Face.
- Dokumen terdampak: `docs/15`, `docs/19`, `docs/22`, `docs/07`, `docs/PROGRESS.md`, `AGENTS.md`.

### ADR-016 · 2026-10-23 · diterima · Protokol Eksekusi Sub-Langkah Mikro Terisolasi (Single-Task Deep Focus Protocol) untuk Pipeline NLP & Model Training
- Konteks: Eksekusi pemrosesan data masif (44.550 data dari 11 biro) menuju tahapan SFT IndoBERT dan Gemini AI Studio sangat krusial dan berisiko tinggi jika dijalankan sebagai satu langkah raksasa tanpa verifikasi parsial.
- Keputusan:
  1. Menerapkan **Protokol Eksekusi Sub-Langkah Mikro Terisolasi (Single-Task Deep Focus Protocol)**: Memecah setiap proses besar menjadi langkah-langkah mikro yang terisolasi, mandiri, dan terverifikasi secara ketat sebelum beranjak ke langkah berikutnya.
  2. Memecah eksekusi Step 15 menjadi 5 sub-langkah berurutan:
     - **Step 15A**: Audit Konsolidasi 44.550 Data Pra-Split & Profiling Matriks 11 Biro.
     - **Step 15B**: Algoritma Stratified Split Ilmiah 70% Train, 15% Val, 15% Test & Audit Zero-Leakage ($\text{Train} \cap \text{Val} = \emptyset, \text{Train} \cap \text{Test} = \emptyset$).
     - **Step 15C**: Penyegelan Kriptografis SHA-256 Data Uji, Proteksi Read-Only & Ratifikasi ADR-007.
     - **Step 15D**: Engine Ekspor JSONL Google AI Studio & SFT Tuning (`gemini_train.jsonl` & `gemini_val.jsonl`).
     - **Step 15E**: Automated Pytest Suite, Dual-Repo Sync (Hugging Face & GitHub) & Git Commit Main.
- Alasan: Menjamin ketelitian absolut, mencegah bias/kebocoran data antar-split (*zero data leakage*), menghindari over-promising, dan memberikan visibilitas penuh bagi tim pengembang atas setiap perubahan kecil.
- Konsekuensi: Setiap sub-langkah memiliki file input/output terdefinisi, kriteria pengujian mandiri (*definition of done*), dan checkpoint verifikasi sebelum lanjut.
- Dokumen terdampak: `docs/15`, `docs/22`, `docs/23`, `docs/PROGRESS.md`, `AGENTS.md`.

### ADR-017 · 2026-10-23 · diterima · Pelatihan Model Machine Learning & Deep Learning (IndoBERT) Secara Mandiri pada Dedicated GPU/CPU Lokal (NVIDIA GeForce RTX 4060 8GB & Intel Core i7-12650H) di Antigravity IDE
- Konteks: Rencana awal mengasumsikan pelatihan IndoBERT di Google Colab gratisan. Namun, audit perangkat keras mendeteksi bahwa laptop developer (Axioo Pongo) memiliki dedicated GPU mutakhir **NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, arsitektur Ada Lovelace, Tensor Cores generasi ke-4, CUDA 12.8, PyTorch 2.6.0+cu124 aktif)** serta prosesor **12th Gen Intel Core i7-12650H (10 Cores, 16 Threads, 16GB RAM)**.
- Keputusan:
  1. Seluruh proses pelatihan Machine Learning dan Deep Learning (Step 2.1 Baseline TF-IDF + SVM, Step 2.2-2.4 Fine-Tuning IndoBERT, serta notebook `.ipynb` terkait) **dialihkan sepenuhnya untuk dieksekusi secara lokal pada hardware developer via Antigravity IDE**.
  2. Google Colab dinonaktifkan sebagai ketergantungan utama dan hanya dipertahankan sebagai opsi cadangan darurat (*emergency fallback*).
  3. Konfigurasi training IndoBERT diatur menggunakan mixed precision `fp16=True`, batch size 16/32, max sequence length 128, dan target `cuda:0` untuk memaksimalkan 8GB VRAM RTX 4060.
- Alasan:
  - Performa GPU RTX 4060 lokal (Ada Lovelace) jauh melampaui GPU Tesla T4 (arsitektur Turing tahun 2018) pada Colab gratis.
  - Menghilangkan latensi upload/download dataset masif 44.550 baris ke cloud dan meniadakan risiko putus koneksi (*session timeout/disconnect*).
  - Keamanan data terjamin 100% di mesin lokal, eksekusi terintegrasi langsung di Antigravity IDE.
- Konsekuensi: Dependensi ML lokal (`torch`, `transformers`, `accelerate`, `scikit-learn`) dijalankan langsung pada environment Python lokal; bobot model (`.pt`) disimpan di folder lokal `ml/indobert/weights/` (diabaikan oleh Git via `.gitignore`).
- Dokumen terdampak: `docs/15`, `docs/20`, `docs/22`, `docs/23`, `docs/PROGRESS.md`.


### Template ADR baru

```
### ADR-0xx · tanggal · status · judul
- Konteks:
- Keputusan:
- Alasan:
- Konsekuensi:
- Dokumen terdampak:
```

### Riwayat perubahan kontrak
- 2026-10-16: Penyelarasan batas wewenang triase biro dan kanal resmi UMB berdasarkan ADR-012 dan riset empiris Haikal. Commit: main.
- 2026-10-16: Ratifikasi ADR-013: Ekspansi dataset skala ultra-masif 10 Unit Resmi UMB + Satgas PPKS (minimal 4.000+ baris/unit, total 44.000+ data) & protokol fokus 1 biro tuntas bertahap (*Single-Biro Deep Focus Protocol*). Commit: main.
- 2026-10-16: Ratifikasi ADR-014: Wajib penyerapan kamus & leksikon otentik Lukman (`data/dictionaries/*.csv`) dalam generator dataset 11 biro UMB. Commit: main.
- 2026-10-23: Ratifikasi ADR-015: Strategi sinkronisasi dua repositori (Dual-Repo Sync Policy: Private Fullstack KARMA vs Open-Source Dataset Hugging Face). Commit: main.

---

## Bagian B — Glosarium

| Istilah | Arti dalam proyek ini |
|---|---|
| KARMA | Keluhan Akademik dan Respons Mahasiswa Otomatis |
| Keluhan | Teks bebas dari mahasiswa tentang masalah akademik/layanan kampus |
| Isu | Satu masalah spesifik dalam sebuah keluhan (satu keluhan bisa banyak isu) |
| Kategori | Salah satu dari 8 kode taksonomi (AKD, DSN, FAS, KEU, ADM, KMH, KSJ, LNN) |
| Multi-label | Satu teks boleh punya lebih dari satu label kategori |
| KSJ | Keamanan dan Kesejahteraan — kategori sensitif, selalu ditangani manusia |
| Prioritas | Rendah / Sedang / Tinggi menurut rubrik |
| Sensitif | Keluhan menyangkut perundungan, pelecehan, kekerasan, diskriminasi, keselamatan, kondisi mental berat |
| Tiket / ticket_code | Kode 8 karakter untuk melacak keluhan tanpa akun |
| Penyamaran (masking) | Mengganti data pribadi dengan penanda sebelum teks keluar dari server |
| `DOSEN_n` | Penanda nama dosen yang disamarkan |
| LLM | Large Language Model, diakses lewat API (Gemini/OpenAI/DeepSeek) |
| Provider | Penyedia LLM (satu implementasi di `llm_provider.py`) |
| Prompt version | Versi teks instruksi LLM (`prompts/analyze_vN.txt`) |
| Few-shot | Menyertakan contoh berlabel di prompt |
| Zero-shot | Tanpa contoh di prompt |
| `evidence_span` | Kutipan persis dari teks yang mendukung sebuah isu |
| `evidence_ok` | Hasil pengecekan bahwa `evidence_span` memang ada di teks |
| Confidence | Skor keyakinan 0-1 dari LLM; dipakai untuk tinjauan manusia |
| Human-in-the-loop | Manusia meninjau/menyetujui keluaran sebelum berdampak |
| `needs_human_review` | Penanda keluhan yang wajib ditinjau admin |
| Embedding | Vektor numerik dari teks untuk mengukur kemiripan makna |
| Cosine similarity | Ukuran kemiripan dua vektor (1 = sama arah) |
| Duplikat / mirip | Label hasil deteksi keluhan serupa berdasarkan ambang |
| Cluster | Kelompok keluhan mirip |
| TF-IDF | Representasi teks berbobot kata; dasar baseline klasik |
| IndoBERT | Model BERT untuk bahasa Indonesia; di-fine-tune sebagai pembanding |
| Fine-tuning | Melatih ulang sebagian bobot model dengan data kita |
| Macro-F1 | Rata-rata F1 antar kelas (setiap kelas bobot sama) |
| Recall | Proporsi kasus positif yang berhasil ditemukan |
| Precision | Proporsi prediksi positif yang benar |
| Cohen's kappa | Ukuran kesepakatan dua pelabel, mengoreksi kebetulan |
| Adjudikasi | Memutuskan label akhir saat pelabel berbeda |
| Split | Pembagian data: train / val / test |
| Data uji terkunci | `data/splits/test_locked/`, dipakai satu kali di evaluasi akhir |
| Kebocoran data (leakage) | Informasi data uji masuk ke proses latih/penyetelan sehingga skor menipu |
| Sintetis | Data buatan LLM; hanya untuk train |
| Style tag | Label gaya bahasa untuk evaluasi per kelompok (gaul, typo_berat, dll) |
| Uji gangguan (perturbation) | Mengubah teks (slang/typo) untuk menguji ketangguhan |
| Prompt injection | Teks pengguna yang mencoba memerintah LLM di luar tugasnya |
| RAG | Retrieval-Augmented Generation: ambil dokumen relevan lebih dulu, lalu beri ke LLM |
| Override | Koreksi admin atas label hasil model |
| ADR | Architecture Decision Record, catatan keputusan |
| PostgreSQL | Database relasional yang dipakai proyek ini (versi 16+) |
| Alembic | Alat migrasi skema database; satu-satunya cara mengubah skema |
| Migrasi | Revisi terversi yang mengubah skema database |
| ULT | Unit Layanan Terpadu UMB di Gedung D Lt. Dasar Meruya (loket fisik surat & permohonan akademik) |
| BOP | Biro Operasional Perkuliahan UMB (jadwal kuliah, dosen, ruang kelas, ujian ulang) |
| Ditmawa | Direktorat Kemahasiswaan UMB (menaungi ormawa, beasiswa, SKP, karakter, penalaran) |
| BPKPM | Biro Pembinaan Karakter dan Penalaran Mahasiswa (sub-struktur Ditmawa) |
| Satgas PPKS | Satuan Tugas Pencegahan dan Penanganan Kekerasan Seksual UMB (hotline 0897-6982-663) |
| osTicket | Sistem portal Support Center UMB (support.mercubuana.ac.id) pemilah tiket umum & customer care |
| JSONB | Tipe PostgreSQL untuk menyimpan JSON terindeks (`result_json`, `entities_json`, `payload`) |
| `karma` / `karma_test` | Database dev/demo dan database khusus tes (nama uji harus berakhiran `_test`) |
| Docker Compose | Cara menjalankan PostgreSQL lokal lewat `docker-compose.yml` |
| Milestone (M0-M7) | Titik kemajuan proyek dengan kriteria keluar; lolos hanya jika semua kriteria terpenuhi dengan bukti dan disetujui bertiga |
| CODEOWNERS | Berkas GitHub yang memetakan folder ke pemilik; otomatis meminta tinjauan pemilik pada PR |
| Squash merge | Menggabungkan PR menjadi satu commit di `main` agar riwayat rapi |
| Rebase | Memindahkan commit cabangmu di atas `main` terbaru (hanya untuk cabang pribadi) |
| Kontrak (perubahan) | Perubahan taksonomi, skema JSON, enum, endpoint, tabel; wajib PR berlabel `kontrak` dan disetujui bertiga |
| Walking skeleton | Alur ujung ke ujung versi tipis (kirim → proses → simpan → tampil) untuk memastikan integrasi sejak dini |
| Paket / sub-tugas | Tugas besar (T-25) yang dipecah menjadi sub-tugas (T-25.1, T-25.2); yang dikerjakan adalah sub-tugas |
| Vibe coding | Membangun perangkat lunak dengan arahan ke agen AI; tetap perlu tinjauan manusia |
