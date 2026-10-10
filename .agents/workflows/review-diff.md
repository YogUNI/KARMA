# Workflow: /review-diff

Tinjau perubahan yang belum di-commit (atau PR yang disebut).

Periksa berurutan dan laporkan temuan dari yang paling serius:
1. Pelanggaran `AGENTS.md` bagian 3 (rahasia, penyamaran, data uji, log teks keluhan, kasus sensitif, balasan tanpa persetujuan).
2. Bug logika dan kasus batas yang terlewat.
3. Kontrak berubah tanpa pembaruan dokumen (skema JSON, endpoint, tabel, enum, taksonomi).
4. Tes hilang/lemah; ada tes yang memanggil jaringan.
5. Perubahan di luar lingkup tugas (file tak terkait, format ulang massal).
6. Gaya kode: type hints, penamaan, logika NLP di router, `fetch` tersebar di komponen.
7. Dependensi baru tanpa persetujuan.
8. Angka eksperimen tanpa sumber di `experiments/results/`.

Format: daftar temuan dengan tingkat (Kritis/Penting/Saran), lokasi file:baris, penjelasan singkat, saran perbaikan. Jangan mengubah kode kecuali diminta.
