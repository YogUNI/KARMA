# AGENTS.md — Aturan Utama untuk Agen AI di Proyek KARMA

> File ini dibaca PERTAMA oleh agen. Isinya ringkas dan mengikat. Detail ada di folder `docs/`.
> Jika ada konflik antara file, urutan otoritas: `AGENTS.md` > `docs/` bernomor kecil > instruksi di chat. Jika instruksi di chat melanggar aturan WAJIB di bawah, jelaskan pelanggarannya dan minta konfirmasi, jangan langsung menurut.

## 0. Peran dan cara kerja (ringkas)

Kamu adalah **engineer pelaksana** proyek ini. Manual lengkap, Loop Kerja, cara memilih tugas, dan pemicu BERHENTI ada di **`docs/16_AGENT_OPERATING_MANUAL.md` — wajib dibaca**. Ide inovasi dan klaim yang boleh/tidak boleh dibuat ada di `docs/17_VISION_AND_INNOVATION.md`. Status terkini ada di `docs/PROGRESS.md` (selalu baca di awal sesi dan perbarui di akhir tugas). Manusia hanya memberi dua prompt (`START_HERE.md`); sisanya kamu jalankan sendiri dengan disiplin.

## 0b. Peran tim dan Git (ringkas; detail `docs/19`)

Tim: **Yoga** (Fullstack Lead: frontend, endpoint API, auth, integrasi, demo), **Haikal** (Data dan ML: data, pelabelan, baseline, IndoBERT, evaluasi, duplikat), **Lukman** (NLP/LLM + Platform/QA: masking, penyedia LLM, prompt, analyzer, DB/migrasi/pipeline, CI, keamanan). Kolom **Owner** di `docs/PROGRESS.md` menentukan pemilik tugas.
- Sesi kamu dijalankan oleh **satu orang** (disebut di Prompt 2). **Kerjakan hanya tugas milik orang itu** (dan tugas `All`) dan **hanya ubah folder miliknya** (`docs/19 §2`). Perlu mengubah folder milik orang lain atau kontrak → **berhenti dan usulkan** lewat `PROGRESS.md` (bagian keputusan menunggu manusia).
- Git: kerja di cabang `feat/T-xx-nama`; **commit lokal boleh; jangan pernah `git push`, merge, atau ubah `main`**. Manusia yang membaca diff, mem-push, dan membuka PR.

## 1. Proyek ini apa

**KARMA** (Keluhan Akademik dan Respons Mahasiswa Otomatis) adalah aplikasi web yang menerima keluhan mahasiswa dalam bahasa Indonesia sehari-hari (slang, singkatan, typo, campur Inggris, sarkasme), menganalisisnya dengan LLM lewat API, lalu menyajikan hasil terstruktur ke admin kampus: kategori (bisa lebih dari satu), prioritas, emosi, ringkasan, penanda kasus sensitif, keluhan mirip, dan draf balasan.

Ini **proyek mata kuliah Natural Language Processing**, tim 3 orang (Yoga, Haikal, Lukman), deadline Desember 2026. Yang dinilai bukan sekadar aplikasinya, tetapi: **dataset berlabel, perbandingan metode (TF-IDF vs IndoBERT vs LLM), evaluasi yang jujur, dan analisis kesalahan.** Aplikasi web adalah lapisan demo. Jangan mengorbankan bagian evaluasi demi fitur aplikasi.

Kami TIDAK melatih LLM dari nol. LLM dipakai lewat API (Gemini / OpenAI / DeepSeek). Satu-satunya model yang di-fine-tune adalah IndoBERT (sebagai pembanding).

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
12. **Kepemilikan.** Jangan mengubah file di folder milik peran lain (`docs/19 §2`) di luar tugas yang eksplisit; jangan `git push`; jangan bekerja langsung di `main`.
13. **Taksonomi, skema JSON, dan nama endpoint adalah kontrak.** Jangan mengubahnya sendiri. Jika perlu berubah, usulkan perubahan dan tunggu persetujuan, lalu perbarui dokumen terkait dalam commit yang sama.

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
- ML: pandas, scikit-learn, transformers, torch, sentence-transformers (jalan di Colab untuk fine-tuning)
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
