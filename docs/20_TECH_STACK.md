# 20 — Teknologi yang Dipakai (Sumber Tunggal)

Dokumen ini adalah **satu-satunya daftar teknologi resmi** KARMA. Dokumen lain (`AGENTS.md`, `docs/03`, `docs/12`, `docs/13`) merujuk ke sini. Status: **Diputuskan** (tidak diubah sepihak), **Kandidat** (dipilih/diganti saat tugas terkait, dengan bukti), **Ditentukan saat T-xx**.

## 1. Prinsip pemilihan

1. Pilih yang **membosankan dan terdokumentasi baik**; ini proyek kuliah 10 minggu, bukan eksperimen teknologi.
2. Satu cara untuk satu hal (satu ORM, satu framework tes, satu pustaka HTTP).
3. Semua versi **dikunci** (lockfile). Jangan memakai `latest` yang mengambang.
4. **Agen tidak boleh mengandalkan ingatannya tentang API penyedia atau versi paket.** Sebelum menulis integrasi (LLM, Hugging Face, Vite, SQLAlchemy, dsb.), baca **dokumentasi resmi versi yang akan dipasang**, lalu catat versi terpasang di tabel §8.
5. Menambah teknologi baru = pemicu MERAH (`docs/16 §4`): disebut di rencana, disetujui manusia, dicatat di §8 dan `docs/15`.

## 2. Backend

| Teknologi | Peran | Status | Catatan |
|---|---|---|---|
| Python 3.11+ | Bahasa backend dan seluruh NLP/ML | Diputuskan | Versi minor dikunci di T-14 |
| FastAPI + Uvicorn | Framework API | Diputuskan | Dokumentasi OpenAPI otomatis (`/docs`) |
| Pydantic v2 + pydantic-settings | Skema, validasi keluaran LLM, konfigurasi `.env` | Diputuskan | |
| SQLAlchemy 2.x (gaya `Mapped[...]`) | ORM | Diputuskan | Sinkron dulu |
| Alembic | Migrasi skema | Diputuskan | Hanya Lukman membuat revisi (`docs/19`) |
| PostgreSQL 16+ | Database | Diputuskan (ADR-009) | Lokal via Docker Compose; DB `karma` dan `karma_test` |
| `psycopg[binary]` (v3) | Driver PostgreSQL | Diputuskan | URL `postgresql+psycopg://` |
| JWT: PyJWT (kandidat) | Token admin | Kandidat → T-40 | Hindari pustaka yang tidak dirawat |
| Hash kata sandi: `argon2-cffi` atau `bcrypt` | Kata sandi admin | Kandidat → T-40 | Pilih satu |
| Rate limit: `slowapi` (kandidat) | Batas laju endpoint publik | Kandidat → T-43.1 | Bandingkan dengan solusi sederhana buatan sendiri bila cukup |
| `cryptography` (Fernet) | Enkripsi kontak opsional | Diputuskan | cryptography==50.0.2 (T-67) |
| httpx | HTTP client (tes, panggilan penyedia bila perlu) | Diputuskan | |
| pytest, pytest-cov | Tes | Diputuskan | |
| black, ruff | Format dan lint | Diputuskan | |

## 3. LLM dan NLP

| Teknologi | Peran | Status | Catatan |
|---|---|---|---|
| Gemini API | Penyedia LLM (utama atau cadangan) | Diputuskan sebagai salah satu penyedia | SDK resmi mengikuti dokumentasi saat T-23.1 |
| OpenAI API | Penyedia LLM | Diputuskan sebagai salah satu penyedia | SDK resmi `openai` |
| DeepSeek API | Penyedia LLM | Diputuskan sebagai salah satu penyedia | Umumnya kompatibel dengan format OpenAI; **verifikasi** di dokumentasinya |
| Nama model LLM | | **Ditentukan saat T-03 dan T-31** | Dari `.env`; tidak di-hardcode; catat nama + tanggal di tiap hasil |
| Keluaran JSON terstruktur | Format keluaran LLM | Diputuskan | Gunakan fitur JSON/skema terstruktur penyedia **jika tersedia**; selalu validasi Pydantic |
| Cache disk | Hemat kuota dan reprodusibel | Diputuskan | Kunci dari hash (provider, model, prompt, parameter, teks) |
| Penyamaran data pribadi | Aturan/regex + daftar pola | Diputuskan | Tanpa layanan eksternal |
| sentence-transformers | Embedding lokal | Diputuskan | Model dipilih saat T-34.1 (lihat kandidat §5) |
| scikit-learn | TF-IDF, LR/SVM, metrik | Diputuskan | |
| pandas, numpy | Data | Diputuskan | |
| Sastrawi | Stemming Indonesia | Kandidat (opsional) | Bandingkan dengan/tanpa; bukan wajib |
| Hugging Face Transformers + PyTorch | Fine-tuning IndoBERT | Diputuskan | Dijalankan di Local GPU RTX 4060 Laptop (ADR-017) |
| matplotlib | Grafik hasil eksperimen | Kandidat → T-29 | |

## 4. Frontend

