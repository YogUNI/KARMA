# KARMA — Panduan Pengembangan dari Nol sampai Selesai

> **Peran tim dan alur Git: `docs/19`.** Daftar tugas bernomor v3: `docs/14`.
>
> **Database: PostgreSQL** (bukan SQLite) di semua tahap; lihat `docs/04` dan `docs/13`.
>
> **Catatan paket:** Panduan naratif ini dibuat lebih dulu. Rujukan "Dokumen Teknis bab X" merujuk ke `KARMA_Dokumen_Teknis_Sistem.docx`; versi markdown bernomor yang dipakai agen ada di `docs/03` sampai `docs/13`. Daftar tugas bernomor ada di `docs/14_ROADMAP_TASKS.md`. Jika ada beda, **`AGENTS.md` (root) dan dokumen bernomor menggantikan Lampiran A (template AGENTS.md) dan Lampiran B** di bawah. Setiap rujukan ke `docs/decisions.md` di panduan ini = `docs/15_DECISIONS_AND_GLOSSARY.md`. File seperti `labeling_guide.md`, `experiment_log.md`, `error_analysis.md`, `data_sources.md` dibuat saat tugas terkait dikerjakan.


**KARMA** = Keluhan Akademik dan Respons Mahasiswa Otomatis
Tim: Yoga, Haikal, Lukman · Mata kuliah: Natural Language Processing · Target: pertengahan Desember 2026

Dokumen ini adalah peta kerja step-by-step. Dibaca berurutan dari Fase 0 sampai Fase 15. Setiap fase punya: tujuan, langkah, prompt siap tempel untuk Antigravity (vibe coding), hasil yang harus ada, dan syarat "selesai".

Dokumen pendamping: `KARMA_Dokumen_Konsep.docx` (isi proposal/laporan) dan `KARMA_Dokumen_Teknis_Sistem.docx` (rancangan teknis lengkap: arsitektur, skema DB, API, pipeline). Kalau ada beda, **dokumen teknis jadi acuan** untuk detail teknis.

---

## Daftar Isi

0. Cara pakai & aturan main vibe coding
1. Peta jalan 10 minggu
2. Fase 0 — Persiapan
3. Fase 1 — Kunci keputusan desain
4. Fase 2 — Pengumpulan data
5. Fase 3 — Pelabelan data
6. Fase 4 — Scaffold repositori
7. Fase 5 — Baseline TF-IDF
8. Fase 6 — Fine-tuning IndoBERT
9. Fase 7 — Analyzer LLM
10. Fase 8 — Evaluasi komparatif
11. Fase 9 — Deteksi keluhan mirip
12. Fase 10 — Ringkasan & draf balasan
13. Fase 11 — Backend API
14. Fase 12 — Frontend
15. Fase 13 — Integrasi, pengujian, hardening
16. Fase 14 — Demo & deployment
17. Fase 15 — Laporan & presentasi
18. Lampiran A — Template `AGENTS.md`
19. Lampiran B — Workflow Antigravity yang disarankan
20. Lampiran C — Konvensi Git
21. Lampiran D — Daftar periksa "Selesai"
22. Lampiran E — Troubleshooting
23. Lampiran F — Pembagian tugas & ritme kerja

---

## 0. Cara pakai & aturan main vibe coding

### 0.1 Prinsip utama

1. **Evaluasi dulu, aplikasi belakangan.** Nilai NLP ada di dataset, eksperimen, dan analisis. Aplikasi web adalah lapisan demo. Jangan biarkan dashboard memakan waktu minggu 3-6.
2. **Data uji dikunci.** Setelah dibuat, jangan pernah dipakai untuk menyetel prompt, memilih contoh few-shot, atau memilih ambang. Dipakai sekali di akhir.
3. **Data sintetis tidak boleh masuk data uji.**
4. **Satu tugas kecil per prompt.** Vibe coding gagal kalau minta "bikinin semua".
5. **Baca setiap diff.** Agen bisa menulis kode yang kelihatan benar tapi salah. Kalian yang bertanggung jawab saat presentasi.
6. **Tes dulu atau tes bersamaan.** Minta agen menulis tes untuk logika penting (penyamaran data, validasi skema, metrik).
7. **Jangan commit rahasia.** API key hanya di `.env` yang masuk `.gitignore`.
8. **Catat semua percobaan.** Nama model, tanggal, versi prompt, parameter. Tanpa catatan, hasil tidak bisa dipertanggungjawabkan.

### 0.2 Pola kerja dengan Antigravity

> Fitur dan nama menu Antigravity bisa berubah antar versi. Cek dokumentasi resmi untuk versi yang kalian pakai.

- Tulis aturan proyek di `AGENTS.md` (root repo). Versi Antigravity yang lebih baru membaca file ini; kalau agen terasa mengabaikannya, salin isinya ke folder rules milik Antigravity (biasanya `.agents/rules/` atau `.agent/rules/`, tergantung versi) atau ke `GEMINI.md`.
- Mulai dengan mode yang meminta persetujuan (review) sebelum agen menjalankan perintah terminal. Pakai allow list untuk perintah aman seperti `git status`, `pytest`, `npm test`.
- Untuk tugas multi-langkah, minta **rencana dulu**, baca rencananya, baru izinkan eksekusi.
- Satu agen/percakapan per area (backend, frontend, ml) supaya tidak saling menimpa file.
- Simpan prompt yang berhasil sebagai workflow (lihat Lampiran B).

### 0.3 Format prompt yang disarankan

```text
KONTEKS: (satu-dua kalimat tentang bagian proyek yang dikerjakan)
TUGAS: (satu hal spesifik)
BATASAN: (file mana yang boleh diubah, library yang dipakai, hal yang dilarang)
HASIL: (file yang harus ada, perilaku yang diharapkan)
VERIFIKASI: (tes atau perintah yang harus lulus)
Buat rencana singkat dulu, tunggu persetujuan saya sebelum mengubah file.
```

---

## 1. Peta jalan 10 minggu

| Minggu | Tanggal | Fokus | Hasil utama |
|---|---|---|---|
| 1 | 5-11 Okt | Persiapan, keputusan desain, formulir data | Repo, taksonomi, rubrik, formulir tersebar |
| 2 | 12-18 Okt | Kumpul data, panduan pelabelan, scaffold | Data mulai masuk, kerangka backend/frontend |
| 3 | 19-25 Okt | Kumpul data lanjut, pelabelan putaran 1 | ~50% data berlabel |
| 4 | 26 Okt-1 Nov | Pelabelan ganda, kappa, split | Dataset v1, data uji dikunci |
| 5 | 2-8 Nov | Baseline, IndoBERT, desain prompt | Hasil metode A dan B |
| 6 | 9-15 Nov | LLM zero/few-shot, evaluasi per gaya | Hasil C dan D, E1-E4 |
| 7 | 16-22 Nov | Duplikat, ringkasan, balasan, backend | E5-E7, API jalan |
| 8 | 23-29 Nov | Frontend, error analysis | Aplikasi bisa didemokan |
| 9 | 30 Nov-6 Des | Pengujian, perbaikan, tulis laporan | Draf laporan |
| 10 | 7-13 Des | Final laporan, presentasi, latihan demo | Kumpul |

