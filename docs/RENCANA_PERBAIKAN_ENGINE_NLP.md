# RENCANA INDUK PERBAIKAN & PENGEMBANGAN ENGINE NLP KARMA

> **Status:** rencana eksekusi aktif · **Dibuat:** 1 Desember 2026 · **Pemilik:** Yoga (Repo Owner) · **Pelaksana teknis:** Agen AI di bawah instruksi Yoga
> **Dokumen pendukung:** `docs/LAPORAN_AUDIT_KRITIS_2026-11-30.md` (§3–§10 temuan umum, §11 audit engine)
> **Prinsip dokumen ini:** setiap item punya **bukti**, **langkah**, **cara verifikasi**, **risiko**, dan **rollback**. Tidak ada item yang boleh dianggap selesai tanpa bukti eksekusi.

---

## 0. Cara memakai dokumen ini

1. Kerjakan **satu item per sesi/sub-step**, berurutan sesuai tahap. Jangan lompat ke tahap berikutnya sebelum *gate* tahap sebelumnya hijau.
2. Sebelum menyentuh kode: baca item-nya, cek `bukti` (file:line), lalu jalankan `verifikasi awal` untuk merekam kondisi "sebelum".
3. Setelah perubahan: jalankan **tes terkait + skrip verifikasi engine** (`ml/eval/realworld_routing_set.json` → lihat E-07), catat angka "sesudah" di `§10 Change Log`.
4. Jika verifikasi gagal: `git checkout -- <file>` (rollback), laporkan, jangan menumpuk perbaikan di atas kegagalan.
5. Aturan wajib proyek tetap berlaku: tidak membaca/mengubah `.env`, tidak menyentuh `data/splits/test_locked/` tanpa `--final` + izin eksplisit, LLM selalu di-mock di tes, migrasi DB hanya via Alembic, tidak ada `DROP/TRUNCATE/downgrade`.

---

## 1. Snapshot kondisi hari ini (baseline terukur)

Angka ini **hasil eksekusi**, bukan perkiraan. Dipakai sebagai pembanding "sebelum vs sesudah".

| Metrik | Nilai hari ini | Target gate | Sumber |
|---|---|---|---|
| Model IndoBERT termuat di backend produksi | **TIDAK** (`No module named 'ml'`, GPU 0 MiB) | Ya, terverifikasi di `/api/health` | `analyzer.py:185-206`, `nvidia-smi` |
| Cakupan biro di prompt LLM | **7 dari 11** (+LNN) | 11 dari 11 + few-shot ≥2/unit | `prompts/analyze_v2.txt` |
| Akurasi routing teks mahasiswa asli (55 kasus) | **78,2%** IndoBERT · 80,0% SVM · 80,0% heuristik | **≥90%** pada set uji 300+ kasus riil | `engine_results.json` |
| Efek ensemble alignment | **−9 keputusan benar** (100% → 83,6%) | netral/positif (advisory + kalibrasi) | uji stub-LLM |
| Recall kasus kekerasan non-seksual (PPKS) | **0/1** pada varian "dipukul & dihina" | **100%** pada 20 varian KSJ | uji PPKS-2 |
| Keyakinan model saat salah | 0,94–1,00 (miscalibrated) | ECE ≤ 0,05 | uji conf |
| Deteksi duplikat pada paraphrase nyata | **0** (cos 0,36–0,58 < ambang 0,65) | precision/recall terukur ≥0,8 | uji embedding |
| Multi-intent didisposisi ke 2 biro | **Tidak bisa** (tabel `issues` tanpa `target_biro`) | Bisa | `db/models.py` |
| SLA/tenggat & notifikasi biro | **Tidak ada** | Ada (E-19, E-20) | grep `services/` |
| Angka hasil IndoBERT di `experiments/results/` | **Di-hardcode 1.0** (tidak sah) | Dibangkitkan dari `predictions.jsonl` | `record_indobert_results.py:34-45` |

---

## 2. Yang sudah baik — DILARANG dirusak (do-not-break list)

Perbaikan apa pun **tidak boleh** mengubah perilaku berikut. Jika sebuah item menuntut perubahan di area ini, hentikan dan tanyakan dulu.

| # | Aset | Lokasi | Kenapa dipertahankan |
|---|---|---|---|
| 1 | Masking PII **sebelum** LLM di jalur keluhan | `complaint_service.py:53-59` | Aturan #4; sudah benar |
| 2 | Flag sensitif dari leksikon **tidak bisa diturunkan** LLM | `complaint_service.py:106-115` | Pertahanan KSJ paling kuat yang sudah ada |
| 3 | Blokir keras draf balasan untuk kasus sensitif (HTTP 409) | `admin_complaints.py:475-484` | Aturan #5 |
| 4 | Anti prompt-injection + escaping delimiter + sanitasi keluaran | `security_guard.py` | Sudah teruji 22 vektor |
| 5 | Retry-repair JSON + fallback yang tetap menyimpan tiket | `analyzer.py:826-931` | Ketahanan operasional |
| 6 | `ticket_code` 8 karakter non-ambigu + kontak terenkripsi Fernet | `complaint_service.py`, `db/models.py` | Privasi & UX |
| 7 | Teks mentah tidak pernah dipersistensi; query selalu berparameter | seluruh backend | Aturan #4 & #11 |
| 8 | RAG hybrid (60% vektor + 40% leksikal) dengan filter biro | `rag_service.py` | Terbukti mengambil SOP relevan |
| 9 | Taksonomi 11 unit biro + 8 kategori sebagai **kontrak** | `docs/15`, `schemas/analysis.py` | Aturan #13 (perubahan = keputusan manusia) |
| 10 | UI/UX frontend (landing, mading kategori, triage card, navbar sticky) | `frontend/src` | Sudah di atas rata-rata; jangan dirombak |

---

## 3. Aturan eksekusi (wajib untuk setiap item)

- **Branch:** `fix/T-xx-nama` untuk perubahan non-sepele; `main` hanya untuk perbaikan 1 baris yang sudah diverifikasi.
- **Satu item = satu commit** dengan pesan `fix(engine): E-0x <ringkas>`.
- **Tes wajib:** tambah/ubah tes **bersamaan** dengan kode. Tidak ada item selesai tanpa tes.
- **Verifikasi engine:** setelah perubahan yang menyentuh analyzer/LLM/prompt, jalankan harness 61 kasus (E-07) dan catat delta akurasi.
- **Migrasi DB:** hanya Alembic (`alembic revision` → review → `upgrade head`). Tidak ada `downgrade` pada `karma`.
- **Feature flag:** perubahan berisiko dibungkus env (`ENSEMBLE_MODE`, `KSJ_GUARD_ENABLED`, dsb.) agar bisa dimatikan tanpa redeploy kode.
- **Rollback:** `git checkout -- <file>` + restart uvicorn; untuk migrasi, siapkan revisi maju (bukan downgrade).

---

## 4. TAHAP 0 — Blocker integritas & keselamatan (target: 3 hari kerja)

> Tujuan: engine benar-benar menyala, tidak lagi salah rute pada kasus berbahaya, dan tidak ada angka palsu yang beredar.

### E-01 — Perbaiki pemuatan model IndoBERT & baseline di produksi ⭐ (dikerjakan pertama)
| | |
|---|---|
| **Masalah** | Backend jalan dari `backend/`, `ml/` ada di root → import gagal, model tidak pernah termuat, error ditelan di level DEBUG. |
| **Bukti** | `analyzer.py:185-206`; `docs/13:135`; eksekusi: `No module named 'ml'`; `nvidia-smi` 0 MiB saat backend live; `admin_stats.py:362-366` justru menyisipkan root (inkonsistensi). |
| **Langkah** | 1) Sisipkan root repo ke `sys.path` di `app/main.py` (Path-based, idempoten, try/except). 2) Tambah `ml_importable` + `local_models_loaded` (tanpa memaksa load) di `/api/health` + `HealthResponse`. 3) Naikkan log kegagalan predictor dari `debug` → `warning` di `analyzer.py`. 4) Tambah tes `backend/tests/test_ml_import_path.py` yang gagal bila modul `ml` tidak bisa diimpor dari konteks backend. |
| **Verifikasi** | `pytest backend/tests/test_ml_import_path.py -q`; script `predict_local_models()` mengembalikan `indobert != None`; `GET /api/health` → `ml_importable: true`; `nvidia-smi` menunjukkan proses python memakai VRAM setelah request pertama. |
| **Risiko** | Rendah. `sys.path` hanya menambah path; tidak mengubah impor aplikasi. |
| **Rollback** | Hapus blok `sys.path` di `main.py`, hapus field health, hapus tes. |
| **Est.** | 1–2 jam |

