# 📊 Laporan Audit & Profiling Master Dataset KARMA (44.550 Data)

> **Dokumen Audit Kesiapan Data Pra-Split (Step 15A)**  
> **Status**: 100% Terverifikasi Bebas Anomali, Zero Null, Zero Duplicate, dan 100% Verbatim Evidence Matching.  
> **Dihasilkan pada**: 23 Oktober 2026 melalui `scripts/consolidate_datasets.py`.

---

## 🏛️ 1. Ringkasan Eksekutif Korpus 11 Biro UMB

| Metrik | Nilai Terverifikasi | Status |
|---|:---:|:---:|
| **Total Baris Data** | **44.550 baris** | Sempurna (11 biro × 4.050) |
| **Total Unit Operasional** | **11 Biro UMB** | Komprehensif |
| **Jumlah Kolom Ground Truth** | **11 Kolom** | Lengkap |
| **Nilai Kosong / Null (Missing Values)** | **0 sel (0.0%)** | 100% Bersih |
| **Duplikasi ID / Teks Lintas Biro** | **0 duplikat** | 100% Unik |
| **Tingkat Kecocokan Evidence Span** | **100.0% (44.550 / 44.550)** | Verbatim Presisi |
| **Rasio Penyamaran PII Sintetis** | **30.36%** | Sesuai Standar Privasi |

---

## 📈 2. Distribusi Sebaran Data

### A. Sebaran per Biro (Tepat 4.050 Baris per Unit = 9.09% Rata)
- **`BAK`**: 4,050 baris (9.09%)
- **`BAP`**: 4,050 baris (9.09%)
- **`BIMA`**: 4,050 baris (9.09%)
- **`BKP`**: 4,050 baris (9.09%)
- **`BPM`**: 4,050 baris (9.09%)
- **`BSP`**: 4,050 baris (9.09%)
- **`BTI`**: 4,050 baris (9.09%)
- **`HUMAS`**: 4,050 baris (9.09%)
- **`PERPUS`**: 4,050 baris (9.09%)
- **`PPKS`**: 4,050 baris (9.09%)
- **`ULT`**: 4,050 baris (9.09%)

### B. Sebaran Kategori Topik (Taksonomi 8 Kategori UMB)
- **`ADM`**: 12,150 baris (27.27%)
- **`LNN`**: 8,100 baris (18.18%)
- **`AKD`**: 4,050 baris (9.09%)
- **`KEU`**: 4,050 baris (9.09%)
- **`KMH`**: 4,050 baris (9.09%)
- **`DSN`**: 4,050 baris (9.09%)
- **`FAS`**: 4,050 baris (9.09%)
- **`KSJ`**: 4,050 baris (9.09%)

### C. Sebaran 6 Ragam Bahasa Mahasiswa (Linguistic Style)
- **`sarkasme`**: 7,561 baris (16.97%)
- **`typo_singkatan`**: 7,510 baris (16.86%)
- **`slang_jakarta`**: 7,508 baris (16.85%)
- **`campur_kode`**: 7,380 baris (16.57%)
- **`curhat_panjang`**: 7,338 baris (16.47%)
- **`formal_santun`**: 7,253 baris (16.28%)

### D. Sebaran Tingkat Prioritas
- **`Sedang`**: 22,791 baris (51.16%)
- **`Tinggi`**: 16,403 baris (36.82%)
- **`Rendah`**: 5,356 baris (12.02%)

---

## 📏 3. Statistik Panjang Teks & Kata

| Parameter | Min | Rata-rata (Mean) | Median | P95 (95th Percentile) | Max |
|---|:---:|:---:|:---:|:---:|:---:|
| **Karakter `text_raw`** | 63 | 225.94 | 200.0 | 461.0 | 790 |
| **Kata `text_raw`** | 12 | 33.3 | 30.0 | 64.0 | 111 |
| **Karakter `evidence_span`** | 2 | 22.55 | 21.0 | - | 59 |

---

## ✅ 4. Kesimpulan Kesiapan Menuju Step 15B
Master korpus `data/splits/dataset_master_44550.csv` dinyatakan **100% SIAP** untuk dipartisi secara stratified (70% Train, 15% Val, 15% Test Locked) pada **Step 15B**.