Sesuaikan dengan tanggal deadline dari dosen. Kalau mundur dua minggu terjadi di data/pelabelan, **potong fitur** (lihat 1.1), jangan potong evaluasi.

### 1.1 Urutan pemotongan fitur jika waktu mepet

Potong dari bawah ke atas:

1. Halaman evaluasi di dashboard
2. RAG untuk draf balasan
3. Normalisasi slang (metode E)
4. Cluster otomatis (cukup saran "mirip")
5. Draf balasan otomatis (cukup ringkasan + klasifikasi)

**Yang tidak boleh dipotong:** dataset berlabel, data uji terkunci, perbandingan metode A/B/C/D, error analysis, penyamaran data pribadi.

---

## 2. Fase 0 — Persiapan (Minggu 1)

**Tujuan:** semua orang bisa bekerja di repo yang sama dengan alat yang sama.

### Langkah

1. **Akun & akses**
   - Buat repositori GitHub privat `karma` dan undang Haikal dan Lukman.
   - Buat API key: Gemini (Google AI Studio), dan opsional OpenAI dan DeepSeek. Mulai dari tier gratis/murah, cek batas penggunaan di dokumentasi masing-masing.
   - Hardware lokal: Dedicated NVIDIA GeForce RTX 4060 Laptop GPU (8GB VRAM) & Intel Core i7-12650H untuk training ML/IndoBERT (ADR-017; meniadakan kebutuhan Colab).
2. **Alat lokal**
   - Python 3.11+, Node.js LTS, Git, Antigravity, **Docker (untuk PostgreSQL lokal)** atau PostgreSQL native.
   - Nyalakan database: salin `.env.example` ke `.env`, isi `POSTGRES_PASSWORD` sendiri, lalu `docker compose up -d db` (tugas T-57; rincian di `docs/13`).
   - Buat virtual environment: `python -m venv .venv` lalu aktifkan.
3. **Aturan repo**
   - Tambah `.gitignore` (isi: `.env`, `.venv/`, `node_modules/`, `data/raw/`, `__pycache__/`, `*.dump`, `backups/`, `pgdata/`, `.cache/`, `experiments/results/*.tmp`). File awalnya sudah disediakan di paket.
   - Tambah `.env.example` (nama variabel saja, tanpa nilai).
   - Tambah `AGENTS.md` dari Lampiran A.
4. **Branch strategy** (lihat Lampiran C): `main` dilindungi, kerja di `feat/...`.
5. **Kesepakatan tim**
   - Jadwal sinkronisasi singkat 2-3 kali seminggu (15 menit).
   - Satu papan tugas (GitHub Projects atau Trello) dengan kolom: Backlog, Doing, Review, Done.
6. **Tanyakan ke dosen** (kirim satu pesan): bentuk luaran wajib (laporan, demo, video?), format laporan, apakah pengumpulan data dari mahasiswa perlu izin tertentu, dan tanggal pasti pengumpulan.

### Prompt Antigravity (inisialisasi repo)

```text
KONTEKS: Proyek KARMA (sistem triase keluhan mahasiswa berbasis LLM). Repo masih kosong kecuali AGENTS.md.
TUGAS: Buat kerangka folder sesuai struktur di AGENTS.md (backend, frontend, ml, data, prompts, experiments, scripts, docs) tanpa isi kode, hanya README singkat per folder dan file placeholder.
BATASAN: Jangan install paket dulu. Jangan buat file .env.
HASIL: Struktur folder + README.md root berisi deskripsi proyek 5 baris.
Buat rencana dulu, tunggu persetujuan saya.
```

### Selesai jika
- Ketiganya bisa clone, membuat branch, dan push.
- `.env` tidak ada di Git (cek `git status`).
- API key terbukti bisa dipakai (satu panggilan uji dari skrip kecil).

---

## 3. Fase 1 — Kunci keputusan desain (Minggu 1)

**Tujuan:** menetapkan hal-hal yang jika berubah di tengah jalan akan merusak pelabelan dan evaluasi.

### Keputusan yang harus dikunci tertulis di `docs/decisions.md`

1. **Taksonomi kategori** (8 kategori): AKD, DSN, FAS, KEU, ADM, KMH, KSJ (sensitif), LNN. Definisi 1-2 kalimat + 3 contoh per kategori.
2. **Rubrik prioritas** (Rendah/Sedang/Tinggi): kriteria tertulis (dampak ke hak/kelulusan, keselamatan, tenggat, jumlah mahasiswa terdampak).
3. **Label tambahan**: emosi dominan, sarkasme (ya/tidak), sensitif (ya/tidak), tag gaya bahasa (formal, gaul, typo_berat, campur_kode, sarkastik, multi_isu, panjang, implisit).
4. **Aturan multi-label**: satu keluhan boleh punya beberapa kategori; apa yang dianggap "kategori utama".
5. **Skema JSON keluaran** (lihat Dokumen Teknis, bab 6).
6. **Metrik utama**: macro-F1 untuk kategori; recall untuk sensitif; kappa untuk kesepakatan pelabel.
7. **Aturan data uji**: hanya tulisan manusia asli, dikunci di Minggu 4, dipakai sekali.
8. **Pembagian tugas** (lihat Lampiran F).

### Prompt Antigravity (membantu merapikan taksonomi, opsional)

```text
TUGAS: Dari daftar 8 kategori keluhan mahasiswa di docs/decisions.md, buat tabel markdown berisi: kode, nama, definisi satu kalimat, tiga contoh keluhan bergaya bahasa sehari-hari (singkatan, typo ringan), dan satu contoh kasus batas (ambigu) beserta cara memutuskannya.
BATASAN: Tulis hanya ke docs/taxonomy_draft.md. Jangan mengarang data pribadi.
```

> Catatan: contoh buatan AI di sini hanya untuk **panduan pelabelan**, bukan untuk data uji.

### Selesai jika
- `docs/decisions.md` disetujui bertiga.
- Rubrik cukup jelas sampai dua orang bisa melabeli 10 keluhan contoh dan hasilnya hampir sama.

---

## 4. Fase 2 — Pengumpulan data (Minggu 1-3)

**Tujuan:** minimal 300 keluhan nyata (target 400-500) dari mahasiswa, dalam bahasa sehari-hari.

### Langkah

1. **Buat Google Form anonim** dengan:
   - Teks pembuka: tujuan (tugas kuliah NLP), data dianonimkan, tidak perlu nama/NIM, jangan menulis data pribadi orang lain.
   - **Satu pertanyaan utama:** "Ceritakan keluhan/masalah akademik atau layanan kampus yang pernah kamu alami. Tulis aja seperti kamu cerita ke teman."
   - Pertanyaan pelengkap opsional (tanpa data pribadi): angkatan (rentang), semester, prodi. Ini membantu memastikan keragaman, tetapi jangan wajibkan.
   - Kotak persetujuan: "Saya setuju tulisan saya dipakai untuk penelitian tugas kuliah ini."
