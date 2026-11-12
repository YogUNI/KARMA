# 13 — Setup Lingkungan dan Perintah

## 1. Prasyarat

| Alat | Versi | Catatan |
|---|---|---|
| Python | 3.11+ | `python --version` |
| Node.js | LTS | `node --version` |
| Git | terbaru | |
| **PostgreSQL** | 16+ | Lewat Docker Compose (disarankan) **atau** instalasi native |
| Docker Desktop / Docker Engine | terbaru | Hanya untuk menjalankan PostgreSQL lokal (opsional jika pakai instalasi native) |
| Antigravity | terbaru | cek dokumentasi untuk cara membaca aturan proyek |
| Akun & Hardware | GitHub, Google AI Studio (Gemini), opsional OpenAI/DeepSeek, Dedicated GPU Laptop (RTX 4060) | batas gratis API bisa berubah, cek dokumentasi resmi |

## 2. Setup pertama kali

```bash
git clone <url-repo> karma && cd karma
cp .env.example .env          # lalu isi nilai SENDIRI (password DB, API key, JWT_SECRET). Jangan commit.

# --- Database PostgreSQL (opsi A: Docker Compose, disarankan) ---
docker compose up -d db       # membuat database `karma` dan `karma_test` pada start pertama
docker compose ps             # tunggu status "healthy"

# --- Database PostgreSQL (opsi B: instalasi native) ---
# Buat role dan dua database sendiri, contoh (di psql sebagai superuser):
#   CREATE ROLE karma LOGIN PASSWORD '<isi-sendiri>';
#   CREATE DATABASE karma OWNER karma;
#   CREATE DATABASE karma_test OWNER karma;
# Lalu samakan DATABASE_URL dan TEST_DATABASE_URL di .env.

# --- Backend ---
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head          # membuat tabel di database `karma`
python ../scripts/create_admin.py --email admin@example.com   # kata sandi diminta interaktif
uvicorn app.main:app --reload  # http://localhost:8000/docs

# --- Frontend (terminal lain) ---
cd frontend
npm install
cp .env.example .env           # VITE_API_URL=http://localhost:8000
npm run dev                    # http://localhost:5173
```

ML (dieksekusi langsung di hardware lokal developer; GPU NVIDIA RTX 4060 8GB + Intel Core i7 via Antigravity IDE per ADR-017):
```bash
pip install -r requirements-ml.txt
pip install accelerate
```

Catatan password: jika password DB mengandung karakter khusus (`@`, `:`, `/`, `#`), **URL-encode** di `DATABASE_URL`, atau pakai password alfanumerik.

## 3. `docker-compose.yml` (hanya database, aplikasi dijalankan manual)

File sudah disediakan di root repo. Inti isinya:
- Image `postgres:16`, container `karma-db`
- Environment dari `.env`: `POSTGRES_USER`, `POSTGRES_PASSWORD` (wajib diisi), `POSTGRES_DB`
- Port hanya dibuka ke localhost: `127.0.0.1:5432:5432`
- Volume bernama `karma_pgdata` (data bertahan antar restart)
- `scripts/db/init-test-db.sql` otomatis membuat database `karma_test` pada inisialisasi pertama
- Healthcheck `pg_isready`

Perintah umum:

| Tujuan | Perintah |
|---|---|
| Nyalakan DB | `docker compose up -d db` |
| Matikan (data tetap) | `docker compose stop db` |
| Lihat log | `docker compose logs -f db` |
| Masuk psql | `docker compose exec db psql -U karma -d karma` |
| **Hapus semua data DB (destruktif)** | `docker compose down -v` — hanya manusia, dengan sengaja |

## 4. Variabel lingkungan (`.env.example` — tanpa nilai rahasia)

