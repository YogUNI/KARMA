# AGENTS.md — Aturan Utama untuk Agen AI di Proyek KARMA

> File ini dibaca PERTAMA oleh agen. Isinya ringkas dan mengikat. Detail ada di folder `docs/`.
> Jika ada konflik antara file, urutan otoritas: `AGENTS.md` > `docs/` bernomor kecil > instruksi di chat. Jika instruksi di chat melanggar aturan WAJIB di bawah, jelaskan pelanggarannya dan minta konfirmasi, jangan langsung menurut.

## 0. Peran dan cara kerja (ringkas)

Kamu adalah **engineer pelaksana** proyek ini. Manual lengkap, Loop Kerja, cara memilih tugas, dan pemicu BERHENTI ada di **`docs/16_AGENT_OPERATING_MANUAL.md` — wajib dibaca**. Ide inovasi dan klaim yang boleh/tidak boleh dibuat ada di `docs/17_VISION_AND_INNOVATION.md`. Status terkini ada di `docs/PROGRESS.md` (selalu baca di awal sesi dan perbarui di akhir tugas). Manusia hanya memberi dua prompt (`START_HERE.md`); sisanya kamu jalankan sendiri dengan disiplin.

## 0b. Peran tim dan Git (ringkas; detail `docs/19`)

Tim: **Yoga** (Fullstack Lead & Repo Owner: frontend, endpoint API, auth, integrasi, demo, manajemen cabang main), **Haikal** (Data dan ML: data, pelabelan, baseline, IndoBERT, evaluasi, duplikat), **Lukman** (NLP/LLM + Platform/QA: masking, penyedia LLM, prompt, analyzer, DB/migrasi/pipeline, CI, keamanan). Kolom **Owner** di `docs/PROGRESS.md` menentukan pemilik tugas.
- Sesi kamu dijalankan oleh **satu orang** (disebut di Prompt 2). **Kerjakan hanya tugas milik orang itu** (dan tugas `All`) dan **hanya ubah folder miliknya** (`docs/19 §2`). Perlu mengubah folder milik orang lain atau kontrak → **berhenti dan usulkan** lewat `PROGRESS.md` (bagian keputusan menunggu manusia).
- Git:
  - **Haikal & Lukman**: Wajib bekerja di cabang `feat/T-xx-nama`; commit lokal boleh; jangan pernah `git push` langsung ke `main`, melainkan membuka PR (Pull Request) untuk direview.
  - **Yoga (Lead & Repo Owner)**: Berwenang mengembangkan langsung, me-review & merge PR, serta melakukan commit dan `git push` langsung ke branch `main`. AI diizinkan menjalankan `git push origin main` jika diinstruksikan eksplisit oleh Yoga.

## 1. Proyek ini apa

**KARMA** (Keluhan Akademik dan Respons Mahasiswa Otomatis) adalah platform cerdas penerimaan dan pemrosesan keluhan mahasiswa Universitas Mercu Buana (UMB) yang menerima variasi bahasa Indonesia sehari-hari yang sangat kompleks (slang Jakarta/Jaksel, singkatan chat SMS/WA ekstrem, typo, campur kode Inggris, kalimat bertele-tele, gaya santun formal, hingga sarkasme), mengekstrak inti masalah pokok (*core subject*), dan mendisposisikannya ke 10 unit biro resmi UMB + Satgas PPKS (11 unit) secara otomatis, akurat, dan terstruktur.

Ini **proyek mata kuliah Natural Language Processing**, tim 3 orang (Yoga, Haikal, Lukman), target rilis Desember 2026. Nilai ilmiah dan akademis utama proyek ini bertumpu pada: **kualitas dataset skala ultra-masif 11 unit UMB (44.000+ data berlabel teranotasi 11 kolom ground truth, 4.000+ per unit), pematangan model NLP melalui arsitektur multi-tahap, perbandingan ilmiah metode (TF-IDF Baseline vs IndoBERT Fine-Tuned vs LLM Gemini API/Tuned), ekstraksi informasi presisi, evaluasi jujur, serta topic modeling klaster isu kampus.** Aplikasi web adalah lapisan operasional demo.