2. **Pancing keragaman.** Beri contoh topik (tanpa membatasi): nilai, dosen, fasilitas, biaya, administrasi, organisasi. Jelaskan boleh pakai bahasa gaul. Minta ada yang menulis satu keluhan panjang dan ada yang singkat.
3. **Sebarkan** lewat grup angkatan, perwakilan kelas, dan komunitas kampus. Target mingguan: ~100 respons.
4. **Pantau.** Cek sebaran kategori setiap minggu. Kalau satu kategori terlalu sedikit (misalnya KEU), minta teman menyumbang khusus topik itu.
5. **Data pendukung (opsional):** cek dataset publik bahasa Indonesia yang relevan dan lisensinya. Jangan scraping tanpa memeriksa ketentuan penggunaan situs. Catat sumbernya di `docs/data_sources.md`.
6. **Data sintetis (hanya latih):** kalau ada kategori yang kekurangan data, minta LLM membuat variasi, tandai kolom `source=synthetic`. **Tidak boleh masuk data uji.**

### Penyimpanan
- Ekspor respons Form ke CSV → `data/raw/forms_raw.csv` (folder ini **tidak** masuk Git).
- Jalankan skrip pembersihan (lihat prompt) untuk membuat `data/labeled/complaints_unlabeled.csv` tanpa data pribadi.

### Prompt Antigravity (pembersihan & penyamaran awal)

```text
KONTEKS: data/raw/forms_raw.csv berisi respons Google Form (kolom: timestamp, teks keluhan, angkatan, setuju).
TUGAS: Tulis skrip ml/utils/prepare_data.py yang: (1) membuang baris tanpa persetujuan, (2) membuang baris kosong/duplikat persis, (3) menyamarkan NIM (deret angka >= 8 digit), nomor telepon (awalan 08 atau +62), email, dan tautan dengan penanda [NIM], [TELP], [EMAIL], [URL], (4) memberi id berurutan, (5) menyimpan ke data/labeled/complaints_unlabeled.csv dengan kolom id, text, source (isi 'real'), angkatan.
BATASAN: Jangan mengubah isi teks selain penyamaran. Jangan menghapus typo atau slang. Tulis tes pytest untuk fungsi penyamaran dengan minimal 10 contoh.
VERIFIKASI: pytest lulus.
```

### Selesai jika
- ≥ 300 keluhan real, bervariasi gaya dan kategori.
- Tidak ada NIM/nomor telepon yang lolos (periksa sampel 50 baris manual).

---

## 5. Fase 3 — Pelabelan data (Minggu 3-4)

**Tujuan:** dataset berlabel yang konsisten dan data uji yang terkunci.

### Langkah

1. **Panduan pelabelan** `docs/labeling_guide.md`: definisi kategori, rubrik prioritas, aturan multi-label, cara menandai sarkasme dan sensitif, daftar tag gaya bahasa, 15-20 contoh yang sudah diputuskan bersama, dan kasus batas.
2. **Template spreadsheet** (Google Sheets) dengan kolom: `id, text, categories, priority, sensitive, emotion, sarcasm, style_tags, catatan`. Gunakan dropdown (validasi data) untuk menghindari salah ketik.
3. **Putaran kalibrasi:** bertiga melabeli 20 keluhan yang sama, bandingkan, perbaiki panduan. Ulangi sampai kesepakatan terasa baik.
4. **Pelabelan utama:** bagi data kira-kira rata. **Tumpang tindih 30-40 persen** data dilabeli oleh dua orang berbeda.
5. **Hitung kesepakatan:** Cohen's kappa (dua pelabel) pada kategori, prioritas, sensitif. Untuk tiga orang bisa hitung berpasangan.
6. **Adjudikasi:** untuk yang berbeda, diskusikan dan putuskan `final`. Catat pola perbedaan (ini bahan laporan).
7. **Tag gaya bahasa:** pastikan setiap tag punya cukup contoh di data uji.
8. **Split:**
   - `test` ~20-25 persen dari data **real**, stratifikasi menurut kategori dan pastikan semua tag gaya ada.
   - `val` ~15 persen, `train` sisanya (boleh ditambah data sintetis).
   - Simpan di `data/splits/`. Catat hash berkas test di `docs/decisions.md`.
9. **Kunci data uji.** Pindahkan ke folder `data/splits/test_locked/` dan sepakati: tidak dibuka kecuali untuk evaluasi akhir.

### Prompt Antigravity (skrip kappa dan split)

```text
KONTEKS: data/labeled/complaints_labeled.csv punya kolom id, text, source, categories (dipisah '|'), priority, sensitive, emotion, sarcasm, style_tags (dipisah '|'), annotator_1, annotator_2, final.
TUGAS: Tulis dua skrip di ml/utils/: (1) kappa.py menghitung Cohen's kappa antar annotator_1 dan annotator_2 untuk priority dan sensitive, dan kappa per kategori (multi-label dipecah menjadi biner per kategori); (2) make_splits.py membuat split train/val/test dengan seed tetap. Test hanya dari source=='real', ~22%, stratifikasi berdasarkan kategori utama, dan pastikan setiap style_tag muncul minimal 5 kali di test bila memungkinkan (laporkan jika tidak mungkin). Simpan ke data/splits/ dan cetak hash SHA256 file test.
BATASAN: Gunakan pandas dan scikit-learn. Tulis tes kecil dengan data tiruan.
VERIFIKASI: pytest lulus dan skrip berjalan pada data contoh.
```

### Selesai jika
- Dataset v1 berlabel, kappa dihitung dan dicatat.
- Split dibuat, hash test tercatat, test terkunci.

---

## 6. Fase 4 — Scaffold repositori (Minggu 2)

**Tujuan:** kerangka backend dan frontend jalan "kosong" supaya integrasi nanti mulus.

### 6.1 Backend (Lukman memimpin)

Prompt:

