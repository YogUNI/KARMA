# 00 — Indeks Dokumen KARMA

Dokumen-dokumen ini dibuat supaya manusia dan agen AI (Antigravity) punya pemahaman yang sama tentang proyek. Baca sesuai kebutuhan; `AGENTS.md` di root adalah pintu masuk utama.

| No | File | Isi | Siapa yang paling butuh |
|---|---|---|---|
| 01 | `01_PROJECT_CONTEXT.md` | Tujuan, ruang lingkup, apa yang dinilai, batasan, prinsip | Semua |
| 02 | `02_REQUIREMENTS.md` | Kebutuhan fungsional/non-fungsional, user story, kriteria penerimaan | Semua |
| 03 | `03_ARCHITECTURE.md` | Komponen, alur data, struktur folder, keputusan teknis | Backend, Frontend |
| 04 | `04_DATABASE_SCHEMA.md` | Tabel, kolom, relasi, indeks, aturan data | Backend |
| 05 | `05_API_SPEC.md` | Endpoint, request/response, error, contoh | Backend, Frontend |
| 06 | `06_NLP_PIPELINE.md` | Penyamaran, analisis LLM, validasi, keyakinan, duplikat, balasan | Backend, ML |
| 07 | `07_DATA_AND_LABELING.md` | Taksonomi, rubrik, skema dataset, pelabelan, split | ML, Data |
| 08 | `08_ML_EXPERIMENTS.md` | Metode A-E, eksperimen E1-E7, metrik, prosedur evaluasi | ML |
| 09 | `09_FRONTEND_SPEC.md` | Halaman, komponen, alur, state, UX, aksesibilitas | Frontend |
| 10 | `10_SECURITY_PRIVACY_ETHICS.md` | Ancaman, kontrol, privasi, etika, prompt injection | Semua |
| 11 | `11_TESTING_STRATEGY.md` | Jenis tes, cakupan, mock LLM, data tes | Semua |
| 12 | `12_CODING_STANDARDS.md` | Gaya kode, penamaan, Git, review | Semua |
| 13 | `13_ENV_AND_SETUP.md` | Setup lokal, variabel lingkungan, perintah | Semua |
| 14 | `14_ROADMAP_TASKS.md` | Roadmap v2: tugas per epik dengan estimasi jam, kapasitas per orang, jadwal 10 minggu, jalur kritis, keterlacakan kebutuhan→tugas | Semua |
| 15 | `15_DECISIONS_AND_GLOSSARY.md` | Catatan keputusan (ADR) dan glosarium | Semua |
| 16 | `16_AGENT_OPERATING_MANUAL.md` | Peran agen, Loop Kerja, pemilihan tugas, otonomi hijau/merah, uji pemahaman | Agen (dan manusia yang mengawasi) |
| 20 | `20_TECH_STACK.md` | Daftar teknologi resmi: backend, LLM/NLP, frontend, infrastruktur; status keputusan; yang tidak dipakai; tabel versi terpasang | Semua |
| 21 | `21_PREREQUISITES_AND_LIMITS.md` | Prasyarat hari pertama, pekerjaan manusia, batas jujur paket ini | Semua |
| 22 | `22_MASTER_DEVELOPMENT_PLAN.md` | Master plan pengembangan menyeluruh KARMA dari hulu ke hilir | Semua |
| 23 | `23_NLP_RAG_BENCHMARK_EXECUTION_PLAN.md` | Master plan eksekusi NLP: Fine-Tuning IndoBERT, Engine RAG, & 3-Way Benchmark | Semua |
| — | `templates/` | Draf Google Form dan pesan sebar, draf panduan pelabelan, templat log eksperimen, analisis kesalahan, sumber data | Haikal, Semua |
| 19 | `19_TEAM_ROLES_AND_GIT_WORKFLOW.md` | Peran tim, kepemilikan folder, alur Git harian, aturan PR, cara bekerja dengan Antigravity per orang, pengaturan GitHub | Semua |
| 17 | `17_VISION_AND_INNOVATION.md` | Ide inovasi, nilai pembeda, klaim boleh/tidak boleh, cerita demo | Semua |
| 18 | `18_MILESTONES_AND_QUALITY_GATES.md` | Milestone M0-M7 dengan kriteria keluar, Definition of Ready/Done, urutan pemotongan lingkup, rencana cadangan, ritme tim, sinyal kesehatan | Semua |
| — | `PROGRESS.md` | Status tugas, hambatan, keputusan menunggu, log sesi | Semua |
| — | `DEVELOPMENT_GUIDE.md` | Panduan naratif per fase beserta prompt siap tempel | Semua |

Data buatan untuk pengembangan awal: `data/synthetic/` (lihat README di dalamnya).

Aturan khusus per area: `.agents/rules/`. Prompt berulang: `.agents/workflows/`. Prompt LLM aplikasi: `prompts/`.

> Pintu masuk cepat: `START_HERE.md` (dua prompt saja).

## Cara memakai bersama Antigravity

1. Taruh seluruh isi paket ini di root repo (struktur folder sudah sesuai).
2. Pastikan agen membaca `AGENTS.md`. Jika versi Antigravity kalian tidak membacanya otomatis, salin isinya ke folder rules milik Antigravity atau `GEMINI.md` (cek dokumentasi versi kalian).
3. Untuk tiap sesi kerja: sebut nomor tugas dari `14_ROADMAP_TASKS.md`, contoh: *"Kerjakan T-23 sesuai docs/14_ROADMAP_TASKS.md. Buat rencana dulu."*
4. Setelah selesai: perbarui dokumen yang terdampak dan centang tugas.

## Aturan pemeliharaan dokumen

- Perubahan kontrak (taksonomi, skema JSON, endpoint, tabel) → ubah dokumen terkait **dalam commit yang sama** dengan kodenya, dan catat di `15_DECISIONS_AND_GLOSSARY.md`.
- Jangan menyalin angka hasil eksperimen ke dokumen kecuali dari `experiments/results/`.
