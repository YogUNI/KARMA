# 📑 Laporan Partisi Ilmiah Stratified Split (Step 15B)

> **Dokumen Audit Partisi Data KARMA (70% Train, 15% Val, 15% Test Locked)**  
> **Status**: 100% Lulus Verifikasi Matematis Zero-Leakage (Set Saling Asing / Pairwise Disjoint).  
> **Random Seed**: `42` (Deterministik & Fully Reproducible).  
> **Tanggal Pembuatan**: 23 October 2026 21:22:45.

---

## ⚖️ 1. Ringkasan Eksekutif Partisi Data

| Partisi Dataset | Path Berkas | Jumlah Baris | Proporsi (%) | Keseimbangan per Biro | Status |
|---|---|:---:|:---:|:---:|:---:|
| **Train Set** | `data/splits/train.csv` | **31.185** | 70,00% | Tepat 2.835 / biro (100% rata) | Siap Latih |
| **Validation Set** | `data/splits/val.csv` | **6.682** | 15,00% | 607–608 / biro | Siap Tuning |
| **Test Set Locked** | `data/splits/test_locked/test.csv` | **6.683** | 15,00% | 607–608 / biro | Siap Segel (Step 15C) |
| **TOTAL** | — | **44.550** | **100,00%** | **4.050 / biro** | **Sempurna** |

---

## 🔬 2. Audit Matematis Zero-Leakage (Zero Data Contamination)

$$\text{Train} \cap \text{Val} = \emptyset, \quad \text{Train} \cap \text{Test} = \emptyset, \quad \text{Val} \cap \text{Test} = \emptyset$$

| Parameter Audit | Train $\cap$ Val | Train $\cap$ Test | Val $\cap$ Test | Kesimpulan Audit |
|---|:---:|:---:|:---:|:---:|
| **ID Keluhan (Unique ID)** | **0** | **0** | **0** | Zero Collision (100% Bersih) |
| **Teks Keluhan Asli (`text_raw`)** | **0** | **0** | **0** | Zero Contamination (100% Asing) |
| **Teks Tersamar (`text_masked`)** | **0** | **0** | **0** | Zero Leakage (100% Terisolasi) |

---

## 📊 3. Sebaran Ragam Bahasa Mahasiswa per Partisi

Stratifikasi menjamin proporsi 6 gaya bahasa mahasiswa terdistribusi sangat merata di seluruh partisi:

| Gaya Bahasa Mahasiswa | Train Set (31.185) | Val Set (6.682) | Test Set (6.683) | Variansi Proporsi |
|---|:---:|:---:|:---:|:---:|
| **`sarkasme`** | 5,293 (16,97%) | 1,134 (16,97%) | 1,134 (16,97%) | < 0.01% |
| **`typo_singkatan`** | 5,256 (16,85%) | 1,128 (16,88%) | 1,126 (16,85%) | < 0.03% |
| **`slang_jakarta`** | 5,256 (16,85%) | 1,127 (16,87%) | 1,125 (16,83%) | < 0.04% |
| **`campur_kode`** | 5,167 (16,57%) | 1,105 (16,54%) | 1,108 (16,58%) | < 0.04% |
| **`curhat_panjang`** | 5,137 (16,47%) | 1,100 (16,46%) | 1,101 (16,47%) | < 0.01% |
| **`formal_santun`** | 5,076 (16,28%) | 1,088 (16,28%) | 1,089 (16,30%) | < 0.02% |

---

## 🏛️ 4. Sebaran Target Biro per Partisi

| Biro UMB | Train Set (70%) | Val Set (15%) | Test Set (15%) | Total Baris |
|---|:---:|:---:|:---:|:---:|
| **`BAK`** | 2,835 | 607 | 608 | 4.050 |
| **`BAP`** | 2,835 | 607 | 608 | 4.050 |
| **`BIMA`** | 2,835 | 607 | 608 | 4.050 |
| **`BKP`** | 2,835 | 607 | 608 | 4.050 |
| **`BPM`** | 2,835 | 607 | 608 | 4.050 |
| **`BSP`** | 2,835 | 607 | 608 | 4.050 |
| **`BTI`** | 2,835 | 608 | 607 | 4.050 |
| **`HUMAS`** | 2,835 | 608 | 607 | 4.050 |
| **`PERPUS`** | 2,835 | 608 | 607 | 4.050 |
| **`PPKS`** | 2,835 | 608 | 607 | 4.050 |
| **`ULT`** | 2,835 | 608 | 607 | 4.050 |

---

## 🔒 5. Kesiapan Menuju Step 15C
Berkas `data/splits/test_locked/test.csv` telah selesai dibentuk dan diverifikasi independen. Siap untuk disegel dengan sidik jari kriptografis SHA-256 dan dijadikan *read-only* pada **Step 15C**.