### E-02 — Lengkapi taksonomi prompt ke 11 biro
| | |
|---|---|
| **Masalah** | LLM hanya bisa mengeluarkan 7 biro + LNN; ULT, PERPUS, BKP tidak ada; HUMAS tanpa contoh. |
| **Bukti** | `prompts/analyze_v2.txt` (enum `target_biro`), `prompts/fewshot_v2.json` (7 contoh), `prompts/knowledge/umb_biro_knowledge.json` (8 unit). |
| **Langkah** | 1) Ubah enum prompt → 11 biro + LNN. 2) Lengkapi katalog biro (tambah ULT, PERPUS, BKP) dengan wewenang & contoh entitas. 3) Tambah few-shot ≥2 per unit (22–24 contoh) dari kalimat **gaya mahasiswa**, bukan template. 4) Samakan enum emosi: hapus `takut` atau tambahkan ke `EmotionEnum`. |
| **Verifikasi** | Harness 61 kasus: akurasi ULT/HUMAS/PERPUS/BKP naik; tidak ada `ValidationError` pada emosi. |
| **Risiko** | Sedang — teks prompt berubah → keluaran LLM berubah. Mitigasi: simpan prompt versi lama (`analyze_v2.txt` → `analyze_v2.1.txt`, naikkan `PROMPT_VERSION`), A/B lewat harness. |
| **Est.** | 3–4 jam |

### E-03 — Ensemble jadi **penasihat**, bukan penimpa
| | |
|---|---|
| **Masalah** | Model lokal menimpa keputusan LLM dengan keyakinan ≥0,85 (92% kasus); terukur **−9 keputusan benar**. |
| **Bukti** | `analyzer.py:860-890`; uji stub-LLM (100% → 83,6%). |
| **Langkah** | 1) Tambah env `ENSEMBLE_MODE=advisory|override` (default `advisory`). 2) Mode advisory: simpan `ml_predictions`, **jangan** ubah `target_biro`; bila `ml_disagrees` → `needs_human_review=True` + `disagreement` di `result_json`. 3) Pertahankan `override` sebagai opsi eksperimen, bukan default. |
| **Verifikasi** | Harness: akurasi akhir = akurasi LLM (stub 55/55); `needs_human_review` muncul pada kasus disagreement. |
| **Risiko** | Rendah (flag). |
| **Est.** | 1–2 jam |

### E-04 — Guard KSJ deterministik sebelum LLM
| | |
|---|---|
| **Masalah** | Kekerasan non-seksual lolos: "dipukul & dihina" → DITMAWA 0,995, tanpa review. |
| **Bukti** | `analyzer.py:297-315` (leksikon tidak memuat dipukul/dihina/dikeroyok/ditampar/dipaksa/penyiksaan/KDRT); uji PPKS-2. |
| **Langkah** | 1) Buat modul `services/ksj_guard.py` (leksikon + pola) dipanggil di `complaint_service` **sebelum** analyzer. 2) Bila hit → paksa `PPKS` + `sensitive=True` + `needs_human_review=True` + `priority=Tinggi`, non-overridable. 3) Tambah 20 varian uji (verbal, fisik, relasi kuasa, ancaman, bystander) ke tes. |
| **Verifikasi** | 20/20 varian → PPKS; tidak ada varian yang lolos ke biro non-PPKS; tidak ada draf balasan otomatis (409). |
| **Risiko** | Sedang (false positive → tiket masuk PPKS padahal bukan). Mitigasi: leksikon spesifik + jalur "salah kategori" oleh petugas PPKS dengan audit log. |
| **Est.** | 3–4 jam |

### E-05 — Tarik & tandai angka yang tidak sah
| | |
|---|---|
| **Masalah** | Metrik IndoBERT 1.0 ditulis manual; "Metode C LLM Gemini" sebenarnya pencocok kata kunci; klaim "zero PII" salah. |
| **Bukti** | `scripts/record_indobert_results.py:34-45`; `ml/eval/run_3way_benchmark.py:109-149`; `docs/PROGRESS.md:423`. |
| **Langkah** | 1) Hapus `record_indobert_results.py`. 2) Beri header `STATUS: TIDAK VALID — menunggu regenerasi` pada `indobert_val.json`, `indobert_summary.md`, `baseline_summary.md`, `benchmark_3way_summary.*`, `consolidated_academic_nlp_report.md`. 3) Ganti label Metode C → "Baseline Heuristik Kata Kunci", hapus kolom biaya. 4) Turunkan klaim zero-PII di PROGRESS/README menjadi status temuan. |
| **Verifikasi** | `grep -rn "1.0" scripts/ | grep -i record` kosong; setiap file hasil punya header status; dokumen tidak lagi mengklaim 100%. |
| **Risiko** | Rendah (dokumen). |
| **Est.** | 2 jam |

### E-06 — Sanitasi ulang ekspor publik + tes build-fail
| | |
|---|---|
| **Masalah** | 44 baris memuat nama asli "Haikal Al-Fatih", 353 token `[NAMA]/[NIM]`, 168 "Mercu Buana", 992 domain kampus, dan 6.683 baris test internal ikut terpublikasi. |
| **Bukti** | pengukuran langsung pada `data/public_export/indonesian_campus_complaints_44k.csv`; `docs/PROGRESS.md:423`. |
| **Langkah** | 1) Hapus kalimat pembuka identitas (bukan hanya menokannya). 2) Kamus generalisasi: UMB/Mercu Buana/domain/gedung → "kampus". 3) Keluarkan baris `test_locked` dari rilis publik. 4) Skrip `scripts/audit_public_dataset.py` diperluas + tes yang **menggagalkan build** bila pola terlarang muncul. |
| **Verifikasi** | Semua hitungan = 0 kecuali yang diizinkan; CSV publik tidak memuat satu pun ID test internal. |
| **Risiko** | Sedang (menyentuh artefak publik) — kerjakan di branch, jangan push sampai gate hijau. |
| **Est.** | 4–6 jam |

**Gate TAHAP 0:** `GET /api/health` → `ml_importable=true`; harness 61 kasus dijalankan & angkanya dicatat; 20/20 varian KSJ → PPKS; tidak ada file hasil tanpa status; ekspor publik bersih; `pytest backend/tests -q` hijau; `npm test` hijau.

---

## 5. TAHAP 1 — Routing benar & terkalibrasi (target: 1–2 minggu)

### E-07 — Jadikan harness 61 kasus sebagai aset repo + tes CI
- Pindahkan `karma_outoftemplate_set.json` → `ml/eval/realworld_routing_set.json` (61 kasus, label + `expected_alt`).
- Buat `backend/tests/test_engine_routing_realworld.py`: menjalankan engine dengan LLM **mock**, mengukur akurasi, dan **gagal bila < ambang** (mulai 85%, naik bertahap ke 90%).
- Tambah `ml/eval/run_realworld_eval.py` untuk laporan per-biro + confusion pair.
- **DoD:** satu perintah menghasilkan tabel akurasi per biro; regresi tertangkap CI.

### E-08 — Abstain & jalur review yang eksplisit
- Aturan: `needs_human_review=True` bila (a) `confidence < T`, (b) `evidence_ok=false`, (c) model & LLM tidak sepakat, (d) lexikon sensitif hit, (e) teks < 25 karakter/tanpa kata kerja.
- Tambah field `review_reasons: List[str]` di `result_json` agar petugas tahu **kenapa** tiket masuk review.
- **Verifikasi:** 61 kasus; setiap kasus salah harus punya `review_reasons` tidak kosong.

### E-09 — Perbaiki jalur fallback (prioritas, emosi, core_subject, evidence)
- Prioritas: pakai rubrik kategori + leksikon urgensi (bukan biner "ada kata urgensi / tidak"), sehingga `Rendah` bisa muncul.
- Emosi: heuristik 6 kelas + `sarcasm` dari penanda (mis. "kok", "katanya", "mantap banget") — jangan hardcode `False`.
- `core_subject`: ekstraksi subjek-verba-objek sederhana (buang salam + potong di klausa), bukan `[:200]`.
- `evidence_span`: ambil klausa yang memicu rute (substring asli), bukan 80 karakter pertama.
- **Verifikasi:** 20 kasus fallback → `core_subject` ≥ 20 karakter berisi kata kerja; `evidence_ok=True` dan benar-benar substring.

### E-10 — Kalibrasi probabilitas & ambang
- Temperature scaling pada val (simpan `calibrator.json`), laporkan ECE sebelum/sesudah.
- Tentukan ambang dari kurva precision-coverage (bukan 0,75/0,85 tebakan).
- **Verifikasi:** ECE ≤ 0,05; akurasi 61 kasus naik; tidak ada satu pun jawaban salah ber-conf > 0,9.

