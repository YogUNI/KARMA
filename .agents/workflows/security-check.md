# Workflow: /cek-keamanan

Jalankan pemeriksaan (baca saja, jangan mengubah):
1. Cari kunci/rahasia di kode, dokumen, tes, dan riwayat Git (pola `API_KEY`, `SECRET`, `AIza`, `sk-`, token panjang). Laporkan lokasi TANPA mencetak nilainya.
2. Pastikan `.env` di `.gitignore` dan tidak ter-track.
3. Cari log yang memuat teks keluhan (`logger.*(...text...)`, `print`).
4. Pastikan semua `/api/admin/*` memakai dependency autentikasi.
5. Periksa rate limit di endpoint publik dan login; CORS memakai `ALLOWED_ORIGINS`.
6. Periksa semua jalur ke LLM: apakah lewat `masking.py`? Adakah teks mentah dikirim?
7. Periksa penyimpanan: apakah ada kolom/berkas yang menyimpan teks asli? Periksa juga: kredensial DB di `alembic.ini`/compose/kode, SQL dari f-string, port PostgreSQL terbuka ke publik, dump DB yang ter-track Git.
8. Periksa validasi input (panjang, tipe) dan penanganan error (tidak membocorkan detail internal).
9. Periksa prompt: teks pengguna dibungkus `<keluhan>`; ada tes injeksi.
10. Periksa akses data uji: adakah kode yang membaca `test_locked` tanpa `--final`?

Laporkan dengan tingkat (Kritis/Penting/Saran), lokasi, dan saran perbaikan.
