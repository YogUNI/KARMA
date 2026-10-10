# Dataset Sintetis KARMA v1

> **Data ini BUATAN (template + augmentasi), bukan keluhan mahasiswa asli.** Dibuat supaya tim bisa mengembangkan dan menguji pipeline sambil menunggu respons Google Form. Semua baris `source=synthetic`.

## Isi folder

| File | Baris | Fungsi |
|---|---|---|
| `complaints_synthetic_v1.csv` | 4000 | Keluhan sintetis berlabel lengkap (kategori, prioritas, sensitif, emosi, sarkasme, tag gaya, isu + `evidence_span`) |
| `similar_pairs_synthetic_v1.csv` | 450 | Pasangan keluhan berlabel `duplikat` / `mirip` / `beda` (150 per label) untuk uji deteksi duplikat (T-34, T-35) |
| `masking_test_cases_v1.csv` | 150 | Teks dengan data pribadi **fiktif** + hasil penyamaran yang diharapkan, untuk tes `masking.py` (T-22) |

Generator: `ml/utils/generate_synthetic.py` (seed tetap, bisa dijalankan ulang: `python ml/utils/generate_synthetic.py --n 4000 --seed 42 --out data/synthetic`).

## Kolom `complaints_synthetic_v1.csv`

| Kolom | Isi |
|---|---|
| `id` | `SYN-00001` dst |
| `text` | Teks keluhan (sudah "tersamar": dosen = `DOSEN_n`) |
| `source` | selalu `synthetic` |
| `categories` | satu atau lebih kode, dipisah `|`, urutan = kategori pertama yang disebut |
| `primary_category` | kategori pertama |
| `priority` | `Rendah` / `Sedang` / `Tinggi` (rubrik di `docs/07`) |
| `sensitive` | `true` jika ada KSJ |
| `emotion` | `netral kecewa frustrasi marah cemas berharap` |
| `sarcasm` | `true`/`false` |
| `style_tags` | `formal gaul typo_berat campur_kode multi_isu panjang sarkastik implisit` |
| `n_issues` | jumlah isu (1-3) |
| `issues_json` | daftar isu: `category`, `detail`, `entities`, `evidence_span` (**dijamin substring dari `text`**) |
| `split` | `train` (90%) atau `dev_smoke` (10%) |
| `synthetic_method` | `template_v1` |

`split=dev_smoke` hanya untuk uji asap (apakah kode jalan), **bukan** val/test resmi.

## Distribusi (dihitung dari file)

Kategori utama:

| Kategori | Persen |
|---|---|
| DSN | 18.9% |
| AKD | 17.8% |
| FAS | 16.4% |
| ADM | 15.4% |
| KEU | 12.4% |
| KMH | 7.6% |
| LNN | 5.8% |
| KSJ | 5.7% |

Prioritas:

| Prioritas | Persen |
|---|---|
| Sedang | 43.2% |
| Tinggi | 37.8% |
| Rendah | 19.0% |

Emosi:

| Emosi | Persen |
|---|---|
| frustrasi | 30.1% |
| cemas | 24.0% |
| kecewa | 21.8% |
| marah | 16.5% |
| netral | 4.5% |
| berharap | 3.2% |

Tag gaya (satu baris bisa punya beberapa tag): campur_kode=653, formal=652, gaul=2019, implisit=363, multi_isu=1259, panjang=144, sarkastik=212, typo_berat=676.
Sarkasme: 212 baris. Sensitif: 228 baris. Isu per keluhan: 1 isu=2741, 2 isu=813, 3 isu=446.

## Aturan pelabelan yang dipakai generator (samakan dengan `docs/07`)

1. Keselamatan fisik akibat **fasilitas** (misal lampu tangga mati) = `FAS`, prioritas `Tinggi`, `sensitive=false`.
2. Ancaman/pelecehan/perundungan/diskriminasi oleh **orang** = `KSJ`, `sensitive=true`, prioritas `Tinggi`.
3. Dosen kasar/ngomel = `DSN` (bukan KSJ). Dipermalukan berulang atau diskriminasi = `KSJ`.
4. Prioritas keluhan multi-isu = prioritas tertinggi dari isu-isunya. Kalimat "satu angkatan ngalamin" menaikkan `Sedang` menjadi `Tinggi`.
5. Keluhan formal bernada datar bisa berlabel emosi `netral`.

Kalau tim memutuskan aturan lain di `docs/07`, **ubah generator dan buat ulang**, jangan hanya mengubah dokumen.

## ⚠️ Keterbatasan (baca sebelum memakai)

1. **Teks berasal dari template.** Kalimatnya berulang pola. Model (terutama IndoBERT/TF-IDF) akan menghafal pola dan mendapat skor tinggi yang **menipu**. Jangan pernah melaporkan skor di data ini sebagai hasil.
2. **Tidak ada kasus batas yang ambigu.** Label dibuat dari konstruksi, jadi selalu "benar". Data asli penuh ambiguitas, label meragukan, dan topik di luar dugaan.
3. **Variasi bahasa terbatas.** Slang, typo, dan campur kode dibuat dengan aturan sederhana, tidak sekaya tulisan mahasiswa sungguhan. Tag `implisit` hanya mendekati; bentuknya relatif terbatas.
4. **Distribusi tidak realistis.** Prioritas `Tinggi` cukup banyak (karena keluhan multi-isu mengambil prioritas tertinggi), emosi `berharap` sedikit.
5. **Pasangan duplikat/mirip** didefinisikan: `duplikat` = isu dan entitas sama dengan gaya/kalimat beda; `mirip` = isu sama dengan entitas berbeda (dosen/mata kuliah/unit dst.); `beda` = kategori berbeda. Ini definisi buatan, bukan penilaian manusia.
6. Data pribadi pada `masking_test_cases` **fiktif** (NIM berawalan `00`, telepon berawalan `0800`, email `example.com`, nama umum karangan).

## Boleh dan tidak boleh

| Boleh | Tidak boleh |
|---|---|
| Smoke test pipeline, mock end-to-end, seed demo dashboard | Jadi data **test** atau **val** resmi |
| Mengembangkan baseline/IndoBERT versi awal (cek kode jalan) | Melaporkan skor di data ini sebagai hasil di laporan |
| Tes `masking.py` dan deteksi duplikat tahap awal | Menggantikan data nyata dari Google Form |
| Menambah data **latih** (bobot kecil) bersama data nyata, **setelah** data nyata ada | Masuk ke `data/splits/test_locked/` |
| Bahan inspirasi menulis contoh few-shot (final sebaiknya dari data nyata `train`) | Dikirim ke LLM bersama klaim "ini data mahasiswa" |

## Soal "memasukkan ke otak LLM"

API LLM (Gemini/OpenAI/DeepSeek) **tidak belajar** dari data yang kita kirim; modelnya tetap sama. Data ini dipakai untuk: (1) menguji bahwa alur kode jalan, (2) latihan awal IndoBERT/baseline, (3) mengecek prompt (apakah JSON valid, kutipan bukti benar), (4) seed demo. Evaluasi yang sah tetap pakai data nyata.

## Cara memuat

```python
import pandas as pd, json
df = pd.read_csv("data/synthetic/complaints_synthetic_v1.csv")
train = df[df.split == "train"]
issues = json.loads(df.loc[0, "issues_json"])
```

## Cara memperkaya (opsional)

Untuk variasi yang lebih alami, buat data tambahan dengan LLM memakai `prompts/generate_synthetic_v1.txt`, simpan sebagai `source=synthetic`, **lewatkan `masking.py`**, dan periksa 50 sampel manual. Tetap hanya untuk train.
