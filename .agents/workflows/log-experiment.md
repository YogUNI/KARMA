# Workflow: /catat-eksperimen

Setelah eksperimen selesai, tambahkan entri di `docs/experiment_log.md` (buat file jika belum ada):

```
## <ID eksperimen> — <judul singkat> — <tanggal>
- Tujuan:
- Metode (A/B/C/D/E): 
- Penyedia dan nama model (dari env saat run): 
- Versi prompt / jumlah few-shot:
- Parameter (temperature, max_tokens, ambang, hyperparameter):
- Seed dan jumlah ulangan:
- Split yang dipakai (train/val; test hanya jika --final):
- File hasil: experiments/results/...
- Angka utama (salin dari file hasil, jangan dari ingatan):
- Catatan / temuan / hal mengejutkan:
- Tindak lanjut:
```

Aturan: angka hanya dari file hasil. Jika split test dipakai, tuliskan eksplisit dan hash `test.csv`.