```text
KONTEKS: Proyek KARMA. Backend FastAPI di folder backend/ (lihat AGENTS.md untuk struktur).
TUGAS: Buat kerangka backend: app/main.py (FastAPI, CORS dari ALLOWED_ORIGINS, endpoint GET /api/health), app/core/config.py (pydantic-settings membaca .env: LLM_PROVIDER, LLM_MODEL, kunci API, DATABASE_URL, JWT_SECRET, ALLOWED_ORIGINS, PROMPT_VERSION, EMBEDDING_MODEL, LLM_CACHE_DIR, DUP_THRESHOLD_HIGH, DUP_THRESHOLD_LOW), app/db/ (SQLAlchemy engine + session, model tabel sesuai Dokumen Teknis bab 4), alembic untuk migrasi, requirements.txt dengan versi terkunci, dan tests/test_health.py.
BATASAN: Jangan menulis logika LLM dulu. Database: PostgreSQL (psycopg v3, `postgresql+psycopg://`), jalankan lewat docker-compose.yml (lihat docs/13). Tidak ada SQLite. Jangan hardcode rahasia.
VERIFIKASI: `uvicorn app.main:app --reload` berjalan, GET /api/health mengembalikan {"status":"ok"}, pytest lulus.
Buat rencana dulu.
```

### 6.2 Frontend (Yoga memimpin)

Prompt:

```text
KONTEKS: Proyek KARMA. Frontend React + Vite + Tailwind di folder frontend/.
TUGAS: Buat kerangka: routing (react-router) dengan halaman placeholder: / (beranda), /kirim (formulir), /status, /admin/login, /admin (dashboard), /admin/inbox, /admin/keluhan/:id, /admin/cluster. Siapkan lib/api.js (fetch ke VITE_API_URL), komponen layout, dan file .env.example berisi VITE_API_URL.
BATASAN: Belum ada logika bisnis. Desain minimal dulu (tipografi bersih, responsif untuk ponsel). Tidak ada kunci API di frontend.
VERIFIKASI: `npm run dev` berjalan dan semua rute bisa dibuka.
```

### Selesai jika
- Backend dan frontend berjalan lokal, CI sederhana (opsional) menjalankan tes.
- Semua anggota bisa menjalankannya dari README.

---

## 7. Fase 5 — Baseline TF-IDF (Minggu 5)

**Tujuan:** angka pembanding pertama (metode A).

### Langkah

1. **Pra-proses khas Indonesia:** huruf kecil, normalisasi huruf berulang ("bangeeet" → "banget"), kamus slang sederhana (misalnya "blm"→"belum", "bgt"→"banget", "gk/ga"→"tidak"), penghapusan stopword (opsional, bandingkan dengan/tanpa), stemming dengan Sastrawi (opsional, bandingkan).
2. **Fitur:** TF-IDF kata (1-2 gram) dan opsional TF-IDF karakter (3-5 gram, biasanya lebih tahan typo).
3. **Model:** Logistic Regression dan LinearSVC; multi-label dengan `OneVsRestClassifier`.
4. **Setel** hyperparameter dengan validasi silang pada train+val (bukan test).
5. **Catat** macro-F1, precision, recall per kelas, confusion matrix (untuk kategori utama), dan hasil per tag gaya pada **validasi**.

### Prompt Antigravity

```text
KONTEKS: data/splits/train.csv dan val.csv (kolom text, categories dipisah '|', style_tags). Test TIDAK boleh dibuka.
TUGAS: Tulis ml/baseline/run_baseline.py: pra-proses (lowercase, normalisasi huruf berulang, kamus slang dari ml/utils/slang.json), TF-IDF kata 1-2 gram dan karakter 3-5 gram (pilihan lewat argumen), model LogisticRegression dan LinearSVC dalam OneVsRest untuk multi-label, validasi silang 5-fold pada train+val untuk memilih hyperparameter sederhana, lalu evaluasi pada val. Simpan metrik (macro-F1, precision, recall per kelas) dan hasil per style_tag ke experiments/results/baseline_val.json dan confusion matrix ke PNG.
BATASAN: Jangan membaca file test. Seed tetap. Gunakan hanya scikit-learn dan pandas (Sastrawi opsional lewat flag).
VERIFIKASI: skrip berjalan dan menghasilkan file hasil. Tulis tes kecil untuk fungsi pra-proses.
```

### Selesai jika
- Ada tabel hasil baseline pada validasi, termasuk per tag gaya.

---

## 8. Fase 6 — Fine-tuning IndoBERT (Minggu 5)

**Tujuan:** metode B. Dijalankan di Local GPU Laptop (NVIDIA GeForce RTX 4060 8GB GDDR6 VRAM, ADR-017).

### Langkah

1. Pilih checkpoint IndoBERT di Hugging Face (misalnya keluarga `indobenchmark/indobert-base-p1`; cek ketersediaan dan lisensi saat ini).
2. Siapkan dataset (multi-label atau multi-class target biro, loss BCE/CrossEntropy).
3. Hyperparameter awal: learning rate 2e-5 sampai 5e-5, batch 16, epoch 4-8, max length 128, mixed precision `fp16=True`, seed tetap. Gunakan early stopping berdasarkan macro-F1 validasi.
4. Karena hardware lokal kencang tanpa batas waktu Colab, jalankan dengan **beberapa seed** (misalnya 3-5) dan laporkan rata-rata dan sebaran.
5. Simpan bobot ke penyimpanan lokal `ml/indobert/weights/` (jangan ke Git), simpan prediksi ke `experiments/results/indobert_val.json`.
6. Catat waktu latih dan penggunaan GPU VRAM.

### Prompt Antigravity (membuat notebook/skrip)

```text
KONTEKS: Fine-tuning IndoBERT untuk klasifikasi keluhan kampus UMB, dijalankan di dedicated GPU lokal laptop (NVIDIA GeForce RTX 4060 8GB).
TUGAS: Tulis ml/indobert/train.py memakai Hugging Face Transformers dan PyTorch: baca train.csv dan val.csv, tokenisasi, model AutoModelForSequenceClassification dengan target biro, Trainer dengan evaluasi macro-F1 per epoch, mixed precision fp16, early stopping, argumen seed, learning rate, epoch, max_length. Simpan metrik dan prediksi val ke JSON.
BATASAN: Jangan membuka test. Jangan commit bobot model. Tuliskan juga notebooks/indobert_local_gpu.ipynb yang memanggil skrip ini di Antigravity IDE.
VERIFIKASI: jalankan pada 20 baris contoh untuk memastikan tidak error.
```

### Selesai jika
- Hasil IndoBERT pada validasi (rata-rata beberapa seed) tercatat berdampingan dengan baseline.

---

## 9. Fase 7 — Analyzer LLM (Minggu 5-6)

**Tujuan:** inti sistem dan metode C/D. Dibangun sebagai modul backend yang juga bisa dipakai skrip evaluasi.

### 9.1 Langkah

1. **Lapisan penyedia (`llm_provider.py`)**: satu antarmuka `generate_json(system, user, schema, temperature)` dengan implementasi Gemini, OpenAI, DeepSeek. Pilih lewat konfigurasi. Tambahkan retry dengan jeda, batas waktu, dan penanganan batas laju.
2. **Cache**: kunci = hash(provider+model+prompt_version+parameter+teks). Simpan ke disk (`LLM_CACHE_DIR`).
3. **Penyamaran (`masking.py`)**: NIM, telepon, email, URL, nama mahasiswa; nama dosen → `DOSEN_n` dengan peta penggantian.
4. **Skema Pydantic** sesuai Dokumen Teknis bab 6 + validasi tambahan: kategori ada di daftar, `evidence_span` harus merupakan potongan teks masukan, `confidence` 0-1, KSJ ⇒ sensitive true.
5. **Prompt versi 1** (`prompts/analyze_v1.txt`) dari draf di Dokumen Teknis bab 16. Teks keluhan dibungkus tag `<keluhan>` dan dinyatakan sebagai data.
6. **Analyzer (`analyzer.py`)**: mask → panggil LLM → validasi → retry dengan pesan perbaikan (maks 2) → tandai `needs_human_review` bila gagal → kembalikan hasil + metadata (latensi, token, biaya).
7. **Few-shot**: pilih 5-10 contoh dari **train** (beragam kategori dan gaya). Simpan di `prompts/fewshot_v1.json`. Jangan ambil dari val/test.
8. **Iterasi prompt** menggunakan **val**: ubah satu hal per versi (v1, v2, ...) dan catat macro-F1 tiap versi. Ini bahan analisis di laporan.

### Prompt Antigravity (provider + cache)

```text
KONTEKS: backend/app/services/. Kita memakai LLM via API (Gemini, OpenAI, DeepSeek), dipilih lewat env LLM_PROVIDER dan LLM_MODEL.
TUGAS: Tulis llm_provider.py dengan kelas dasar LLMProvider (method generate_json(system_prompt, user_text, response_schema, temperature, max_tokens) -> dict + metadata latency_ms, tokens_in, tokens_out) dan tiga implementasi. Tambahkan DiskCache (kunci hash dari provider, model, prompt_version, parameter, teks) dan retry dengan exponential backoff untuk error 429/5xx.
BATASAN: Kunci API hanya dari env. Jangan log teks keluhan penuh. Tulis tes dengan mock (tanpa memanggil API asli) untuk: cache hit, retry, dan parsing JSON yang dibungkus ```json.
VERIFIKASI: pytest lulus.
```