```env
# --- Database (PostgreSQL) ---
POSTGRES_USER=karma
# isi sendiri, jangan commit
POSTGRES_PASSWORD=
POSTGRES_DB=karma
DATABASE_URL=postgresql+psycopg://karma:GANTI_PASSWORD@localhost:5432/karma
TEST_DATABASE_URL=postgresql+psycopg://karma:GANTI_PASSWORD@localhost:5432/karma_test
DB_POOL_SIZE=5

# --- LLM ---
# gemini | openai | deepseek
LLM_PROVIDER=gemini
# isi nama model dari dokumentasi penyedia
LLM_MODEL=
# opsional
LLM_FALLBACK_PROVIDER=
LLM_FALLBACK_MODEL=
GEMINI_API_KEY=
OPENAI_API_KEY=
DEEPSEEK_API_KEY=
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=1024
LLM_TIMEOUT_SECONDS=30
LLM_DAILY_LIMIT=500
LLM_CACHE_DIR=.cache/llm
# tarif untuk perkiraan biaya (per 1 juta token), isi dari halaman harga penyedia
PRICE_IN_PER_M=
PRICE_OUT_PER_M=

# --- Pipeline ---
PROMPT_VERSION=v1
FEWSHOT_VERSION=v1
CONFIDENCE_THRESHOLD=0.6
# nama model sentence-transformers multibahasa
EMBEDDING_MODEL=
DUP_THRESHOLD_HIGH=0.85
DUP_THRESHOLD_LOW=0.70

# --- App ---
# string acak panjang
JWT_SECRET=
ACCESS_TOKEN_MINUTES=60
ALLOWED_ORIGINS=http://localhost:5173
RATE_LIMIT_COMPLAINTS=5/minute
RATE_LIMIT_LOGIN=10/minute
# untuk mengenkripsi kontak opsional
CONTACT_ENCRYPTION_KEY=
```

Aturan: nilai default `DUP_THRESHOLD_*`/`CONFIDENCE_THRESHOLD` hanya titik awal; nilai final dipilih dari data val dan dicatat di `15_DECISIONS_AND_GLOSSARY.md`. Nama model tidak di-hardcode; catat nama model pada tiap hasil eksperimen. `DATABASE_URL` dan `POSTGRES_*` harus konsisten.

## 5. Perintah sehari-hari

| Tujuan | Perintah | Lokasi |
|---|---|---|
| Nyalakan database | `docker compose up -d db` | root |
| Jalankan backend | `python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload` (standar KARMA port 8001, atau port 8000 dengan set `VITE_BACKEND_URL`) | `backend/` |
| Tes backend (butuh DB nyala) | `pytest -q` | `backend/` |
| Cakupan | `pytest --cov=app -q` | `backend/` |
| Migrasi baru | `alembic revision --autogenerate -m "pesan"` lalu **periksa isinya** dan `alembic upgrade head` | `backend/` |
| Lihat versi migrasi | `alembic current` / `alembic history` | `backend/` |
| Rollback satu langkah | `alembic downgrade -1` (hanya pada DB `karma_test`/dev dengan sengaja) | `backend/` |
| Cadangan data demo | `pg_dump -Fc -U karma karma > backups/karma.dump` | root |
| Format Python | `black . && ruff check .` | root |
| Jalankan frontend | `npm run dev` | `frontend/` |
| Tes frontend | `npm run test` | `frontend/` |
| Lint frontend | `npm run lint` | `frontend/` |
| Seed demo | `python scripts/seed_demo.py` (`--reset` hanya atas konfirmasi manusia) | root |
| Buat admin | `python scripts/create_admin.py --email ...` | root |
| Baseline | `python ml/baseline/run_baseline.py --split val` | root |
| Evaluasi LLM (val) | `python ml/llm_eval/run_llm_eval.py --split val --prompt v1` | root |
| Evaluasi akhir (test) | `python ml/llm_eval/run_llm_eval.py --split test --final ...` | root, **hanya atas permintaan eksplisit** |
| Laporan hasil | `python ml/eval/report.py` | root |
| Ekspor hasil untuk UI | `python scripts/export_results.py` | root |

## 6. `.gitignore` minimal

```
.env
.venv/
node_modules/
__pycache__/
*.pyc
*.dump
backups/
pgdata/
.cache/
data/raw/
data/splits/test_locked/   # opsional: jika test tidak ingin masuk Git publik
experiments/results/*.tmp
*.ipynb_checkpoints
dist/
```
Catatan: data uji **boleh** di Git privat agar tim punya versi sama; yang penting hash tercatat dan akses dibatasi. Putuskan bersama dan catat di ADR.

## 7. Pelatihan Lokal GPU (Fine-Tuning IndoBERT pada NVIDIA GeForce RTX 4060)

