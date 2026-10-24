# 19 — Peran Tim dan Alur Git

Dokumen ini menjawab dua hal: **siapa mengerjakan bidang apa** dan **bagaimana tiga orang (dan tiga agen AI) bekerja di satu repositori tanpa saling merusak**. Daftar tugas rinci per orang: `docs/14_ROADMAP_TASKS.md §6b`.

## 1. Peran

| Orang | Peran | Tanggung jawab utama |
|---|---|---|
| **Yoga** | **Fullstack Lead (aplikasi)** | Frontend React; endpoint API (publik, admin, statistik) dan login admin; integrasi frontend-backend; skrip dan rekaman demo; README; koordinasi tim dan papan tugas; Bab 1 dan 6 laporan |
| **Haikal** | **Data dan ML Engineer** | Google Form, pengumpulan, pembersihan, pelabelan, kappa, split, audit dataset; data sintetis; baseline TF-IDF, IndoBERT, metrik, laporan hasil; skrip evaluasi LLM; embedding dan deteksi duplikat; utilitas data (seed, retensi, enkripsi kontak); Bab 3 dan Bab 5 laporan |
| **Lukman** | **NLP/LLM Engineer + Platform/QA** | Masking; penyedia LLM (cache, retry, fallback); prompt, analyzer, validator, ambang keyakinan; tes prompt injection; draf balasan/RAG; database, migrasi, orkestrasi pipeline; CI; keamanan; sinkron dokumentasi; Bab 2 dan 4 laporan |

Semua orang ikut: pelabelan data, tinjauan bersama, penilaian manusia, analisis kesalahan, bug bash, latihan demo, dan penulisan laporan bab hasil.

### Pengganti jika berhalangan (backup)

| Jika tidak ada | Pengganti utama | Catatan |
|---|---|---|
| Yoga | Lukman untuk API/auth; Haikal untuk tampilan sederhana | Frontend adalah titik tunggal paling rawan; hindari absen panjang di minggu 3-8 |
| Haikal | Lukman untuk evaluasi LLM; Yoga untuk pelabelan | Pelabelan harus tetap berjalan; jangan menunda M1 |
| Lukman | Yoga untuk database/pipeline; Haikal untuk evaluasi | Mesin NLP paling sulit diganti; jadwalkan transfer pengetahuan di `docs/` |

## 2. Kepemilikan folder dan kontrak

| Folder / file | Pemilik | Aturan |
|---|---|---|
| `frontend/` | Yoga | Pemilik menyetujui sendiri (merge sendiri setelah CI hijau) |
| `backend/app/api/`, `scripts/` (demo) | Yoga | idem |
| `backend/app/services/`, `prompts/` | Lukman | idem |
| `backend/app/db/`, `backend/alembic/`, `docker-compose.yml`, `.github/` | Lukman | Perubahan skema DB = kontrak (lihat bawah) |
| `data/`, `ml/`, `experiments/` | Haikal | idem; `data/splits/test_locked/` tidak boleh disentuh siapa pun tanpa `--final` dan kesepakatan |
| `docs/` umum, `README.md`, `PROGRESS.md` | Semua | Perbarui baris tugas sendiri saja di `PROGRESS.md` |
| **Kontrak:** `docs/04`, `05`, `06`, `07`, `backend/app/schemas/`, `frontend/src/lib/constants.js`, taksonomi, skema JSON, enum, endpoint, tabel | **Bertiga** | PR berlabel `kontrak`, disetujui ketiganya, dokumen diperbarui di PR yang sama, dicatat sebagai ADR di `docs/15` |
| `AGENTS.md`, `.agents/`, `docs/16`, `docs/17` | Bertiga | Perubahan aturan agen disepakati bersama |

`.github/CODEOWNERS` meminta tinjauan pemilik secara otomatis (permintaan, bukan penghalang). **Ganti placeholder username GitHub** di file itu sebelum dipakai.

## 3. Alur harian (siklus tektokan)

### 3.1 Sebelum mulai kerja (pagi atau awal sesi)

```bash
git switch main
git pull --ff-only                  # ambil kode terbaru dari teman
# lalu cek apakah perlu menyesuaikan lingkungan lokal:
pip install -r backend/requirements.txt    # jika requirements berubah
npm --prefix frontend install               # jika package.json berubah
cd backend && alembic upgrade head && cd ..    # jika ada migrasi baru (sama di PowerShell 7; di Windows PowerShell 5 jalankan per baris)
docker compose up -d db                     # pastikan database menyala
```
Lalu baca `docs/PROGRESS.md` (baris tugas dan catatan terbaru) dan deskripsi PR yang baru ter-merge (bagian "Yang perlu disesuaikan").

