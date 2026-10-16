# 03 — Arsitektur

## 1. Komponen

| Komponen | Tanggung jawab | Teknologi | Lokasi |
|---|---|---|---|
| Frontend web | Formulir, status tiket, dashboard admin | React (Vite), Tailwind, Recharts | `frontend/` |
| Backend API | Terima keluhan, jalankan pipeline, auth admin, data dashboard | FastAPI, Pydantic v2, SQLAlchemy 2.x | `backend/app/` |
| Layanan LLM | Satu antarmuka untuk Gemini/OpenAI/DeepSeek + cache + retry | modul `services/llm_provider.py` | `backend/app/services/` |
| Layanan embedding | Teks → vektor (lokal) untuk deteksi mirip | sentence-transformers (multibahasa) | `services/embeddings.py` |
| Basis data | Keluhan tersamar, analisis, embedding, balasan, audit | **PostgreSQL 16+** (lokal via Docker Compose), SQLAlchemy 2.x + psycopg 3, Alembic | `backend/app/db/` |
| Paket ML | Data, baseline, IndoBERT, evaluasi LLM, metrik | pandas, scikit-learn, transformers | `ml/` |
| Prompt | Prompt LLM bertingkat versi | file teks/JSON | `prompts/` |

## 2. Diagram alur (teks)

```
Mahasiswa ──POST /api/complaints──▶ Backend
                                     │ 1. validasi + buat ticket_code
                                     │ 2. masking.py  → teks tersamar (+ peta penggantian di memori)
                                     │ 3. analyzer.py → LLM (via llm_provider, cache) → JSON → validasi Pydantic → retry ≤2
                                     │ 4. embeddings.py → vektor → duplicates.py → saran mirip/cluster
                                     │ 5. reply.py (jika tidak sensitif) → draf
                                     │ 6. simpan ke DB (hanya teks tersamar)
                                     ▼
                                   {ticket_code}

Admin ──JWT──▶ GET /api/admin/... ──▶ inbox / detail / koreksi / setujui balasan
Mahasiswa ──GET /api/complaints/{ticket}/status──▶ status + balasan yang disetujui
```

## 3. Struktur repositori (kontrak)

```
karma/
  AGENTS.md  README.md  START_HERE.md  .gitignore  .env.example
  docker-compose.yml        # hanya PostgreSQL untuk dev
  .agents/rules/*.md  .agents/workflows/*.md
  docs/*.md
  prompts/
    analyze_v1.txt  reply_v1.txt  fewshot_v1.json
  data/
    biro/                   # 11 file CSV terdedikasi per biro UMB (2.500+ baris/file)
    dictionaries/           # kamus slang, singkatan chat WA, aturan morfologi
    jsonl/                  # dataset fine-tuning format JSONL (train & val)
    raw/                    # TIDAK masuk Git
    labeled/                # complaints_labeled.csv (tanpa data pribadi)
    splits/
      train.csv  val.csv
      test_locked/test.csv  # DIKUNCI (SHA-256)
  ml/
    baseline/  indobert/  llm_eval/  eval/  topic_modeling/  utils/
  experiments/results/      # JSON/CSV/PNG hasil (sumber semua angka)
  backend/
    app/
      main.py
      api/        {public.py, auth.py, admin.py, admin_complaints.py, chat.py, deps.py}
      core/       {config.py, security.py, logging.py, ratelimit.py}
      db/         {base.py, session.py, models.py}
      knowledge_base/ # 10 bank SOP resmi unit UMB untuk RAG
      schemas/    {complaint.py, analysis.py, admin.py, chat.py, common.py}
      services/   {llm_provider.py, analyzer.py, masking.py, embeddings.py, duplicates.py, reply.py, rag_service.py, chat_service.py, pipeline.py, stats.py}
    alembic/  alembic.ini
    tests/        {conftest.py, test_*.py}
    requirements.txt
  frontend/
    src/
      pages/  components/  lib/  hooks/
    package.json  vite.config.js  tailwind.config.js
  scripts/       {create_admin.py, seed_demo.py, export_results.py, db/init-test-db.sql}
```

## 4. Tanggung jawab modul backend

| Modul | Fungsi murni? | Boleh akses DB? | Catatan |
|---|---|---|---|
| `masking.py` | Ya | Tidak | Mengembalikan `(teks_tersamar, peta)`. Wajib dites |
| `llm_provider.py` | Tidak (jaringan) | Tidak | Hanya I/O ke API + cache + retry |
| `analyzer.py` | Hampir (memanggil provider) | **Tidak** | Dipakai juga oleh skrip evaluasi |
| `embeddings.py` | Ya (model lokal) | Tidak | Muat model sekali (singleton) |
| `duplicates.py` | Ya | Tidak | Menerima vektor, mengembalikan skor |
| `reply.py` | Hampir | Tidak | Menolak sensitif |
| `pipeline.py` | Tidak | **Ya** | Orkestrasi: satu-satunya yang merangkai modul + menyimpan |
| `api/*` | Tidak | Via dependency | Tipis: validasi → panggil service → respons |

Aturan: **logika NLP tidak boleh ada di router.** Router tipis, service tebal, `analyzer` bebas DB agar bisa dipakai skrip evaluasi.

## 5. Keputusan arsitektur

| Keputusan | Pilihan | Alasan |
|---|---|---|
| Eksekusi pipeline | Sinkron dulu, `BackgroundTasks` bila > 15 dtk | Sederhana, cukup untuk demo |
| Embedding | Model lokal | Hemat kuota API, tidak kirim data keluar |
| Basis data | PostgreSQL (bukan SQLite) | Dekat dengan lingkungan nyata; JSONB, constraint, transaksi kuat; dipakai juga di tes |
| Penyimpanan embedding | Kolom `real[]` di PostgreSQL, kemiripan dihitung di Python | Skala kecil; pgvector di luar cakupan |
| Autentikasi | JWT admin; mahasiswa tanpa akun | Kurangi friksi |
| Format keluaran LLM | JSON + validasi Pydantic | Dapat diuji, dapat dievaluasi |
| Penyedia LLM | Abstraksi + konfigurasi | Perbandingan antar-penyedia dan cadangan |
| Cache LLM | Disk (hash dari provider+model+prompt_version+parameter+teks) | Eksperimen berulang tanpa biaya |
| Migrasi DB | Alembic (satu-satunya cara mengubah skema) | Skema terlacak dan dapat direproduksi |
| Frontend ↔ backend | REST JSON | Sederhana |

## 6. Konfigurasi

Semua konfigurasi dari env (lihat `13_ENV_AND_SETUP.md`). Tidak ada nilai rahasia atau nama model yang di-hardcode.

## 7. Penanganan kegagalan (ringkas)

| Kegagalan | Perilaku |
|---|---|
| LLM timeout / 429 / 5xx | Retry backoff; lalu penyedia cadangan (bila dikonfigurasi); lalu simpan keluhan, `needs_human_review=true` |
| JSON tidak valid | Retry ≤ 2 dengan pesan perbaikan; lalu tandai tinjauan manusia |
| Embedding gagal | Lewati deteksi mirip, catat peringatan |
| Penyamaran gagal | **Hentikan**, jangan kirim ke LLM; simpan dengan status tinjauan manusia |
| DB error / koneksi putus | 500 dengan pesan umum, log detail tanpa teks keluhan; `pool_pre_ping` memulihkan koneksi basi; transaksi di-rollback |