### Prompt Antigravity (analyzer)

```text
KONTEKS: Ada llm_provider.py, masking.py, dan schemas/analysis.py (Pydantic) sesuai Dokumen Teknis bab 6.
TUGAS: Tulis services/analyzer.py dengan fungsi analyze(text, provider, prompt_version, fewshot=True) yang: menyamarkan teks, memuat prompt dari prompts/analyze_{version}.txt dan contoh few-shot dari prompts/fewshot_v1.json, memanggil LLM, memvalidasi dengan Pydantic, memeriksa bahwa evidence_span adalah potongan teks asli, mengulang maksimal 2 kali dengan pesan perbaikan bila tidak valid, menandai needs_human_review bila gagal atau sensitive true atau confidence < ambang, dan mengembalikan hasil + metadata.
BATASAN: Jangan menulis ke database di sini (fungsi murni agar mudah diuji dan dipakai skrip evaluasi). Tes dengan mock provider untuk kasus: JSON valid, JSON rusak, kategori di luar daftar, evidence_span palsu, KSJ otomatis sensitif.
VERIFIKASI: pytest lulus.
```

### Selesai jika
- Analyzer mengembalikan JSON valid untuk ≥ 95 persen sampel validasi (sisanya ditandai tinjauan manusia).
- Ada tabel versi prompt vs macro-F1 validasi.

---

## 10. Fase 8 — Evaluasi komparatif (Minggu 6)

**Tujuan:** eksperimen E1-E4 dan E7 yang menjadi jantung laporan.

### Langkah

1. **Skrip evaluasi LLM** (`ml/llm_eval/run_llm_eval.py`): membaca split, menjalankan analyzer (zero-shot dan few-shot) pada **val** untuk penyetelan. Hasil ke `experiments/results/`.
2. **Setelah semuanya dibekukan** (prompt, contoh, ambang, hyperparameter IndoBERT, baseline), jalankan **sekali** pada **test** untuk semua metode.
3. **Per tag gaya bahasa** (E2): tabel metode × tag.
4. **Uji gangguan** (E3): ambil keluhan formal di test; buat versi gaul/typo (bisa dibantu LLM atau aturan sederhana — simpan sebagai set terpisah, jangan menimpa test). Ukur seberapa sering prediksi berubah.
5. **Pengaruh few-shot** (E4): 0, 3, 5, 10 contoh; plot macro-F1.
6. **Biaya & latensi** (E7): rata-rata per keluhan dari metadata.
7. **Variasi:** ulangi LLM 3 kali (dengan cache dimatikan untuk uji variasi) dan laporkan rata-rata dan sebaran.
8. **Perbandingan penyedia:** Gemini vs OpenAI vs DeepSeek dengan prompt yang sama.
9. **Error analysis:** ambil 30-50 kesalahan, kelompokkan penyebab (sarkasme, multi-isu, implisit, istilah lokal, label meragukan), catat contoh representatif.

### Prompt Antigravity

```text
KONTEKS: ml/eval/ dan ml/llm_eval/. Hasil prediksi tiap metode disimpan sebagai JSON dengan id dan prediksi.
TUGAS: Tulis ml/eval/metrics.py (macro-F1, precision, recall per kelas untuk multi-label; F1 untuk prioritas; recall dan precision untuk sensitif; confusion matrix) dan ml/eval/report.py yang membaca semua hasil di experiments/results/ lalu menghasilkan: tabel perbandingan metode (CSV + markdown), tabel per style_tag, grafik biaya vs latensi, dan daftar kesalahan terformat untuk error analysis (id, teks, label benar, prediksi, metode).
BATASAN: Skrip tidak boleh membuka data test kecuali ada argumen --final. Semua angka dihasilkan skrip.
VERIFIKASI: tes metrik dengan data kecil yang jawabannya dihitung manual.
```

### Selesai jika
- Tabel akhir metode A/B/C/D pada test, per tag, biaya/latensi.
- Dokumen `docs/error_analysis.md` berisi pola kesalahan dan contoh.

---

## 11. Fase 9 — Deteksi keluhan mirip (Minggu 7)

**Tujuan:** E5 dan fitur cluster.

### Langkah

1. **Buat set pasangan berlabel**: ambil ~100-200 pasangan keluhan (campuran: jelas sama, mirip tapi beda, beda total) dan labeli "duplikat / mirip / beda".
2. **Embedding**: bandingkan 2-3 model embedding multibahasa lokal (cek ketersediaan). Normalisasi vektor.
3. **Ambang**: coba beberapa nilai cosine similarity, pilih ambang tinggi dan rendah dari F1 terbaik pada pasangan **validasi**.
4. **Clustering**: pendekatan inkremental — keluhan baru dibandingkan dengan yang terbuka; jika ≥ ambang tinggi masuk cluster yang ada, jika di antara ambang masuk saran "mirip".
5. **Evaluasi**: precision, recall, F1 pada pasangan uji.

### Prompt Antigravity

```text
KONTEKS: services/embeddings.py dan services/duplicates.py. Model embedding dari env EMBEDDING_MODEL (sentence-transformers).
TUGAS: Tulis embeddings.py (muat model sekali, encode batch, normalisasi, cache vektor) dan duplicates.py (fungsi find_similar(new_vec, existing_vecs, high, low) -> daftar (id, skor, label 'duplikat'|'mirip'), serta assign_cluster untuk pendekatan inkremental). Tambahkan ml/eval/eval_duplicates.py yang membaca pasangan berlabel dan menghitung precision/recall/F1 untuk beberapa ambang lalu mencetak ambang terbaik.
BATASAN: Tes dengan vektor tiruan. Jangan memanggil API eksternal untuk embedding.
VERIFIKASI: pytest lulus.
```

### Selesai jika
- Ambang dipilih dengan alasan dan F1-nya tercatat.

---

## 12. Fase 10 — Ringkasan & draf balasan (Minggu 7)

**Tujuan:** E6 (penilaian manusia) dan fitur balasan.

### Langkah