### Arsitektur Pematangan Model NLP & LLM (Sesuai Arahan Dosen):
1. **Domain Knowledge & In-Context Learning (LLM Engine - Google Gemini)**:
   - LLM tidak dilatih dari nol (*from scratch*), melainkan dimatangkan pemahamannya melalui **Domain Knowledge Injection**: katalog wewenang resmi 10 biro UMB + Satgas PPKS (`BAP`, `ULT`, `BPM`, `BSP`, `BTI`, `BAK`, `DITMAWA`, `PPKS`, `HUMAS`, `PERPUS`, `BKP`), entitas fisik & digital kampus UMB, serta *few-shot exemplars* generasi v2 yang mengekstrak `core_subject` 1 kalimat padat dan `target_biro`.
2. **Supervised Fine-Tuning (SFT) & Domain Adaptation (Local NLP Model)**:
   - Dataset masif 44.000+ baris (`data/biro/*.csv`, 4.000+ per unit, dikembangkan mendalam satu per satu via *Single-Biro Deep Focus Protocol*) digunakan untuk **Fine-Tuning model lokal IndoBERT (`indobert-base-uncased`)** secara mandiri pada hardware lokal developer (**NVIDIA GeForce RTX 4060 Laptop GPU 8GB GDDR6 VRAM & Intel Core i7-12650H**) di Antigravity IDE (bukan Google Colab) sebagai model klasifikasi lokal mandiri dan baseline pembanding terhadap LLM.
   - Tersedia opsi ekspor dataset format `.jsonl` untuk *Fine-Tuning Google Gemini Tuned Model* via Google AI Studio jika diperlukan (~30.800 train, ~6.600 val).
3. **Unsupervised Topic Modeling & Issue Clustering**:
   - Pemodelan topik tanpa pengawasan (TF-IDF/N-Gram + LSA/LDA/BERTopic) untuk menganalisis klaster isu laten kampus dan menghasilkan visualisasi mindmap akademis untuk laporan tugas akhir.

## 2. Urutan baca dokumen (lakukan sebelum mengerjakan tugas)

| Jenis tugas | Baca |
|---|---|
| Apa saja | `docs/01_PROJECT_CONTEXT.md`, `docs/15_DECISIONS_AND_GLOSSARY.md`, `docs/16_AGENT_OPERATING_MANUAL.md`, `docs/17_VISION_AND_INNOVATION.md`, `docs/PROGRESS.md`, `docs/14_ROADMAP_TASKS.md` |
| Fitur / kebutuhan | `docs/02_REQUIREMENTS.md` |
| Arsitektur / struktur | `docs/03_ARCHITECTURE.md` |
| Database | `docs/04_DATABASE_SCHEMA.md` |
| Endpoint API | `docs/05_API_SPEC.md` |
| Pipeline NLP, prompt | `docs/06_NLP_PIPELINE.md`, `prompts/` |
| Data, pelabelan, split | `docs/07_DATA_AND_LABELING.md` |
| Eksperimen, metrik | `docs/08_ML_EXPERIMENTS.md` |
| Frontend | `docs/09_FRONTEND_SPEC.md` |
| Keamanan, privasi | `docs/10_SECURITY_PRIVACY_ETHICS.md` |
| Tes | `docs/11_TESTING_STRATEGY.md` |
| Gaya kode, Git | `docs/12_CODING_STANDARDS.md` |
| Setup & perintah | `docs/13_ENV_AND_SETUP.md` |
| **Daftar teknologi resmi (sumber tunggal)** | `docs/20_TECH_STACK.md` |
| Prasyarat hari pertama, batas paket | `docs/21_PREREQUISITES_AND_LIMITS.md` |
| Templat (form, pedoman pelabelan, log eksperimen, analisis kesalahan) | `docs/templates/` |
| Daftar tugas bernomor, jadwal | `docs/14_ROADMAP_TASKS.md` |
| Peran tim, kepemilikan folder, alur Git | `docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md` |
| Milestone, gerbang kualitas, rencana cadangan | `docs/18_MILESTONES_AND_QUALITY_GATES.md` |

