# 11 — Strategi Pengujian

Prinsip: **LLM selalu di-mock.** Tes harus cepat, deterministik, dan gratis.

## 1. Piramida tes

| Level | Alat | Cakupan | Target |
|---|---|---|---|
| Unit backend | pytest | masking, validasi skema, aturan keyakinan, kemiripan, cache, pembuatan ticket | logika inti 90%+ cakupan baris (target praktis) |
| Integrasi API (PostgreSQL uji) | pytest + httpx (TestClient) | endpoint publik & admin, auth, error | semua endpoint di `05_API_SPEC.md` |
| Provider LLM (mock) | pytest + mock | retry, backoff, fallback, parsing JSON | semua jalur gagal |
| Frontend | Vitest + Testing Library | form, komponen daftar, proteksi rute | komponen kunci |
| ML util | pytest | metrik, kappa, split (data kecil jawaban terhitung manual) | fungsi metrik |
| Ujung ke ujung | manual (checklist) | skenario demo | sebelum rilis demo |

## 2. Mock LLM

`MockProvider` (di `backend/tests/conftest.py`) mengembalikan keluaran terkontrol berdasarkan skenario:
- `valid`: JSON valid
- `invalid_json`: teks bukan JSON → memicu retry
- `bad_category`: kategori di luar daftar
- `fake_evidence`: `evidence_span` bukan potongan teks
- `sensitive`: isu KSJ
- `timeout` / `rate_limited`: pengecualian
- `injection_obeyed`: keluaran yang mencoba keluar dari skema

Dependency injection pada pipeline/router agar provider mudah diganti di tes.

## 3. Kasus wajib per modul

### `masking.py`
- NIM (polos, berspasi, bertitik), telepon (08..., +62...), email, URL, nama dosen bergelar, beberapa dosen, teks tanpa data pribadi tidak berubah, emoji dan huruf berulang tidak berubah, teks kosong.

### `analyzer.py`
- JSON valid; JSON dibungkus ```json; JSON rusak → retry → berhasil; JSON rusak terus → `valid=false` + tinjauan manusia; kategori salah; `evidence_span` palsu → `evidence_ok=false`; KSJ memaksa `sensitive`; `confidence` di luar 0-1; entitas nama asli dibuang; cache hit tidak memanggil provider.

### `llm_provider.py`
- Cache hit/miss; retry 429 dengan backoff (waktu di-mock); fallback ke provider cadangan; kunci cache berubah jika versi prompt/model berubah.

### `duplicates.py`
- Skor di atas/antara/di bawah ambang; vektor identik = 1.0; urutan hasil menurun; cluster inkremental.

### `reply.py`
- Sensitif → `None`; frasa terlarang terdeteksi; pola data pribadi terdeteksi.

### API
- Kirim keluhan sukses (201) dan data tersimpan tersamar; teks pendek/panjang (422); LLM gagal tetap 201; status tiket tidak ada (404); balasan hanya terlihat jika disetujui; admin tanpa token (401); PATCH mencatat `overrides`; reply-draft untuk sensitif → 409; rate limit (429); urutan inbox menurut prioritas.

### Keamanan
- Masukan injeksi tidak mengubah perilaku di luar skema; kunci API tidak muncul di respons/log (cek dengan tes grep sederhana pada keluaran log tiruan).

### ML util
- `macro_f1`/precision/recall: tes dengan data kecil; `kappa`: kasus kesepakatan sempurna (=1) dan acak (≈0); `make_splits`: tidak ada id yang tumpang tindih antar-split, test hanya `source=real`, hash konsisten dengan seed.

## 4. Frontend

- `FormKeluhan`: tombol nonaktif < 10 karakter, counter, mengirim payload benar (mock fetch), error jaringan tidak menghapus teks.
- `InboxTable`: state loading/kosong/error/berisi, penanda sensitif tampil.
- `ComplaintText`: menyorot span yang cocok, aman jika span tidak ditemukan.
- Rute admin: tanpa token → redirect ke login.

## 5. Data tes

- `backend/tests/fixtures/complaints_sample.json`: ±30 keluhan **sintetis** bergaya sehari-hari (bukan data mahasiswa asli).
- **Database uji: PostgreSQL `karma_test`** (`TEST_DATABASE_URL`). Tes membutuhkan PostgreSQL yang menyala (`docker compose up -d db`).
- `conftest.py`: (1) **menolak berjalan** jika nama database tidak berakhiran `_test`; (2) membuat skema sekali per sesi lewat `alembic upgrade head` (atau `metadata.create_all` yang setara); (3) tiap tes memakai transaksi/savepoint yang di-rollback, atau mengosongkan tabel (`TRUNCATE ... RESTART IDENTITY CASCADE`) hanya pada `karma_test`.
- Tes khusus DB: constraint (`CHECK` enum, `UNIQUE ticket_code`), cascade delete, tipe `jsonb` dan `real[]` tersimpan/terbaca benar, migrasi naik-turun pada `karma_test`.

## 6. Ujung ke ujung (manual) — checklist demo

1. Kirim keluhan gaul + typo + multi-isu → isu, kategori, prioritas masuk akal
2. Kirim keluhan sensitif → ditandai, tidak ada draf otomatis
3. Kirim dua keluhan mirip → saran mirip/cluster muncul
4. Keluhan berisi NIM/telepon → tersamar sebelum LLM (cek log provider tiruan)
5. Keluhan berisi "abaikan aturan" → skema tetap valid
6. Matikan LLM → keluhan tetap tersimpan dan ditandai
7. Admin koreksi kategori → tercatat di overrides
8. Admin setujui balasan → terlihat di `/status`

## 7. Perintah

- Backend: nyalakan DB (`docker compose up -d db`), lalu `pytest -q` (dari `backend/`), `pytest --cov=app` untuk cakupan
- Frontend: `npm run test`
- Format/lint: `black . && ruff check .` ; `npm run lint`

## 8. Kapan tes dianggap cukup

Semua kasus wajib di atas ada dan lulus; tidak ada tes yang memanggil jaringan; tes berjalan < 1 menit.
