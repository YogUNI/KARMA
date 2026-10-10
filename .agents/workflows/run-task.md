# Workflow: /kerjakan-tugas

Gunakan: `/kerjakan-tugas T-xx`

1. Buka `docs/14_ROADMAP_TASKS.md`, temukan tugas `T-xx`. Tampilkan ringkasannya: owner, dependensi, dokumen "Baca", output, kriteria selesai.
2. Periksa dependensi: apakah tugas yang disebut di "Depends" sudah ada di repo (file/tes)? Jika belum, laporkan dan tanyakan apakah lanjut dengan asumsi.
3. Baca semua dokumen di bagian "Baca" dan `AGENTS.md` bagian 3 (aturan wajib).
4. Tulis RENCANA: file yang akan dibuat/diubah, langkah berurutan, tes yang akan ditulis, risiko, pertanyaan terbuka. Periksa pemicu MERAH (`docs/16 §4`). Jika ada: **berhenti dan tunggu persetujuan**. Jika tidak ada: lanjut.
5. Setelah disetujui (atau jika tidak ada pemicu merah): kerjakan kecil-kecil, tulis tes bersamaan, jalankan tes terkait.
6. Periksa kriteria "Selesai jika" satu per satu dan laporkan statusnya (terpenuhi/tidak/sebagian).
7. Tulis laporan akhir sesuai format di `.agents/rules/06-git-testing-docs.md`.
8. Perbarui `docs/PROGRESS.md` (status, catatan, log sesi). Jangan menandai tugas milik manusia sebagai selesai tanpa konfirmasi.