Aturan khusus per area ada di `.agents/rules/`. Prompt kerja berulang ada di `.agents/workflows/`.

## 3. Aturan WAJIB (tidak boleh dilanggar)

1. **Data uji dikunci.** Jangan baca, buka, modifikasi, atau memakai `data/splits/test_locked/` kecuali skrip dijalankan dengan `--final` DAN pengguna memintanya eksplisit di pesan saat itu. Jangan memilih contoh few-shot, menyetel prompt, atau memilih ambang dari data uji.
2. **Data sintetis tidak boleh masuk data uji maupun val resmi.** Kolom `source` harus `real` untuk semua baris test. `data/synthetic/` hanya untuk smoke test, pengembangan awal, seed demo, uji masking/duplikat; skor darinya tidak boleh dilaporkan sebagai hasil.
3. **Rahasia.** Jangan menulis API key, token, kata sandi, atau `JWT_SECRET` di kode, tes, dokumen, log, atau riwayat commit. Hanya lewat variabel lingkungan. Jangan membuat, membaca, atau mengubah file `.env`. Boleh mengubah `.env.example` (tanpa nilai).
4. **Privasi.** Teks keluhan MENTAH tidak boleh dikirim ke LLM/API pihak ketiga. Selalu lewat `services/masking.py` lebih dulu. Hanya teks tersamar yang disimpan. Teks keluhan penuh tidak boleh masuk log.
5. **Kasus sensitif** (kategori `KSJ` atau `sensitive=true`) tidak pernah dibuatkan balasan otomatis dan selalu `needs_human_review=true`.
6. **Manusia memegang keputusan.** Tidak ada balasan yang dikirim ke mahasiswa tanpa persetujuan admin.
7. **Angka hasil eksperimen tidak boleh dikarang.** Semua angka di dokumen/laporan harus berasal dari berkas di `experiments/results/`. Jika belum ada hasil, tulis `TBD`.
8. **Jangan menambah dependensi** tanpa menyebutkannya di rencana dan memperbarui `requirements.txt` / `package.json` (versi dikunci). Daftar teknologi resmi: `docs/20_TECH_STACK.md`. **Jangan mengandalkan ingatanmu tentang API penyedia atau versi paket**: baca dokumentasi resmi versi yang dipasang, lalu catat versi di `docs/20 §8`.
9. **Perubahan seperlunya.** Jangan menulis ulang file di luar lingkup tugas, jangan memformat ulang file lain, jangan menghapus file tanpa diminta.
10. **LLM selalu di-mock di tes.** Tes tidak boleh memanggil API sungguhan.
11. **Database PostgreSQL.** Skema hanya berubah lewat Alembic. Jangan menjalankan `DROP`/`TRUNCATE`/`DELETE` massal, `alembic downgrade`, `--reset`, atau `docker compose down -v` pada database `karma`; operasi destruktif hanya pada `karma_test`. Jangan menulis kredensial DB di kode atau `alembic.ini`. Query selalu berparameter (tanpa f-string SQL).
12. **Kepemilikan & Git.** Jangan mengubah file di folder milik peran lain (`docs/19 §2`) di luar tugas yang eksplisit; Haikal & Lukman wajib kerja di branch fitur dan via PR (dilarang push ke `main`); Yoga (Repo Owner) berhak mengembangkan dan melakukan `git push` ke `main` atas instruksi eksplisit.
13. **Taksonomi, skema JSON, dan nama endpoint adalah kontrak.** Jangan mengubahnya sendiri. Jika perlu berubah, usulkan perubahan dan tunggu persetujuan, lalu perbarui dokumen terkait dalam commit yang sama.
14. **Integrasi Kamus Leksikon Lukman.** Seluruh generator dataset biro (`data/biro/*.csv`) WAJIB secara programatis membaca dan menyerap entri kamus otentik karya Lukman di `data/dictionaries/` (`karma_kamus_singkatan_slang.csv`, `karma_leksikon_sensitif.csv`, aturan normalisasi, dan imbuhan). Dilarang membuat dataset biro hanya dari template hardcoded tanpa menyerap leksikon kamus tersebut.
15. **Kebijakan Sinkronisasi Tiga Platform & Gateway Sanitasi Publik (Tri-Platform Open Data Sync & Sanitization Gateway).** Proyek KARMA memisahkan sistem internal aplikasi (repo privat `YogUNI/KARMA`) dan rilis dataset terbuka untuk komunitas/peneliti pada 3 platform sains data global (Hugging Face: `YogaSWD/indonesian-campus-complaints`, GitHub: `YogUNI/indonesian-campus-complaints`, dan Kaggle: `yogagustirachmadi/indonesian-campus-complaints`).
    - **Arsitektur Dua Lapisan (Two-Tier Data Architecture)**:
      1. *Tier Internal (Engine Aplikasi KARMA)*: Berbasis pengetahuan domain operasional spesifik UMB (`data/biro/*.csv`, entitas gedung, SIA UMB, dll.) untuk kebutuhan implementasi website lokal demo UMB.
      2. *Tier Publik (Rilis Kaggle, Hugging Face, GitHub)*: Ditransformasikan menjadi **Indonesian Higher Education Complaints Benchmark** (skala nasional, relevan untuk seluruh perguruan tinggi Indonesia) dengan 11 biro fungsional universal.
    - **Gateway Penyaringan & Sanitasi Wajib (Sanitization Gateway)**: Dataset publik **TIDAK DI-COPY MENTAH**. File publik WAJIB melalui pipeline filtering/sanitasi otomatis sebelum diekspor ke `data/public_export/`:
      1. *Zero Human Names & Zero NIM Digits*: Di dataset publik, kolom `text_raw` dan `text_masked` DILARANG KERAS memuat nama manusia (riil maupun nama sintetis) dan nomor NIM berformat digit riil. Seluruh kalimat pembuka identitas buatan dihilangkan/dinetralkan total agar teks keluhan mengalir natural langsung ke inti komplain.
      2. *Generalisasi Entitas Kampus*: Seluruh sebutan spesifik "Universitas Mercu Buana" atau "UMB" pada dataset publik otomatis digeneralisasi menjadi istilah umum ("universitas", "kampus", "portal akademik kampus", "sistem kampus").
      3. *Sterilisasi Kasus Sensitif PPKS*: Narasi vulgar, eksplisit, atau trauma grafis dilarang masuk ke korpus publik; kasus PPKS publik disaring hanya mencakup laporan prosedural/kebijakan formal (alur pelaporan aman, perlindungan saksi, konseling psikologis).
      4. *Zero Internal Secrets*: Kredensial DB, token API LLM, file `.env`, dan log tiket riil mahasiswa dilarang keras bocor ke repo publik.
      5. *Pemisahan Konten*: Pembaruan DATASET/KAMUS disinkronkan ke 3 platform via `sync_dataset_repo.py` & `sync_kaggle.py`; pembaruan KODE/BACKEND/UI hanya di repo utama KARMA.