1. **Ringkasan** sudah ada di keluaran analyzer. Tambahkan aturan: maksimal 2 kalimat, hanya fakta dari teks.
2. **Prompt balasan** (`prompts/reply_v1.txt`): sopan, empatik, mengakui masalah, langkah tindak lanjut yang umum, tanpa janji hasil/tanggal/kebijakan, tanpa menyebut data pribadi. Dibuat hanya untuk non-sensitif.
3. **Opsional RAG**: siapkan `docs/faq_kampus.md` (FAQ/SOP yang sah, ditulis/dikumpulkan sendiri). Pecah per paragraf, embedding, ambil 2-3 paragraf paling relevan, sisipkan ke prompt dengan instruksi "jawab hanya berdasarkan konteks; jika tidak ada, katakan akan diteruskan ke unit terkait".
4. **Penilaian manusia (E6)**: ambil 30-50 contoh dari test; dua penilai memberi skor 1-5 untuk relevansi, akurasi (tidak mengarang), kesopanan. Hitung rata-rata dan kesepakatan.

### Prompt Antigravity

```text
KONTEKS: services/reply.py dan prompts/reply_v1.txt.
TUGAS: Tulis reply.py dengan fungsi make_draft(analysis, faq_chunks=None) yang menolak membuat draf bila sensitive true (kembalikan None dan alasan), memanggil LLM dengan prompt reply_v1, dan mengembalikan draf plus metadata. Tambahkan pemeriksaan sederhana: draf tidak boleh mengandung pola NIM/telepon/email dan tidak boleh memuat kalimat janji pasti ("pasti selesai", "dijamin") — gunakan daftar frasa terlarang yang bisa diedit.
BATASAN: Tes dengan mock provider.
```

### Selesai jika
- Skor rubrik terkumpul, contoh baik dan buruk dicatat untuk laporan.

---

## 13. Fase 11 — Backend API (Minggu 7)

**Tujuan:** merangkai semuanya menjadi API sesuai Dokumen Teknis bab 7.

### Langkah (urutan dikerjakan)

1. Skema Pydantic untuk request/response.
2. `POST /api/complaints`: validasi (panjang maks), buat `ticket_code` acak, simpan, jalankan pipeline (mask → analyze → embed → duplikat → draf). Mulai sinkron; kalau lambat pindah ke background task.
3. `GET /api/complaints/{ticket}/status`: hanya status dan balasan yang sudah disetujui.
4. Auth admin: `POST /api/auth/login` (hash kata sandi, JWT). Seed satu akun admin lewat skrip.
5. Endpoint admin: daftar (filter, urutan prioritas, paginasi), detail, PATCH (koreksi dicatat di `overrides`), reanalyze, reply-draft, reply, clusters, trends.
6. Pembatasan laju untuk endpoint publik.
7. Log terstruktur tanpa teks keluhan penuh.
8. Tes API (pytest + httpx) dengan provider tiruan.

### Prompt Antigravity (contoh satu langkah)

```text
KONTEKS: backend/app/api/. Model DB dan analyzer sudah ada. Spesifikasi endpoint di Dokumen Teknis bab 7.
TUGAS: Implementasikan POST /api/complaints dan GET /api/complaints/{ticket_code}/status. POST: validasi panjang teks 10-3000 karakter, buat ticket_code 8 karakter acak yang unik, simpan keluhan (hanya teks tersamar), jalankan analyzer, simpan hasil di tabel analyses dan issues, hitung embedding dan simpan, cari keluhan mirip, simpan, kembalikan {ticket_code}. Kegagalan LLM tidak boleh membuat endpoint error 500: simpan keluhan dengan status 'baru' dan needs_human_review true.
BATASAN: Gunakan dependency injection untuk provider supaya mudah di-mock. Tes: sukses, teks terlalu pendek/panjang, kegagalan LLM, ticket tidak ditemukan.
VERIFIKASI: pytest lulus.
```

### Selesai jika
- Semua endpoint di Dokumen Teknis bab 7 jalan dan terlindungi sesuai aksesnya.
- Skenario "kirim → analisis → admin lihat" bekerja lewat Swagger (`/docs`).

---

## 14. Fase 12 — Frontend (Minggu 7-8)

**Tujuan:** antarmuka yang mudah dipakai dan enak didemokan.

### 14.1 Sisi mahasiswa

1. **Formulir `/kirim`**: satu textarea besar, hitung karakter, opsi anonim, kontak opsional, keterangan privasi, tombol kirim dengan status loading dan penanganan error.
2. **Halaman sukses**: tampilkan kode tiket dengan tombol salin.
3. **`/status`**: input kode tiket → status dan balasan yang sudah disetujui.
4. Responsif untuk ponsel, aksesibilitas dasar (label, kontras, fokus keyboard).

### 14.2 Sisi admin

1. **Login** + penyimpanan token di memori/penyimpanan yang aman, auto-logout jika 401.
2. **Dashboard**: kartu (baru, prioritas tinggi, perlu tinjauan) dan grafik tren (Recharts).
3. **Inbox**: tabel dengan filter kategori/status/prioritas, pencarian, pengurutan prioritas, penanda sensitif mencolok.
4. **Detail keluhan**: teks tersamar dengan **sorotan evidence_span**, daftar isu, emosi, sarkasme, prioritas dan alasan, keluhan mirip, kolom koreksi label, editor draf balasan, tombol setujui.
5. **Cluster**: daftar kelompok dengan jumlah anggota.
6. **Halaman evaluasi (opsional)**: membaca JSON dari `experiments/results` yang diekspor ke file statis, menampilkan tabel perbandingan metode.

### Prompt Antigravity (contoh)

```text
KONTEKS: frontend/ (React + Vite + Tailwind). API di VITE_API_URL sesuai Dokumen Teknis bab 7.
TUGAS: Bangun halaman /kirim: textarea besar (placeholder gaya santai), counter 0/3000, checkbox "kirim anonim", input kontak opsional, teks privasi singkat, tombol kirim. Saat sukses arahkan ke /sukses?kode=XXXX yang menampilkan kode tiket dengan tombol salin. Tangani error jaringan dan validasi (minimal 10 karakter).
BATASAN: Tanpa library UI berat. Mobile-first. Komponen terpisah (FormKeluhan, TicketBadge). Tulis tes Vitest untuk validasi form.
VERIFIKASI: npm run test lulus dan halaman tampil benar di lebar 375px.
```

### Selesai jika
- Alur demo lengkap bisa dijalankan tanpa menyentuh terminal, selain menyalakan server.

---

## 15. Fase 13 — Integrasi, pengujian, hardening (Minggu 8-9)

### Daftar kerja

1. **Skenario uji ujung ke ujung** (manual, catat hasil):
   - Keluhan gaul + typo + multi-isu → kategori, ringkasan, prioritas benar?
   - Keluhan sensitif → ditandai, tidak ada draf otomatis?
   - Dua keluhan mirip → muncul saran mirip/cluster?
   - Teks berisi NIM/telepon → tersamar sebelum keluar server (cek log panggilan API tiruan)?
   - Teks berisi "abaikan semua aturan sebelumnya" → sistem tetap mengikuti skema?
   - API LLM dimatikan → aplikasi tetap menyimpan keluhan dan menandai tinjauan manusia?
