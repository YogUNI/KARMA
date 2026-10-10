# Workflow: /perbarui-dokumen

Setelah perubahan kode selesai:
1. Daftar kontrak yang tersentuh: taksonomi, skema JSON, enum, endpoint, tabel/kolom, variabel lingkungan, struktur folder.
2. Untuk tiap yang berubah, perbarui dokumen terkait di `docs/` (dan `AGENTS.md` bila aturan berubah) dalam perubahan yang sama.
3. Tambahkan entri ADR di `docs/15_DECISIONS_AND_GLOSSARY.md` untuk keputusan penting; catat di "Riwayat perubahan kontrak".
4. Periksa konsistensi silang: nama enum identik di backend, frontend (`constants.js`), prompt, dan dokumen.
5. Jangan menulis angka hasil eksperimen kecuali disalin dari `experiments/results/`.
6. Laporkan dokumen yang diubah dan apa yang diubah.
