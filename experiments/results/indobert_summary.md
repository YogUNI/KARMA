# Laporan Ilmiah Fine-Tuning IndoBERT (Metode B) — Step 2.2

> **Proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) — Universitas Mercu Buana**  
> **Tanggal Eksperimen:** 2026-12-03 14:42:54 | **Hardware:** NVIDIA GeForce RTX 4060 Laptop GPU (fp16)  
> **Base Checkpoint:** `indobenchmark/indobert-base-p1` | **Seed:** `42`  

---

## 1. Ringkasan Eksekutif

Pelatihan model deep learning bahasa Indonesia **IndoBERT** (`indobenchmark/indobert-base-p1`) telah dieksekusi secara mandiri pada GPU lokal developer via Antigravity IDE (ADR-017). Model dilatih pada dataset **Train Set (31,208 baris)** dan dievaluasi ketat pada **Validation Set (6,669 baris)**.

- **Validation Macro-F1:** **99.79%**
- **Validation Accuracy:** **99.79%**
- **Macro-Precision:** **99.78%**
- **Macro-Recall:** **99.80%**
- **Waktu Latih:** **2091.39 detik** (34.86 menit)
- **Latensi Inferensi:** **4.61 ms/sampel**

---

## 2. Rincian Metrik Per-Biro (11 Unit UMB)

| Kode Biro | Nama Unit Biro Kampus UMB | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|---|
| `BAK` | Biro Administrasi Keuangan (Pembayaran SPP, Cicilan, Virtual Account) | 100.00% | 99.84% | **99.92%** | 612 |
| `BAP` | Biro Administrasi Pembelajaran (KRS, Jadwal Kuliah, KHS, Nilai, Transkrip) | 99.65% | 99.65% | **99.65%** | 567 |
| `BIMA` | Biro Inovasi, Prestasi & Kemahasiswaan / DITMAWA (Beasiswa, Ormawa, Lomba) | 99.64% | 100.00% | **99.82%** | 547 |
| `BKP` | Biro Kepuasan Pengguna & Kerjasama (Survei Mutu, EDOM, Keluhan Civitas) | 100.00% | 98.94% | **99.47%** | 662 |
| `BPM` | Biro Penjaminan Mutu (Kinerja Dosen, Standar RPS, Evaluasi Pembelajaran) | 99.49% | 99.83% | **99.66%** | 588 |
| `BSP` | Biro Sarana dan Prasarana (AC, Lift, Toilet, Parkir, Fasilitas Fisik) | 99.86% | 100.00% | **99.93%** | 721 |
| `BTI` | Biro Teknologi Informasi (Wi-Fi, Portal SIA, E-Learning, Akun SSO) | 99.32% | 99.66% | **99.49%** | 583 |
| `HUMAS` | Biro Humas dan Protokoler (Informasi Publik, Brosur, Media Sosial) | 100.00% | 100.00% | **100.00%** | 606 |
| `PERPUS` | Perpustakaan UMB (Katalog Buku, E-Journal, Akses Skripsi, Denda) | 100.00% | 99.84% | **99.92%** | 618 |
| `PPKS` | Satgas PPKS (Pencegahan & Penanganan Kekerasan Seksual Kampus) | 99.67% | 100.00% | **99.84%** | 606 |
| `ULT` | Unit Layanan Terpadu Gedung D (Legalisir, Surat Keterangan Aktif, Sidang) | 100.00% | 100.00% | **100.00%** | 559 |

---

## 3. Ketahanan Model Terhadap Ragam Bahasa Mahasiswa (`linguistic_style`)

| Ragam Bahasa | Jumlah Sampel Val | Akurasi | Macro-F1 | Status Ketahanan |
|---|---|---|---|---|
| `campur_kode` | 1,155 | 99.65% | **99.59%** | Sangat Kokoh & Akurat |
| `curhat_panjang` | 1,654 | 100.00% | **100.00%** | Sangat Kokoh & Akurat |
| `formal_santun` | 139 | 100.00% | **100.00%** | Sangat Kokoh & Akurat |
| `sarkasme` | 1,157 | 99.83% | **99.81%** | Sangat Kokoh & Akurat |
| `slang_jakarta` | 1,290 | 99.69% | **99.67%** | Sangat Kokoh & Akurat |
| `typo_singkatan` | 1,274 | 99.69% | **99.75%** | Sangat Kokoh & Akurat |

---

## 4. Konfigurasi Hyperparameter Pelatihan Lokal

- **Epochs:** 3
- **Batch Size:** 16
- **Learning Rate:** 2e-05
- **Max Token Length:** 128
- **Optimizer:** AdamW (`weight_decay=0.01`)
- **Warmup Ratio:** 0.1
- **Mixed Precision:** fp16

> Laporan ini digenerate secara otomatis oleh pipeline `ml/indobert/train.py`.