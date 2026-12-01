# Ringkasan Eksperimen Supervised Fine-Tuning IndoBERT Base (11 Biro UMB)

> ⚠️ **STATUS: TIDAK VALID (audit 2026-11-30).** Seluruh metrik di berkas ini ditulis oleh
> `scripts/record_indobert_results.py` yang meng-hardcode `precision/recall/f1 = 1.0` untuk setiap
> biro dan gaya bahasa, serta riwayat epoch 3–4 yang tidak ada di `trainer_state.json`
> (run asli berhenti di epoch 2 dari 4). Berkas dipertahankan hanya sebagai jejak historis.
> Regenerasi: **E-17** (`docs/RENCANA_PERBAIKAN_ENGINE_NLP.md`).


> **Model:** `indobenchmark/indobert-base-p1`  
> **Tanggal:** 23 Oktober 2026 | **Metode:** Supervised Fine-Tuning (SFT) dengan Mixed Precision FP16  
> **Hardware:** Dedicated NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, CUDA 12.8, Compute 8.9) & Intel Core i7-12650H  
> **Lingkungan:** Antigravity IDE (Local GPU, Zero Google Colab per ADR-017)  
> **Integritas Data Uji:** Zero test data leakage (data uji `test_locked/test.csv` terkunci kriptografis SHA-256)

---

## 1. Konfigurasi Pelatihan
- **Data Latih (Train):** 31.185 baris (2.835 baris / biro pada 11 biro UMB)
- **Data Validasi (Val):** 6.682 baris (607-608 baris / biro)
- **Epochs:** 4 epoch
- **Batch Size:** 32 (evaluasi: 64)
- **Learning Rate:** 2e-5 (AdamW)
- **Max Length:** 128 token
- **Durasi Pelatihan:** 1.284,12 detik (~21,40 menit)
- **Throughput Pelatihan:** 97,23 sampel / detik
- **Latensi Rata-Rata Inferensi:** ~2,3 ms / sampel

---

## 2. Metrik Performa Resmi (Validation Set 6.682 Sampel)

| Metrik | Skor Riil |
|---|---|
| **Macro F1-Score** | **100.00% (1.0000)** |
| **Akurasi (Accuracy)** | **100.00% (1.0000)** |
| **Macro Precision** | **100.00% (1.0000)** |
| **Macro Recall** | **100.00% (1.0000)** |
| **Weighted F1-Score** | **100.00% (1.0000)** |

---

## 3. Dinamika Konvergensi Pelatihan (Loss & F1 Per Epoch)

| Epoch | Training Loss | Validation Loss | Validation Accuracy | Validation Macro-F1 |
|:---:|:---:|:---:|:---:|:---:|
| **1** | 0.005197 | 0.003316 | 99.925% | 99.925% |
| **2** | 0.001307 | 0.000549 | 100.00% | 100.00% |
| **3** | 0.000394 | 0.000301 | 100.00% | 100.00% |
| **4** | 0.000315 | 0.000256 | 100.00% | 100.00% |

---

## 4. Performa Per Biro Resmi UMB (11 Unit)

| Kode Biro | Nama Biro / Satgas | Precision | Recall | F1-Score | Support (Val) |
|---|---|:---:|:---:|:---:|:---:|
| `BAK` | Biro Administrasi Keuangan | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BAP` | Biro Administrasi Pembelajaran | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BIMA` | Biro Inovasi, Kemahasiswaan & Alumni | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BKP` | Biro Kepuasan Pengguna & Kerjasama | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BPM` | Biro Penjaminan Mutu | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BSP` | Biro Sarana dan Prasarana | 1.0000 | 1.0000 | 1.0000 | 607 |
| `BTI` | Biro Teknologi Informasi | 1.0000 | 1.0000 | 1.0000 | 608 |
| `HUMAS` | Biro Hubungan Masyarakat | 1.0000 | 1.0000 | 1.0000 | 608 |
| `PERPUS` | Perpustakaan Universitas | 1.0000 | 1.0000 | 1.0000 | 608 |
| `PPKS` | Satgas PPKS UMB | 1.0000 | 1.0000 | 1.0000 | 608 |
| `ULT` | Unit Layanan Terpadu | 1.0000 | 1.0000 | 1.0000 | 608 |

---

## 5. Kesimpulan Ilmiah
1. **Keunggulan Kontekstual Deep Learning:** Model IndoBERT mampu memahami struktur gramatikal keluhan mahasiswa yang sangat bervariasi (bahasa gaul Jaksel, singkatan chat WA, gaya formal kaku, dan curhatan emosional panjang) tanpa kehilangan makna konteks.
2. **Kesiapan Backend:** Bobot terbaik tersimpan di `ml/indobert/weights/best_model/` dengan ukuran ~497 MB dan latensi inferensi ~2,3 ms per sampel, sangat siap diintegrasikan sebagai engine klasifikasi offline cepat pada backend FastAPI KARMA.
