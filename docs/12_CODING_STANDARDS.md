# 12 — Standar Kode dan Git

## 1. Umum

- Bahasa identifier: Inggris. Komentar, docstring ringkas, dan pesan ke pengguna: Indonesia.
- Fungsi kecil, satu tanggung jawab. Hindari file > 300 baris tanpa alasan.
- Jangan membuat abstraksi berlebihan. Mulai sederhana; tambah abstraksi saat benar-benar berulang.
- Tidak ada "magic number": taruh di konfigurasi atau konstanta bernama.
- Tidak ada kode mati, `print` debug, atau komentar `TODO` tanpa nomor tugas (`TODO(T-xx)`).

## 2. Python

- Python 3.11+. Type hints di semua fungsi publik. Pydantic v2 untuk skema; SQLAlchemy 2.x gaya `Mapped[...]`.
- Format: `black` (line length 100); lint: `ruff` (aturan default + `I` impor terurut). Tidak ada impor bintang.
- Penamaan: `snake_case` fungsi/variabel, `PascalCase` kelas, `UPPER_SNAKE` konstanta.
- Konfigurasi hanya lewat `core/config.py` (`pydantic-settings`). Jangan memanggil `os.environ` di tempat lain.
- Logging: modul `logging`, bukan `print`. Jangan log teks keluhan penuh; log `complaint_id`, panjang teks, durasi, provider.
- Error: exception khusus (`LLMError`, `ValidationFailed`, `MaskingError`); router menerjemahkannya ke respons seragam.
- Async: gunakan sinkron kecuali ada alasan jelas; hindari mencampur sync/async sembarangan. Pemanggilan blocking di handler async dibungkus thread pool.
- Reprodusibilitas ML: seed tetap (`random`, `numpy`, `torch`), simpan seed di hasil.
- Database: SQLAlchemy 2.x gaya `Mapped[...]`, driver `psycopg[binary]` (v3), URL `postgresql+psycopg://`. Query berparameter, tanpa f-string SQL. Skema hanya lewat Alembic. Pakai `naming_convention`. Enum sebagai `varchar` + `CHECK`. Sesi per request via dependency.
- Dependensi: `requirements.txt` dengan versi terkunci (`==`). Pisahkan `requirements-ml.txt` (torch, transformers) agar backend ringan.

### Pola router tipis

```python
@router.post("/complaints", status_code=201)
def create_complaint(payload: ComplaintCreate, svc: PipelineService = Depends(get_pipeline)):
    ticket = svc.process(payload)
    return {"ticket_code": ticket}
```
Logika NLP tidak boleh di router.

## 3. JavaScript/React

- Komponen fungsional + hooks. File `PascalCase.jsx` untuk komponen, `camelCase.js` untuk util.
- ESLint + Prettier. Tidak ada `console.log` tertinggal.
- Semua request lewat `lib/api.js`. Tidak ada `fetch` tersebar di komponen.
- Tailwind: kelas utilitas; ekstrak komponen bila pola berulang. Tidak ada CSS inline berlebihan.
- State sederhana dulu (`useState`/`useReducer`/context); tambah library state hanya dengan persetujuan.
- Aksesibilitas dasar (label, aria-live, fokus).

## 4. Notebook dan skrip ML

- Logika di `.py` yang dapat diuji; notebook hanya memanggil dan menampilkan.
- Skrip menerima argumen CLI (`argparse`), mencetak ringkasan, dan menulis hasil ke `experiments/results/`.
- Skrip evaluasi tidak boleh membuka test kecuali `--final`.
- Jangan commit output notebook berukuran besar (bersihkan output) dan bobot model.

## 5. Git

- Cabang: `main` (stabil, selalu hijau), `feat/<nama>`, `fix/<nama>`, `exp/<nama>`, `docs/<nama>`.
- Commit: `feat:`, `fix:`, `exp:`, `docs:`, `test:`, `refactor:`, `chore:` + kalimat singkat imperatif. Satu perubahan logis per commit.
- Pull request: kecil (< 400 baris bila bisa), deskripsi memakai templat (`.github/pull_request_template.md`): tugas, cara uji, dokumen terdampak, **yang perlu disesuaikan orang lain**. CI hijau wajib. **Merge sendiri (Squash) boleh untuk area milik sendiri**; perubahan **kontrak** dan area bersama butuh persetujuan bertiga (`docs/19`).
- Jangan commit: `.env`, `data/raw/`, dump database (`*.dump`, `backups/`), cache LLM, bobot model, `node_modules`, `.venv`.
- Tag: `data-v1`, `eval-final`, `v1.0-demo`.
- Konflik file: satu orang satu area (`docs/19 §2`); perubahan di area orang lain lewat PR atau diminta ke pemiliknya.
- Alur harian dan perintah Git lengkap: `docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md`.
- Jangan `git push --force` ke `main`.

## 6. Review (daftar periksa peninjau)

1. Sesuai spesifikasi di docs? Dokumen ikut diperbarui?
2. Ada tes? LLM di-mock?
3. Ada rahasia, data pribadi, teks keluhan di log?
4. Menyentuh data uji?
5. Perubahan di luar lingkup?
6. Nama dan struktur sesuai konvensi?
7. Penanganan error dan kasus batas?
8. Angka eksperimen berasal dari berkas hasil?

## 7. Dokumentasi di kode

- Docstring singkat untuk fungsi publik (apa, parameter penting, apa yang dikembalikan, kapan error).
- Komentar menjelaskan **kenapa**, bukan **apa**.
- README per folder besar (ml/, backend/, frontend/) berisi cara pakai.
