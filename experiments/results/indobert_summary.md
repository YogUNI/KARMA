# Laporan Ilmiah Fine-Tuning IndoBERT (Metode B) — Step 2.2

> **Proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) — Universitas Mercu Buana**  
> **Tanggal Eksperimen:** 2026-10-23 22:46:27 | **Hardware:** NVIDIA GeForce RTX 4060 Laptop GPU (fp16)  
> **Base Checkpoint:** `indobenchmark/indobert-base-p1` | **Seed:** `42`  

---

## 1. Ringkasan Eksekutif

Pelatihan model deep learning bahasa Indonesia **IndoBERT** (`indobenchmark/indobert-base-p1`) telah dieksekusi secara mandiri pada GPU lokal developer via Antigravity IDE (ADR-017). Model dilatih pada dataset **Train Set (198 baris)** dan dievaluasi ketat pada **Validation Set (44 baris)**.

- **Validation Macro-F1:** **11.92%**
- **Validation Accuracy:** **11.36%**
- **Macro-Precision:** **18.10%**
- **Macro-Recall:** **11.36%**
- **Waktu Latih:** **6.45 detik** (0.11 menit)
- **Latensi Inferensi:** **3.22 ms/sampel**

---

## 2. Rincian Metrik Per-Biro (11 Unit UMB)

| Kode Biro | Nama Unit Biro Kampus UMB | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|---|
| `BAK` | Biro Administrasi Keuangan (Pembayaran SPP, Cicilan, Virtual Account) | 50.00% | 25.00% | **33.33%** | 4 |
| `BAP` | Biro Administrasi Pembelajaran (KRS, Jadwal Kuliah, KHS, Nilai, Transkrip) | 0.00% | 0.00% | **0.00%** | 4 |
| `BIMA` | Biro Inovasi, Prestasi & Kemahasiswaan / DITMAWA (Beasiswa, Ormawa, Lomba) | 0.00% | 0.00% | **0.00%** | 4 |
| `BKP` | Biro Kepuasan Pengguna & Kerjasama (Survei Mutu, EDOM, Keluhan Civitas) | 9.09% | 25.00% | **13.33%** | 4 |
| `BPM` | Biro Penjaminan Mutu (Kinerja Dosen, Standar RPS, Evaluasi Pembelajaran) | 0.00% | 0.00% | **0.00%** | 4 |
| `BSP` | Biro Sarana dan Prasarana (AC, Lift, Toilet, Parkir, Fasilitas Fisik) | 100.00% | 25.00% | **40.00%** | 4 |
| `BTI` | Biro Teknologi Informasi (Wi-Fi, Portal SIA, E-Learning, Akun SSO) | 0.00% | 0.00% | **0.00%** | 4 |
| `HUMAS` | Biro Humas dan Protokoler (Informasi Publik, Brosur, Media Sosial) | 0.00% | 0.00% | **0.00%** | 4 |
| `PERPUS` | Perpustakaan UMB (Katalog Buku, E-Journal, Akses Skripsi, Denda) | 0.00% | 0.00% | **0.00%** | 4 |
| `PPKS` | Satgas PPKS (Pencegahan & Penanganan Kekerasan Seksual Kampus) | 40.00% | 50.00% | **44.44%** | 4 |
| `ULT` | Unit Layanan Terpadu Gedung D (Legalisir, Surat Keterangan Aktif, Sidang) | 0.00% | 0.00% | **0.00%** | 4 |

---

## 3. Ketahanan Model Terhadap Ragam Bahasa Mahasiswa (`linguistic_style`)

| Ragam Bahasa | Jumlah Sampel Val | Akurasi | Macro-F1 | Status Ketahanan |
|---|---|---|---|---|
| `campur_kode` | 6 | 16.67% | **11.11%** | Perlu Adaptasi Tambahan |
| `curhat_panjang` | 8 | 0.00% | **0.00%** | Perlu Adaptasi Tambahan |
| `formal_santun` | 6 | 0.00% | **0.00%** | Perlu Adaptasi Tambahan |
| `sarkasme` | 13 | 23.08% | **18.18%** | Perlu Adaptasi Tambahan |
| `slang_jakarta` | 7 | 14.29% | **12.50%** | Perlu Adaptasi Tambahan |
| `typo_singkatan` | 4 | 0.00% | **0.00%** | Perlu Adaptasi Tambahan |

---

## 4. Konfigurasi Hyperparameter Pelatihan Lokal

- **Epochs:** 1
- **Batch Size:** 16
- **Learning Rate:** 2e-05
- **Max Token Length:** 128
- **Optimizer:** AdamW (`weight_decay=0.01`)
- **Warmup Ratio:** 0.1
- **Mixed Precision:** fp16

> Laporan ini digenerate secara otomatis oleh pipeline `ml/indobert/train.py`.