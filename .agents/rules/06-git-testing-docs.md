# Rule 06 — Git, Tes, dan Dokumentasi (aktifkan: Always On)

## Git
- Cabang `feat/*`, `fix/*`, `exp/*`, `docs/*`. Jangan commit langsung ke `main`.
- Commit: `feat:`, `fix:`, `exp:`, `docs:`, `test:`, `refactor:`, `chore:`; satu perubahan logis per commit.
- Jangan commit: `.env`, `data/raw/`, dump database (`*.dump`, `backups/`), cache LLM, bobot model, `node_modules`, `.venv`.
- Agen: **commit lokal ke cabang fitur boleh; `git push`, merge, dan perubahan di `main` tidak boleh** (manusia yang melakukannya setelah membaca diff). Jangan `force push`. Jangan menulis ulang riwayat tanpa diminta.
- Hormati kepemilikan folder (`docs/19 §2`); satu sesi = satu sub-tugas = satu cabang.

## Tes
- Tulis tes bersamaan dengan kode. Jalankan tes terkait dan laporkan hasilnya.
- LLM selalu di-mock. Tidak ada panggilan jaringan di tes.
- Jangan menghapus atau melemahkan tes yang gagal agar "hijau"; perbaiki penyebabnya atau laporkan.
- Jangan mengklaim "sudah jalan" tanpa menjalankannya.

## Dokumentasi
- Perilaku/kontrak berubah → perbarui dokumen terkait di commit yang sama dan catat di `docs/15_DECISIONS_AND_GLOSSARY.md`.
- Nomor tugas (`T-xx`) dirujuk di PR/commit bila relevan. Centang tugas di `docs/14_ROADMAP_TASKS.md` setelah selesai (minta konfirmasi tim jika ragu).

## Format laporan akhir tiap tugas
1. Dokumen yang dibaca
2. File yang berubah/dibuat
3. Cara verifikasi (perintah) dan hasilnya
4. Keterbatasan / yang belum dikerjakan
5. Dokumen yang perlu diperbarui
6. Pertanyaan terbuka (jika ada)