| Teknologi | Peran | Status | Catatan |
|---|---|---|---|
| React (Vite) | Aplikasi web | Diputuskan | Versi dikunci di T-16 |
| Tailwind CSS | Styling | Diputuskan | |
| react-router | Navigasi | Diputuskan | |
| Recharts | Grafik tren | Diputuskan | |
| Fetch API via `lib/api.js` | Akses backend | Diputuskan | Tidak ada pustaka HTTP tambahan kecuali disetujui |
| State: `useState`/`useReducer`/context | Status UI | Diputuskan | TanStack Query **opsional**, hanya jika disetujui di rencana |
| MSW (Mock Service Worker) atau handler mock sederhana | Mock API (T-75) | Kandidat → T-75 | Mengikuti `docs/05` |
| Vitest + Testing Library | Tes komponen | Diputuskan | |
| ESLint + Prettier | Lint dan format | Diputuskan | |
| Audit aksesibilitas: axe/Lighthouse | T-77 | Kandidat (opsional) | |

## 5. Kandidat model (diverifikasi saat tugas, **bukan** keputusan final)

| Kebutuhan | Kandidat | Dipilih saat | Verifikasi |
|---|---|---|---|
| IndoBERT | `indobenchmark/indobert-base-p1`, `indolem/indobert-base-uncased` | T-20.1 | Ketersediaan, lisensi, ukuran, hasil dry-run |
| Embedding multibahasa | `intfloat/multilingual-e5-small` atau `-base`, `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, `BAAI/bge-m3` | T-34.1 / T-35.2 | Dukungan bahasa Indonesia, ukuran, kecepatan, F1 duplikat pada val |

Aturan: bandingkan 2-3 kandidat pada val (bukan test), pilih berdasarkan angka dan biaya komputasi, catat di `docs/15`.

## 6. Infrastruktur dan alat tim

| Teknologi | Peran | Status |
|---|---|---|
| Docker + Docker Compose | Hanya untuk PostgreSQL lokal | Diputuskan (aplikasi tidak dikontainerisasi) |
| Git + GitHub | Kolaborasi | Diputuskan |
| GitHub Actions | CI (lint, tes backend dengan service PostgreSQL, tes frontend) | Diputuskan → T-59 |
| GitHub Projects (atau Trello) | Papan tugas | Diputuskan → T-58 |
| Antigravity | IDE agen untuk vibe coding | Diputuskan |
| Google Forms + Sheets | Pengumpulan data dan pelabelan | Diputuskan |
| Dedicated Laptop GPU (NVIDIA RTX 4060 8GB) | GPU lokal untuk IndoBERT & ML | Diputuskan (ADR-017) |
| Deployment publik | Hosting statis + hosting aplikasi + PostgreSQL terkelola | **Opsional** → T-53.3 (keputusan akhir minggu 8) |

## 7. Yang sengaja TIDAK dipakai

| Tidak dipakai | Alasan |
|---|---|
| SQLite | Keputusan tim: PostgreSQL di semua tahap |
| Melatih LLM dari nol, fine-tuning LLM via API | Di luar cakupan; fine-tune hanya IndoBERT |
| pgvector / vector database | Data kecil; embedding `real[]` + numpy cukup |
| Redis, Celery, antrean pesan | Tidak perlu pada skala demo; `BackgroundTasks` bila perlu |
| Microservices, Kubernetes | Berlebihan |
| Redux, MobX, state library berat | Tidak perlu |
| GraphQL | REST cukup |
| Aplikasi mobile native | Di luar cakupan (web responsif) |
| Login mahasiswa (OAuth/SSO) | Cukup kode tiket |
| Layanan penyamaran data pihak ketiga | Data pribadi tidak boleh keluar |
| Framework UI berat (MUI, Ant Design, dsb.) tanpa persetujuan | Cukup Tailwind |

## 8. Versi terpasang (diisi agen/manusia saat tugas selesai)

| Komponen | Versi terpasang | Tanggal | Diisi oleh | Tugas |
|---|---|---|---|---|
| Python | | | | T-14 |
| FastAPI / Pydantic / SQLAlchemy / Alembic / psycopg | | | | T-14, T-15 |
| PostgreSQL (image) | | | | T-57 |
| SDK Gemini / OpenAI | | | | T-23.1, T-23.2 |
| Node.js / React / Vite / Tailwind / Recharts | | | | T-16 |
| Transformers / PyTorch / sentence-transformers | | | | T-20.1, T-34.1 |
| Model IndoBERT terpilih | | | | T-20.1 |
| Model embedding terpilih | | | | T-34.1 |
| Model LLM utama / cadangan | | | | T-03, T-31 |
| Pustaka JWT / hash / rate limit | | | | T-40, T-43.1 |

## 9. Teknologi → tugas

| Teknologi | Tugas utama |
|---|---|
| PostgreSQL + Alembic | T-57, T-15 |
| FastAPI + Pydantic | T-14, T-64, T-39, T-41.x |
| Penyedia LLM | T-03, T-23.x, T-25.x, T-31 |
| sentence-transformers | T-34.x, T-35.x |
| scikit-learn, pandas | T-18, T-19, T-21, T-29 |
| Transformers + PyTorch + Local GPU RTX 4060 | T-20.x |
| React + Tailwind + Vite | T-16, T-74, T-44.x, T-45, T-46, T-47.x |
| Recharts | T-48.1 |
| Vitest/Testing Library | semua tugas frontend |
| GitHub Actions | T-59 |
| Docker Compose | T-57 |