### 3.2 Mengerjakan tugas

```bash
git switch main && git pull --ff-only
git switch -c feat/T-46-inbox        # satu cabang per sub-tugas
# kerja bareng Antigravity (Prompt 2), commit kecil dan sering:
git add -A
git commit -m "feat: inbox admin dengan filter (T-46)"
```

Selama bekerja lebih dari setengah hari, sinkronkan cabang dengan `main`:
```bash
git fetch origin
git rebase origin/main               # sesuaikan dengan kode terbaru
# bila ada konflik: selesaikan file per file, lalu `git add <file>` dan `git rebase --continue`
```
Jika cabang sudah pernah di-push, setelah rebase gunakan `git push --force-with-lease` (**hanya di cabang sendiri**).

### 3.3 Mengirim hasil

```bash
git push -u origin feat/T-46-inbox
```
Buka Pull Request ke `main` (templat otomatis muncul). Isi bagian **"Yang perlu disesuaikan orang lain"** dan tag orangnya. Tunggu CI hijau, lalu **Squash and merge** dan hapus cabang. Setelah merge, beri kabar singkat di grup chat: "PR #N sudah di main, perlu `alembic upgrade head`."

### 3.4 Setelah teman merge sesuatu yang memengaruhi kamu

```bash
git switch main && git pull --ff-only
git switch feat/T-xx-cabang-saya
git rebase main                       # atau: git merge main (jika kamu lebih nyaman)
# jalankan ulang tes kamu: pytest -q  /  npm run test
```
Jika yang berubah adalah kontrak (endpoint, skema, enum), ikuti PR-nya: perbarui kode milikmu yang memakainya, jangan menunggu orang lain "membereskan".

### 3.5 Kalau dua orang bergantung satu sama lain

- **Selalu bergantung pada kontrak (`docs/05`, `docs/06`, skema), bukan pada kode yang belum di-merge.** Frontend memakai mock API (T-75) sampai backend siap; analyzer memakai MockProvider.
- Jika tugasmu membutuhkan hasil yang belum ter-merge, jangan menyalin cabang orang lain. Tunggu merge, atau gunakan mock sesuai kontrak.

## 4. Aturan cabang, commit, PR

| Hal | Aturan |
|---|---|
| Cabang | `feat/T-xx-nama`, `fix/T-xx-nama`, `exp/nama`, `docs/nama`. Umur pendek (idealnya ≤ 2 hari). Satu orang satu cabang; **dua orang tidak berbagi cabang** |
| Commit | `feat:`, `fix:`, `exp:`, `docs:`, `test:`, `refactor:`, `chore:` + kalimat imperatif + nomor tugas |
| PR | Kecil (< ±400 baris bila bisa); satu tugas per PR; deskripsi memakai templat; CI hijau; tidak ada rahasia, data pribadi, atau data mentah |
| Merge | **Squash and merge** ke `main`. Merge sendiri boleh untuk area milik sendiri. Kontrak dan area bersama butuh persetujuan bertiga |
| `main` | Selalu hijau dan bisa dijalankan. Khusus **Yoga (Lead & Repo Owner)** diizinkan commit langsung per step setelah verifikasi/tes lulus; **Haikal & Lukman** wajib via branch fitur dan PR. Tidak ada force push |
| Konflik | Selesaikan di cabangmu (rebase), bukan di `main`. Jangan menimpa pekerjaan orang lain "supaya cepat" |
| Salah merge | `git revert` lewat PR baru. Jangan menulis ulang riwayat `main` |

## 5. File yang sering konflik dan cara menanganinya

| File | Penyebab | Cara |
|---|---|---|
| `docs/PROGRESS.md` | Semua mengubah | Ubah **hanya barismu**; commit kecil; jika konflik, ambil dua versi dan gabungkan baris |
| `backend/requirements.txt`, `frontend/package.json` | Tambah dependensi | Dependensi baru disebut di rencana dulu; setelah merge, yang lain menjalankan instalasi |
| Migrasi Alembic | Dua orang membuat revisi bersamaan | Hanya **Lukman** yang membuat revisi migrasi. Orang lain meminta perubahan skema lewat PR kontrak. Jika tetap terjadi dua head, selesaikan dengan `alembic merge` oleh Lukman |
| `frontend/src/lib/constants.js` | Kontrak | Hanya lewat PR `kontrak` |
| `docs/14`, `docs/18` | Pembaruan roadmap | Perubahan estimasi/jadwal didiskusikan di sinkronisasi mingguan, lalu satu orang yang mengedit |

