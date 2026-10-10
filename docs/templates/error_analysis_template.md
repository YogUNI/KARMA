# Analisis Kesalahan (salin ke `docs/error_analysis.md`, T-33)

Sumber: daftar kesalahan dari `ml/eval/report.py` (30-50 kasus campuran metode). Semua teks tersamar.

## 1. Ringkasan

| Kelompok penyebab | Jumlah kasus | Metode terdampak | Catatan |
|---|---|---|---|
| Sarkasme | | | |
| Multi-isu (isu terlewat) | | | |
| Implisit | | | |
| Istilah lokal/slang tak dikenal | | | |
| Label meragukan (kasus batas) | | | |
| Typo berat | | | |
| Kategori batas (FAS vs KSJ, ADM vs AKD, dst.) | | | |
| Halusinasi bukti (`evidence_ok=false`) | | | |
| Lainnya | | | |

## 2. Contoh representatif per kelompok

```
### <kelompok>
- Teks (tersamar):
- Label benar:
- Prediksi (metode):
- Dugaan penyebab:
- Usulan perbaikan (prompt/data/aturan):
```

## 3. Pelajaran dan keterbatasan

- Apa yang konsisten salah di semua metode?
- Apa yang hanya salah di LLM / hanya di IndoBERT / hanya di baseline?
- Perbaikan yang bisa dilakukan tanpa menyentuh data uji.
- Keterbatasan yang harus dinyatakan di laporan.