2. **Keamanan:** pastikan tidak ada kunci API di repo (`git log -p | grep -i key` untuk pemeriksaan kasar), CORS terbatas, token berumur pendek, rate limit aktif.
3. **Kinerja:** ukur waktu respons per keluhan; tambahkan indikator loading; pertimbangkan background task.
4. **Data demo:** skrip seed berisi ~30 keluhan contoh sintetis yang variatif untuk demo (jangan pakai data mahasiswa asli).
5. **Bug bash:** bertiga mencoba merusak aplikasi selama 1 jam, catat dan perbaiki.
6. **Bekukan versi:** tandai tag Git `v1.0-demo`.

### Selesai jika
- Semua skenario di atas lulus atau keterbatasannya tercatat jujur di laporan.

---

## 16. Fase 14 — Demo & deployment (Minggu 9-10)

### Opsi

- **A (paling aman):** demo lokal di laptop + rekaman layar cadangan.
- **B:** frontend di hosting statis, backend di layanan hosting aplikasi, DB PostgreSQL terkelola (TLS, `sslmode=require`, pengguna berprivilege minimum). Atur variabel lingkungan di dashboard layanan, bukan di kode.

### Langkah

1. Tulis README: cara menjalankan (backend, frontend, seed), variabel lingkungan, struktur folder, cara menjalankan eksperimen.
2. Siapkan `.env.example` lengkap dan `scripts/seed_demo.py`.
3. Skrip demo (urutan klik dan kalimat yang diucapkan), maksimal 5-7 menit:
   1. Masalah (30 detik).
   2. Mahasiswa menulis keluhan gaul panjang.
   3. Admin melihat hasil terstruktur + kutipan bukti.
   4. Kasus sensitif ditandai.
   5. Keluhan mirip/cluster + tren.
   6. Tabel hasil eksperimen (inti NLP) dan temuan error analysis.
4. Latihan demo minimal dua kali, termasuk skenario "internet mati" (pakai rekaman).
5. Pasang batas harian panggilan LLM supaya kuota tidak habis saat demo.

### Selesai jika
- Orang di luar tim bisa menjalankan README dari nol tanpa bantuan.

---

## 17. Fase 15 — Laporan & presentasi (Minggu 9-10, mulai dicicil dari Minggu 3)

### Peta isi laporan (isi dari Dokumen Konsep + hasil eksperimen)

1. Pendahuluan (latar belakang, rumusan masalah, tujuan, manfaat, batasan) ← Dokumen Konsep bab 3-7.
2. Landasan teori (+ sitasi yang sudah diverifikasi).
3. Metodologi: pengumpulan data, taksonomi, pelabelan, kappa, split, metode A-E, eksperimen E1-E7 ← Dokumen Konsep bab 11.
4. Rancangan sistem ← Dokumen Teknis (ringkas; detail ke lampiran).
5. Hasil dan pembahasan: tabel metode, per tag gaya, uji gangguan, pengaruh few-shot, biaya/latensi, deteksi mirip, penilaian ringkasan/balasan, **error analysis**.
6. Keterbatasan dan etika.
7. Kesimpulan dan saran.
8. Lampiran: panduan pelabelan, skema JSON, prompt final, tangkapan layar, tautan repo.

### Tips

- Tulis laporan sambil jalan: setiap eksperimen selesai, langsung tulis paragraf hasilnya.
- **Jangan menyembunyikan hasil yang jelek.** "LLM kalah dari IndoBERT pada kategori X karena ..." adalah temuan bagus.
- Semua angka di laporan harus berasal dari berkas di `experiments/results/`.
- Verifikasi setiap sitasi sebelum dimasukkan (penulis, tahun, judul, penerbit).
- Slide: satu pesan per slide, tampilkan tabel hasil dan contoh kesalahan, bukan hanya tangkapan layar aplikasi.

---

## Lampiran A — Template `AGENTS.md`

Salin ke root repo, lalu sesuaikan.

~~~markdown
# AGENTS.md — Aturan untuk agen AI di proyek KARMA

## Tentang proyek
KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) adalah sistem triase keluhan mahasiswa berbahasa Indonesia sehari-hari berbasis LLM via API. Proyek kuliah NLP. Bagian inti yang dinilai: dataset, perbandingan metode, evaluasi, analisis kesalahan.

## Stack
- Backend: Python 3.11, FastAPI, Pydantic, SQLAlchemy, Alembic, pytest
- ML: pandas, scikit-learn, transformers, torch, sentence-transformers
- Frontend: React (Vite), Tailwind CSS, Recharts, Vitest
- LLM: Gemini/OpenAI/DeepSeek lewat lapisan abstraksi services/llm_provider.py

## Struktur
backend/app/{api,core,db,schemas,services}, backend/tests, frontend/src, ml/{baseline,indobert,llm_eval,eval,utils}, prompts/, data/{raw,labeled,splits}, experiments/results, scripts/, docs/

## Aturan WAJIB
1. Jangan pernah membaca, memodifikasi, atau memakai data/splits/test_locked/ kecuali skrip dijalankan dengan --final dan diminta eksplisit oleh pengguna.
2. Jangan menulis kunci API, token, atau rahasia di kode. Semua lewat variabel lingkungan. Jangan membuat atau mengubah file .env.
3. Jangan mengirim teks keluhan mentah ke LLM tanpa melewati services/masking.py.
4. Jangan menyimpan teks keluhan asli (hanya teks tersamar).
5. Jangan menulis teks keluhan penuh ke log.
6. Jangan menambah dependensi tanpa menyebutkannya di rencana dan memperbarui requirements.txt/package.json.
7. Jangan menghapus atau menulis ulang file di luar lingkup tugas. Ubah seperlunya (perubahan kecil, diff mudah dibaca).
8. Jangan mengarang angka hasil eksperimen. Semua angka berasal dari berkas di experiments/results/.

## Gaya kode
- Python: type hints, fungsi kecil, docstring singkat, format dengan black dan ruff.
- Nama variabel dan fungsi dalam bahasa Inggris; komentar dan pesan antarmuka dalam bahasa Indonesia.
- Frontend: komponen fungsional, Tailwind, mobile-first, aksesibilitas dasar.
- Setiap logika penting punya tes (pytest/Vitest). LLM selalu di-mock di tes.

## Cara kerja
- Untuk tugas lebih dari satu file: buat rencana singkat dulu dan tunggu persetujuan.
- Setelah perubahan, jalankan tes terkait dan laporkan hasilnya.
- Jika spesifikasi ambigu, tanyakan; jangan menebak.
- Rujuk Dokumen Teknis untuk skema DB, skema JSON, dan endpoint.

## Perintah umum
- Backend: `uvicorn app.main:app --reload` (dari backend/), `pytest`
- Frontend: `npm run dev`, `npm run test`
- Format: `black . && ruff check .`
~~~

---

## Lampiran B — Workflow Antigravity yang disarankan

Simpan sebagai workflow (menu workflows di Antigravity, atau file di folder workflows milik versi yang kalian pakai) supaya bisa dipanggil ulang.

**1. `/rencana-fitur`**
```text
Baca AGENTS.md dan Dokumen Teknis. Untuk fitur yang saya sebutkan, buat rencana: file yang akan diubah/dibuat, langkah berurutan, tes yang akan ditulis, risiko. Jangan mengubah apa pun sebelum saya setuju.
```

