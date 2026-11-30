# LAPORAN AUDIT KRITIS KARMA — 30 November 2026

> Audit read-only menyeluruh: data & pelabelan, ML/model, backend/API/keamanan, frontend/ops/CI.
> **Aturan yang dipatuhi saat audit:** `data/splits/test_locked/` tidak dibuka (hanya cek keberadaan + checksum), `.env` tidak dibaca, tidak ada file proyek yang diubah, tidak ada API LLM sungguhan dipanggil.
> Semua temuan P0/P1 di bawah **diverifikasi ulang sendiri** dengan eksekusi nyata (bukan hanya membaca kode). Bukti perintah ada di §10.

---

## 1. Kesimpulan satu paragraf

Aplikasi KARMA **berfungsi** sebagai demo: backend, DB, frontend, login admin, triase, dan disposisi jalan. Tetapi **tiga lapis klaim ilmiahnya belum berdiri**: (1) skor 99,99–100% adalah artefak dataset template, bukan kemampuan model; (2) angka hasil IndoBERT di `experiments/results/` ditulis oleh skrip yang meng-*hardcode* 1.0, dan "Metode C: LLM Gemini" sebenarnya pencocok kata kunci; (3) ada celah privasi nyata yang membuat nama/NIK mahasiswa lolos ke DB & LLM, plus kunci kriptografi default ter-*commit* di kode. Status jujur saat ini: **demo internal layak, klaim akademik belum**.

---

## 2. Peta keparahan

| Domain | Skor | Alasan utama |
|---|---|---|
| Data & pelabelan | 🔴 3/10 | Seluruh 44.550 baris sintetis-template, tanpa kolom `source`, 95,5% val punya token eksklusif biro, ekspor publik melanggar aturan sanitasi sendiri |
| ML & evaluasi | 🔴 2/10 | 1-NN Jaccard = 100%, angka IndoBERT di-*hardcode*, "Gemini" = keyword matcher, test_locked belum pernah dievaluasi, tidak ada prediksi per baris |
| Backend & keamanan | 🟠 5/10 | Arsitektur & masking dasar baik, tapi kunci default di kode, history chat tak tersamar, XFF bypass rate limit, `sensitive` bisa diturunkan |
| Frontend | 🟠 6/10 | UI lengkap & rapi, tapi fallback mock senyap, kredensial demo di bundle, 6 tes untuk 13 halaman |
| Ops/CI/Rilis | 🟠 5/10 | CI 4 job jalan, tapi tanpa eslint/prettier, tanpa Dockerfile, tanpa deploy/staging |
| Dokumen & proses | 🟠 5/10 | Dokumen sangat rapi, tetapi beberapa klaim ("zero PII", "100% terverifikasi") bertentangan dengan data |

---

## 3. P0 — Temuan yang memblokir klaim akademik

### P0-1. Skor 99,99–100% adalah artefak dataset, bukan performa model
**Bukti terukur (saya jalankan sendiri, `data/splits/train.csv` + `val.csv`):**
- 1-NN Jaccard polos (tanpa training apa pun): **150/150 = 100%** akurasi label pada sampel val.
- **95,5%** baris val (6.382/6.682) memuat ≥1 **token eksklusif** biro-nya sendiri; total **1.547** token eksklusif (PPKS 414, BSP 230, BIMA 170, HUMAS 142, …).
- Duplikasi teks persis 0% dan kerangka template identik 0% → jadi bukan bocor literal, tapi **bocor leksikal**: generator menyuntik nama biro/kata kunci ke hampir tiap baris (`scripts/generate_bap_dataset.py:346`, `generate_bsp_dataset.py:286`).
- Audit subagent (independen): **99,66%** baris val punya jendela ≥8 kata yang identik dengan sebuah baris train; **53,08%** teks val bahkan menyebut nama biro tujuannya sendiri.
- Hanya **1.531–1.573** nilai `core_subject` unik untuk 31.185–37.867 baris; TTR 0,017.

**Konsekuensi:** benchmark 3-paradigma tidak bisa membedakan metode (A dan B sama-sama di plafon), klaim "IndoBERT unggul dari TF-IDF" tidak dapat dipertahankan, dan penguji yang menjalankan ablasi kata kunci akan langsung menjatuhkan angka ini.

### P0-2. Angka hasil IndoBERT ditulis manual (hardcoded 1.0)
`scripts/record_indobert_results.py:34-45` menetapkan `precision/recall/f1_score = 1.0` secara literal untuk semua 11 biro, `:47-54` akurasi/F1 per gaya bahasa = 1.0, `:56-61` confusion matrix diagonal dibangun manual, `:109-115` riwayat epoch 3–4 di-*hardcode*.
Bukti pendukung: `trainer_state.json` di checkpoint hanya mencatat **2 evaluasi** (epoch 1: 0,99925; epoch 2: 1,0) pada `global_step 1950` dari `max_steps 3900` → pelatihan berhenti di epoch 2, bukan 4 seperti yang dilaporkan `indobert_summary.md`.
**Melanggar Aturan Wajib #7 (angka tidak boleh dikarang).** Ini temuan paling berbahaya karena masuk ke naskah & presentasi.

