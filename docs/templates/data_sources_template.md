# Sumber Data (salin ke `docs/data_sources.md`)

| Sumber | Jenis (real/synthetic/publik) | Jumlah baris | Tanggal ambil | Lisensi/ketentuan | Persetujuan/izin | Dipakai untuk (train/val/test/pendukung) | Catatan |
|---|---|---|---|---|---|---|---|
| Google Form KARMA | real | | | persetujuan di formulir | ya | train/val/test | |
| `data/synthetic/complaints_synthetic_v1.csv` | synthetic | 4000 | | buatan tim | — | uji asap, train (bobot kecil) | **bukan** val/test |
| (dataset publik, jika ada) | publik | | | | | pendukung | cek ToS sebelum dipakai |

Aturan: data uji hanya `real`; data publik tidak masuk test; catat hash berkas split di `docs/15`.