## 6. Bekerja dengan Antigravity per orang

- Tiap orang menjalankan sesi Antigravity **di komputernya sendiri** dengan Prompt 2 dan menyebut **siapa dia** dan **fokus areanya** (lihat `START_HERE.md`). Agen hanya mengambil tugas milik orang itu (kolom Owner) dan tugas `All`.
- **Alur Git per Peran**:
  - **Haikal & Lukman**: Bekerja di **cabang fitur** `feat/T-xx-...` dan boleh **commit lokal**. Agen tidak pernah `git push` langsung ke `main`. Manusia yang mem-push dan membuka PR setelah **membaca diff**.
  - **Yoga (Lead & Repo Owner)**: Berwenang mengembangkan langsung, menguji, dan **melakukan commit langsung di branch `main` pada setiap step yang telah tuntas terverifikasi**. Agen diizinkan menjalankan `git push origin main` jika diinstruksikan eksplisit oleh Yoga.
- Jika agen perlu mengubah sesuatu di folder milik orang lain atau kontrak, ia berhenti dan membuat catatan di `PROGRESS.md` (bagian "Keputusan menunggu manusia") berisi usulan; manusia membawanya ke pemilik atau ke PR `kontrak`.
- Satu sesi agen = satu sub-tugas = satu cabang (atau commit step terisolasi untuk Yoga).
- Jangan menyalakan dua agen pada cabang yang sama.

## 7. Pengaturan GitHub (sekali di awal, T-58)

1. Repo privat; ketiganya **Collaborator** dengan peran write.
2. Proteksi `main` (Settings → Branches/Rules): wajib Pull Request, **wajib status check CI**, larang force push dan penghapusan, hapus cabang otomatis setelah merge, izinkan hanya **Squash merge**. Jumlah approval wajib: 0 (aturan kontrak ditegakkan lewat label dan disiplin tim).
3. Label: `kontrak`, `blocked`, `butuh-keputusan`, `eksperimen`.
4. Papan (GitHub Projects): kolom Backlog, Doing, Review, Done, diisi dari `PROGRESS.md`.
5. Ganti placeholder di `.github/CODEOWNERS`.
6. Catatan: pada repo privat di akun gratis, fitur proteksi cabang bisa terbatas. Cek di Settings; jika tidak tersedia, pakai GitHub Student Developer Pack atau jadikan aturan di atas disiplin tim (tetap lewat PR).

## 8. Contoh skenario

**A. Yoga menambah endpoint baru**
1. Yoga memperbarui `docs/05` dan skema, membuka PR berlabel `kontrak`.
2. Haikal dan Lukman menyetujui. Merge.
3. Lukman menyesuaikan jika ada dampak ke pipeline; Haikal menyesuaikan skrip yang memakai endpoint itu (jika ada).
4. Semua menjalankan `git pull`, `rebase`, dan tes.

**B. Lukman mengubah skema JSON keluaran LLM**
1. Lukman mengusulkan perubahan lewat PR `kontrak` yang memperbarui `docs/06`, `schemas/analysis.py`, `prompts/`, `frontend/src/lib/constants.js` bila perlu.
2. Haikal memeriksa dampak ke dataset berlabel dan skrip evaluasi; Yoga memeriksa dampak ke UI.
3. Setelah bertiga setuju: merge, lalu `ADR` dicatat.

**C. Haikal menambah dataset baru**
1. Haikal bekerja di `data/` dan `ml/` di cabang `feat/T-xx`, tidak menyentuh `backend/`.
2. Data mentah tidak masuk Git; hanya data berlabel tersamar dan hash.
3. PR menyebut jumlah baris, sumber, dan hasil audit; Lukman/Yoga tidak perlu mengubah apa pun kecuali kontrak berubah.

## 9. Ritual tim

Lihat `docs/18 §5`. Tambahan khusus Git: setiap awal sinkronisasi mingguan, pastikan **tidak ada cabang yang menggantung lebih dari 3 hari** dan **tidak ada PR yang menunggu lebih dari 1 hari tanpa alasan**.

## 10. Kebijakan Sinkronisasi Tri-Platform Dataset Terbuka (Tri-Platform Open Data Sync Policy)

Untuk memaksimalkan manfaat riset bagi komunitas NLP dan portofolio tim sekaligus menjaga kerahasiaan sistem internal aplikasi, proyek KARMA menerapkan pemisahan repositori:

