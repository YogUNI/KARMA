# 21 — Prasyarat Hari Pertama dan Batas Paket Ini

## 1. Prasyarat (disiapkan **manusia** sebelum agen bekerja)

### Akun dan akses
- [ ] Akun GitHub ketiganya; repo privat dibuat; ketiganya collaborator (write)
- [ ] Antigravity terpasang dan masuk (login) di komputer masing-masing
- [ ] Kunci API **Gemini** (Google AI Studio) minimal satu orang; opsional OpenAI/DeepSeek. Catat batas gratis/biaya. **Kunci disimpan di `.env` masing-masing, tidak dibagikan lewat chat**
- [x] Dedicated Laptop GPU (NVIDIA RTX 4060 8GB GDDR6 VRAM) & CPU Intel Core i7 untuk IndoBERT lokal (ADR-017)
- [ ] Google Drive/Sheets bersama (privat) untuk pelabelan dan data mentah
- [ ] Grup chat tim dan jadwal sinkronisasi (2 kali per minggu)

### Alat lokal
- [ ] Git, Python 3.11+, Node.js LTS
- [ ] Docker Desktop (atau PostgreSQL native) untuk database lokal
- [ ] Editor/terminal; pada Windows: PowerShell atau WSL2 (lihat `docs/13 §9`)

### Keputusan dan informasi
- [ ] Jawaban dosen: luaran wajib, format laporan/proposal, tanggal, izin pengumpulan data (T-04)
- [ ] Username GitHub untuk `.github/CODEOWNERS`
- [ ] Kapasitas jam nyata tiap orang (cek setelah minggu 1)

## 2. Urutan hari pertama (ke tugas)

1. Buat repo, ekstrak zip, commit pertama (T-01, T-02).
2. Isi `.env` masing-masing; nyalakan `docker compose up -d db` (T-57).
3. Jalankan **Prompt 1** di Antigravity masing-masing; cek jawabannya (T-02).
4. Tanya dosen (T-04); sepakati taksonomi dan rubrik (T-05).
5. Siapkan Google Form dan teks persetujuan dari `docs/templates/google_form_draft.md` (T-60, T-07) dan mulai sebar (T-08).
6. Setelah itu: **Prompt 2** dengan nama masing-masing.

## 3. Pekerjaan manusia yang tidak bisa diwakilkan agen

Tanya dosen; menyebar formulir; melabeli data; adjudikasi; mengunci data uji; menjalankan evaluasi akhir `--final`; menilai ringkasan/balasan; membaca diff dan `git push`; memutuskan kontrak; menulis klaim jujur di laporan.

## 4. Batas paket ini (jujur)

Paket ini adalah **spesifikasi, aturan, dan rencana kerja**, bukan aplikasi jadi. Hal-hal berikut **tidak ada** dan akan dibuat/diputuskan saat pengerjaan:

| Yang tidak ada di paket | Kapan dibuat | Siapa |
|---|---|---|
| Kode aplikasi (backend, frontend, skrip ML) | Selama tugas T-xx | Agen + manusia membaca diff |
| Versi paket terkunci, `requirements.txt`, `package.json` | T-14, T-16, T-20.1 | Agen (membaca dokumentasi resmi) |
| Nama model LLM, embedding, IndoBERT final | T-03, T-20.1, T-31, T-34.1 | Tim berdasarkan bukti |
| Desain visual rinci (wireframe, palet) | T-74 | Yoga + agen |
| Kunci API, password, `JWT_SECRET` | T-02, T-03, T-57 | Manusia, jangan lewat chat |
| Data mahasiswa nyata dan label | T-08, T-11.x | Tim |
| Hasil eksperimen dan angka laporan | T-19 sampai T-33 | Dari skrip; tidak dikarang |
| Deployment publik | T-53.3 (opsional) | Lukman |
| Isi laporan akhir | T-54.x | Tim |

**Yang belum diuji langsung:** perintah `docker compose`, `alembic`, `pytest`, dan integrasi penyedia LLM belum dijalankan di lingkungan nyata (paket disusun tanpa akses ke mesin kalian). Tugas pertama akan memunculkan penyesuaian kecil; catat dan perbarui dokumen terkait.

**Pengetahuan agen bisa usang.** Nama model, SDK, dan fitur Antigravity berubah cepat. Karena itu agen wajib membaca dokumentasi resmi sebelum menulis integrasi (`docs/20 §1`), dan manusia memeriksa hasilnya.

**Angka jam dan tanggal adalah asumsi** sampai T-04 dan minggu 1 selesai (`docs/18 §7`).

## 5. Cara mendeteksi "ada yang kurang" selama pengerjaan

- Agen menemukan spesifikasi ambigu → ia **bertanya**, bukan menebak, lalu mencatat di `PROGRESS.md`.
- Tugas membutuhkan sesuatu yang belum dijelaskan → buat sub-tugas baru `T-xx.n`, perbarui `docs/14`.
- Perubahan kontrak/teknologi → PR `kontrak` + ADR di `docs/15` + tabel versi di `docs/20 §8`.
- Setiap akhir minggu: cek sinyal kesehatan di `docs/18 §6`.