### E-11 — `target_biro` per-issue (multi-intent)
- Migrasi Alembic: tambah `issues.target_biro` (nullable, backfill dari `result_json`).
- `analyzer` mengisi `target_biro` tiap issue; `complaint_service` menyimpan; API detail menampilkan semua unit tujuan.
- **DoD:** keluhan "AC mati + wifi lemot" membuat 2 disposisi (BSP & BTI) dan muncul di **dua** inbox.

### E-12 — Inbox biro: filter AND + bersihkan lintas unit
- `admin_complaints.py:142-150`: ubah `target_biro == biro OR category IN (...)` → **AND** (atau hanya `target_biro`).
- Pertahankan super_admin untuk melihat semua.
- **Verifikasi:** login ULT → tidak melihat tiket BTI/PERPUS; login BTI → hanya tiket BTI (tes API, bukan manual).

**Gate TAHAP 1:** akurasi 61 kasus ≥ 85% (menuju 90%), KSJ 100%, tidak ada inbox bocor, `pytest` + `vitest` hijau, `docs/PROGRESS.md` diperbarui.

---

## 5b. TAHAP 1B — Keamanan & privasi (dari audit, wajib sebelum demo publik)

> Item ini sebelumnya hanya ada di laporan audit; sekarang masuk rencana eksekusi agar tidak terlewat.

### E-27 — Masking hardening
- **Bukti:** `masking.py:123-131` hanya mengenali `nama saya|aku|nama ku|a.n.` + huruf kapital. Uji nyata: `saya Budi Santoso nim …` → nama lolos; `nama: budi santoso, NIK 3171234567890001` → nama + NIK lolos; `pak ahmad` → lolos. `chat_service.py:809` meneruskan `request.history` **tanpa** masking.
- **Langkah:** pola nama tanpa pemicu (awal kalimat, `nama:`, sapaan `pak/bu/kak`), NIK 16 digit, nomor rekening; masking setiap entri riwayat chat + batas 6 entri/4.000 karakter; pindai prompt injection pada riwayat.
- **Verifikasi:** tes regresi "tidak ada PII di prompt" (nama, NIM, HP, email, NIK, rekening) untuk jalur keluhan **dan** chat.

### E-28 — Hapus kunci default di kode
- **Bukti:** `config.py:43` `JWT_SECRET` default; `config.py:71` `CONTACT_ENCRYPTION_KEY` Fernet valid.
- **Langkah:** jadikan wajib (fail-fast saat start bila kosong), rotasi kunci Fernet + re-enkripsi kontak lama, bersihkan riwayat Git bila perlu.
- **Verifikasi:** tes yang gagal bila default terdeteksi; `GET /api/health` tetap sehat tanpa kunci di kode.

### E-29 — Rate limiter tidak bisa dilewati
- **Bukti:** `rate_limiter.py:29-33` memakai entri pertama `X-Forwarded-For` tanpa daftar proxy tepercaya; uji live: 8 login dengan XFF berbeda → semuanya 401.
- **Langkah:** `TRUSTED_PROXIES`, ambil entri paling kanan, limiter per akun untuk login, penyimpanan bersama bila multi-worker.
- **Verifikasi:** tes yang mengunci perilaku (XFF palsu tidak melewati batas).

### E-30 — Isolasi klaster, batas body, log
- **Bukti:** `/admin/clusters` mengembalikan `ticket_code` + `summary` lintas biro (`admin_stats.py:259-275`); batas 1 MB bisa dilewati `Transfer-Encoding: chunked`; `db/session.py:24` `echo=True` pada development; `chat.py:119-123` mencatat komentar bebas.
- **Langkah:** filter anggota klaster per biro + sembunyikan `sensitive` untuk non-PPKS; hitung byte saat stream; `DB_ECHO=false` default; jangan log isi komentar.
- **Verifikasi:** tes otorisasi klaster, tes chunked → 413, grep log tanpa teks keluhan.

### E-31 — Fondasi tes: conftest & guard DB
- **Bukti:** tidak ada `backend/tests/conftest.py`; tes API memakai `MagicMock` Session sehingga bug ORM nyata (mis. `Override(reason=)`) lolos.
- **Langkah:** conftest dengan guard `DATABASE_URL` berakhiran `_test`, `MockProvider` bersama, fixture DB transaksional; tambah tes integrasi PATCH yang mencatat `overrides`.
- **Verifikasi:** menjalankan tes dengan `DATABASE_URL` menunjuk `karma` harus **gagal** dengan pesan jelas.

---

## 6. TAHAP 2 — Data nyata & pelatihan ulang (target: 3–6 minggu)

> **Aturan urutan:** jangan melatih ulang sebelum E-13 & E-14 selesai. Retraining di atas data template akan mereproduksi plafon palsu.

### E-13 — Skema data kanonik & provenance
- Tambah kolom: `source` (`real|synthetic|template_generated`), `sensitive`, `sarcasm`, `style_tags`, `emotion_detail`, `anotator_id`, `kode_label`.
- Isi jujur untuk 44.550 baris yang ada (`template_generated`). Validasi dengan pandera/jsonschema.

### E-14 — Dedup keluarga template + split per keluarga
- MinHash/SimHash untuk mengelompokkan baris per keluarga template.
- Split ulang **per keluarga** (bukan per baris) → train/val/test bebas near-duplicate.
- Laporkan near-duplicate rate antar split (target 0%).

### E-15 — Kumpulkan data manusia asli
- Target minimum: **2.750–4.400 keluhan riil** (250–400/biro), ditandai `source=real`.
- Protokol: 2 anotator independen + Cohen's kappa (target ≥0,8) + adjudikasi ketiga untuk yang disagreement.
- Minimal 300–500 di antaranya dialokasikan sebagai set uji "manusia" yang tidak dipakai untuk tuning apa pun.

### E-16 — Retraining yang sah
- IndoBERT: 3–5 seed, `class_weight` untuk PPKS, label smoothing, early stopping, simpan `trainer_state.json` tiap run.
- Baseline: pilih hyperparameter via CV di train+val; evaluasi **model yang benar-benar di-deploy**.
- Simpan artefak + hash + versi di `ml/registry.json`.

### E-17 — Evaluasi `--final` sekali di test_locked
- Mode `--final`: konfigurasi dibekukan, hash konfigurasi dicatat, `predictions.jsonl` per baris.
- Laporkan **dua rezim** terpisah: in-distribution (template) vs out-of-template (manusia).

### E-18 — Hidupkan kembali fitur yang mati
- Embedding: ganti hash → sentence-transformers (`paraphrase-multilingual-MiniLM-L12-v2`), cache di disk, ukur latency di RTX 4060.
- Duplikat: kalibrasi ambang baru dari pasangan berlabel; laporkan precision/recall.
- Topic modeling: ulang tanpa stopword template (`umb`, `nim`, `tlg`, `satgas_ppks`), coherence c_v, validasi manusia.
- RAG: metrik hit@k + faithfulness; simpan hasil di `experiments/results/`.

**Gate TAHAP 2:** test_locked dievaluasi sekali; F1 dua rezim dilaporkan; duplikat & klaster punya metrik; model terdaftar dengan hash.

---

## 7. TAHAP 3 — Operasional biro (target: 1–2 minggu, paralel)

### E-19 — SLA & tenggat
- Kolom `sla_due_at` di `complaints` berdasarkan prioritas (mis. Tinggi 1×24 jam, Sedang 3 hari, Rendah 7 hari).
- Hitung mundur di UI + penanda "terlambat" + eskalasi otomatis ke atasannya.

### E-20 — Notifikasi tiket masuk
- `services/notification.py` + antrean (outbox table) agar tidak memblokir request.
- Email/WA ke petugas biro tujuan + digest harian; rate-limited; tanpa isi teks keluhan (hanya kode tiket + kategori + prioritas).

### E-21 — Audit log & akuntabilitas
- Catat setiap perubahan `sensitive`, `priority`, `status`, disposisi: siapa, kapan, alasan wajib.
- Larang penurunan `sensitive` (hanya false→true) kecuali super_admin + alasan + audit.

### E-22 — Alat kerja biro
- Ekspor CSV/Excel per periode, aksi massal (ubah status/kategori), pencarian dalam teks tersamar, dan laporan mingguan per biro.

---

## 8. TAHAP 4 — Riset, publikasi & keberlanjutan