1. **Repositori Sistem Utama: Repo Privat (`YogUNI/KARMA`)**
   - **Cakupan**: Seluruh kode sumber aplikasi (Frontend React/Vite, Backend FastAPI, skema DB Alembic, service NLP/LLM, prompt internal, file environment, test suite, dan dokumentasi arsitektur internal).
   - **Sifat**: Private.

2. **Distribusi Dataset Terbuka Tri-Platform untuk Komunitas Riset AI Global**
   - **Hugging Face Hub**: [`YogaSWD/indonesian-campus-complaints`](https://huggingface.co/datasets/YogaSWD/indonesian-campus-complaints)
   - **GitHub Open Dataset**: [`YogUNI/indonesian-campus-complaints`](https://github.com/YogUNI/indonesian-campus-complaints)
   - **Kaggle Dataset**: [`yogagustirachmadi/indonesian-campus-complaints`](https://www.kaggle.com/datasets/yogagustirachmadi/indonesian-campus-complaints)
   - **Cakupan**: Khusus berkas data publik terkurasi non-sensitif (`data/biro/*.csv`), leksikon kamus Lukman (`data/dictionaries/*.csv`), data splits (`train.csv`, `val.csv`), format data ramah ML (`.jsonl`), serta dokumentasi kartu dataset (`README.md` / *Dataset Card*).
   - **Sifat**: Publik / Open Source (lisensi CC-BY-4.0).

### 10.1 Aturan Sinkronisasi Terkunci (WAJIB DIPATUHI):
* **Pembaruan Terkait DATASET / KAMUS (Step 14A s.d. 14K, ekspansi data biro, kamus slang/typo Lukman)**:
  ➔ **WAJIB disinkronkan ke KETIGA platform**: Hugging Face, GitHub Dataset, dan Kaggle via:
  ```bash
  python scripts/sync_dataset_repo.py
  python scripts/sync_kaggle.py
  ```
* **Pembaruan Terkait KODE / SISTEM (Frontend, Backend, Desain UI, Database, Bugfix, Config, CI/CD)**:
  ➔ **HANYA di-push ke Repo Utama KARMA (`YogUNI/KARMA`)**. **DILARANG KERAS** di-push ke platform rilis dataset agar repositori dataset tetap murni dan bersih.

### 10.2 Pipeline Penyaringan Otomatis (Sanitization & Filtering Gateway Sebelum Rilis Publik)
Dataset yang diunggah ke Hugging Face dan GitHub Dataset **BUKAN salinan mentah tanpa filter** dari database/sistem internal KARMA. Untuk menjamin keselamatan hukum, kepatuhan UU PDP, dan etika kecerdasan buatan, proses sinkronisasi wajib melewati gerbang sanitasi otomatis (`scripts/sync_dataset_repo.py`):

1. **Sterilisasi Identitas Pribadi (Zero Real PII)**:
   - Kolom `text_raw` diaudit ketat agar tidak ada nama mahasiswa asli, NIM riil, nomor WhatsApp aktif, atau alamat email pribadi.
   - Kolom `text_masked` wajib menggunakan entitas pengganti terstandar: `[NAMA]`, `[NIM]`, `[NO_HP]`, `[EMAIL]`, `[DOSEN]`.
2. **Penyaringan Kasus Sensitif Satgas PPKS (`dataset_ppks_satgas.csv`)**:
   - Narasi pelecehan seksual yang bersifat vulgar, eksplisit, atau memuat detail trauma grafis **DILARANG KERAS** dirilis ke publik demi etika riset dan pencegahan viktimisasi sekunder.
   - Versi publik untuk PPKS **hanya memuat aduan prosedural/kebijakan umum kampus** (mekanisme lapor, kerahasiaan saksi, catcalling verbal ringan di koridor, permohonan bimbingan konseling psikologis BPKPM).
   - Di Hugging Face, repositori dataset dikonfigurasi sebagai **Gated Dataset / Research-Only** dengan lisensi akademik (CC-BY-4.0).
3. **Penyaringan Leksikon Sensitif Lukman (`karma_leksikon_sensitif.csv`)**:
   - Diberi lisensi riset akademis (*Research-Only*) sebagai sumber acuan pembuatan filter *content moderation* dan *safety alignment* NLP Bahasa Indonesia.
4. **Isolasi Rahasia Sistem**:
   - Seluruh file `.env`, API key, token JWT, konfigurasi port, dump SQL produksi, dan log keluhan mahasiswa yang masuk via web dilarang keluar dari repo private KARMA.
