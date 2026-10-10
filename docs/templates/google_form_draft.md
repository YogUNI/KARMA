# Draf Google Form dan Pesan Sebar (untuk T-60, T-07, T-08)

> Draf, bukan final. Isi bagian `[...]`, sesuaikan dengan jawaban dosen (T-04), lalu disetujui bertiga. **Jangan mengarang kontak layanan kampus**; isi hanya yang sudah diverifikasi.

## 1. Pengaturan formulir (checklist)

- [ ] **Jangan** mengumpulkan alamat email dan **jangan** mewajibkan login Google (supaya anonim)
- [ ] Izinkan lebih dari satu respons per orang (satu orang bisa punya beberapa masalah berbeda)
- [ ] Pertanyaan utama wajib diisi; angkatan opsional
- [ ] Respons ke Google Sheets **privat** (hanya tim)
- [ ] Nonaktifkan notifikasi yang menampilkan isi respons ke banyak orang
- [ ] Uji coba oleh 3 orang dan 2 teman di luar tim; cek tampilan di ponsel

## 2. Judul dan deskripsi (bagian pembuka)

**Judul:** Ceritakan Masalah Kuliahmu (Anonim) — Penelitian Tugas Kuliah NLP

**Deskripsi:**

> Halo! Kami mahasiswa [Teknik Informatika, Universitas Mercu Buana] yang sedang mengerjakan tugas mata kuliah Natural Language Processing. Kami membangun sistem yang membantu pihak kampus memahami keluhan mahasiswa yang ditulis dengan bahasa sehari-hari.
>
> **Yang kami butuhkan:** ceritamu tentang masalah akademik atau layanan kampus yang pernah kamu alami. Tulis saja seperti kamu cerita ke teman. Bahasa gaul, singkatan, dan typo **boleh banget**.
>
> **Privasi:** formulir ini **anonim**. Kami tidak meminta nama, NIM, atau email. **Tolong jangan menuliskan nama orang, NIM, nomor telepon, atau data pribadi siapa pun** (kalau perlu menyebut dosen, tulis "dosen mata kuliah X" saja). Tulisanmu hanya dipakai untuk penelitian tugas kuliah ini, dianonimkan, dan tidak akan dipakai untuk menilai atau mencari siapa pun.
>
> Kamu boleh mengisi lebih dari sekali untuk masalah yang berbeda. Terima kasih sudah membantu!
>
> *Jika kamu sedang mengalami situasi yang membuatmu tidak aman atau sangat tertekan, formulir ini bukan layanan bantuan. Silakan hubungi [layanan konseling/pihak berwenang resmi kampus: isi kontak yang sudah diverifikasi] atau orang yang kamu percaya.*

## 3. Pertanyaan

**P1 (wajib, jawaban panjang):**
> Ceritakan satu masalah akademik atau layanan kampus yang pernah kamu alami atau kamu lihat. Tulis bebas pakai bahasa sehari-harimu, sepanjang atau sependek apa pun. Kalau ada beberapa masalah sekaligus, boleh ditulis semua.

*Teks bantuan di bawah pertanyaan:*
> Contoh topik (kamu tidak harus memakainya): nilai, jadwal, KRS, dosen, tugas, fasilitas/wifi/AC, biaya/UKT/beasiswa, administrasi/surat, organisasi/kegiatan, rasa aman/nyaman, atau saran lainnya.

**P2 (opsional, pilihan ganda):** Angkatanmu: `2021 atau sebelumnya` / `2022` / `2023` / `2024` / `2025` / `Memilih tidak menjawab`

**P3 (wajib, kotak centang):**
> ☐ Saya memahami tujuan penelitian ini dan setuju tulisan saya (tanpa identitas) dipakai untuk tugas kuliah NLP ini.

**Tidak ada** pertanyaan nama, NIM, email, prodi, atau nomor telepon.

## 4. Pesan penutup formulir

> Terima kasih! Ceritamu sangat membantu. Kalau kamu punya masalah lain, silakan isi lagi.

## 5. Pesan sebar (untuk grup angkatan/WhatsApp)

> Halo teman-teman! 👋 Kami lagi ngerjain tugas NLP bikin sistem pemilah keluhan mahasiswa. Boleh bantu isi form ini? Anonim, nggak minta nama/NIM, cuma cerita masalah kuliah/kampus yang pernah kamu alamin, pakai bahasa sehari-hari aja (gaul dan typo boleh 😄). 1-2 menit kok. Boleh isi lebih dari sekali kalau masalahnya beda. Link: [tautan]. Makasih banget! 🙏

**Tips penyebaran:** minta perwakilan kelas/angkatan lain ikut menyebar; sebar ulang di hari berbeda dan jam berbeda; target mingguan ada di `docs/PROGRESS.md` (75/150/300 respons di minggu 2/3/4). Jangan memberi contoh keluhan yang terlalu spesifik di pesan sebar karena dapat membuat jawaban seragam.

## 6. Setelah data masuk

- Ekspor ke CSV **hanya oleh anggota tim**, simpan di folder privat; **jangan commit ke Git** (`data/raw/`).
- Jalankan skrip pembersihan dan penyamaran (T-09) sebelum pelabelan.
- Jika ada respons yang memuat identitas jelas atau cerita sangat sensitif yang rentan dikenali: **jangan dipakai**, hapus dari data, catat jumlahnya (bukan isinya).