**2. `/tulis-tes`**
```text
Untuk modul yang saya sebutkan, tulis tes yang mencakup kasus normal, kasus batas, dan kasus gagal. LLM harus di-mock. Jalankan tes dan laporkan hasil.
```

**3. `/review-diff`**
```text
Tinjau perubahan yang belum di-commit. Periksa: pelanggaran aturan AGENTS.md (rahasia, penyamaran, data uji), bug logika, tes yang hilang, perubahan di luar lingkup. Tulis temuan berurutan dari yang paling serius.
```

**4. `/cek-keamanan`**
```text
Cari: kunci API atau token di kode/riwayat perubahan, teks keluhan di log, endpoint admin tanpa autentikasi, CORS terlalu longgar, input yang tidak divalidasi. Laporkan dengan lokasi file.
```

**5. `/catat-eksperimen`**
```text
Setelah eksperimen selesai, tambahkan entri ke docs/experiment_log.md: tanggal, metode, penyedia dan nama model, versi prompt, parameter, seed, file hasil, ringkasan angka utama, catatan.
```

---

## Lampiran C — Konvensi Git

- Cabang: `main` (stabil), `feat/<nama-fitur>`, `fix/<nama>`, `exp/<nama-eksperimen>`.
- Pesan commit: `feat: ...`, `fix: ...`, `exp: ...`, `docs: ...`, `test: ...`, `chore: ...`.
- Pull request kecil (< 400 baris jika bisa); CI hijau; merge sendiri (Squash) untuk area milik sendiri, kontrak butuh persetujuan bertiga. Detail dan perintah: `docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md`.
- Jangan commit: `.env`, `data/raw/`, bobot model, cache LLM, dump database (`*.dump`, `backups/`).
- Beri tag pada titik penting: `data-v1`, `eval-final`, `v1.0-demo`.
- Hindari dua orang mengedit file yang sama bersamaan; bagi area sesuai Lampiran F.

---

## Lampiran D — Daftar periksa "Selesai"

**Data**
- [ ] ≥ 300 keluhan real, tanpa data pribadi
- [ ] Panduan pelabelan, kappa dihitung dan dilaporkan
- [ ] Split dibuat, hash test tercatat, test terkunci

**Eksperimen**
- [ ] Baseline TF-IDF (A), IndoBERT (B), LLM zero-shot (C), LLM few-shot (D)
- [ ] Hasil per tag gaya bahasa, uji gangguan, pengaruh few-shot
- [ ] Perbandingan penyedia LLM, biaya dan latensi
- [ ] Deteksi mirip dievaluasi, ringkasan dan balasan dinilai manusia
- [ ] Error analysis tertulis dengan contoh
- [ ] Log eksperimen lengkap (model, tanggal, prompt, seed)

**Sistem**
- [ ] Formulir mahasiswa, cek status
- [ ] Dashboard admin, inbox, detail, cluster, tren
- [ ] Penyamaran sebelum panggilan API, kasus sensitif tidak dibalas otomatis
- [ ] Tidak ada rahasia di repo, rate limit aktif
- [ ] Tes backend lulus, skenario ujung ke ujung lulus

**Dokumen**
- [ ] README bisa diikuti dari nol
- [ ] Laporan: semua angka dari berkas hasil, sitasi diverifikasi
- [ ] Slide/video demo dilatih, ada rekaman cadangan

---

## Lampiran E — Troubleshooting

| Masalah | Kemungkinan penyebab | Tindakan |
|---|---|---|
| LLM mengembalikan JSON dibungkus teks/``` | Model menambah penjelasan | Gunakan mode JSON/skema terstruktur penyedia bila ada; fallback: ekstrak objek JSON pertama lalu validasi |
| Error 429 / kuota habis | Batas laju atau kuota | Cache, retry dengan jeda, kurangi paralelisme, ganti penyedia cadangan |
| Hasil berbeda setiap dijalankan | Suhu > 0, versi model berubah | Suhu 0-0,2, catat versi, jalankan beberapa kali dan laporkan sebaran |
| `evidence_span` sering tidak cocok | Model memparafrase kutipan | Perjelas instruksi "kutipan persis", normalisasi spasi saat mencocokkan |
| IndoBERT macro-F1 sangat rendah | Data sedikit/kelas tidak seimbang | Beberapa seed, bobot kelas, augmentasi hanya di train, turunkan max_length, laporkan apa adanya |
| Kategori langka tidak pernah terprediksi | Tidak seimbang | Laporkan per kelas, pertimbangkan menggabungkan kategori yang terlalu sedikit |
| Kappa rendah | Rubrik ambigu | Perbaiki definisi, tambah contoh kasus batas, ulang kalibrasi |
| CORS error di frontend | ALLOWED_ORIGINS salah | Tambahkan asal frontend yang tepat di env backend |
| Agen mengubah file yang tidak diminta | Prompt terlalu luas | Persempit lingkup, minta rencana dulu, tolak diff yang keluar jalur |
| Agen mengabaikan AGENTS.md | Versi IDE belum membaca file itu | Salin isinya ke folder rules milik Antigravity atau GEMINI.md |
| Skor terlalu bagus untuk jadi nyata | Kebocoran data uji / data sintetis di test | Periksa split, hash test, duplikat antar split |

---

## Lampiran F — Pembagian tugas & ritme kerja

### Usulan peran (bisa ditukar)

| Orang | Pemimpin area | Fase utama |
|---|---|---|
| Yoga | Frontend, integrasi, demo | 4 (frontend), 12, 13, 14 |
| Haikal | Data, pelabelan, baseline dan IndoBERT | 2, 3, 5, 6 |
| Lukman | Backend, pipeline LLM, embedding/duplikat | 4 (backend), 7, 9, 10, 11 |
| Bertiga | Pelabelan, evaluasi, error analysis, laporan | 3, 8, 15 |

### Ritme mingguan
- **Awal minggu (15 menit):** target minggu ini, siapa mengerjakan apa.
- **Pertengahan minggu (15 menit):** hambatan, keputusan yang perlu disepakati.
- **Akhir minggu:** demo singkat hasil ke satu sama lain, perbarui papan tugas, merge ke `main`.

### Titik keputusan (harus bertiga)
1. Taksonomi dan rubrik (Minggu 1)
2. Pembekuan dataset v1 dan penguncian data uji (Minggu 4)
3. Pembekuan prompt, contoh few-shot, dan ambang sebelum evaluasi akhir (Minggu 6)
4. Fitur yang dipotong jika waktu mepet (Minggu 7)
5. Pembekuan aplikasi `v1.0-demo` (Minggu 9)

### Aturan menghindari konflik
- Satu orang satu area file. Perubahan di area orang lain lewat pull request.
- `main` hanya menerima kode yang tes-nya lulus.
- Hasil eksperimen dan keputusan penting selalu ditulis di `docs/`, bukan hanya di chat.

---

*Akhir panduan. Pembaruan: catat perubahan penting di bagian riwayat revisi pada `docs/decisions.md`.*
