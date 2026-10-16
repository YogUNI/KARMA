# 02 — Kebutuhan (Requirements)

Format ID: `FR-xx` fungsional, `NFR-xx` non-fungsional, `US-xx` user story. Prioritas: **M** (Must), **S** (Should), **C** (Could).

## 1. Kebutuhan fungsional

### 1.1 Sisi mahasiswa

| ID | Kebutuhan | Prio |
|---|---|---|
| FR-01 | Mahasiswa dapat mengirim keluhan dalam satu kotak teks bebas (10-3000 karakter) tanpa memilih kategori | M |
| FR-02 | Pilihan kirim anonim; kontak bersifat opsional | M |
| FR-03 | Setelah kirim, tampil kode tiket (8 karakter alfanumerik unik) dengan tombol salin | M |
| FR-04 | Cek status memakai kode tiket: status dan balasan yang SUDAH disetujui admin | M |
| FR-05 | Teks privasi singkat terlihat di formulir (data dipakai untuk tugas kuliah, disamarkan) | M |
| FR-06 | Tampilan nyaman di ponsel | M |

### 1.2 Pipeline analisis

| ID | Kebutuhan | Prio |
|---|---|---|
| FR-10 | Penyamaran data pribadi (NIM, telepon, email, URL, nama) sebelum teks dikirim ke LLM | M |
| FR-11 | Analisis LLM menghasilkan JSON sesuai skema di `06_NLP_PIPELINE.md` (ekstraksi `core_subject` 1 kalimat padat dan disposisi `target_biro` 11 unit UMB) | M |
| FR-12 | Mendukung multi-isu: satu keluhan dapat memiliki beberapa isu dengan kategori masing-masing | M |
| FR-13 | Setiap isu menyertakan `evidence_span` berupa kutipan persis dari teks | M |
| FR-14 | Ekstraksi entitas: dosen, mata kuliah, unit, waktu (bila ada) | S |
| FR-15 | Deteksi emosi dominan dan sarkasme | S |
| FR-16 | Penentuan prioritas Rendah/Sedang/Tinggi berdasarkan rubrik | M |
| FR-17 | Penanda sensitif; kasus sensitif otomatis `needs_human_review` | M |
| FR-18 | Ringkasan 1-2 kalimat berisi fakta dari teks saja | M |
| FR-19 | Skor keyakinan; di bawah ambang → tinjauan manusia | M |
| FR-20 | Validasi keluaran dengan Pydantic; retry maks 2 kali; gagal → tandai tinjauan manusia | M |
| FR-21 | Cache hasil panggilan LLM untuk eksperimen dan hemat kuota | M |
| FR-22 | Pencatatan latensi, token, perkiraan biaya, versi prompt, nama model per analisis | M |
| FR-23 | Deteksi keluhan mirip lewat embedding dan cosine similarity; label `duplikat` / `mirip` | S |
| FR-24 | Pengelompokan inkremental (cluster) | C |
| FR-25 | Draf balasan untuk non-sensitif; tidak menjanjikan hal yang tidak ada di sumber | S |
| FR-26 | RAG draf balasan dari 10 dokumen SOP kampus sah | C |
| FR-27 | Penyedia LLM dapat diganti lewat konfigurasi; ada penyedia cadangan | S |
| FR-28 | Kegagalan LLM tidak membuat pengiriman keluhan gagal (simpan, tandai tinjauan manusia) | M |

### 1.3 Sisi admin

| ID | Kebutuhan | Prio |
|---|---|---|
| FR-30 | Login admin (email + kata sandi) dengan token berumur pendek | M |
| FR-31 | Inbox: daftar keluhan terisolasi multi-tenant per biro UMB (10 biro + Satgas PPKS) dan Super Admin BKP, filter (status, kategori, prioritas, sensitif, perlu tinjauan), pencarian kata kunci, urut prioritas/tanggal, paginasi | M |
| FR-32 | Detail keluhan: teks tersamar dengan sorotan `evidence_span`, isu, emosi, sarkasme, prioritas+alasan, keyakinan, keluhan mirip | M |
| FR-33 | Admin dapat mengoreksi kategori/prioritas/sensitif; koreksi dicatat (`overrides`) | M |
| FR-34 | Admin dapat mengubah status (baru, ditinjau, diproses, selesai) | M |
| FR-35 | Admin dapat membuat/menyunting draf balasan dan menyetujuinya; hanya yang disetujui terlihat oleh mahasiswa | M |
| FR-36 | Reanalyze: jalankan ulang analisis (opsi penyedia/versi prompt) | S |
| FR-37 | Dashboard: kartu ringkasan + grafik tren kategori per minggu | S |
| FR-38 | Halaman cluster keluhan mirip | C |
| FR-39 | Jejak audit tindakan admin | S |
| FR-40 | Halaman hasil evaluasi (tabel perbandingan metode dari file statis) | C |

### 1.4 Eksperimen (paket ML)