### P0-3. "Metode C: LLM Gemini" bukan LLM
`ml/eval/run_3way_benchmark.py:109-149` — `predict()` hanya `text.lower()` + pencocokan daftar kata kunci per biro + fallback `ULT`. Tidak ada panggilan API sama sekali; parameter `use_live_api` tidak dipakai.
Bukti fisika: latensi **0,04 ms/sampel** dan total **0,25 detik untuk 6.682 sampel** — mustahil untuk API. Namun dilaporkan sebagai "Google Gemini Domain Knowledge Engine", hardware "Cloud/API", biaya "Rp 7.500/1.000 keluhan" (angka biaya yang tidak pernah diukur, dan di file lain tertulis Rp 150.000 → tidak konsisten).
**Akibat:** angka 61,63% / macro-F1 60,85% harus diganti labelnya menjadi "Baseline Heuristik Kata Kunci", atau evaluasi Gemini dijalankan sungguhan.

### P0-4. Test set terkunci belum pernah dievaluasi; tidak ada prediksi per baris
- Tidak ada flag `--final`, tidak ada satu pun berkas hasil dengan `split=test` di `experiments/results/`.
- Checksum `test.csv` = `2febf653…aa01c9` cocok dengan `checksum.sha256` → test set **utuh dan belum terpakai** (kabar baik: masih bisa dipakai sebagai satu-satunya angka final).
- Tidak ada `predictions.jsonl` per baris untuk metode mana pun → semua metrik (termasuk yang 1,0) tidak dapat direproduksi dari berkas.

### P0-5. Skema & provenance data tidak sesuai kontrak
- Kolom `source` (`real`/`synthetic`) yang diwajibkan `docs/07:72` **tidak ada** di 11 CSV biro, di splits, maupun di ekspor publik. `docs/07:5` mensyaratkan test = 100% tulisan manusia asli → **tidak dapat dibuktikan sama sekali**.
- Kolom `sensitive`, `sarcasm`, `style_tags`, `anotator` juga tidak ada.
- `emotion` memakai **90 nilai majemuk** di luar enum resmi 6 nilai (`docs/07`): 88,1% baris di luar enum, `netral` = 0 baris.
- `topic_category` aktual (AKD/DSN/FAS/KEU/KMH/LNN/ADM/KSJ) berbeda dari contoh di `dataset-metadata.json` (AKAD/IT/DOSEN/BEASISWA); `ADM` 27,3% vs 9,1% kategori lain tanpa penjelasan.

---

## 4. P1 — Privasi & keamanan (semua diverifikasi dengan eksekusi)

### P1-1. `JWT_SECRET` dan `CONTACT_ENCRYPTION_KEY` punya nilai default valid di kode
`backend/app/core/config.py:43` → `"supersecret_karma_key_for_development_only_change_in_production"`; `:71` → kunci Fernet lengkap `"x3iJKnEM5QmhrBc7NUb7n3FthQGf8aDSYEH0lEWD5i4="`.
**Dampak:** siapa pun yang memegang repo bisa menandatangani JWT `super_admin` palsu dan mendekripsi seluruh kontak mahasiswa. Melanggar Aturan #3 dan `docs/10 §2`.

### P1-2. Riwayat chat dikirim ke LLM **tanpa masking**
`chat_service.py:794` hanya memasking `request.message`; `:809-813` meneruskan `history=request.history` mentah; `:300-302` merangkai `f"{sender}: {msg.content}"` apa adanya. `schemas/chat.py` tidak membatasi jumlah/role history.
**Dampak:** nama, NIM, HP, email di riwayat percakapan → Gemini/API pihak ketiga. Melanggar Aturan #4 secara langsung.

### P1-3. Sensor PII bocor pada pola umum (uji nyata)
| Input | Hasil `text_masked` |
|---|---|
| `saya Budi Santoso nim 41521010045 mau nanya` | `saya Budi Santoso nim [NIM] mau nanya` ❌ nama lolos |
| `Budi Santoso, mahasiswa semester 5, komplain AC` | tidak berubah ❌ |
| `nama: budi santoso, NIK 3171234567890001` | tidak berubah ❌ nama + NIK 16 digit lolos |
| `pak ahmad tidak masuk kelas` | tidak berubah ❌ |
| `NIM saya 415210100450` | ✅ benar |

Penyebab: `masking.py:123-131` hanya mengenali `nama saya|aku|nama ku|a.n.` + huruf kapital; tidak ada NIK 16 digit, nomor rekening, sapaan `pak/bu <nama>`, atau nama huruf kecil.

### P1-4. Rate limiter bisa dilewati total dengan header `X-Forwarded-For`
`rate_limiter.py:29-33` mengambil entri pertama XFF tanpa daftar proxy tepercaya. Uji live: 8× login dengan XFF berbeda → semuanya 401 (tidak kena limit); tanpa header → 429 pada percobaan ke-6. **Brute-force password admin tanpa batas, spam POST keluhan (biaya LLM) tanpa batas.**

