# Log Eksperimen (salin ke `docs/experiment_log.md`)

Aturan: angka **disalin dari file di `experiments/results/`**, bukan dari ingatan. Jika split `test` dipakai, tulis eksplisit dan catat hash `test.csv`.

```
## <ID eksperimen> — <judul singkat> — <tanggal>
- Tujuan:
- Metode (A/B/C/D/E):
- Penyedia dan nama model (dari env saat run):
- Versi prompt / jumlah few-shot:
- Parameter (temperature, max_tokens, ambang, hyperparameter):
- Seed dan jumlah ulangan:
- Split (train/val; test hanya jika --final):
- File hasil: experiments/results/...
- Angka utama (macro-F1 dst., salin dari file hasil):
- Biaya dan latensi rata-rata:
- Temuan / hal mengejutkan:
- Tindak lanjut:
```