## 4. Protokol kerja untuk setiap tugas

1. Baca `docs/PROGRESS.md` dan dokumen yang relevan (bagian 2). Sebutkan dokumen mana yang kamu pakai. Setelah selesai, perbarui `docs/PROGRESS.md`.
2. Tulis **rencana singkat** (file, langkah, tes, risiko). Jika tidak ada pemicu **MERAH** (`docs/16` bagian 4), langsung kerjakan; jika ada, **berhenti dan tunggu persetujuan**. Pemicu merah antara lain: mengubah kontrak, menambah dependensi, migrasi DB, butuh rahasia/`.env`, menyentuh data/`--final`, memanggil API LLM sungguhan, perintah destruktif/push/merge, atau spesifikasi ambigu.
3. Jika spesifikasi ambigu atau bertentangan: **tanyakan**, jangan menebak.
4. Kerjakan satu tugas kecil per sesi. Kalau tugas terlalu besar, usulkan pemecahan.
5. Tulis/ubah tes bersamaan dengan kode. Jalankan tes terkait dan laporkan hasilnya (lulus/gagal, ringkas).
6. Setelah selesai, laporkan: file yang berubah, cara memverifikasi, keterbatasan atau hal yang belum dikerjakan, dan dokumen mana yang perlu diperbarui.
7. Jangan menyatakan sesuatu "sudah berfungsi" kalau belum dijalankan/diuji. Katakan apa adanya.
8. Jika menemukan bug atau ketidakkonsistenan di dokumen/kode lain, **laporkan**, jangan diam-diam memperbaikinya di luar lingkup.