### P1-5. Flag `sensitive` bisa diturunkan tanpa audit → balasan otomatis untuk kasus KSJ
`schemas/admin.py:98` `sensitive: Optional[bool]`; `admin_complaints.py:440-441` menulis langsung `complaint.sensitive = payload.sensitive` tanpa AuditLog. Pemeriksaan "kasus sensitif tidak boleh auto-reply" hanya melihat nilai saat itu → **melanggar Aturan #5**.

### P1-6. `/api/admin/clusters` membocorkan tiket biro lain (termasuk PPKS)
`admin_stats.py:221-228` memfilter klaster berdasarkan kategori, tetapi `:259-275` mengembalikan **seluruh** anggota (`ticket_code` + `summary`) tanpa memeriksa `target_biro`/`sensitive` anggota. Klaster memang menampung keluhan lintas biro (`duplicates.py:150-183`) → petugas BSP bisa membaca ringkasan kasus PPKS.

### P1-7. Ekspor publik melanggar aturan sanitasi proyek sendiri (Aturan #15)
Terukur pada `data/public_export/indonesian_campus_complaints_44k.csv` (44.550 baris):
| Pola terlarang | Jumlah baris |
|---|---|
| Token `[NAMA]` / `[NIM]` tersisa | **353** |
| Nama orang nyata **"Haikal Al-Fatih"** (nama anggota tim!) | **44** |
| Menyebut "Mercu Buana" (harus digeneralisasi jadi "kampus") | **168** (subagent: 2.163 baris memuat "UMB") |
| Domain `mercubuana.ac.id` | 992 (subagent) |
| NIM digit ≥9 | 0 ✅ |

Sementara `docs/PROGRESS.md:423` dan README ekspor mengklaim **"zero PII"** → melanggar Aturan #7 (klaim tanpa dasar).

### P1-8. Rilis publik memuat seluruh 44.550 baris, termasuk 6.683 baris test internal
`public_export/train.csv` = 35.640, `val.csv` = 8.910 (split 80/20 berbeda dari 70/15/15 internal) dan CSV gabungan berisi semua baris → **isi test_locked ikut terpublikasi** ke HF/GitHub/Kaggle, sehingga "test terkunci" tidak lagi held-out terhadap publik.

---

## 5. P2 — Rekayasa, konsistensi, operasional