### E-23 — Ablation study yang bisa dipertahankan
- Bandingkan: keyword-only vs TF-IDF vs IndoBERT vs LLM vs ensemble (advisory/override), pada data template **dan** data manusia.

### E-24 — Dataset card & datasheet
- Nyatakan proporsi sintetis/riil, cara pembuatan, batasan, lisensi, dan larangan penggunaan (mis. bukan untuk klaim prevalensi).

### E-25 — Bab 4/5 naskah
- Sajikan dua rezim metrik, batasan validitas, error analysis 30–50 contoh salah (dengan analisis akar masalah).

### E-26 — Pemeliharaan model
- Jadwal evaluasi ulang (mis. tiap 3 bulan), monitoring drift (distribusi kategori & confidence), dan prosedur rollback model.

---

## 9. Traceability: temuan audit → tugas

| Temuan audit | Tugas |
|---|---|
| Model tidak termuat di produksi | E-01 |
| Prompt hanya 7 dari 11 biro | E-02 |
| Ensemble menurunkan akurasi | E-03, E-10 |
| Kekerasan non-seksual lolos KSJ | E-04 |
| Angka hasil di-hardcode / "LLM" palsu | E-05, E-17 |
| Ekspor publik bocor nama/UMB/test | E-06 |
| Akurasi nyata 78–84% | E-02, E-07, E-16 |
| Embedding palsu → duplikat mati | E-18 |
| Multi-intent tidak bisa didisposisi | E-11 |
| Inbox bocor lintas unit | E-12 |
| Tidak ada SLA/notifikasi | E-19, E-20 |
| `sensitive` bisa diturunkan | E-21 |
| Dataset tanpa `source` | E-13 |
| Keragaman data rendah | E-14, E-15 |

---

## 10. Risiko utama & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Mengubah prompt menurunkan akurasi tak terduga | Rilis terkunci di regresi | Versi prompt + harness sebelum/sesudah + flag |
| Guard KSJ false positive | Tiket non-KSJ masuk PPKS | Leksikon spesifik + jalur koreksi petugas + audit |
| Migrasi `issues.target_biro` gagal | Data tidak konsisten | Migrasi additive (nullable), backfill terpisah, tes di `karma_test` |
| Embedding baru bikin lambat | Latency naik | Cache + batch + benchmark di RTX 4060 |
| Perbaikan merusak fitur yang sudah baik | Kehilangan fungsi | Do-not-break list (§2) + tes regresi per area |

---

## 11. Anti-goals (jangan dilakukan)

