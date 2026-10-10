# Rule 03 — Backend dan Python (aktifkan: Glob `backend/**`, `ml/**`, `scripts/**`)

## Stack dan gaya
- Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.x (`Mapped[...]`), Alembic, pytest, httpx.
- Format `black` (100 kolom), lint `ruff`. Type hints di fungsi publik. Docstring singkat.
- Konfigurasi hanya lewat `core/config.py` (pydantic-settings). Tidak memanggil `os.environ` di tempat lain.
- Logging dengan `logging`; tidak ada `print` debug; jangan log teks keluhan.

## Integrasi pihak ketiga (wajib)
- Sebelum menulis integrasi penyedia LLM, Hugging Face, driver DB, atau pustaka lain: **baca dokumentasi resmi versi yang akan dipasang** (jangan mengandalkan ingatan). Catat versi di `docs/20 §8`.
- Teknologi baru di luar `docs/20` = pemicu MERAH.

## Arsitektur (wajib)
- Router TIPIS: validasi → panggil service → respons. Tidak ada logika NLP di router.
- `analyzer.py` BEBAS DB (dipakai skrip evaluasi). Hanya `pipeline.py` yang merangkai modul dan menyimpan ke DB.
- LLM diakses hanya lewat `services/llm_provider.py` (abstraksi + cache + retry). Jangan memanggil SDK penyedia langsung dari modul lain.
- Nama model dan penyedia dari env. Jangan hardcode nama model.
- Dependency injection untuk provider/session agar mudah di-mock.

## Perilaku wajib
- Penyamaran gagal → hentikan, jangan panggil LLM.
- LLM gagal/timeout/JSON rusak → retry terbatas → simpan keluhan dengan `needs_human_review=true`. Endpoint kirim keluhan tidak boleh 500 karena LLM.
- KSJ ⇒ `sensitive=true` dan `needs_human_review=true` dipaksa di kode.
- `evidence_span` harus substring teks (normalisasi spasi/huruf) → jika tidak, `evidence_ok=false`.
- Error ke klien memakai format seragam (lihat `docs/05_API_SPEC.md`).
- Endpoint admin selalu dengan dependency autentikasi. Endpoint publik punya rate limit.

## Database (PostgreSQL)
- Hanya PostgreSQL (psycopg v3, URL `postgresql+psycopg://`). Tidak ada SQLite, termasuk di tes.
- Query berparameter (SQLAlchemy). Dilarang SQL dari f-string/format.
- Tipe: `jsonb`, `timestamptz`, `real[]` untuk embedding, enum = `varchar` + `CHECK`. Pakai `naming_convention`.
- Jangan menjalankan `DROP`/`TRUNCATE`/`DELETE` massal, `alembic downgrade`, atau `docker compose down -v` pada database `karma`. Hanya pada `karma_test`.
- Kredensial DB hanya dari env; tidak di `alembic.ini` atau `docker-compose.yml`.
- Perubahan skema = revisi Alembic baru. Jangan edit revisi lama.
- Ikuti `docs/04_DATABASE_SCHEMA.md` (nama tabel/kolom/enum).

## Tes
- Tiap modul penting punya tes. LLM selalu `MockProvider`. DB tes = PostgreSQL `karma_test` (`TEST_DATABASE_URL`); `conftest.py` menolak berjalan jika nama DB tidak berakhiran `_test`. Tes butuh `docker compose up -d db`.
- Tes tidak boleh memanggil jaringan.

## Dependensi
- Versi dikunci di `requirements.txt`. `requirements-ml.txt` terpisah untuk torch/transformers.
- Tambah dependensi hanya setelah disebut di rencana.

## Skrip ML
- Logika di modul yang dapat diuji; skrip pakai `argparse`; seed tetap; tulis hasil ke `experiments/results/`.
- Skrip evaluasi tidak membuka test tanpa `--final`.