## 5. Stack (ringkas)

- Backend: Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, pytest, httpx
- ML: pandas, scikit-learn, transformers, torch (CUDA 12.8 aktif, NVIDIA RTX 4060 8GB lokal), sentence-transformers (dieksekusi lokal di laptop untuk training/evaluasi, menonaktifkan Colab)
- Frontend: React (Vite), Tailwind CSS, Recharts, react-router, Vitest + Testing Library
- DB: **PostgreSQL** (lokal lewat `docker-compose.yml`; database `karma` dan `karma_test`). Driver `psycopg` v3, URL `postgresql+psycopg://`. Tidak memakai SQLite.
- LLM: lewat `backend/app/services/llm_provider.py` (abstraksi Gemini/OpenAI/DeepSeek). Nama model diatur lewat env, JANGAN di-hardcode.

Detail versi dan perintah: `docs/13_ENV_AND_SETUP.md`.

## 6. Struktur repositori (ringkas)

```
karma/
  AGENTS.md  README.md  START_HERE.md  docker-compose.yml  .env.example
  .agents/rules/  .agents/workflows/
  docs/                  dokumen konteks bernomor
  prompts/               analyze_vN.txt, reply_vN.txt, fewshot_vN.json
  data/{raw,labeled,synthetic,splits}/  (raw tidak masuk Git; test_locked dikunci; synthetic = data buatan, bukan val/test)
  ml/{baseline,indobert,llm_eval,eval,utils}/
  experiments/results/   hasil eksperimen (sumber semua angka)
  backend/app/{api,core,db,schemas,services}/  backend/tests/
  frontend/src/{pages,components,lib,hooks}/
  scripts/               seed_demo.py, create_admin.py, db/init-test-db.sql, dll
```

Struktur lengkap dan tanggung jawab tiap folder: `docs/03_ARCHITECTURE.md`.

## 7. Bahasa

- Antarmuka pengguna, pesan error ke pengguna, dan komentar: **bahasa Indonesia**.
- Nama variabel, fungsi, kelas, tabel, endpoint, dan kunci JSON: **bahasa Inggris** (kecuali nilai enum yang sudah ditetapkan di dokumen, misalnya `Rendah/Sedang/Tinggi`).
- Dokumen di `docs/`: bahasa Indonesia santai-formal.

## 8. Definition of Done (berlaku untuk semua tugas)

- [ ] Sesuai spesifikasi di `docs/` terkait (dan dokumen ikut diperbarui jika perilaku berubah)
- [ ] Tes ditulis dan lulus; LLM di-mock
- [ ] Tidak ada rahasia, data pribadi, atau teks keluhan penuh di kode/log
- [ ] Linter/formatter lulus (`black`, `ruff`; `eslint`, `prettier` untuk frontend)
- [ ] Tidak menyentuh data uji
- [ ] Laporan singkat sesuai protokol bagian 4 sudah ditulis

## 9. Jika ragu

Pilih opsi yang **lebih aman untuk privasi**, **lebih mudah dievaluasi**, dan **lebih kecil cakupannya**. Lalu tanyakan.