| ID | Kebutuhan | Prio |
|---|---|---|
| FR-50 | Dataset berlabel skala ultra-masif 10 Biro UMB + Satgas PPKS (11 unit) minimal 4.000+ baris per unit (total ~44.000 - 45.000+ data teranotasi 11 kolom ground truth) dengan skema di `07_DATA_AND_LABELING.md` | M |
| FR-51 | Skrip kappa, split stratifikasi masif (70-15-15), hash data uji terkunci | M |
| FR-52 | Baseline TF-IDF + LR/SVM | M |
| FR-53 | Fine-tuning IndoBERT (multi-seed) | M |
| FR-54 | Evaluasi LLM zero-shot dan few-shot, beberapa penyedia | M |
| FR-55 | Hasil per tag gaya bahasa | M |
| FR-56 | Uji gangguan (perturbation) | S |
| FR-57 | Pengaruh jumlah contoh few-shot | S |
| FR-58 | Evaluasi deteksi duplikat | S |
| FR-59 | Penilaian manusia atas ringkasan dan balasan (rubrik) | S |
| FR-60 | Laporan otomatis tabel/grafik dari `experiments/results/` | M |

## 2. Kebutuhan non-fungsional

| ID | Kebutuhan | Target |
|---|---|---|
| NFR-01 | Privasi: tidak ada data pribadi ke API pihak ketiga; hanya teks tersamar disimpan | Wajib |
| NFR-02 | Keamanan: rahasia hanya di env; CORS terbatas; rate limit endpoint publik; kata sandi di-hash | Wajib |
| NFR-03 | Reprodusibilitas: seed tetap, versi paket dikunci, log eksperimen | Wajib |
| NFR-04 | Waktu respons kirim keluhan | Target ≤ 15 detik (sinkron); kalau lebih, pindah ke background |
| NFR-05 | Ketersediaan demo | Mode cadangan jika LLM/internet gagal (data seed, rekaman) |
| NFR-06 | Kualitas kode: tes untuk logika penting, linter bersih | Wajib |
| NFR-07 | Aksesibilitas dasar: label form, kontras, fokus keyboard | Sebaiknya |
| NFR-08 | Biaya: batas harian panggilan LLM, cache | Wajib |
| NFR-09 | Observabilitas: log terstruktur tanpa teks keluhan penuh | Wajib |
| NFR-10 | Dokumentasi: README bisa diikuti dari nol | Wajib |
| NFR-11 | Basis data PostgreSQL; skema dikelola Alembic; tes memakai database terpisah `karma_test` | Wajib |

## 3. User story dan kriteria penerimaan

### US-01 Mahasiswa mengirim keluhan bebas
*Sebagai mahasiswa, saya ingin menulis keluhan dengan bahasa sehari-hari agar tidak perlu mengikuti format tertentu.*
- Given saya membuka `/kirim`, when saya menulis ≥ 10 karakter dan menekan kirim, then saya diarahkan ke halaman sukses berisi kode tiket.
- Given teks < 10 atau > 3000 karakter, then saya melihat pesan validasi berbahasa Indonesia dan tidak ada request terkirim (atau server menolak 422).
- Given LLM gagal, then keluhan tetap tersimpan dan saya tetap mendapat kode tiket.

### US-02 Mahasiswa mengecek status
- Given kode tiket valid, then saya melihat status dan balasan yang sudah disetujui saja.
- Given kode tidak ada, then saya melihat pesan "tidak ditemukan" tanpa membocorkan informasi lain.

### US-03 Admin memilah keluhan
- Given saya login, when saya membuka inbox, then keluhan terurut prioritas (Tinggi dulu) lalu terbaru, dan penanda sensitif/perlu tinjauan terlihat jelas.
- Given saya mengubah kategori pada sebuah keluhan, then perubahan tersimpan dan tercatat di `overrides` dengan nilai lama dan baru.

### US-04 Admin menangani kasus sensitif
- Given keluhan berkategori KSJ, then tidak ada draf balasan otomatis, penanda sensitif tampil, dan status awal `needs_human_review=true`.

### US-05 Admin melihat keluhan mirip
- Given dua keluhan dengan makna sangat mirip, then keluhan kedua menampilkan keluhan pertama sebagai `duplikat` atau `mirip` dengan skor.

### US-06 Admin menyetujui balasan
- Given ada draf, when admin menyunting lalu menyetujui, then `final_text`, `approved_by`, `approved_at` tersimpan dan balasan terlihat di `/status` mahasiswa.
- Given belum disetujui, then mahasiswa tidak melihat apa pun selain status.

### US-07 Tim menjalankan evaluasi
- Given split sudah dibuat, when menjalankan skrip evaluasi tanpa `--final`, then hanya val yang dipakai.
- Given `--final`, then test dipakai sekali, hasil ditulis ke `experiments/results/`, dan hash file test dicatat di log.

## 4. Di luar cakupan (jangan dikerjakan kecuali diminta eksplisit)

Aplikasi mobile native, login mahasiswa, notifikasi email/WhatsApp, integrasi SIAKAD, multi-kampus/multi-tenant, pembayaran, chat real-time, fine-tuning LLM, moderasi konten otomatis di luar penanda sensitif.