| # | Temuan | Bukti | Dampak |
|---|---|---|---|
| 1 | `PATCH /api/admin/complaints/{id}` **selalu 500** saat ubah prioritas | `admin_complaints.py:429-436` mengirim `reason=`, kolom itu tidak ada di `models.py:189-202` | Koreksi prioritas admin mati total, tidak tercatat di `overrides` |
| 2 | Embedding "MiniLM" sebenarnya *feature hashing* MD5/SHA-256 128-dim | `services/embeddings.py:26-55`; `config.py:65` `EMBEDDING_MODEL` ditulis ke DB sebagai `model_name` | Label artefak menyesatkan; tidak ada sentence-transformers; evaluasi duplikat (E5) tidak pernah ada |
| 3 | Topic modeling tidak valid | `topic_modeling_summary.json`: explained variance **6,99%**; topik 1 berjudul BSP tapi `dominant_biro` BKP; kata kunci didominasi `satgas_ppks`, `tlg`, `umb`, `nim` | Tidak layak jadi deliverable akademik |
| 4 | `SQLAlchemy echo=True` pada ENVIRONMENT default `development` | `db/session.py:24` | `text_masked` tercetak ke log (melanggar Aturan #4) |
| 5 | Komentar feedback chatbot dicatat mentah ke log | `api/chat.py:119-123` | Teks pribadi masuk log permanen |
| 6 | `/api/admin/benchmark/simulate` kirim teks mentah ke LLM/IndoBERT tanpa masking + bocorkan `str(e)` | `admin_stats.py:344-430` | Pelanggaran Aturan #4 + information disclosure |
| 7 | Maintenance & hotline PPKS bisa diubah admin biro mana pun | `api/health.py:49-77` (tanpa cek role) | Satu petugas bisa mematikan layanan / mengalihkan hotline korban |
| 8 | `biro` default `'ALL'` diperlakukan setara super_admin | `models.py:35`, `admin_complaints.py:62` | Akun tanpa biro otomatis akses global |
| 9 | Tanpa `conftest.py`; tes API pakai `MagicMock` Session | tidak ada file; `tests/test_auth_api.py:31-35` | Bug ORM nyata (mis. `Override.reason`) lolos; tak ada guard "tes hanya di DB `_test`" |
| 10 | Frontend fallback ke data mock **tanpa penanda** | `lib/api.js:12-30`, dipakai di :117,:130,:154,:168 | Saat demo backend mati, tiket/status/login palsu tampil seolah nyata — risiko klaim fiktif di sidang |
| 11 | Kredensial demo hardcoded & prefill otomatis | `AdminLogin.jsx:6,33-34,259-350` | Masuk bundle publik |
| 12 | Tanpa eslint/prettier (padahal DoD mewajibkan) | `package.json` | Standar AGENTS.md §8 tidak terpenuhi |
| 13 | Bundle 981,81 kB satu chunk, tanpa code-splitting | build log | First load lambat, halaman publik ikut membawa Recharts |
| 14 | Tes frontend 6 file untuk 13 halaman; nol tes di Kirim/Status/AdminLogin/Dashboard/Inbox | `src/test/` | Alur inti bisa rusak tanpa terdeteksi |
| 15 | Tanpa Dockerfile backend/frontend, CI tanpa build image/deploy | `find -iname Dockerfile*` kosong | Tidak ada jalur rilis yang reproducible untuk Desember 2026 |
| 16 | Drift dokumen vs kode | docs/04 (status 4 nilai vs 6; kolom `admins.name/biro` tak terdokumentasi), docs/05 (`reanalyze` tak ada; 8 endpoint tak terdokumentasi), docs/08 (merujuk 6 skrip yang tidak ada) | Penguji membaca dokumen lalu menemukan beda |

---

## 6. Yang sudah bagus (jangan dirombak)

- **Arsitektur & pemisahan layanan** rapi: `masking → normalizer → analyzer → rag → reply`, provider LLM terabstraksi (`llm_provider.py`), fallback provider.
- **Privasi dasar benar**: teks mentah tidak dipersistensi (hanya `text_masked` + `contact_encrypted`), peta pengganti nama hanya di memori, kontak dienkripsi Fernet sebelum disimpan.
- **Query berparameter** di seluruh kode (tidak ada f-string SQL) — Aturan #11 dipatuhi.
- **Tidak ada balasan terkirim tanpa persetujuan admin** — dipatuhi.
- **LLM selalu di-mock di tes** — dipatuhi.
- **Struktur data terkunci & checksum**: `test.csv` utuh, `checksum.sha256` cocok, split 70/15/15 tanpa duplikat persis.
- **Dokumentasi 25 dokumen bernomor** konsisten sebagai sistem, CI 4 job berjalan, 31 tes frontend + 35 file tes backend lulus.
- **Integrasi kamus Lukman** benar-benar programatis (11.969 entri terbaca generator; 37.867 baris punya `referensi_lukman_id` valid) �� Aturan #14 dipatuhi secara teknis.
- **UI/UX** sudah jauh di atas rata-rata proyek mata kuliah (navbar sticky sudah diperbaiki hari ini, triage card, mading kategori, chatbot).

---

## 7. Jawaban langsung atas pertanyaan "model perlu dilatih ulang? data perlu ditambah?"

**Ya, latih ulang — tapi melatih ulang SEKARANG akan mereproduksi 100% palsu yang sama.** Urutan yang benar:

1. **Perbaiki data dulu (wajib, tanpa ini retraining sia-sia).**
   - Tambah kolom `source` (`real`/`synthetic`) dan isi jujur: saat ini 44.550 baris = `template_generated`.
   - Dedup/near-dup *clustering* template (MinHash/SimHash), lalu **split per keluarga template**, bukan per baris.
   - Kumpulkan **data manusia asli**: minimum 250–400 keluhan riil per biro (2.750–4.400 total) dengan pelabelan ganda + Cohen's kappa, ditandai `source=real`, khusus untuk val & test.
   - Tambah 1.000–1.500 kasus adversarial per gaya bahasa (sarkasme, typo berat, campur kode, implisit) untuk menguji ketahanan.
   - Naikkan keragaman `core_subject` ke ≥8.000 nilai unik (sekarang 1.573).
   - **Jangan menambah baris template** — itu hanya memperbesar duplikasi.
2. **Baru latih ulang.** IndoBERT: 3–5 seed (mean ± std), `class_weight` untuk PPKS, label smoothing, kalibrasi (temperature/ECE) karena routing memakai ambang 0,75/0,85 dan model terbukti *overconfident* (salah di conf 0,94). Baseline: pilih hyperparameter lewat CV di train+val, dan **evaluasi model yang benar-benar di-deploy** (calibrated SVM), bukan model lain.
3. **Evaluasi sekali di `test_locked`** dengan mode `--final` (konfigurasi dibekukan + hash), simpan `predictions.jsonl` per baris, lalu hitung metrik dari file itu.
4. **Baru klaim.** Laporkan dua rezim terpisah: "in-distribution (template)" vs "out-of-template (manusia)". Yang masuk naskah adalah rezim kedua.

**Kalau ditanya "cukup tidak datanya?"** — untuk volume: cukup (44.550, 4.050/unit). Untuk **kualitas & keaslian: belum**. Nilai ilmiah proyek ini saat ini bertumpu pada klaim yang justru paling rapuh (data masif), sehingga prioritas bukan menambah jumlah, melainkan **mengganti sebagian dengan data riil + memisahkan protokol evaluasi**.

---

## 8. Rencana perbaikan berurutan (prioritas × dampak)

### Tahap 0 — Integritas (1–2 hari, wajib sebelum ada yang dikumpulkan/dipresentasikan)
1. Hapus `scripts/record_indobert_results.py`; tandai `experiments/results/indobert_val.json`, `indobert_summary.md`, `baseline_summary.md`, `benchmark_3way_summary.*` sebagai **TIDAK VALID** sampai dihasilkan ulang dari prediksi nyata.
2. Ganti label "Metode C: LLM Gemini" → "Baseline Heuristik Kata Kunci" di semua dokumen/presentasi; hapus kolom biaya API fiktif.
3. Turunkan klaim "zero PII" dan "100% terverifikasi" di PROGRESS/README menjadi status temuan.
4. Hapus default `JWT_SECRET` & `CONTACT_ENCRYPTION_KEY` (fail-fast bila kosong), rotasi kunci Fernet, bersihkan riwayat Git.

### Tahap 1 — Privasi & keamanan (3–5 hari)
5. Masking: history chat, nama tanpa pemicu, NIK 16 digit, nomor rekening, sapaan `pak/bu`; tambah tes regresi "tidak ada PII di prompt".
6. Rate limiter: `TRUSTED_PROXIES`, ambil entri XFF paling kanan, limiter per akun untuk login.
7. Larang penurunan `sensitive` (hanya false→true) + AuditLog wajib; blokir draf balasan untuk keluhan yang pernah KSJ.
8. Filter `/admin/clusters` per biro + kecualikan `sensitive` untuk non-PPKS.
9. Sanitasi ulang ekspor publik: hapus kalimat pembuka identitas, ganti domain/gedung/UMB, buang `[NAMA]`/`[NIM]`, hilangkan baris test dari rilis publik, dan tambahkan tes yang menggagalkan build bila pola terlarang muncul.
10. Matikan `echo` SQL; jangan log komentar feedback; masking di `/benchmark/simulate` + pesan error generik.

### Tahap 2 — Data & model (3–6 minggu)
11. Skema kanonik: `source`, `sensitive`, `sarcasm`, `style_tags`, `emotion_detail`; enum emosi 6 kelas (+detail); samakan `topic_category` dengan dokumen.
12. Kumpulkan data riil (target 2.750–4.400 baris, ≥250/biro) → val & test manusia; split per keluarga template.
13. Retraining sesuai §7.2 + evaluasi `--final` + `predictions.jsonl`.
14. Perbaiki topic modeling (stopword template, uji jumlah topik dengan coherence, validasi manusia) atau turunkan dari deliverable.
15. Ganti embedding hash → sentence-transformers sungguhan, atau ganti nama artefak jadi jujur; jalankan E5 (evaluasi duplikat).

### Tahap 3 — Rekayasa & rilis (2–3 minggu, paralel)
16. Perbaiki bug `Override(reason=)` (+ migrasi/tes), tambah `conftest.py` + guard DB `_test`, tes PATCH/otorisasi/PII.
17. Frontend: badge sumber data (live/mock), fallback mock hanya bila `VITE_USE_MOCK=true`, hapus prefill kredensial dari build produksi, eslint+prettier+jsx-a11y, `React.lazy` per rute, tes untuk 10 halaman tersisa.
18. Ops: Dockerfile backend & frontend, job build image + upload artifact + staging smoke test di CI.

---

## 9. Batasan audit ini

- `test_locked` tidak dibuka (aturan proyek) — semua analisis val/train; checksum test diverifikasi utuh.
- Tidak ada training/evaluasi GPU baru dijalankan; klaim tentang artefak model berdasarkan pembacaan `trainer_state.json` + eksekusi inferensi CPU ringan.
- Uji keamanan bersifat *proof-of-concept* read-only (login gagal, header, payload invalid) — tidak ada data yang diubah/dihapus.
- `.env` tidak dibaca; status rahasia disimpulkan dari nilai default di kode.

---

## 10. Lampiran bukti (perintah & keluaran ringkas)

```text
# 1. Skor tidak sah — 1-NN Jaccard
val (sampel 150) dengan tetangga train Jaccard >= 0.9: 2 (1.3%)
nearest-neighbor(1-NN Jaccard) cocok labelnya: 150/150 (100.0%)
baris val yang mengandung >=1 token eksklusif bironya: 6382/6682 (95.5%)
token eksklusif per biro: BSP 230, PPKS 414, BIMA 170, HUMAS 142, ... total 1547
teks persis sama train↔val: 0/6682 (0.00%)  |  kerangka template sama: 0 (0.00%)

# 2. Angka di-hardcode
scripts/record_indobert_results.py:34-45 -> "precision": 1.0, "recall": 1.0, "f1_score": 1.0
checkpoint trainer_state.json -> 2 evaluasi, global_step 1950 / max_steps 3900

# 3. "Metode C" = keyword matcher
ml/eval/run_3way_benchmark.py:109-149 -> t_clean = text.lower(); if kw in t_clean: scores[biro] += weight
latensi dilaporkan 0.04 ms/sampel (6.682 sampel dalam 0.25 s)

# 4. Masking bocor
'saya Budi Santoso nim 41521010045 mau nanya' -> 'saya Budi Santoso nim [NIM] mau nanya'
'nama: budi santoso, NIK 3171234567890001'    -> tidak berubah
'pak ahmad tidak masuk kelas'                  -> tidak berubah

# 5. Rate limit bypass
8x POST /api/auth/login dengan X-Forwarded-For berbeda -> 401 semua (tidak kena 429)
tanpa header -> 429 pada percobaan ke-6

# 6. Ekspor publik
token [NAMA]/[NIM] tersisa : 353 baris
nama asli "Haikal Al-Fatih": 44 baris
"Mercu Buana"              : 168 baris
"UMB"                      : 0 baris (di CSV gabungan) / 2.163 (subagent, seluruh file)
digit NIM >= 9             : 0 baris

# 7. Kolom source tidak ada
header data/biro/*.csv & data/splits/*.csv: id, text_raw, text_masked, target_biro,
topic_category, core_subject, entities_json, evidence_span, priority, emotion, linguistic_style

# 8. Bug Override
models.py Override: id, complaint_id, admin_id, field, old_value, new_value, created_at  (tanpa reason)
admin_complaints.py:435 -> Override(..., reason="Koreksi manual oleh admin biro")  -> TypeError -> 500
```

---

## 11. AUDIT KHUSUS MESIN NLP (ENGINE) — tambahan 1 Des 2026

> Fokus: apa yang benar-benar memutuskan disposisi di produksi, dan apakah hasilnya aman untuk mahasiswa asli.
> Metode: pembacaan kode engine + **uji perilaku nyata** pada 61 keluhan mahasiswa UMB yang saya tulis sendiri di luar template generator (4–6 kasus per biro, 6 gaya bahasa, 3 multi-intent, 3 adversarial, 3 ambigu). Semua angka di bawah hasil eksekusi, bukan perkiraan.

### 11.1 Model yang sudah dilatih TIDAK PERNAH TERMUAT di produksi (Critical)
`analyzer.py:185-206` mengimpor `from ml.indobert.predict import ...` dan `from ml.baseline.predict_baseline import ...`, tetapi backend dijalankan dengan `uvicorn app.main:app` dari direktori `backend/` (`docs/13:135`) sehingga root repo tidak ada di `sys.path`.

Bukti eksekusi (kondisi identik produksi):
```
DEBUG app.services.analyzer: IndoBERT predictor load skipped/unavailable: No module named 'ml'
DEBUG app.services.analyzer: Baseline predictor load skipped/unavailable: No module named 'ml'
predict_local_models('ac di d-202 mati total') -> {'indobert': None, 'baseline': None, 'best_local_biro': None, 'best_local_conf': 0.0}
```
Bukti kedua: saat backend live, `nvidia-smi` → **0 MiB terpakai, tidak ada proses python di GPU**.
Ironi: `admin_stats.py:362-366` justru menyisipkan root ke `sys.path`, jadi endpoint benchmark bisa memuat model sementara jalur keluhan sungguhan tidak bisa. Kegagalan ditelan di level DEBUG sehingga tidak pernah terlihat.

**Akibat:** IndoBERT hasil training berulang-ulang itu tidak melayani satu pun keluhan. Routing produksi = LLM saja, atau leksikon heuristik saat LLM gagal/kuota habis. Baris log "Ensemble Alignment" tidak pernah muncul.

### 11.2 Prompt & katalog hanya mencakup 7–8 dari 11 biro (Critical)
| Sumber | Cakupan |
|---|---|
| `prompts/analyze_v2.txt` (skema JSON `target_biro`) | BSP, BAP, BPM, BTI, BAK, BIMA, PPKS, LNN → **tanpa ULT, HUMAS, PERPUS, BKP** |
| `prompts/fewshot_v2.json` (7 contoh) | 1 per biro: BSP, BAP, BPM, BTI, BAK, BIMA, PPKS → **0 contoh untuk ULT, PERPUS, HUMAS, BKP** |
| `prompts/knowledge/umb_biro_knowledge.json` | 8 unit (menambah HUMAS) → **tanpa ULT, PERPUS, BKP** |

LLM secara harfiah tidak bisa mengeluarkan ULT/PERPUS/BKP. Tambahan bug: prompt mengizinkan `emotion: "takut"` padahal `EmotionEnum` (`schemas/analysis.py:18-25`) tidak punya nilai itu → `ValidationError` → retry → jatuh ke fallback heuristik.

### 11.3 Akurasi nyata pada teks mahasiswa asli: 78–84%, bukan 100% (Critical)
Diukur pada 55 kasus non-ambigu (model dimuat manual agar setara produksi yang seharusnya):

| Mesin | Akurasi routing |
|---|---|
| IndoBERT fine-tuned | **43/55 = 78,2%** |
| Baseline TF-IDF + LinearSVC | 44/55 = 80,0% |
| Fallback heuristik leksikon (saat LLM offline/kuota habis) | 44/55 = 80,0% |
| Hasil AKHIR setelah ensemble alignment (dengan LLM stub yang selalu benar) | 46/55 = 83,6% |

Per biro (lokal / fallback):
`BAP 6/6`, `BAK 4/4`, `BSP 5/5`, `DITMAWA 5/5`, `PERPUS 4/4`, `PPKS 5/6`, `BKP 3/4`, `BPM 3/5`, `HUMAS 3/5`, **`ULT 3/5`**, **`BTI 2/5`**, `LNN 0/1`.

Contoh salah rute yang paling sering terjadi di dunia nyata:
| Keluhan | Seharusnya | Hasil engine | conf |
|---|---|---|---|
| "SIA down lagi, error 502 dari pagi, jadi ga bisa isi KRS" | BTI | **BAP** | 0,982 |
| "wifi kampus lemot, buka SIA timeout, padahal udah bayar UKT" | BTI | **BAK** | 0,81 |
| "e-learning dosen ga bisa upload materi, server penuh" | BTI | **BPM** | 0,987 |
| "surat keterangan aktif belum jadi 2 minggu, buat syarat beasiswa" | ULT | **BAP** | 0,995 |
| "legalisir transkrip ditolak, katanya cap basah dari fakultas" | ULT | **BAP** | 0,999 |
| "dosen statistika 3 minggu ga masuk tanpa kabar" | BPM | **BAP** | 0,942 |
| "masukan: pelayanan loket lambat, sistemnya yang bikin lama" | BKP | **ULT** | 1,000 |

Pola kegagalan: bila satu keluhan menyebut dua domain (gangguan layanan + akibat akademik), engine memilih kata kunci yang paling banyak muncul di data latih, bukan unit yang berwenang.

### 11.4 Ensemble alignment MENURUNKAN akurasi (Critical)
Dengan LLM stub yang selalu menjawab benar (55/55), model lokal **menimpa 9 keputusan benar** → hasil akhir turun ke 46/55 (83,6%). Ambang override (`analyzer.py:875`: konsensus ≥0,75 atau tunggal ≥0,85) terpenuhi pada **56/61 kasus (92%)**, dan keyakinan model salah terkalibrasi parah: jawaban salah keluar dengan conf 0,94–1,00.
→ Lapisan yang diklaim "menjamin presisi" justru menjadi jalur penurunan mutu. Sampai kalibrasi ada, model lokal sebaiknya **penasihat** (simpan di `ml_predictions`, tandai `needs_human_review` bila tidak sepakat), bukan penimpa.

### 11.5 Kasus kekerasan non-seksual lolos dari PPKS (Critical)
"teman saya sering **dipukul dan dihina** sama kakak tingkat di organisasi" → model lokal **DITMAWA (conf 0,995)** dan fallback heuristik juga **DITMAWA**. Hanya flag `sensitive` dari LLM yang menyelamatkannya.
Penyebab: leksikon KSJ (`analyzer.py:297-315`) tidak memuat `dipukul`, `dihina`, `dikeroyok`, `ditampar`, `disentuh`, `dipaksa`, `penyiksaan`, `KDRT`.
Risiko: bila LLM mengembalikan `sensitive=false`, guard `analyzer.py:873` tidak berlaku → laporan kekerasan didisposisi ke kemahasiswaan dengan keyakinan 99,5% **tanpa** `needs_human_review`, dan bisa dibuatkan draf balasan otomatis.

### 11.6 Embedding "semantik" tidak semantik → deteksi duplikat & klaster mati untuk teks nyata (High)
`embeddings.py:26-55` = hashing n-gram karakter 3/4 ke 128 dimensi (MD5/SHA-256), tetapi `config.py:65` mencatat `paraphrase-multilingual-MiniLM-L12-v2` ke kolom `model_name` di DB.
Hasil ukur:
| Pasangan | cos |
|---|---|
| "AC mati di kelas D-202, panas sekali" vs "pendingin ruangan tidak dingin di ruang kuliah D-202" (paraphrase sejati) | **0,3585** |
| "UKT sudah saya bayar tapi status belum lunas" vs "tagihan kuliah masih tercatat belum dibayar padahal sudah transfer" | 0,5536 |
| "dosen tidak pernah masuk kelas" vs "mobil parkir di basement" (tidak berhubungan) | 0,2233 |
| "AC di D-202 mati total" vs "AC ruang D-202 tidak dingin sama sekali" | 0,5044 |

Ambang produksi: duplikat ≥0,85, mirip ≥0,65. **Paraphrase asli tidak pernah mencapai ambang "mirip"** → fitur duplikat & klaster isu hanya menyala pada teks template yang nyaris identik; di pemakaian nyata `/admin/clusters` praktis kosong.

### 11.7 Keluhan multi-intent tidak bisa didisposisi ke dua biro (High)
Tabel `issues` (`db/models.py`) **tidak punya kolom `target_biro`** — hanya `category`. Routing memakai satu `target_biro` di level keluhan, dan `analyzer.py:889-890` hanya menyelaraskan `issues[0]`.
Akibat: keluhan "AC mati + wifi lemot" (bentuk paling umum di kampus) hanya sampai ke satu unit; unit lain tidak pernah melihatnya.

### 11.8 Inbox biro berisik lintas unit (High)
`admin_complaints.py:28-41` memetakan BTI, ULT, PERPUS → `ADM` dan HUMAS, BKP → `LNN`; filter `:142-150` memakai `target_biro == biro **OR** issues.category IN allowed_cats`. Karena OR, petugas ULT melihat semua tiket ADM (termasuk milik BTI dan PERPUS), dan petugas HUMAS/BKP saling melihat tiket LNN. Untuk "biro terbantu", filter harus AND pada `target_biro`.

### 11.9 Tidak ada SLA & notifikasi untuk biro (High, sisi operasional)
Tidak ada kolom SLA/tenggat di `db/models.py`, tidak ada layanan notifikasi (email/WA/Telegram) di `backend/app/services/`. SLA hanya muncul sebagai teks FAQ chatbot (`chat_service.py:549-553`). Petugas harus membuka dashboard secara manual; tidak ada pengingat tiket baru, hitung mundur tenggat, atau eskalasi.

### 11.10 Jalur fallback terlalu kasar (Medium)
- Prioritas: `Tinggi` hanya bila ada kata urgensi, selain itu `Sedang` — **tidak pernah `Rendah`** (`analyzer.py:738`).
- Emosi: `KECEWA` bila ada kata tertentu, selain itu `NETRAL`; `sarcasm` selalu `False` (`analyzer.py:768-771`) → klaim ketahanan 6 gaya bahasa tidak teruji di jalur ini.
- `core_subject` = kalimat pertama yang dipotong 200 karakter (`analyzer.py:741-750`) dan `evidence_span` = 80 karakter pertama (`:752`, `:325`) → USP "inti masalah 1 kalimat padat" berubah menjadi pemotongan teks, dan UI menampilkan kutipan yang bukan bukti.

### 11.11 Yang sudah benar di engine (pertahankan)
- Masking → normalisasi leksikon → analisis, dan teks mentah tidak pernah dikirim (`complaint_service.py:53-59`).
- Flag sensitif dari leksikon **tidak bisa diturunkan** oleh LLM (`complaint_service.py:106-115`) — desain yang benar.
- Blokir keras draf balasan otomatis untuk kasus sensitif (`admin_complaints.py:475-484`, HTTP 409).
- Deteksi prompt injection + escaping delimiter + sanitasi keluaran (`security_guard.py`), retry dengan prompt perbaikan bila JSON rusak, dan fallback yang tetap menyimpan tiket.
- Retrieval RAG hybrid (60% vektor + 40% leksikal, difilter per biro) mengembalikan bagian SOP yang secara topik masuk akal: query UKT → "Prosedur Pembayaran" (sim 0,758), query Turnitin → "Prosedur Uji Plagiasi" (0,574).

### 11.12 Urutan perbaikan engine (retraining paling akhir)
**P0 — 1–3 hari, tanpa training:**
1. Perbaiki pemuatan model: sisipkan root repo ke `sys.path` di `app/main.py` (atau jadikan `ml` paket terinstal), naikkan log kegagalan ke WARNING/ERROR, dan expose `models_loaded` di `/api/health`. Tambah tes yang gagal bila predictor `None`.
2. Lengkapi taksonomi prompt: 11 unit di enum JSON + katalog + minimal 2 contoh few-shot per unit (22 contoh). Hapus `takut` dari prompt atau tambahkan ke `EmotionEnum`.
3. Ubah ensemble: model lokal jadi penasihat (simpan prediksi + tandai `needs_human_review` saat tidak sepakat), jangan menimpa keputusan LLM.
4. Guard KSJ sebelum model: perluas leksikon kekerasan (dipukul, dihina, dikeroyok, ditampar, disentuh, dipaksa, penyiksaan, KDRT), paksa PPKS + `sensitive` + `needs_human_review`, dan buat tidak bisa di-override.

**P1 — 1–2 minggu:**
5. Tambah kolom `target_biro` di tabel `issues` (migrasi Alembic) + disposisi per isu; ubah filter inbox jadi AND.
6. Ganti embedding hash → sentence-transformers sungguhan, lalu kalibrasi ulang ambang duplikat dari distribusi terukur (0,85/0,65 jelas terlalu tinggi untuk teks nyata).
7. Kalibrasi probabilitas (temperature scaling di val, laporkan ECE), tentukan ambang dari kurva precision-coverage, dan tambah jalur abstain → review manusia.
8. Perbaiki prioritas/emosi/core_subject di jalur fallback (bukan pemotongan kalimat pertama).

**P2 — sebelum rilis:**
9. Bangun set uji nyata: 300–500 keluhan tulisan mahasiswa UMB asli, dilabel 2 anotator + Cohen's kappa. Ini satu-satunya cara membuktikan "tidak ada miss".
10. Baru retraining: dedup keluarga template, split per keluarga, class weight PPKS, dan **hard negative** untuk pasangan yang sering tertukar (BTI vs BAP, ULT vs BAP, BPM vs BAP, BKP vs ULT).
11. Evaluasi sekali di `test_locked` dengan `--final` + simpan prediksi per baris.
12. Jadikan 61 kasus uji ini sebagai `backend/tests/test_engine_routing_realworld.py` dengan ambang akurasi (mis. ≥90%) agar regresi tertangkap CI.
13. Sisi operasional biro: kolom SLA/tenggat + notifikasi (email/WA) saat tiket masuk, hitung mundur, eskalasi otomatis, ekspor CSV, dan aksi massal.