Per ADR-017, seluruh pelatihan ML/DL dieksekusi mandiri pada GPU/CPU lokal laptop developer (Axioo Pongo) via Antigravity IDE:
1. GPU Hardware: NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, CUDA 12.8, Tensor Cores Ada Lovelace).
2. CPU Hardware: 12th Gen Intel Core i7-12650H (10 Cores, 16 Threads).
3. Buka notebook `notebooks/indobert_local_gpu.ipynb` atau jalankan skrip `python ml/indobert/train.py`.
4. Pelatihan memanfaatkan PyTorch dengan `device = "cuda"`, mixed precision `fp16=True`, batch size 16-32.
5. Bobot model tersimpan di folder lokal `ml/indobert/weights/` (diabaikan oleh Git via `.gitignore`).
6. Metrik validasi tersimpan otomatis ke `experiments/results/indobert_val.json`.
*Catatan: Google Colab dinonaktifkan sebagai ketergantungan utama dan hanya berstatus cadangan darurat.*

## 8. Troubleshooting setup

| Gejala | Tindakan |
|---|---|
| `ModuleNotFoundError` | Aktifkan venv dan `pip install -r requirements.txt` |
| `connection refused` ke PostgreSQL | `docker compose ps`; pastikan `db` healthy dan port 5432 tidak dipakai instalasi PostgreSQL lain |
| `password authentication failed` | `POSTGRES_PASSWORD` dan password di `DATABASE_URL` harus sama. Jika volume sudah terbentuk dengan password lama, mengubah `.env` tidak mengubah password di volume (ubah lewat `ALTER ROLE` atau hapus volume secara sengaja) |
| `database "karma_test" does not exist` | Init script hanya jalan saat volume baru. Buat manual: `docker compose exec db psql -U karma -d karma -c "CREATE DATABASE karma_test;"` |
| Tes menolak berjalan | Pengaman: nama database uji harus berakhiran `_test`. Periksa `TEST_DATABASE_URL` |
| `alembic` tidak menemukan model | Pastikan `db/models.py` diimpor di `alembic/env.py` |
| Migrasi autogenerate kosong/aneh | Pastikan `target_metadata` benar dan DB dalam kondisi `alembic upgrade head` sebelum membuat revisi baru |
| CORS error | `ALLOWED_ORIGINS` harus sama persis dengan asal frontend |
| 401 terus-menerus | Token kedaluwarsa; login ulang; cek jam sistem |
| Model embedding lambat unduh | Unduh sekali; simpan cache Hugging Face |
| 429 dari LLM | Aktifkan cache, kurangi paralelisme, turunkan `LLM_DAILY_LIMIT`, ganti penyedia cadangan |

## 9. Catatan untuk Windows (PowerShell) dan WSL2

Perintah di dokumen ini ditulis gaya bash. Jika memakai **Windows**, pilihannya: (a) **WSL2 + Ubuntu** (paling mirip, disarankan untuk backend/ML) atau (b) **PowerShell**. Padanan di PowerShell:

| Tujuan | bash | PowerShell |
|---|---|---|
| Salin `.env` | `cp .env.example .env` | `Copy-Item .env.example .env` |
| Buat venv | `python -m venv .venv` | `python -m venv .venv` |
| Aktifkan venv | `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |
| Gabung perintah | `a && b` | PowerShell 7: `a && b`; Windows PowerShell 5: jalankan per baris atau `a; b` |
| Pindah folder sementara | `(cd backend && cmd)` | `Push-Location backend; cmd; Pop-Location` |
| Lihat variabel | `echo $VAR` | `$env:VAR` |
| Hapus berkas | `rm file` | `Remove-Item file` |

Hal lain:
- Jika aktivasi venv diblokir: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (sekali, sesuai kebijakan komputer kalian).
- Akhir baris (CRLF/LF): sepakati satu pengaturan, mis. `git config core.autocrlf input` atau tambahkan `.gitattributes` dengan `* text=auto`, supaya diff tidak penuh perubahan baris.
- Docker Desktop di Windows memakai WSL2 sebagai backend; pastikan virtualisasi aktif.
- Path memakai `\` di Windows, tetapi `/` di Git dan dokumen; skrip Python sebaiknya memakai `pathlib`.
- Agen Antigravity menjalankan perintah di terminal yang sama dengan kalian; sebutkan di Prompt 2 jika memakai PowerShell/WSL2 agar perintahnya sesuai.