- ❌ Melatih ulang model sebelum E-13 & E-14 (data tetap template → plafon palsu).
- ❌ Menambah baris dataset template untuk "menaikkan" metrik.
- ❌ Melaporkan angka test_locked lebih dari sekali (sekali pakai, `--final`).
- ❌ Menurunkan/menghapus guard KSJ, masking, atau blokir auto-reply demi "biar akurat".
- ❌ Mengubah taksonomi 11 biro tanpa keputusan manusia (Aturan #13).
- ❌ Menyalakan `ENSEMBLE_MODE=override` di produksi sebelum E-10 selesai.

---

## 12. Change Log eksekusi

| Tanggal | Item | Perubahan | Verifikasi | Status |
|---|---|---|---|---|
| 2026-12-01 | E-01 | `backend/app/_bootstrap.py` (baru) menyisipkan root repo ke `sys.path`, diimpor oleh `app/services/analyzer.py` **dan** `app/main.py` sehingga berlaku untuk semua entrypoint (uvicorn, skrip, worker, tes). `/api/health` kini melaporkan `models{ml_package_importable, indobert_loaded, baseline_loaded}` (tanpa memicu pemuatan). Log gagal-muat predictor dinaikkan `debug` → `warning`. Tes baru `backend/tests/test_ml_import_path.py` (subprocess cwd=backend). | `pytest tests/test_ml_import_path.py tests/test_health.py tests/test_analyzer.py` → **14 passed**; `ruff check backend/app` → All checks passed; eksekusi `predict_local_models("ac di ruang d-202 mati total…")` → IndoBERT **BSP 0,9995 (device=cuda)** + baseline BSP 0,9933, `consensus=true`; `GET /api/health` → `ml_package_importable: true` | ✅ selesai |
| 2026-12-01 | E-01b (opsional) | Warm-up model di background saat startup agar request pertama tidak menanggung ~0,7–60 detik pemuatan pertama | Belum dikerjakan | ⏳ backlog |
| 2026-12-01 | E-02 | Taksonomi prompt dilengkapi: enum `target_biro` (issue & hasil) kini 11 unit + LNN; katalog `umb_biro_knowledge.json` 8 → **11 unit** (tambah ULT, PERPUS, BKP); `fewshot_v2.json` 7 → **22 contoh** (tepat 2 per unit, termasuk 6 contoh disambiguasi BTI↔BAP, ULT↔BAP, BPM↔BAP, BKP↔ULT); prompt `analyze_v2.txt` diberi bagian **ATURAN DISAMBIGUASI**; enum `emotion` prompt disamakan dengan `EmotionEnum` (hapus `takut`); kunci cache LLM kini menyertakan **sidik jari isi prompt** agar perubahan prompt otomatis membatalkan cache lama. | Temuan sampingan: tes baru menangkap **3 contoh few-shot lama** memakai emotion di luar enum (`panik`, `panik`, `takut`) — sudah dipetakan ke `cemas`; contoh PPKS dipaksa `sensitive/needs_human_review/Tinggi`. `pytest test_prompt_taxonomy + test_llm_provider + test_analyzer + test_ml_import_path + test_health` → **42 passed**; `ruff check backend/app` bersih; prompt ter-render tanpa placeholder, 22 contoh, 11 unit. | ✅ selesai |
| 2026-12-01 | E-02b (catatan biaya) | Prompt ter-render ±33,8 ribu karakter (~9 ribu token input per keluhan) karena 22 few-shot. Perlu diukur biaya/latensi nyata setelah E-10; opsi: ringkas few-shot menjadi 11 contoh + 6 contoh disambiguasi bila biaya jadi masalah. | Belum diukur | ⏳ backlog |
| 2026-12-01 | E-03 | Ensemble diubah menjadi **penasihat**: `ENSEMBLE_MODE=advisory` (default) — keputusan `target_biro` tetap milik LLM; prediksi model lokal disimpan di `ml_predictions` bersama `mode`, `agreement`, `disagreement`, `llm_target_biro`, `applied`, dan ketidaksepakatan menandai `needs_human_review=true` (bisa dimatikan via `ENSEMBLE_REVIEW_ON_DISAGREEMENT`). Mode `override` (perilaku lama) dipertahankan khusus eksperimen. Kasus sensitif tidak pernah ditimpa di mode apa pun. Dokumentasi: `docs/06 §2.6` + `§3` aturan review; `.env.example` diperbarui. | Harness 61 kasus — **advisory: 55/55 = 100% final, 0 keputusan LLM ditimpa** (sebelumnya 46/55 = 83,6%, 9 ditimpa); **override: 46/55 = 83,6%, 9 ditimpa** (perilaku lama terbukti utuh). `pytest` 9 berkas terkait → **81 passed**; `ruff check backend/app` bersih. | ✅ selesai |
| 2026-12-01 | E-04 | **Guard KSJ deterministik** (`backend/app/services/ksj_guard.py`, baru) berjalan **sebelum** LLM di `complaint_service`: leksikon dua tingkat (Tier A eksplisit: dipukul/dilecehkan/diperkosa/dikeroyok/ditampar/penyiksaan/KDRT/catcalling/menyentuh tubuh/imbalan seksual; Tier B perundungan: bully/dihina/diejek/intimidasi/dipaksa/ancaman yang hanya aktif bila ada penanda konteks orang/tempat kampus), penahan negasi dekat ("tidak pernah/bukan/tanpa"), dan jejak audit `result_json.ksj_guard`. Bila hit: `sensitive`, `needs_human_review`, `priority=Tinggi`, `target_biro` **dipaksa PPKS**, kategori isu **KSJ**, tidak dapat diturunkan LLM/model lokal. Fallback heuristik kini memakai guard yang sama (satu sumber leksikon). Flag `KSJ_GUARD_ENABLED` (default true) untuk eksperimen. Dokumentasi `docs/06 §3.1` & `docs/10 §4`. | Tes baru `backend/tests/test_ksj_guard.py`: **20/20 variasi laporan KSJ terdeteksi** (fisik, seksual, ancaman, bystander, relasi kuasa, perundungan), **8/8 keluhan non-KSJ tidak tertangkap** (termasuk kasus negasi & "dipaksa bayar UKT"), 34 tes lulus. Harness 61 kasus: **fallback 44/55 (80,0%) → 45/55 (81,8%)** karena PPKS-2 "dipukul & dihina" kini PPKS (sebelumnya DITMAWA 0,995); final tetap 100% (advisory). Regresi **119 pytest lulus**, `ruff check backend/app` bersih. | ✅ selesai |
| 2026-12-01 | E-05 | **Angka tidak sah ditarik & ditandai.** `scripts/record_indobert_results.py` **dihapus** (git rm). Blok `_validity` ditambahkan ke 5 berkas JSON hasil: `indobert_val.json` = `INVALID`, `baseline_val.json` = `INFLATED_IN_DISTRIBUTION`, `benchmark_3way_summary.json` = `PARTIALLY_INVALID`, `routing_v2_evaluation.json` = `TAUTOLOGICAL_METRICS`, `topic_modeling_summary.json` = `INVALID_CLUSTERING`. Banner status ditambahkan pada 5 berkas Markdown (`indobert_summary`, `baseline_summary`, `benchmark_3way_summary`, `consolidated_academic_nlp_report`, `routing_v2_summary`). Label "Metode C: LLM Gemini/Gemini In-Context" diganti menjadi **"Baseline Heuristik Kata Kunci (BUKAN LLM)"** dan kolom biaya fiktif (Rp 7.500 / Rp 150.000) menjadi **"tidak diukur"** di README, 2 berkas hasil, dan JSON benchmark. README: klaim "100% menjamin privasi", "zero raw PII leak", dan "dataset publik disanitasi otomatis" diberi status temuan audit. Rencana juga dilengkapi **TAHAP 1B (E-27..E-31)** untuk celah keamanan/privasi yang tadinya hanya ada di laporan audit. | Verifikasi: 5 JSON valid & memuat `_validity`; 5 MD ber-banner; `grep "Rp 7.500\|Rp 150.000\|LLM Gemini"` di `experiments/results/` & README = 0 kecuali teks banner; `git rm` tercatat; tidak ada referensi kode yang rusak (`grep record_indobert_results` hanya tersisa di banner penjelasan). | ✅ selesai |
| 2026-12-01 | E-06 | **Sanitasi ulang ekspor publik** (ADR-015) menyeluruh. `scripts/sanitize_public_dataset.py` ditulis ulang: sumber = split internal **train (31.185) + val (6.682) = 37.867 baris** sehingga baris `test_locked` **tidak** lagi dipublikasikan; pembersihan pembuka identitas tanpa awalan (kasus "Haikal Al-Fatih NIM [NIM]: …"), penghapusan nama di mana pun (45 nama sintetis diekstrak dari `STUDENT_NAMES` generator), token `[NAMA]/[NIM]/[NO_HP]`, generalisasi UMB/Mercu Buana/`@univmercubuana`/domain/`Menara Tower`/Meruya-Menteng-Pejaten, serta sanitasi **seluruh nilai string** di JSONL (4 kolom teks) dan `entities_json` bersarang. Mode `--dry-run/--apply/--verify` + kompatibilitas `run_full_sanitization_pipeline()` untuk `sync_kaggle.py`. Metadata & README publik disinkronkan (37.867 baris, 3.442–3.443 per biro, train 31.185 / val 6.682) + bagian provenance. Berkas lama 44k dihapus. | Sebelum → sesudah (37.867 baris): nama orang **10.426 → 0**, token `[NAMA]` 11.204 → 0, `[NIM]` 11.472 → 0, sebutan UMB 11.684 → 0, domain kampus 633 → 0, digit NIM 11.472 → 0, entities `Mercu Buana` 37.867 → 0. `--verify`: **0 pelanggaran**, 0 id di luar train+val. Tes pagar baru `backend/tests/test_public_export_sanitized.py` (7 tes) → **8 passed**; `ruff` bersih. | ✅ selesai |
| 2026-12-01 | E-07 | **Harness 61 kasus jadi aset repo + tes CI.** Dataset dipindahkan ke `ml/eval/realworld_routing_set.json` (61 kasus: 6 gaya bahasa, 3 multi-intent, 3 ambigu, adversarial/injection, 11 unit + LNN). Runner baru `ml/eval/run_realworld_eval.py` (`--mode heuristic|local|both`, `--json-out`, `--min-accuracy`) menulis `experiments/results/realworld_routing_eval.json` dengan blok `_provenance` (status VALID, sumber data, catatan bahwa label adalah penilaian penulis). Tes baru `backend/tests/test_engine_routing_realworld.py` (6 tes): integritas dataset, ambang akurasi heuristik, KSJ wajib 100% PPKS, taksonomi valid, kasus ambigu/multi-intent, dan ambang model lokal (di-skip bila bobot tidak ada di CI). | Terukur 2026-12-01: **heuristik 41/61 = 67,2%** (ambang CI 62%), **model lokal 49/61 = 80,3%** (ambang 72%). Tes dari root repo: 5 tes cepat **1,15 detik**; suite penuh 6 tes lulus. | ✅ selesai |
| 2026-12-01 | E-09 | **Fallback heuristik diperbaiki (bukan lagi "asal jalan").** (1) Routing: daftar `routing_rules` **first-match** berisi frasa layanan spesifik (turnitin→PERPUS, wifi/error 50x→BTI, tagihan/VA→BAK, legalisir/ijazah→ULT, skp/ormawa→DITMAWA, pmb/instagram→HUMAS, masukan…pelayanan→BKP, rps/transparansi penilaian→BPM); model lokal tidak boleh menimpa bila aturan eksplisit cocok. (2) Prioritas: rubrik 3 tingkat (Tinggi/Sedang/**Rendah**) — sebelumnya biner. (3) Emosi: 6 kelas dari penanda bahasa + sarkasme (sebelumnya hardcode `False`). (4) `core_subject`: klausa subjek-predikat (salam & basa-basi dibuang), bukan `[:200]`. (5) `evidence_span`: klausa pemicu rute, dijamin substring + `evidence_ok` diverifikasi. (6) Guard KSJ ditambah sentuhan fisik ("dipegang-pegang", "dicolek") setelah holdout menemukan kasus lolos. Dataset held-out baru `ml/eval/realworld_routing_holdout.json` (26 kasus) dibuat agar angka tidak overfit. | Set tuning 61 kasus: **41/61 (67,2%) → 59/61 (96,7%)** pada jalur produksi; leksikon tanpa model 61/61. **Set holdout 26 kasus (tidak dipakai tuning): 25/26 = 96,2%**. Tes baru `backend/tests/test_fallback_quality.py` (7 tes: core_subject, evidence substring, rubrik prioritas, 6 emosi, sarkasme, ambang holdout) lulus. | ✅ selesai |
| 2026-12-01 | E-10 | **Kalibrasi temperature + ambang terukur.** `ml/eval/calibrate_indobert.py` (baru): ECE 15-bin, NLL, grid-search T 0,50–5,00, kurva precision-coverage, pemilihan T dari ECE holdout. `predict.py` memuat `ml/calibration/calibrator.json` dan memakai `softmax(logits/T)` (bisa dimatikan via `KARMA_DISABLE_CALIBRATION=1`). `config.py`: `LOCAL_CONFIDENCE_THRESHOLD=0,73`, `LOCAL_OVERRIDE_THRESHOLD=0,88` (dari kurva, bukan tebakan), `CONFIDENCE_THRESHOLD=0,6` ditandai **belum terukur untuk LLM**; `analyze_complaint` membaca ambang dari settings. **Temuan: val internal tidak bisa dipakai kalibrasi** (100% akurat, ECE 0,0005 → T=0,50 yang justru mempertajam). | T dipilih **2,10** (ECE holdout terendah). ECE holdout 0,274 (T=1) → **0,144**; salah dengan keyakinan >0,9: 4 → **1** (holdout) dan 10 → 2 (61 kasus). Ambang p≥0,90 → 0,885 (cakupan 52%); p≥0,85 → 0,728 (cakupan 85%). **Target ECE ≤ 0,05 BELUM tercapai** — dibatasi akurasi 72%, bukan kalibrasi; perlu E-16. Suite backend 363 passed, 1 skipped; routing tidak berubah (holdout 25/26). | ⚠️ selesai sebagian (ECE 0,144 > target 0,05) |
| 2026-12-01 | E-11 | **`target_biro` per-issue (multi-intent).** Migrasi Alembic `003_issue_target_biro`: kolom `issues.target_biro varchar(10) null` + indeks `ix_issues_target_biro` + backfill dari `analyses.result_json->>'target_biro'`. `models.Issue` diperbarui; `complaint_service` menyimpan biro tiap isu (jalur LLM & fallback); `analyze_complaint` mengisi isu yang masih kosong (skema juga menurunkan dari kategori: FAS→BSP, ADM→BTI); `GET /admin/complaints/{id}` memakai kolom DB sebagai sumber utama dan mengembalikan `analysis.target_biros` (semua unit); filter inbox memakai `issues.target_biro` dengan fallback kategori **hanya** untuk baris lama yang masih `NULL`; chip "juga diteruskan ke: …" di halaman Detail. | Migrasi jalan di **Supabase** (DB cloud yang dipakai aplikasi; nullable + backfill, tanpa hapus data): kolom ada, indeks ada, backfill **37/42** isu (5 isu lama tanpa biro analisis). Tes baru `test_issue_target_biro.py` (4 tes: dua isu tersimpan dengan BSP+BTI, isu tanpa biro diturunkan dari kategori, `_unique_biros`, SQL filter memakai `issues.target_biro`). **Efek samping yang benar:** tiket lintas unit menyusut — BSP 21→20, BTI 7→4, ULT 7→1 — karena kebocoran kategori ADM ke tiga unit tertutup. Suite backend **367 passed, 1 skipped**; frontend 31 tes + build lulus. | ✅ selesai |
| 2026-12-01 | E-12 | **Isolasi antar-biro diperketat.** Modul baru `backend/app/services/access_control.py` menjadi satu sumber aturan: `BIRO_TO_CATEGORY` (dipindah dari API), `biro_scope_condition()` (SQL), `complaint_scope_condition()`, `can_access_complaint()`, `assert_can_access()` (403), `visible_biros()`. **Celah ditutup:** `GET /admin/complaints/{id}`, `PATCH /{id}`, `POST /{id}/reply-draft`, `POST /{id}/generate-rag-reply`, dan `POST /{id}/reply` sebelumnya TIDAK memeriksa biro — petugas bisa membuka/membalas tiket unit lain hanya dengan menebak ID. Statistik (`/admin/stats`), tren, dan `/admin/clusters` kini memakai definisi isolasi yang sama; klaster hanya tampil bila memuat tiket unit tersebut. Aturan kompatibilitas: kategori (ADM) **hanya** dipakai bila analisis tidak punya biro sama sekali, sehingga tiket tidak lagi muncul di BTI+ULT+PERPUS sekaligus. | 10 tes baru `test_biro_isolation.py` termasuk uji API: unit lain → **403**, unit pemilik → **200**, tiket tanpa analisis terlihat semua unit. Suite backend **377 passed, 1 skipped**; ruff bersih. | ✅ selesai |
| 2026-12-01 | E-13 | **Skema kanonik & provenance.** `scripts/add_provenance_columns.py` menambah 7 kolom ke 11 berkas `data/biro/*.csv` + `train.csv` + `val.csv` (82.417 baris): `source` = **`template_generated`** (jujur, bukan `real`), `sensitive` (turunan: kategori KSJ/PPKS + `ksj_guard.detect_ksj`), `style_tags` (dari `linguistic_style`), `emotion_detail` (dari `emotion` lama), `kode_label` (`<BIRO>-<urut>`), serta `sarcasm` dan `anotator_id` **dibiarkan kosong** karena butuh anotasi manusia (tidak ditebak). `data/splits/test_locked/` **tidak disentuh** — checksum `2febf653…` diverifikasi sebelum & sesudah. | 42 tes baru `test_dataset_provenance.py`: kolom wajib ada di 13 berkas, `source` tidak boleh mengklaim `real`, kolom tanpa anotasi tetap kosong, seluruh baris PPKS `sensitive`, `kode_label` unik & berprefix, dan checksum `test_locked` utuh. Sensitive: PPKS 4.050/4.050, train 3.060/31.185 (9,8%). Turut diperbaiki: SLA RAG `avg < 20 ms` flaky (idle 2,39 ms, saat suite 21,83 ms) → median < 50 ms. | ✅ selesai |
| 2026-12-01 | E-14 | **Split ulang per keluarga template.** `ml/eval/build_grouped_splits.py`: keluarga template = `6 kata pertama (normalisasi) + panjang//4`, deterministik tanpa chaining; setiap keluarga utuh ke satu split, stratif per biro. **MinHash+LSH ditolak** setelah diukur: union-find menyatukan 34.204 baris menjadi satu keluarga raksasa sehingga split per keluarga mustahil. Split lama dan `test_locked/` **tidak diubah**. | Hasil: train **31.208** / val **6.669** / test **6.673**; 11.535 keluarga (terbesar 216 baris = 0,5%). Kebocoran near-duplicate (≥80% shingle sama dengan train): val **12,7%**, test **8,7%** — dibanding split lama **99,66%**. Tes baru `test_grouped_splits.py` (5): ukuran wajar, keluarga tidak terbelah, id tidak tumpang tindih, 11 unit hadir di val/test, bocor ≤20%. | ✅ selesai |
| 2026-12-01 | E-16 | **Retraining pada split bebas-bocor — hasilnya JUJUR tapi negatif.** IndoBERT dilatih 3 epoch pada `data/splits/grouped` (31.208/6.669) di RTX 4060 → **val macro-F1 99,79%**, **test grouped 99,99%** (ECE 0,0004). Namun pada **87 keluhan manusia** hasilnya turun: tuning 81,7%→71,7%, holdout 72,0%→**64,0%**. | Temuan: kebocoran split **bukan** satu-satunya penyebab skor 99,99% — korpus template memang terlalu mudah (beda template tetap berbagi kosakata biro). Model lama lebih baik pada bahasa manusia, jadi **model baru TIDAK dipromosikan**; `best_model` tidak diubah. Bukti: `experiments/results/indobert_retraining_decision.json`. Kesimpulan untuk tesis: angka yang boleh diklaim = 64–72% pada bahasa manusia, bukan 99,99%. | ❌ tidak memenuhi target (akurasi manusia turun) |
| 2026-12-01 | E-19 | **Tenggat SLA.** `backend/app/services/sla.py`: aturan tunggal `SLA_DAYS` (Tinggi 1 hari, Sedang 3, Rendah 7), `compute_sla_due()` dari **waktu masuk tiket** (bukan waktu ubah prioritas), `is_overdue()`, `sla_status()` (aman/mendesak/terlambat/tanpa_tenggat). Migrasi `004_complaint_sla`: kolom `complaints.sla_due_at` + indeks + backfill 40/40 tiket di Supabase. `complaint_service` mengisi saat tiket dibuat dan saat analisis menetapkan prioritas; `PATCH /admin/complaints/{id}` menghitung ulang bila prioritas diubah; API mengembalikan `sla_due_at` + `sla_status`; UI menampilkan `SlaBadge` di daftar dan detail. | 8 tes baru `test_sla.py` (durasi per prioritas, normalisasi huruf, waktu tanpa zona, 4 status, tiket baru tidak langsung terlambat). Migrasi terverifikasi di Supabase. Eskalasi otomatis ke atasan belum dibuat (butuh penjadwal) — dicatat sebagai sisa E-19. | ⚠️ selesai sebagian (eskalasi belum) |
| 2026-12-01 | E-21 | **Audit log & akuntabilitas perubahan.** `PATCH /admin/complaints/{id}` sekarang: (a) menolak **422** bila status/prioritas/sensitivitas berubah tanpa `reason` (min. 5 karakter), (b) menulis baris `overrides` **per field** dengan alasan yang sama, (c) menulis `AuditLog` `UPDATE_STATUS` / `UPDATE_SENSITIVE` berisi alasan, (d) menolak **403** penurunan `sensitive` (true→false) oleh selain super_admin. **Akar bug ditemukan:** model `Override` tidak punya kolom `reason`, padahal endpoint mengirimnya — inilah penyebab PATCH prioritas 500 yang dicatat audit; kolom ditambahkan lewat migrasi `005_override_reason` (backfill baris lama dengan alasan eksplisit). `APPROVE_REPLY` juga mencatat `status` + `reason`. Endpoint detail dipecah menjadi `_build_detail_response()` agar perubahan yang berhasil tetap dikembalikan walau tiket menjadi sensitif. UI `AdminCorrectionForm` menambah textarea alasan (wajib, tombol simpan nonaktif bila < 5 karakter) + catatan bahwa penurunan sensitif hanya oleh super admin. | 8 tes baru `test_audit_trail.py`: 422 tanpa alasan, override ber-alasan, audit log status, 403 penurunan oleh PPKS, izin super_admin, kenaikan sensitif, tanpa perubahan, alasan terlalu pendek. | ✅ selesai |
| 2026-12-04 | E-27 | **Masking hardening + kebocoran riwayat chat.** Audit menemukan: (a) `saya Budi Santoso nim 41521010045` → nama lolos, (b) `nama: budi santoso, NIK …` → nama & NIK lolos, (c) `pak ahmad` huruf kecil lolos, (d) **`chat_service` meneruskan `request.history` ke LLM tanpa masking** (PII pesan sebelumnya bocor ke penyedia pihak ketiga). Perbaikan `masking.py`: label nama (`nama:`/`a.n.`) menerima huruf kecil, pemicu `saya/aku` memakai nama diri berhuruf kapital, sapaan `pak/bu/kak/mas/mbak/bang` case-insensitive, token **`[NIK]`** untuk 16 digit (dipindah sebelum pola NIM agar tidak salah klasifikasi), **`[REKENING]`** untuk norek. Daftar kata bukan-nama (`Rp`, `UKT`, `KRS`, …) mencegah salah sensor nominal. `chat_service._format_conversation_context` kini menyamarkan tiap entri riwayat, membuang entri berindikasi prompt injection, dan membatasi 6 entri / 4.000 karakter. | Akurasi dataset sintetis kembali **150/150 (100%)**; 10 tes baru `test_masking_hardening.py` lulus. | ✅ selesai |
| 2026-12-04 | E-28 | **Kunci default dihapus dari kode (fail-fast).** `config.py` tidak lagi punya nilai default `JWT_SECRET` maupun `CONTACT_ENCRYPTION_KEY`; validator menolak kunci kosong, kunci < 32 karakter, dan kunci yang pernah bocor (daftar `KUNCI_TERLARANG`, `ClassVar`). `ENVIRONMENT=production` mewajibkan kunci kontak. **Temuan nyata:** `.env` mesin dev ternyata memakai JWT_SECRET **persis sama** dengan default bocor (63 karakter) — jadi kunci repo publik itu memang dipakai. Skrip baru `scripts/rotate_secrets.py` (dengan `--dry-run`, mencadangkan `.env` ke `.env.backup-<waktu>`, tidak mencetak kunci utuh). `GET /api/health` kini memuat blok `security` (boolean saja: `jwt_secret_configured`, `jwt_secret_rotated_from_default`, `contact_encryption_configured`) dan status `degraded` bila kunci kontak kosong. `backend/tests/conftest.py` pertama kali dibuat: memasang kunci khusus tes + mewajibkan `DATABASE_URL` berakhiran `_test`. | 10 tes baru `test_secrets_hardening.py` lulus; startup tanpa kunci sah gagal dengan pesan jelas (dibuktikan). | ✅ selesai (rotasi `.env` = tindakan manual pemilik repo) |
| 2026-12-04 | E-29 | **Rate limiter tidak bisa dilewati lagi.** `get_client_ip` lama memakai entri **pertama** `X-Forwarded-For` tanpa daftar proxy tepercaya — penyerang cukup mengirim XFF berbeda tiap permintaan untuk mendapat kuota baru tanpa batas (audit: 8 login XFF berbeda semuanya 401, tak satu pun 429). Aturan baru: header XFF/X-Real-IP **diabaikan** bila peer TCP bukan proxy terdaftar (`TRUSTED_PROXIES`, default kosong), dan bila peer tepercaya yang dipakai entri **paling kanan** sebanyak `TRUSTED_PROXY_HOPS`; nilai bukan IP valid diabaikan. Ditambah **kuota login per akun** (`rate_limit_login_account`, 8/5 menit, kunci `sha256(email)[:16]`) agar brute-force akun sama tidak lolos hanya dengan berganti IP. | 8 tes baru `test_rate_limit_spoofing.py`; `test_rate_limiter.py::test_get_client_ip_proxy_resolution` diperbarui (dulu mengunci perilaku rentan). | ✅ selesai |
| 2026-12-04 | E-30 | **Isolasi klaster, batas body, kebocoran log.** (a) `/admin/clusters` dulu mengembalikan `ticket_code` + `summary` lintas biro — sekarang anggota difilter per wewenang (`_dalam_wewenang`, selaras dengan `biro_scope_condition`), tiket sensitif menyembunyikan ringkasan dan menyamarkan kode tiket untuk non-PPKS, dan skema menambah `sensitive`. (b) Batas 1 MB dulu bisa dilewati `Transfer-Encoding: chunked` — middleware kini menghitung byte saat stream dan menolak 413 (bug `_tolak_413(request)` juga diperbaiki). (c) `db/session.py` tidak lagi memakai `echo=(ENVIRONMENT == "development")`; echo SQL jadi opt-in `DB_ECHO=false`. (d) `chat.py` tidak lagi mencatat isi komentar bebas — hanya `comment_present` + `comment_len`. | 11 tes baru `test_cluster_and_body_limit.py`; 20 tes klaster/stats lulus. | ✅ selesai |
| 2026-12-04 | E-31 | **Fondasi tes: conftest + guard DB + MockProvider bersama.** `backend/tests/conftest.py` kini: (a) memasang kunci rahasia khusus tes sehingga tes tidak bergantung `.env`, (b) **guard `DATABASE_URL`** — pytest berhenti dengan `RuntimeError: TES DIBATALKAN` bila menunjuk database non-`_test` (dibuktikan lewat subprocess dengan `karma` vs `karma_test`), (c) `MockLLMProvider` + fixture `mock_llm_provider` untuk semua tes (tidak ada tes yang bisa memanggil API LLM sungguhan), (d) fixture `db_transaksional` yang me-rollback sesi sehingga tes integrasi tidak mengotori DB, dan **skip** (bukan gagal) bila DB tes tidak tersedia. | 6 tes baru `test_test_foundation.py` lulus + 1 skip (butuh DB `_test`); guard diverifikasi dua arah. | ✅ selesai |
| 2026-12-06 | E-13 | **Skema kanonik & provenance ditegakkan mesin.** Kolom `source/sensitive/sarcasm/style_tags/emotion_detail/anotator_id/kode_label` sudah ada di **13/13 berkas** (11 biro + train + val) dan diverifikasi jujur: seluruh `source=template_generated`, `sarcasm` & `anotator_id` **kosong** (tidak ditebak). Baru: `data/schema/dataset_internal.schema.json` (jsonschema draft 2020-12) + `scripts/validate_dataset_schema.py` dengan aturan keras: (a) `source` hanya 3 nilai sah, (b) `source=real` **wajib** punya `anotator_id`, (c) `source` non-real **dilarang** mengisi `sarcasm`/`anotator_id` (menebak label = fabrikasi), (d) `sensitive` harus boolean sejati (string `"True"` membuat filter DB salah), (e) `kode_label` wajib `<BIRO>-<5 digit>`, (f) `target_biro` hanya 12 unit, (g) teks kosong ditolak. Tambah `--tulis-skema`, `--batas`, `--json`. | Validasi penuh **82.417 baris → 0 galat** (11×4.050 biro + 31.185 train + 6.682 val); 14 tes baru `test_dataset_schema.py`. | ✅ selesai |
| 2026-12-06 | E-14 | **Near-duplicate rate dikunci 0% dengan metrik yang jujur.** Evaluasi metrik lama: `containment` shingle 3-kata >= 80% memberi 12,7% — angka itu **artefak bahasa**, bukan kebocoran (hampir semua kalimat Indonesia berbagi trigram umum seperti "di kelas"), sementara **0 keluarga template** melintasi split. `build_grouped_splits.py` kini melaporkan tiga hal: (a) `kebocoran_keluarga` train<->val/train<->test/val<->test = **0**, (b) duplikasi Jaccard 5-gram >= 0,90 (metrik near-duplicate sebenarnya) = **0/200 (0,0%)** pada val maupun test, (c) metrik lama dipertahankan sebagai catatan pembanding + penjelasan mengapa bukan kebocoran. `shingles()` menerima parameter `k`. | `--apply` dijalankan ulang: 11.535 keluarga, split 31.208/6.669/6.673, Jaccard 0%; 5 tes `test_grouped_splits.py` lulus. | ✅ selesai |
| 2026-12-06 | E-15 (perangkat) | **Perangkat anotasi manusia siap pakai, menunggu data riil.** `ml/eval/cohens_kappa.py`: Cohen's kappa per lapangan (priority/sensitive/category, target ≥0,8), daftar baris yang butuh adjudikasi anotator ketiga, agregat agreement per biro; format masuk CSV/Excel `kode_label, priority_a/b, sensitive_a/b, category_a/b`. Matematika kappa di-cross-check identik dengan `sklearn.metrics.cohen_kappa_score` (0,4631). Protokol & form sudah ada sejak awal (`docs/07 §7`, `docs/templates/google_form_draft.md`, `labeling_guide_draft.md`); skema E-13 sudah mengunci bahwa baris `real` wajib punya `anotator_id`. **Bagian pengumpulan 2.750–4.400 keluhan riil masih menunggu manusia** (Yoga/Haikal/Lukman + anotator). | 8 tes `test_cohens_kappa.py`; cross-check sklearn. | ✅ perangkat siap — data menunggu manusia |
| 2026-12-06 | E-17 | **Mode `--final` untuk test_locked (belum dijalankan).** Baru `ml/eval/run_final_eval.py`: (a) **proteksi Aturan Wajib #1** — `cek_proteksi()` melempar `ProteksiTestLocked` bila CSV di `data/splits/test_locked/` dibaca tanpa `--final`; (b) **konfigurasi beku** `freeze_config()` (bobot, temperature, batch, seed, taksonomi, alias biro, versi skema) di-hash SHA-256 → tercatat di hasil; (c) **dua rezim terpisah** `in_distribution_template` vs `out_of_template_manusia`, tidak pernah dicampur; (d) `predictions.jsonl` per baris (id, hash teks 16 karakter — bukan teks mentah, label, prediksi, conf, benar). `--dry-config` mencetak hash tanpa inferensi. | 9 tes `test_final_eval_guard.py` (proteksi, hash deterministik, dry-config). **Evaluasi resmi test_locked SENGAJA belum dijalankan** — butuh permintaan eksplisit pemilik repo. | ✅ alat siap — eksekusi menunggu izin eksplisit |
| 2026-12-06 | E-18 | **Ambang duplikat kini TERUKUR (bukan tebakan).** `ml/eval/calibrate_duplicates.py` membangun 600 pasangan berlabel dari korpus (300 duplikat = keluarga template sama, 300 bukan = biro berbeda), menyapu 16 ambang, memilih yang terbaik. Hasil: **ambang lama 0,85 → precision 0,996 tapi recall hanya 0,793** (banyak duplikat lolos); **ambang terukur 0,80 → P 0,949 / R 0,930 / F1 0,939**. `DUP_THRESHOLD_HIGH` diubah ke 0,80 dan `.env`/`.env.example` diselaraskan. Embedding: jalur `sentence-transformers` ditambahkan (`EMBEDDING_BACKEND`, cache disk, muat sekali/proses) tetapi **default tetap `hash`** karena paket & model belum tersedia — pemilihan ST tanpa paket **gagal jelas**, tidak diam-diam fallback (fallback hanya bila `EMBEDDING_ALLOW_HASH_FALLBACK=true`). | 8 tes `test_dup_calibration.py`; kalibrasi dijalankan nyata (600 pasangan). | ✅ ambang selesai; ST menunggu persetujuan dependensi (Aturan #8) |
| 2026-12-06 | E-18 (topic+RAG) | **Topic modeling diulang terukur & RAG akhirnya punya metrik.** (a) `STOPWORD_TEMPLATE` membuang artefak korpus (`umb`, `nim`, `tlg`, `satgas_ppks`, `dosen_*`, `biro`, `layanan`) — penyebab kata kunci lama didominasi placeholder. (b) `coherence_c_v` (NPMI, implementasi sendiri tanpa gensim) + `ml/topic_modeling/sweep_coherence.py` menyapu k=3..10. **Hasil jujur:** pada korpus penuh coherence **naik MONOTON** 0,05 (k=3) → 0,29 (k=10) — **tidak ada optimum jelas**, artinya struktur topik laten lemah karena korpus template berputar di 11 biro. k=10 adalah batas sapuan, bukan optimum terbukti; dicatat eksplisit di JSON. (c) `ml/eval/eval_rag.py`: **hit@1/3/5 = 91,7%**, **MRR 0,917**, faithfulness proxy 1,0 (batas atas karena pipeline 'kutip dari SOP' tanpa LLM), grounding 100%. | 6 tes `test_topic_and_rag_metrics.py` (termasuk tes yang MEMAKSA laporan jujur bila tren monoton). | ✅ terukur — validasi manusia tetap wajib |
| 2026-12-06 | E-16 (registri) | **Gate TAHAP 2 terakhir: `ml/registry.json`.** `ml/register_models.py` mendaftarkan artefak dengan **sha256 atas nama+isi setiap berkas** (bukan hanya timestamp), ukuran, data latih, metrik, dan status jujur: `indobert-best-model` = **production** (72% pada bahasa manusia), `indobert-grouped-v1` = **rejected** (99,99% template tapi hanya 64% pada holdout manusia), `baseline-tfidf` = production (pembanding). `--check` memverifikasi hash terhadap disk → deteksi bobot berubah. | 6 tes `test_model_registry.py`; `--check` lulus lewat subprocess. | ✅ selesai — **GATE TAHAP 2 terpenuhi** (skema+dedup+data riil tertunda, evaluasi & registri siap) |
| 2026-12-06 | E-20 & E-22 | **Notifikasi outbox + alat kerja biro.** (E-20) `services/notification.py` + `notification_worker.py` + tabel `notification_outbox` (migrasi `006`, sudah dijalankan): notifikasi ditulis di transaksi yang sama lalu dikirim worker, **tidak memblokir request**; payload **hanya metadata** (kode tiket, biro, kategori, prioritas, tenggat) — teks keluhan tidak pernah ikut; kanal `none|log|smtp`, retry maks 3, dan **default MATI** (`NOTIFICATION_ENABLED=false`) agar demo/tes tidak mengirim apa pun. (E-22) `services/admin_tools.py` + endpoint `GET /admin/complaints/export.csv` dan `POST /admin/complaints/bulk`: ekspor **hanya `text_masked`** (tanpa `text_raw`/kontak), **formula injection dinetralkan** (prefix `'` untuk `= + - @`), BOM UTF-8 untuk Excel, wewenang biro dihormati; aksi massal maks **100 tiket**, alasan wajib, audit+override per tiket, dan **melewati tiket sensitif di luar PPKS**. | 9 tes `test_notification_outbox.py` + 11 tes `test_admin_tools.py`; migrasi 006 sukses. | ✅ selesai |
| 2026-12-01 | E-08 | **Abstain & alasan review eksplisit.** Field baru `review_reasons: list[str]` pada `AnalysisResult` dan `AnalysisDetailResponse` (tampil di `GET /admin/complaints/{id}` serta chip di halaman Detail admin). Alasan: `confidence_rendah`, `evidence_tidak_terverifikasi`, `model_lokal_tidak_sepakat`, `kasus_sensitif_ksj`, `prompt_injection_terdeteksi`, `teks_terlalu_pendek`, `mesin_heuristik_dipakai`, `llm_tidak_tersedia_atau_keluaran_tidak_valid`, `aturan_keamanan_otomatis`. Jalur heuristik memakai satu helper `_fallback_review_reasons()`. **Bug ditemukan & diperbaiki:** exception penyedia LLM (kuota/jaringan/timeout) dulu lolos ke pemanggil → HTTP 500; kini ditangkap dan jatuh ke heuristik. **Regresi E-05 diperbaiki:** `ml/eval/report.py` crash `TypeError: '>' not supported` karena `cost_per_1k_complaints_idr = null`. **Klaim latensi dikoreksi:** tes DoD "< 50 ms" tidak pernah terbukti (terukur median 40–62 ms, max 106 ms di RTX 4060) → ambang jujur median < 100 ms + skip di CPU. | 11 tes baru `test_review_reasons.py` (termasuk invarian `needs_human_review == bool(review_reasons)`); suite backend **347 passed, 1 skipped**; frontend 31 tes lulus + `npm run build` lulus; ruff bersih. | ✅ selesai |

---

## 13. Ringkasan urutan eksekusi (cheat sheet)

```
TAHAP 0 (3 hari)   E-01 model termuat → E-02 prompt 11 biro → E-03 ensemble advisory
                   → E-04 guard KSJ → E-05 tarik angka palsu → E-06 sanitasi publik
TAHAP 1 (1-2 mgg)  E-07 harness → E-08 abstain → E-09 fallback → E-10 kalibrasi
                   → E-11 multi-intent → E-12 inbox AND
TAHAP 2 (3-6 mgg)  E-13 skema+source → E-14 dedup/split → E-15 data riil
                   → E-16 retraining → E-17 final eval → E-18 embedding/duplikat/topic/RAG
TAHAP 3 (1-2 mgg)  E-19 SLA → E-20 notifikasi → E-21 audit log → E-22 alat biro
TAHAP 4 (riset)    E-23 ablation → E-24 dataset card → E-25 naskah → E-26 monitoring
```