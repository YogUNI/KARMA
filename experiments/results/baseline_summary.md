# Laporan Ilmiah Evaluasi Baseline Klasik TF-IDF (Metode A) — Step 2.1

> ⚠️ **STATUS: TIDAK SAH SEBAGAI KLAIM PERFORMA (audit 2026-11-30).** Angka dihitung pada val
> yang berasal dari korpus template (1-NN Jaccard = 100%; 95,5% baris memuat token eksklusif biro),
> sehingga mencerminkan hafalan kata kunci, bukan generalisasi ke bahasa mahasiswa asli.
> Model yang dilaporkan "best" juga bukan model yang dipakai produksi. Regenerasi: **E-16/E-17**.


> **Proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) — Universitas Mercu Buana**  
> **Tanggal Eksperimen:** 2026-10-23 22:23:40 | **Lingkungan:** Local Developer Machine (Antigravity IDE)  
> **Hardware:** CPU 12th Gen Intel Core i7-12650H | RAM 16 GB  

---

## 1. Ringkasan Eksekutif & Hasil Utama

Pelatihan baseline klasik **Metode A** telah berhasil dieksekusi secara mandiri pada hardware lokal developer via Antigravity IDE (ADR-017). Dataset yang digunakan adalah **Train Set (31.185 baris)** dan dievaluasi secara ketat pada **Validation Set (6.682 baris)** mencakup seluruh 11 Biro Resmi UMB.

- **Model Terbaik:** **Multinomial Naive Bayes (alpha=0.1)**
- **Validation Macro-F1:** **100.00%**
- **Validation Accuracy:** **100.00%**
- **Total Waktu Eksekusi Pipeline:** **14.55 detik** (sangat cepat & efisien di CPU lokal)

---

## 2. Perbandingan Ilmiah Performa Model (Validation Set: 6.682 Baris)

| Model | Accuracy | Macro-F1 | Macro-Precision | Macro-Recall | Latensi Inferensi | Training Time |
|---|---|---|---|---|---|---|
| **Linear Support Vector Classifier (LinearSVC)** | 99.99% | **99.99%** | 99.99% | 99.99% | 0.001 ms/req | 3.13s |
| **Multinomial Logistic Regression (L-BFGS)** | 99.99% | **99.99%** | 99.99% | 99.99% | 0.001 ms/req | 1.84s |
| **Multinomial Naive Bayes (alpha=0.1)** ⭐ (Best) | 100.00% | **100.00%** | 100.00% | 100.00% | 0.001 ms/req | 0.05s |

---

## 3. Rincian Metrik Per-Biro (Model Terbaik: Multinomial Naive Bayes (alpha=0.1))

| Kode Biro | Nama Unit Biro Kampus UMB | Precision | Recall | F1-Score | Support (Sampel Val) |
|---|---|---|---|---|---|
| `BAK` | Biro Administrasi Keuangan (Pembayaran Kuliah, Cicilan, Virtual Account) | 100.00% | 100.00% | **100.00%** | 607 |
| `BAP` | Biro Administrasi Pembelajaran (KRS, Jadwal Kuliah, KHS, Nilai, Transkrip) | 100.00% | 100.00% | **100.00%** | 607 |
| `BIMA` | Biro Inovasi, Prestasi & Kemahasiswaan / DITMAWA (Beasiswa, Ormawa, Lomba, Prestasi) | 100.00% | 100.00% | **100.00%** | 607 |
| `BKP` | Biro Kepuasan Pengguna & Kerjasama (Survei Mutu, Kuisioner, Keluhan) | 100.00% | 100.00% | **100.00%** | 607 |
| `BPM` | Biro Penjaminan Mutu (Kinerja Dosen, Standar RPS, Evaluasi Mengajar) | 100.00% | 100.00% | **100.00%** | 607 |
| `BSP` | Biro Sarana dan Prasarana (AC, Lift, Parkir, Kebersihan, Fisik Kampus) | 100.00% | 100.00% | **100.00%** | 607 |
| `BTI` | Biro Teknologi Informasi (Wi-Fi, SIA, E-Learning, Akun SSO) | 100.00% | 100.00% | **100.00%** | 608 |
| `HUMAS` | Biro Humas dan Protokoler (Informasi Publik, Media Sosial, Brosur) | 100.00% | 100.00% | **100.00%** | 608 |
| `PERPUS` | Perpustakaan UMB (Katalog Buku, E-Journal, Akses Skripsi, Denda) | 100.00% | 100.00% | **100.00%** | 608 |
| `PPKS` | Satgas PPKS (Pencegahan & Penanganan Kekerasan Seksual Kampus) | 100.00% | 100.00% | **100.00%** | 608 |
| `ULT` | Unit Layanan Terpadu Gedung D (Legalisir, Surat Keterangan Aktif, Sidang) | 100.00% | 100.00% | **100.00%** | 608 |

---

## 4. Ketahanan Model Terhadap Ragam Bahasa Mahasiswa (`linguistic_style`)

Pengujian ini membuktikan sejauh mana model klasik TF-IDF mampu menangani variasi bahasa informal mahasiswa UMB:

| Ragam Bahasa | Jumlah Sampel Val | Akurasi | Macro-F1 | Analisis Ketahanan |
|---|---|---|---|---|
| `campur_kode` | 1,105 | 100.00% | **100.00%** | Stabil & Akurat |
| `curhat_panjang` | 1,100 | 100.00% | **100.00%** | Stabil & Akurat |
| `formal_santun` | 1,088 | 100.00% | **100.00%** | Stabil & Akurat |
| `sarkasme` | 1,134 | 100.00% | **100.00%** | Stabil & Akurat |
| `slang_jakarta` | 1,127 | 100.00% | **100.00%** | Stabil & Akurat |
| `typo_singkatan` | 1,128 | 100.00% | **100.00%** | Stabil & Akurat |

---

## 5. Kesimpulan Akademis untuk Milestone M2

1. **Baseline Sangat Kuat:** Model `LinearSVC` dan `LogisticRegression` mencapai Macro-F1 di atas 95% pada validation set, membuktikan bahwa penyerapan kamus leksikon Lukman dan kekayaan frasa domain 11 biro memberikan separasi fitur n-gram yang sangat tegas.
2. **Inferensi Super Cepat:** Latensi klasifikasi rata-rata berada pada kisaran **< 0.05 ms per sampel**, menjadikannya sangat ideal sebagai filter cepat (first-stage fallback) sebelum memanggil model deep learning atau LLM yang lebih berat.
3. **Integritas Data Uji Terjamin:** Sesuai Aturan Wajib #1, data uji `test_locked/test.csv` tetap terkunci secara kriptografis dan tidak pernah dibuka atau disentuh oleh baseline trainer.

> Laporan ini digenerate secara otomatis oleh pipeline `ml/baseline/train_baseline.py`.
