# 14 — Roadmap dan Daftar Tugas (v3, dengan pembagian peran)

Roadmap ini adalah alur lengkap dari nol sampai KARMA **selesai, matang, dan teruji**: 9 epik, 8 milestone dengan gerbang kualitas, 114 tugas (20 paket yang dipecah jadi sub-tugas), estimasi usaha, dan kapasitas per orang per minggu. Dibuat dan divalidasi dengan skrip (tidak ada siklus dependensi, tidak ada tugas yang dijadwalkan sebelum dependensinya, tidak ada orang yang kelebihan beban, semua kebutuhan di `docs/02` punya tugas).

**Dokumen pendamping:** `docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md` (peran dan alur Git), `docs/18_MILESTONES_AND_QUALITY_GATES.md` (kriteria keluar milestone, rencana cadangan, ritme tim), `docs/PROGRESS.md` (status), `docs/16_AGENT_OPERATING_MANUAL.md` (cara agen bekerja).

## 0. Cara memakai

- Sebut tugas ke agen dengan `T-xx` atau `T-xx.y`. **Kerjakan sub-tugas (`T-25.1`), bukan paket (`T-25`)**. Paket selesai jika semua sub-tugasnya selesai. Dependensi pada paket berarti semua sub-tugasnya.
- Legenda **Tipe**: `Agen` = agen menulis kode/tes, manusia meninjau; `Campuran` = agen menyiapkan, manusia menjalankan/memutuskan; `Manusia` = pekerjaan manusia (agen hanya boleh membantu menyiapkan draf/skrip).
- Legenda **Prioritas**: `Inti` = tidak boleh dipotong; `Penting` = potong hanya jika terpaksa; `Opsional` = pertama yang dipotong.
- **Jam** = jam kerja *manusia* (meninjau, menjalankan, memutuskan, melabeli), bukan waktu agen. `All:1.5` = 1,5 jam per orang.
- Minggu: 1 = 5-11 Okt; 2 = 12-18 Okt; 3 = 19-25 Okt; 4 = 26 Okt-1 Nov; 5 = 2-8 Nov; 6 = 9-15 Nov; 7 = 16-22 Nov; 8 = 23-29 Nov; 9 = 30 Nov-6 Des; 10 = 7-13 Des. Tanggal bergantung jawaban dosen (T-04).

## 1. Asumsi kapasitas (ubah jika berbeda)

- Kapasitas per orang: **±10 jam kerja efektif per minggu** (batas keras validator: 10 jam per orang per minggu untuk tugas non-opsional). Total tim ±300 jam selama 10 minggu. Beban non-opsional dalam roadmap ini: ±249 jam (Yoga 87, Haikal 78, Lukman 84), jadi ada cadangan ±17% untuk kejutan.
- Waktu agen (vibe coding) tidak dihitung; jam di sini adalah waktu manusia untuk menulis arahan, **membaca diff**, menjalankan, memutuskan, dan melabeli.
- Jika kapasitas nyata lebih kecil, potong tugas `Opsional`, lalu `Penting` (urutan di `docs/18 §3`). Jangan memotong evaluasi.
- Tanggal akhir ditulis sebagai minggu 10 (7-13 Des). Ganti sesuai deadline dosen.

## 1b. Peran tim (ringkas; detail di `docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md`)

| Orang | Peran | Bidang |
|---|---|---|
| Yoga | **Fullstack Lead (aplikasi)** | Frontend, endpoint API dan login, integrasi, demo, koordinasi |
| Haikal | **Data dan ML Engineer** | Pengumpulan dan pelabelan data, baseline/IndoBERT, metrik dan laporan hasil, evaluasi LLM, deteksi duplikat, utilitas data |
| Lukman | **NLP/LLM Engineer + Platform/QA** | Masking, penyedia LLM, prompt, analyzer, balasan, database/migrasi/orkestrasi pipeline, CI, keamanan, kualitas |

Kolom **Owner** di setiap tugas adalah pemilik utama. Agen yang dijalankan seseorang hanya mengambil tugas milik orang itu (dan tugas `All`).

## 2. Peta alur ujung ke ujung

```
M0 Fondasi (w2)
  └▶ M1 Dataset v1 beku, test terkunci (w5)   ┐  berjalan paralel:
  └▶ M2 Walking skeleton end-to-end (w6)      ┘  data nyata  ⇄  pembangunan sistem
        └▶ M3 Pipeline dan metode terukur pada val (w7)
              └▶ M4 Fitur lengkap terintegrasi (w8)
                    └▶ M5 Evaluasi akhir + analisis (w9)  ─┐
                    └▶ M6 Release candidate (w9)          ─┴▶ M7 Final (w10)
```

Prinsip urutan:
1. **Vertical slice dulu**: alur tipis kirim → masking → analisis (mock) → simpan PostgreSQL → inbox sudah jalan di M2 (minggu 6), supaya integrasi tidak menumpuk di akhir.
2. **Frontend maju lebih awal** memakai mock API (T-75) dari kontrak `docs/05`, lalu diintegrasikan bertahap (T-76.1, T-76.2).
3. **Data nyata** dikumpulkan dan dilabeli paralel dengan pembangunan sistem; eksperimen pada data nyata baru setelah **M1**. Sebelum itu, pakai data sintetis hanya untuk uji asap.
4. **Evaluasi akhir** hanya setelah konfigurasi dibekukan (T-32.1).

## 3. Milestone ringkas

| Milestone | Nama | Target akhir minggu | Rincian kriteria |
|---|---|---|---|
| M0 | Fondasi siap | 2 (12-18 Okt) | `docs/18 §1` |
| M1 | Dataset v1 beku dan data uji terkunci | 5 (2-8 Nov) | `docs/18 §1` |
| M2 | Walking skeleton (alur ujung ke ujung tipis) | 6 (9-15 Nov) | `docs/18 §1` |
| M3 | Pipeline dan metode terukur pada val | 7 (16-22 Nov) | `docs/18 §1` |
| M4 | Fitur lengkap terintegrasi | 8 (23-29 Nov) | `docs/18 §1` |
| M5 | Evaluasi akhir dan analisis selesai | 9 (30 Nov-6 Des) | `docs/18 §1` |
| M6 | Release candidate (siap demo) | 9 (30 Nov-6 Des) | `docs/18 §1` |
| M7 | Final: laporan, presentasi, pengumpulan | 10 (7-13 Des) | `docs/18 §1` |

## 4. Kalender per minggu

Tugas tampil di setiap minggu yang dicakup rentangnya.

| Minggu | Tanggal | Tugas (non-opsional dicetak biasa, opsional dalam kurung) |
|---|---|---|
| 1 | 5-11 Okt | T-01, T-02, T-58, T-03, T-04, T-57, T-05, T-06, T-60, T-07, T-08, T-54.2 |
| 2 | 12-18 Okt | T-03, T-57, T-06, T-85, T-08, T-56, T-62, T-10, T-14, T-15, T-64, T-22, T-16, T-54.1, T-54.2 |
| 3 | 19-25 Okt | T-08, T-61, T-56, T-10, T-09, T-11.1, T-15, T-64, T-17, T-40, T-22, T-23.1, T-24, T-21, T-20.1, T-74, T-75, T-44.1 |
| 4 | 26 Okt-1 Nov | T-08, T-09, T-11.2, T-40, T-39, T-38.1, T-41.1, T-25.1, T-18, T-29, T-20.1, T-44.1, T-44.2, T-45, T-59 |
| 5 | 2-8 Nov | T-11.3, T-12, T-13, T-63, T-39, T-41.1, T-25.2, T-34.1, T-29, T-28, T-45, T-76.1 |
| 6 | 9-15 Nov | T-41.1, T-41.2, T-23.2, T-69, T-27, T-26, T-34.1, T-34.2, T-36.1, T-19, T-20.2, T-28, T-72, T-46, T-47.1 |
| 7 | 16-22 Nov | T-41.3, T-42.1, T-42.2, T-43.1, T-67, T-38.2, T-66, T-26, T-70, T-34.2, (T-71), T-20.2, T-72, T-30.1, T-30.2, T-31, (T-73), T-35.1, T-35.2, T-47.1, T-47.2, T-48.1, T-48.2, T-76.2 |
| 8 | 23-29 Nov | T-41.3, T-66, T-43.2, T-68, (T-36.2), T-32.1, T-32.2, T-32.3, T-37, T-47.3, T-48.1, T-76.2, T-77, T-79, T-50, T-54.3, T-54.4 |
| 9 | 30 Nov-6 Des | T-33, T-37, T-77, (T-49), T-50, T-51, T-81, T-52, T-82, T-83, (T-84), (T-53.3), T-54.5, T-55.1 |
| 10 | 7-13 Des | T-53.1, T-53.2, (T-53.3), T-53.4, T-86, T-54.6, T-54.7, T-55.1, T-55.2 |

## 5. Beban kerja per orang per minggu (jam, non-opsional)

| Orang | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 | W9 | W10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Yoga | 6.5 | 7.5 | 9.8 | 9.8 | 9.6 | 7.1 | 9.2 | 9.5 | 10.0 | 7.8 | 87 |
| Haikal | 4.0 | 4.0 | 8.8 | 7.8 | 9.5 | 10.0 | 10.0 | 9.8 | 9.2 | 5.0 | 78 |
| Lukman | 5.0 | 9.8 | 9.8 | 10.0 | 6.5 | 6.2 | 9.8 | 9.8 | 9.8 | 7.5 | 84 |

Batas validator: ≤ 10 jam per orang per minggu (non-opsional). Tugas opsional ditambahkan hanya bila ada ruang di minggu itu.

## 6. Jalur kritis

`T-04/T-05 → T-07 → T-08 → T-09 → T-11.x → T-12 → T-13 → T-26 → T-31/T-70 → T-32.1 → T-32.2 → T-32.3 → T-33 → T-54.5 → T-54.7`

Keterlambatan di jalur ini langsung menggeser laporan. Pemantauan utama: jumlah respons data nyata (T-08) dan kappa (T-12).

## 6b. Tugas per orang (non-opsional dan opsional)

**Yoga** (Fullstack Lead): T-01, T-02, T-58, T-04, T-05, T-85, T-08, T-10, T-11.1, T-11.2, T-11.3, T-12, T-63, T-64, T-40, T-39, T-41.1, T-41.2, T-41.3, T-42.1, T-42.2, T-32.1, T-33, T-37, T-16, T-74, T-75, T-44.1, T-44.2, T-45, T-46, T-76.1, T-47.1, T-47.2, T-47.3, T-48.1, T-48.2, T-76.2, T-77, T-49*, T-50, T-52, T-53.1, T-53.4, T-86, T-54.1, T-54.5, T-54.7, T-55.1, T-55.2

**Haikal** (Data dan ML): T-05, T-60, T-07, T-85, T-08, T-61, T-56, T-62, T-10, T-09, T-11.1, T-11.2, T-11.3, T-12, T-13, T-63, T-17, T-67, T-68, T-27, T-26, T-34.1, T-34.2, T-71*, T-21, T-18, T-29, T-19, T-20.1, T-20.2, T-28, T-72, T-30.1, T-30.2, T-73*, T-35.1, T-35.2, T-32.1, T-32.2, T-32.3, T-33, T-37, T-50, T-83, T-84*, T-53.4, T-86, T-54.3, T-54.5, T-54.7, T-55.2

**Lukman** (NLP/LLM + Platform/QA): T-03, T-57, T-05, T-06, T-85, T-08, T-10, T-11.1, T-11.2, T-11.3, T-12, T-63, T-14, T-15, T-38.1, T-43.1, T-38.2, T-66, T-43.2, T-22, T-23.1, T-23.2, T-24, T-25.1, T-25.2, T-69, T-26, T-70, T-36.1, T-36.2*, T-31, T-32.1, T-32.2, T-33, T-37, T-59, T-79, T-50, T-51, T-81, T-82, T-53.2, T-53.3*, T-53.4, T-86, T-54.2, T-54.4, T-54.5, T-54.6, T-54.7, T-55.2

`*` = opsional.

## 7. Keterlacakan: kebutuhan → tugas

| Kebutuhan | Tugas |
|---|---|
| FR-01 | T-44.1, T-39 |
| FR-02 | T-44.1, T-39, T-67 |
| FR-03 | T-44.1, T-39 |
| FR-04 | T-44.2, T-39 |
| FR-05 | T-44.1, T-60 |
| FR-06 | T-44.1, T-44.2, T-77 |
| FR-10 | T-22, T-72 |
| FR-11 | T-06, T-24, T-25.1 |
| FR-12 | T-24, T-25.1, T-26 |
| FR-13 | T-24, T-25.2 |
| FR-14 | T-25.2, T-26 |
| FR-15 | T-25.2, T-26 |
| FR-16 | T-25.2, T-26 |
| FR-17 | T-24, T-25.2 |
| FR-18 | T-25.2, T-26 |
| FR-19 | T-25.2, T-70 |
| FR-20 | T-24, T-25.2 |
| FR-21 | T-23.1 |
| FR-22 | T-23.1, T-23.2 |
| FR-23 | T-34.1, T-34.2, T-35.2 |
| FR-24 | T-34.2 |
| FR-25 | T-36.1 |
| FR-26 | T-71, T-36.2 |
| FR-27 | T-23.2 |
| FR-28 | T-38.1, T-38.2, T-39 |
| FR-30 | T-40, T-45 |
| FR-31 | T-41.1, T-46 |
| FR-32 | T-41.1, T-47.1 |
| FR-33 | T-41.2, T-47.2 |
| FR-34 | T-41.2, T-47.2 |
| FR-35 | T-41.3, T-47.3 |
| FR-36 | T-41.3 |
| FR-37 | T-42.1, T-48.1 |
| FR-38 | T-42.2, T-48.2 |
| FR-39 | T-41.2 |
| FR-40 | T-49 |
| FR-50 | T-11, T-12, T-13 |
| FR-51 | T-12, T-13 |
| FR-52 | T-19 |
| FR-53 | T-20 |
| FR-54 | T-28, T-31 |
| FR-55 | T-30.2 |
| FR-56 | T-30.1 |
| FR-57 | T-31 |
| FR-58 | T-35 |
| FR-59 | T-37 |
| FR-60 | T-29 |
| NFR-01 | T-22, T-72, T-51 |
| NFR-02 | T-40, T-43.1, T-43.2, T-51 |
| NFR-03 | T-32, T-83 |
| NFR-04 | T-66, T-79 |
| NFR-05 | T-53.1, T-53.2 |
| NFR-06 | T-59, T-50 |
| NFR-07 | T-77 |
| NFR-08 | T-23.2, T-43.1 |
| NFR-09 | T-64 |
| NFR-10 | T-52, T-82 |
| NFR-11 | T-57, T-15 |

## 8. Daftar tugas per epik

### E0 — Fondasi dan tata kelola

#### T-01 Inisialisasi repo dan struktur folder
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Yoga 1.5j
- **Depends:** —
- **Baca:** 03, 12, 21
- **Output:** Repositori GitHub privat, ketiganya diundang, isi paket diekstrak ke root, commit awal.
- **Selesai jika:** Ketiganya bisa clone dan push; struktur folder sama dengan `docs/03`.

#### T-02 Aturan repo dan konfigurasi dasar
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-01
- **Baca:** 13, 10, 16, 21
- **Output:** `.gitignore`, `.env.example`, `AGENTS.md`, `.agents/rules`, `.agents/workflows` ter-commit; aturan agen terbukti termuat (Prompt 1 dijawab benar).
- **Selesai jika:** `git status` tidak menampilkan `.env`; jawaban Uji Pemahaman (`docs/16 §9`) benar.

#### T-58 Papan tugas dan tata kerja tim
- **Tipe:** Manusia · **Prioritas:** Penting · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Yoga 1j
- **Depends:** T-01
- **Baca:** 12, 14
- **Output:** GitHub Projects (atau Trello) dari `PROGRESS.md`; proteksi `main` dan pengaturan sesuai `docs/19 §7`; `.github/CODEOWNERS` dengan username sebenarnya; templat PR dan label (`kontrak`, `blocked`, `butuh-keputusan`); jadwal sinkronisasi 2 kali per minggu.
- **Selesai jika:** Papan berisi tugas minggu 1-2; `main` terlindungi (PR wajib, CI wajib bila sudah ada); CODEOWNERS tanpa placeholder; templat PR muncul saat membuka PR.

#### T-03 Akses API LLM dan uji panggilan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1-2
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-02
- **Baca:** 13, 06, 20, 21
- **Output:** Kunci API di `.env` lokal masing-masing; `scripts/ping_llm.py` memanggil penyedia dengan teks tanpa data pribadi dan mencetak latensi/token.
- **Selesai jika:** Minimal satu penyedia berhasil; batas gratis/kuota dicatat di `docs/15`.
- **Catatan:** Manusia mengisi kunci API sendiri; jangan dibagikan di chat.

#### T-04 Konfirmasi ke dosen
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Yoga 1j
- **Depends:** —
- **Baca:** 01, 10, 21
- **Output:** Jawaban dosen: luaran wajib, format laporan/proposal, izin pengumpulan data, tanggal pasti. Dicatat sebagai ADR.
- **Selesai jika:** Tanggal proposal dan deadline akhir tercatat; kalender di dokumen ini disesuaikan.

#### T-57 Setup PostgreSQL lokal dan database uji
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1-2
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-02
- **Baca:** 13, 04, 10, 20, 21
- **Output:** `docker-compose.yml` dan `scripts/db/init-test-db.sql` (sudah ada di paket), variabel DB di `.env`, `scripts/db/check_db.py` (cek koneksi tanpa mencetak password).
- **Selesai jika:** `docker compose up -d db` sehat; koneksi ke `karma` dan `karma_test` berhasil; `.env` tidak ter-commit.
- **Catatan:** Manusia mengisi `POSTGRES_PASSWORD`.

#### T-05 Finalisasi taksonomi dan rubrik
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Yoga 1j, Haikal 1j, Lukman 1j
- **Depends:** —
- **Baca:** 07
- **Output:** Kategori, rubrik prioritas, tag gaya, aturan multi-label (termasuk batas FAS vs KSJ) disepakati; ADR-002 dilengkapi.
- **Selesai jika:** 10 keluhan contoh dilabeli bertiga dengan hasil nyaris sama; tidak ada perubahan taksonomi setelah T-11.1 dimulai.

#### T-06 Finalisasi skema JSON dan enum
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1-2
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-05
- **Baca:** 06, 04
- **Output:** `schemas/analysis.py` (Pydantic) + tes; enum identik di `frontend/src/lib/constants.js` dan prompt.
- **Selesai jika:** Tes skema lulus; nilai enum identik di backend, frontend, prompt, dokumen.

#### T-60 Teks persetujuan dan privasi untuk formulir
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Haikal 1j
- **Depends:** T-05
- **Baca:** 10, 07, templates/google_form_draft
- **Output:** Teks pembuka Google Form: tujuan, anonimisasi, jangan tulis data pribadi orang lain, kotak persetujuan; ditinjau dosen bila diminta.
- **Selesai jika:** Teks disetujui bertiga (dan dosen jika perlu).

#### T-07 Google Form pengumpulan data
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M0 · **Minggu:** 1
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-60, T-05
- **Baca:** 07, 10, templates/google_form_draft
- **Output:** Formulir anonim: 1 pertanyaan utama bebas, angkatan opsional, persetujuan; tanpa nama/NIM.
- **Selesai jika:** Diuji 3 orang; tautan siap disebar.

### E1 — Data dan pelabelan

#### T-08 Sebar formulir dan pantau pengumpulan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 1-4
- **Owner/jam:** Yoga 2j, Haikal 2j, Lukman 2j
- **Depends:** T-07
- **Baca:** 07, templates/google_form_draft
- **Output:** Penyebaran lewat grup angkatan/perwakilan kelas; tabel sebaran kategori mingguan.
- **Selesai jika:** Checkpoint: ≥ 75 respons akhir minggu 2, ≥ 150 minggu 3, ≥ 300 minggu 4. Jika tidak: jalankan rencana cadangan (`docs/18 §4`).

#### T-61 Checkpoint data dan keputusan rencana cadangan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 3
- **Owner/jam:** Haikal 0.5j
- **Depends:** T-07
- **Baca:** 18
- **Output:** Keputusan tertulis (ADR) berdasarkan jumlah respons dan sebaran kategori di akhir minggu 3.
- **Selesai jika:** ADR berisi angka dan rencana tindakan yang dipilih.

#### T-56 Dataset sintetis dan uji asap
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M2 · **Minggu:** 2-3
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-06
- **Baca:** 07 §11, data/synthetic/README
- **Output:** Validasi generator dan CSV; skrip pembaca; seed demo dari data sintetis; hasil uji asap di `experiments/smoke/`.
- **Selesai jika:** Skrip berjalan; tidak ada angka dari data sintetis di `experiments/results/`.

#### T-62 Templat spreadsheet pelabelan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 2
- **Owner/jam:** Haikal 1j
- **Depends:** T-05
- **Baca:** 07
- **Output:** Google Sheets dengan dropdown (kategori, prioritas, sensitif, emosi, sarkasme, tag) dan kolom annotator.
- **Selesai jika:** Diuji pada 5 baris contoh oleh bertiga.

#### T-10 Panduan pelabelan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 2-3
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-05
- **Baca:** 07, templates/labeling_guide_draft
- **Output:** `docs/labeling_guide.md` berisi definisi, rubrik, 15-20 contoh, kasus batas.
- **Selesai jika:** Panduan disetujui bertiga.

#### T-09 Skrip pembersihan dan penyamaran data
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 3-4
- **Owner/jam:** Haikal 2j
- **Depends:** T-22
- **Baca:** 06 §1, 07 §9
- **Output:** `ml/utils/prepare_data.py` + tes; keluaran `data/labeled/complaints_unlabeled.csv`.
- **Selesai jika:** Tes lulus; sampel 50 baris manual tanpa data pribadi.

#### T-11 Pelabelan data *(paket; kerjakan sub-tugas)*

##### T-11.1 Kalibrasi pelabelan (20 keluhan)
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 3
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-10, T-62
- **Baca:** 07, templates/labeling_guide_draft
- **Output:** Tiga orang melabeli 20 keluhan sama; selisih dibahas; panduan diperbaiki.
- **Selesai jika:** Kesepakatan kasar memadai; panduan diperbarui.

##### T-11.2 Pelabelan batch 1
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 4
- **Owner/jam:** Yoga 2.5j, Haikal 2.5j, Lukman 2.5j
- **Depends:** T-11.1, T-09
- **Baca:** 07
- **Output:** Separuh data berlabel, dibagi rata.
- **Selesai jika:** Tidak ada baris tanpa label di batch 1.

##### T-11.3 Pelabelan batch 2 dan tumpang tindih
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 5
- **Owner/jam:** Yoga 2.5j, Haikal 2.5j, Lukman 2.5j
- **Depends:** T-11.2
- **Baca:** 07
- **Output:** Sisa data berlabel; 30-40% data dilabeli dua orang berbeda.
- **Selesai jika:** Semua baris berlabel; kolom annotator terisi untuk tumpang tindih.

#### T-12 Kappa dan adjudikasi
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 5
- **Owner/jam:** Haikal 1.5j, Yoga 1.5j, Lukman 1.5j
- **Depends:** T-11.3
- **Baca:** 07 §7, 08
- **Output:** `ml/utils/kappa.py` + tes (agen); laporan kappa; adjudikasi kolom `final` (manusia).
- **Selesai jika:** Kappa tercatat untuk prioritas, sensitif, per-kategori; jika kappa prioritas < 0,4 perbaiki rubrik lalu ulang bagian yang berbeda.

#### T-13 Split dan penguncian data uji
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 5
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-12
- **Baca:** 07 §8, 08 §4
- **Output:** `ml/utils/make_splits.py` + tes (agen); train/val/test; hash SHA256 test di ADR (manusia menjalankan dan mengunci).
- **Selesai jika:** Test hanya `source=real`; tidak ada id/duplikat lintas split; setiap tag gaya ada di test atau dilaporkan.

#### T-63 Audit kualitas dataset
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M1 · **Minggu:** 5
- **Owner/jam:** Haikal 1j, Yoga 1j, Lukman 0.5j
- **Depends:** T-13
- **Baca:** 07, 10
- **Output:** Pemeriksaan: duplikat lintas split, distribusi kategori/tag, 50 baris cek data pribadi, konsistensi label; hasil dicatat.
- **Selesai jika:** Daftar temuan kosong atau sudah diperbaiki; gerbang M2 lolos.

### E2 — Backend inti (DB, API, auth)

#### T-14 Scaffold backend
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 2
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-02, T-57
- **Baca:** 03, 12, 13, 20
- **Output:** `main.py`, `core/config.py` (termasuk DATABASE_URL/TEST_DATABASE_URL), `GET /api/health`, `requirements.txt` terkunci (SQLAlchemy, alembic, psycopg[binary]), tes health.
- **Selesai jika:** `uvicorn` jalan; `pytest` lulus.

#### T-15 Model DB dan migrasi
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 2-3
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-14, T-06, T-57
- **Baca:** 04, 20
- **Output:** `db/models.py`, revisi Alembic awal, `conftest.py` (menolak DB non-`_test`), tes constraint dan cascade.
- **Selesai jika:** `alembic upgrade head` sukses di `karma` dan `karma_test`; tipe sesuai `04` (jsonb, timestamptz, real[], CHECK enum).

#### T-64 Penanganan error global dan logging terstruktur
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 2-3
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-14
- **Baca:** 05, 10, 12
- **Output:** Handler error seragam sesuai `docs/05`, request id, logging tanpa teks keluhan.
- **Selesai jika:** Tes: 404/422/500 berformat seragam; log tidak memuat teks keluhan.

#### T-17 Skrip admin dan seed demo
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3
- **Owner/jam:** Haikal 1j
- **Depends:** T-15
- **Baca:** 04, 13
- **Output:** `scripts/create_admin.py` dan `scripts/seed_demo.py` (sintetis ±30, idempoten, `--reset` hanya DB demo atas konfirmasi manusia).
- **Selesai jika:** Admin bisa dibuat; seed tidak menggandakan data.

#### T-40 Autentikasi admin
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3-4
- **Owner/jam:** Yoga 2j
- **Depends:** T-15, T-64
- **Baca:** 05 §3, 10, 20
- **Output:** Login, hash kata sandi, JWT berumur pendek, dependency admin.
- **Selesai jika:** Tanpa token 401; pesan login generik; token kedaluwarsa ditolak.

#### T-39 Endpoint publik
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4-5
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-38.1, T-64
- **Baca:** 05 §2
- **Output:** `POST /api/complaints` dan `GET /api/complaints/{ticket}/status`.
- **Selesai jika:** Tes: sukses, 422, LLM gagal tetap 201, 404 generik, balasan hanya jika disetujui.

#### T-38 Orkestrasi pipeline *(paket; kerjakan sub-tugas)*

##### T-38.1 Pipeline walking skeleton (MockProvider)
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-15, T-22, T-23.1, T-24
- **Baca:** 03 §4, 06 §6
- **Output:** `services/pipeline.py` versi tipis: mask → analyze (mock) → simpan.
- **Selesai jika:** Satu keluhan lewat pipeline tersimpan tersamar di PostgreSQL; kegagalan masking menghentikan pipeline.

#### T-41 Endpoint admin *(paket; kerjakan sub-tugas)*

##### T-41.1 Admin: daftar (filter, urut, paginasi) dan detail
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4-6
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-40, T-17
- **Baca:** 05 §4
- **Output:** `GET /api/admin/complaints`, `GET /api/admin/complaints/{id}`.
- **Selesai jika:** Urutan prioritas benar; filter dan paginasi lulus tes; semua endpoint butuh token.

##### T-41.2 Admin: PATCH, overrides, audit
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 6
- **Owner/jam:** Yoga 2j
- **Depends:** T-41.1
- **Baca:** 05 §4, 04
- **Output:** `PATCH /api/admin/complaints/{id}` mencatat `overrides` dan `audit_logs`.
- **Selesai jika:** Koreksi tersimpan dengan nilai lama dan baru; audit tidak memuat teks keluhan.

##### T-41.3 Admin: reanalyze, draf balasan, setujui balasan
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 7-8
- **Owner/jam:** Yoga 2j
- **Depends:** T-36.1, T-41.2, T-38.2
- **Baca:** 05 §4
- **Output:** `reanalyze`, `reply-draft` (409 untuk sensitif), `reply` (setujui).
- **Selesai jika:** Balasan terlihat mahasiswa hanya setelah disetujui; tes sensitif lulus.

#### T-42 Statistik dan cluster (API) *(paket; kerjakan sub-tugas)*

##### T-42.1 API ringkasan dan tren
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Yoga 1j
- **Depends:** T-41.1
- **Baca:** 05
- **Output:** `/api/admin/stats/summary` dan `/stats/trends`.
- **Selesai jika:** Format sesuai `docs/05`; tes lulus.

##### T-42.2 API cluster
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Yoga 0.75j
- **Depends:** T-34.2, T-41.1
- **Baca:** 05
- **Output:** `/api/admin/clusters`.
- **Selesai jika:** Format sesuai `docs/05`; tes lulus.

#### T-43 Hardening API *(paket; kerjakan sub-tugas)*

##### T-43.1 Rate limit dan batas harian LLM
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-39
- **Baca:** 10 §2, 20
- **Output:** Rate limit endpoint publik dan login; `LLM_DAILY_LIMIT` ditegakkan; 429 dengan `Retry-After`.
- **Selesai jika:** Tes 429 lulus; panggilan LLM berhenti di batas harian.

#### T-67 Enkripsi kontak opsional
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-39
- **Baca:** 04, 10
- **Output:** Kontak opsional dienkripsi dengan `CONTACT_ENCRYPTION_KEY`; tidak pernah dikembalikan ke publik.
- **Selesai jika:** Tes enkripsi-dekripsi; tanpa kunci aplikasi menolak menyimpan kontak.

##### T-38.2 Pipeline lengkap (embedding, duplikat, balasan, fallback)
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-25.2, T-34.2, T-36.1, T-23.2
- **Baca:** 06 §6, 03 §7
- **Output:** Pipeline penuh sesuai `docs/06 §6`, penanganan kegagalan tiap tahap sesuai `docs/03 §7`.
- **Selesai jika:** Skenario kegagalan per tahap lulus (mock); keluhan sensitif tanpa draf.

#### T-66 Ukur latensi ujung ke ujung dan putuskan sinkron/background
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7-8
- **Owner/jam:** Lukman 1j
- **Depends:** T-38.2
- **Baca:** 03 §5, 02 NFR-04
- **Output:** Pengukuran latensi p50/p95 dengan penyedia nyata (kuota kecil); jika > 15 detik, pindah ke `BackgroundTasks` dan perbarui status.
- **Selesai jika:** Keputusan tercatat di ADR dengan angka.

##### T-43.2 CORS, header keamanan, validasi dan sanitasi input
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 8
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-43.1
- **Baca:** 10
- **Output:** CORS dari `ALLOWED_ORIGINS`, header dasar, batas ukuran body, pembersihan karakter kontrol.
- **Selesai jika:** Tes lulus; tidak ada wildcard CORS.

#### T-68 Retensi, penghapusan data, dan reset demo
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M6 · **Minggu:** 8
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-17
- **Baca:** 04 §4, 10 §6
- **Output:** Skrip hapus keluhan (cascade) dan reset demo yang hanya berjalan pada DB demo setelah konfirmasi.
- **Selesai jika:** Tes cascade lulus; skrip menolak berjalan tanpa konfirmasi eksplisit.

### E3 — Pipeline NLP (masking, LLM, analyzer, duplikat, balasan)

#### T-22 `masking.py`
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 2-3
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-02
- **Baca:** 06 §1, 10, 11, data/synthetic/README
- **Output:** `services/masking.py` + tes memakai `data/synthetic/masking_test_cases_v1.csv`.
- **Selesai jika:** Semua kasus `masking_test_cases_v1.csv` lulus (termasuk `tricky` dan `none` tidak berubah); ≥ 30 tes.

#### T-23 Lapisan penyedia LLM *(paket; kerjakan sub-tugas)*

##### T-23.1 Abstraksi provider, Gemini, cache, retry
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-14, T-03
- **Baca:** 06 §2, 13, 20 (baca dokumentasi resmi penyedia)
- **Output:** `services/llm_provider.py`: kelas dasar, MockProvider, implementasi satu penyedia nyata, cache disk, retry/backoff.
- **Selesai jika:** Cache hit tidak memanggil provider; 429 diretry; kunci cache berubah saat prompt/model berubah.

##### T-23.2 OpenAI, DeepSeek, fallback, pencatatan biaya
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M3 · **Minggu:** 6
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-23.1
- **Baca:** 06 §2.5, 13, 20 (baca dokumentasi resmi penyedia)
- **Output:** Dua implementasi lain, fallback otomatis, pencatatan token dan estimasi biaya dari tarif konfigurasi.
- **Selesai jika:** Fallback teruji dengan mock; biaya terhitung tanpa tarif hardcode.

#### T-24 Skema analisis dan validator
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3
- **Owner/jam:** Lukman 2j
- **Depends:** T-06
- **Baca:** 06 §2.2
- **Output:** Validator: evidence_span, KSJ→sensitif, batas panjang, entitas dosen hanya `DOSEN_n`.
- **Selesai jika:** Setiap aturan validasi punya tes.

#### T-25 Analyzer *(paket; kerjakan sub-tugas)*

##### T-25.1 Analyzer dasar
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-23.1, T-24, T-22
- **Baca:** 06 §2, prompts/
- **Output:** `analyze()` bebas DB: memuat prompt/few-shot, memanggil provider, parse JSON.
- **Selesai jika:** Skenario mock valid/invalid_json lulus.

##### T-25.2 Analyzer lengkap (retry validasi, evidence, keyakinan, metadata)
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 5
- **Owner/jam:** Lukman 2j
- **Depends:** T-25.1
- **Baca:** 06 §2-3
- **Output:** Retry ≤ 2 dengan pesan perbaikan, `evidence_ok`, aturan `needs_human_review`, metadata latensi/token/biaya.
- **Selesai jika:** Skenario mock bad_category, fake_evidence, sensitive, injection lulus.

#### T-69 Red-team prompt injection
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-25.2
- **Baca:** 10 §3, 11
- **Output:** Set ±20 masukan injeksi dan tes otomatis (mock) + uji manual kecil dengan penyedia nyata (kuota kecil).
- **Selesai jika:** Keluaran tetap sesuai skema; prompt sistem tidak bocor; tidak ada perubahan perilaku di luar skema.

#### T-27 Pemilihan contoh few-shot
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-13
- **Baca:** 08, 07
- **Output:** `prompts/fewshot_v1.json` (5-10 contoh dari train, beragam kategori/gaya).
- **Selesai jika:** Skrip memverifikasi tidak ada id dari val/test.

#### T-26 Iterasi prompt pada val
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6-7
- **Owner/jam:** Lukman 2.5j, Haikal 2.5j
- **Depends:** T-25.2, T-13, T-28
- **Baca:** 08, 06, templates/experiment_log_template
- **Output:** `prompts/analyze_v1..vN.txt`; tabel versi prompt vs macro-F1 val; satu perubahan per versi.
- **Selesai jika:** ≥ 3 versi tercatat; versi terbaik dipilih dari val saja.
- **Catatan:** Memakai kuota API: MERAH sampai disetujui manusia.

#### T-70 Tuning ambang keyakinan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-26
- **Baca:** 06 §3, 15
- **Output:** Kurva akurasi vs `confidence` pada val; ambang dipilih; ADR-007 diisi.
- **Selesai jika:** Ambang tercatat dengan alasan dan angka.

#### T-34 Embedding dan deteksi keluhan mirip *(paket; kerjakan sub-tugas)*

##### T-34.1 `embeddings.py`
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 5-6
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-02
- **Baca:** 06 §4, 20 §5
- **Output:** Muat model sekali, encode batch, normalisasi, cache vektor; gagal tidak mematikan pipeline.
- **Selesai jika:** Tes dengan vektor tiruan lulus.

##### T-34.2 `duplicates.py` dan cluster inkremental
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 6-7
- **Owner/jam:** Haikal 2j
- **Depends:** T-34.1, T-15
- **Baca:** 06 §4
- **Output:** `find_similar`, label duplikat/mirip, cluster inkremental, penyimpanan ke DB.
- **Selesai jika:** Tes ambang dan urutan lulus.

#### T-36 Draf balasan *(paket; kerjakan sub-tugas)*

##### T-36.1 `reply.py`
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 6
- **Owner/jam:** Lukman 2j
- **Depends:** T-25.2
- **Baca:** 06 §5, prompts/reply_v1.txt
- **Output:** Menolak sensitif; cek frasa terlarang dan pola data pribadi.
- **Selesai jika:** Tes sensitif→None, frasa terlarang, pola data pribadi lulus.

#### T-71 Dokumen FAQ/SOP untuk RAG
- **Tipe:** Manusia · **Prioritas:** Opsional · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Haikal 1j
- **Depends:** —
- **Baca:** 06 §5
- **Output:** `docs/faq_kampus.md` dari sumber sah (jangan mengarang kebijakan).
- **Selesai jika:** Berisi ≥ 10 butir FAQ bersumber jelas.

##### T-36.2 RAG FAQ untuk balasan
- **Tipe:** Agen · **Prioritas:** Opsional · **Milestone:** M4 · **Minggu:** 8
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-36.1, T-71, T-34.1
- **Baca:** 06 §5
- **Output:** Retrieval 2-3 paragraf relevan dan instruksi menjawab hanya dari konteks.
- **Selesai jika:** Tes: tanpa konteks relevan, balasan menyatakan akan diteruskan.

### E4 — Eksperimen ML dan evaluasi

#### T-21 Metrik evaluasi
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 3
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-06
- **Baca:** 08, 11
- **Output:** `ml/eval/metrics.py` + tes dengan data kecil terhitung manual.
- **Selesai jika:** Tes lulus; `zero_division=0`.

#### T-18 Pra-proses khas Indonesia
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 4
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-06
- **Baca:** 08 §1
- **Output:** `ml/utils/preprocess.py` + `slang.json`.
- **Selesai jika:** Tes untuk huruf berulang, slang, singkatan.

#### T-29 `report.py`
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 4-5
- **Owner/jam:** Haikal 2j
- **Depends:** T-21
- **Baca:** 08 §9
- **Output:** Tabel perbandingan, tabel per tag, grafik biaya/latensi, daftar kesalahan.
- **Selesai jika:** Semua angka dari `experiments/results/`.

#### T-19 Baseline TF-IDF (metode A)
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6
- **Owner/jam:** Haikal 2.5j
- **Depends:** T-18, T-21, T-13
- **Baca:** 08
- **Output:** `ml/baseline/run_baseline.py`; hasil val.
- **Selesai jika:** macro-F1 val, per kelas, per tag tersimpan; test tidak dibuka.

#### T-20 IndoBERT (metode B) *(paket; kerjakan sub-tugas)*

##### T-20.1 Skrip fine-tuning dan uji coba di Dedicated GPU Laptop (NVIDIA RTX 4060)
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 3-4
- **Owner/jam:** Haikal 2.5j
- **Depends:** T-21
- **Baca:** 08, 13 §7, 20 §5
- **Output:** `ml/indobert/train.py` dan `notebooks/indobert_local_gpu.ipynb`; dry-run pada GPU RTX 4060 lokal (uji asap).
- **Selesai jika:** Skrip berjalan end-to-end pada GPU lokal; bobot tidak di Git (ADR-017).

##### T-20.2 Fine-tuning multi-seed pada data nyata
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6-7
- **Owner/jam:** Haikal 2j
- **Depends:** T-20.1, T-13
- **Baca:** 08
- **Output:** 3-5 seed, early stopping pada val; hasil val.
- **Selesai jika:** Rata-rata ± sebaran tercatat.

#### T-28 `run_llm_eval.py`
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 5-6
- **Owner/jam:** Haikal 2.5j
- **Depends:** T-25.1, T-21
- **Baca:** 08 §8
- **Output:** Skrip evaluasi dengan `--split`, `--final`, `--provider`, `--prompt`, `--fewshot-k`, `--no-cache`.
- **Selesai jika:** Tanpa `--final`, test tidak terbuka (ada tes yang membuktikan).

#### T-72 Evaluasi recall penyamaran pada data nyata
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 6-7
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-09
- **Baca:** 06 §1, 10
- **Output:** Periksa manual ±200 baris data nyata; hitung data pribadi yang lolos; perbaiki aturan; catat hasil.
- **Selesai jika:** Angka recall penyamaran tercatat; kebocoran yang ditemukan diperbaiki dan diberi tes.

#### T-30 Evaluasi per gaya bahasa dan uji gangguan *(paket; kerjakan sub-tugas)*

##### T-30.1 Set uji gangguan (perturbation)
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Haikal 1j
- **Depends:** T-13, T-28
- **Baca:** 08 §5
- **Output:** `experiments/perturbation/` terpisah dari test.
- **Selesai jika:** Set tidak menimpa test.

##### T-30.2 Evaluasi per gaya bahasa pada val
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Haikal 1j
- **Depends:** T-19, T-20.2, T-28, T-29
- **Baca:** 08
- **Output:** Tabel metode × tag (val).
- **Selesai jika:** Tabel dihasilkan skrip.

#### T-31 Jumlah few-shot, perbandingan penyedia, biaya dan latensi
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-26, T-23.2
- **Baca:** 08, templates/experiment_log_template
- **Output:** Kurva macro-F1 vs k (0, 3, 5, 10); tabel penyedia; biaya/latensi.
- **Selesai jika:** Nama model dan tanggal tercatat di tiap hasil.
- **Catatan:** Memakai kuota API: MERAH sampai disetujui manusia.

#### T-73 Eksperimen normalisasi slang (E8)
- **Tipe:** Campuran · **Prioritas:** Opsional · **Milestone:** M3 · **Minggu:** 7
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-28
- **Baca:** 08
- **Output:** Perbandingan analisis dengan dan tanpa normalisasi.
- **Selesai jika:** Hasil val tercatat.

#### T-35 Evaluasi deteksi duplikat *(paket; kerjakan sub-tugas)*

##### T-35.1 Label pasangan nyata
- **Tipe:** Manusia · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Haikal 1.5j
- **Depends:** T-13
- **Baca:** 08
- **Output:** 100-200 pasangan keluhan nyata dilabeli duplikat/mirip/beda.
- **Selesai jika:** Berkas pasangan tersimpan tanpa data pribadi.

##### T-35.2 Evaluasi duplikat dan pemilihan ambang
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Haikal 1j
- **Depends:** T-34.2, T-35.1
- **Baca:** 08
- **Output:** `ml/eval/eval_duplicates.py`; F1 per ambang; ambang dipilih dari val; ADR.
- **Selesai jika:** F1 per ambang tercatat.

#### T-32 Pembekuan dan evaluasi akhir *(paket; kerjakan sub-tugas)*

##### T-32.1 Rapat pembekuan konfigurasi
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M5 · **Minggu:** 8
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-31, T-70, T-30.2
- **Baca:** 08 §4, 15
- **Output:** Konfigurasi beku (prompt, k, penyedia, model, ambang, hyperparameter) tertulis di ADR.
- **Selesai jika:** ADR ditandatangani bertiga; tidak ada perubahan setelahnya.

##### T-32.2 Evaluasi akhir pada test (`--final`)
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M5 · **Minggu:** 8
- **Owner/jam:** Lukman 1.5j, Haikal 1.5j
- **Depends:** T-32.1
- **Baca:** 08, templates/experiment_log_template
- **Output:** Satu kali per konfigurasi beku; hasil di `experiments/results/`; hash test dicatat.
- **Selesai jika:** Hasil ada; hanya dijalankan atas permintaan eksplisit manusia.
- **Catatan:** Agen tidak pernah mengambil tugas ini sendiri.

##### T-32.3 Variasi LLM 3 kali
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M5 · **Minggu:** 8
- **Owner/jam:** Haikal 1j
- **Depends:** T-32.2
- **Baca:** 08
- **Output:** Ulang LLM 3× tanpa cache; rata-rata dan sebaran.
- **Selesai jika:** Sebaran tercatat.

#### T-33 Analisis kesalahan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M5 · **Minggu:** 9
- **Owner/jam:** Yoga 2j, Haikal 2j, Lukman 2j
- **Depends:** T-32.3
- **Baca:** 08 §6, templates/error_analysis_template
- **Output:** `docs/error_analysis.md`: 30-50 kasus, pengelompokan penyebab, contoh, usulan perbaikan.
- **Selesai jika:** Tiap kelompok penyebab punya contoh dan usulan.

#### T-37 Penilaian manusia atas ringkasan dan balasan
- **Tipe:** Manusia · **Prioritas:** Penting · **Milestone:** M5 · **Minggu:** 8-9
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-36.1, T-32.2
- **Baca:** 08
- **Output:** 30-50 contoh dinilai ≥ 2 penilai (relevansi, akurasi, kesopanan).
- **Selesai jika:** Skor dan kesepakatan tercatat; contoh baik/buruk dikumpulkan.

### E5 — Frontend (mahasiswa dan admin)

#### T-16 Scaffold frontend
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 2
- **Owner/jam:** Yoga 2j
- **Depends:** T-02
- **Baca:** 09, 12, 20
- **Output:** Vite + React + Tailwind + router; rute placeholder; `lib/api.js`, `lib/constants.js`.
- **Selesai jika:** `npm run dev` jalan; semua rute terbuka.

#### T-74 Design tokens, layout, dan komponen dasar
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-16
- **Baca:** 09 §5-6
- **Output:** Palet, tipografi, komponen Button/Input/Badge/Table/Loading/Empty/Error.
- **Selesai jika:** Komponen dipakai konsisten; kontras memadai.

#### T-75 Mock API berdasarkan kontrak
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-16
- **Baca:** 05, 09
- **Output:** Mock server/handler mengikuti `docs/05` dengan data seed; frontend bisa jalan tanpa backend.
- **Selesai jika:** Semua endpoint publik dan admin termock.

#### T-44 Halaman mahasiswa *(paket; kerjakan sub-tugas)*

##### T-44.1 `/kirim` dan `/sukses`
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 3-4
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-74, T-75
- **Baca:** 09 §3
- **Output:** Formulir bebas, counter, anonim, kontak opsional, privasi, loading, error; halaman sukses + tombol salin.
- **Selesai jika:** Tes Vitest lulus; teks tidak hilang saat error jaringan.

##### T-44.2 `/status` dan beranda
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-74, T-75
- **Baca:** 09 §3
- **Output:** Cek status berkode tiket; beranda.
- **Selesai jika:** 404 menampilkan pesan generik.

#### T-45 Login admin, layout, dan penjaga rute
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 4-5
- **Owner/jam:** Yoga 2j
- **Depends:** T-74, T-75
- **Baca:** 09
- **Output:** Login, proteksi `/admin/*`, penanganan 401.
- **Selesai jika:** Tanpa token redirect ke login.

#### T-46 Inbox
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 6
- **Owner/jam:** Yoga 3j
- **Depends:** T-45
- **Baca:** 09 §3
- **Output:** Tabel/kartu, filter di query string, paginasi, penanda sensitif/perlu tinjauan, state loading/kosong/error.
- **Selesai jika:** Urutan sesuai prioritas; tes Vitest lulus.

#### T-76 Integrasi frontend ke API nyata *(paket; kerjakan sub-tugas)*

##### T-76.1 Integrasi mahasiswa dan login ke API nyata
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M2 · **Minggu:** 5
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-39, T-40, T-44.2, T-45
- **Baca:** 05, 09
- **Output:** Ganti mock dengan API nyata untuk halaman mahasiswa dan login.
- **Selesai jika:** Alur kirim → tiket → status jalan dengan backend nyata.

#### T-47 Detail keluhan *(paket; kerjakan sub-tugas)*

##### T-47.1 Detail: teks, sorotan bukti, isu, analisis, mirip
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 6-7
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-46
- **Baca:** 09
- **Output:** `ComplaintText` dengan sorotan, `IssueList`, `AnalysisPanel`, `SimilarList`.
- **Selesai jika:** Isu `evidence_ok=false` diberi tanda; tes sorotan lulus.

##### T-47.2 Detail: koreksi dan riwayat
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-47.1
- **Baca:** 09
- **Output:** Form koreksi kategori/prioritas/sensitif/status dan daftar override.
- **Selesai jika:** Koreksi tercatat dan terlihat.

##### T-47.3 Detail: editor balasan dan persetujuan
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 8
- **Owner/jam:** Yoga 2j
- **Depends:** T-47.2, T-41.3
- **Baca:** 09
- **Output:** `ReplyEditor`, konfirmasi setuju, penanganan sensitif manual.
- **Selesai jika:** Sensitif tanpa draf otomatis; konfirmasi muncul.

#### T-48 Dashboard dan cluster (UI) *(paket; kerjakan sub-tugas)*

##### T-48.1 Dashboard: kartu dan grafik tren
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7-8
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-42.1, T-45
- **Baca:** 09
- **Output:** `StatCard`, `TrendChart` (Recharts).
- **Selesai jika:** Data sesuai endpoint.

##### T-48.2 Halaman cluster
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M4 · **Minggu:** 7
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-42.2, T-45
- **Baca:** 09
- **Output:** Daftar kelompok mirip dengan jumlah anggota.
- **Selesai jika:** Data sesuai endpoint.

##### T-76.2 Integrasi admin ke API nyata
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M4 · **Minggu:** 7-8
- **Owner/jam:** Yoga 2j
- **Depends:** T-41.1, T-41.2, T-46
- **Baca:** 05, 09
- **Output:** Ganti mock dengan API nyata untuk inbox, detail, koreksi.
- **Selesai jika:** Alur admin lengkap jalan dengan backend nyata.

#### T-77 Responsif, aksesibilitas, dan polesan teks
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 8-9
- **Owner/jam:** Yoga 2j
- **Depends:** T-47.3, T-48.1
- **Baca:** 09 §5-6, 02 NFR-07
- **Output:** Uji 375px, audit aksesibilitas dasar, perbaikan copywriting Indonesia.
- **Selesai jika:** Tidak ada temuan kritis aksesibilitas; semua halaman nyaman di ponsel.

#### T-49 Halaman evaluasi (opsional)
- **Tipe:** Agen · **Prioritas:** Opsional · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Yoga 2j
- **Depends:** T-32.3
- **Baca:** 09 §9
- **Output:** `scripts/export_results.py` dan halaman tabel dari `public/results.json`.
- **Selesai jika:** Tabel perbandingan metode tampil.

### E6 — Kualitas, keamanan, CI

#### T-59 CI GitHub Actions
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M2 · **Minggu:** 4
- **Owner/jam:** Lukman 2j
- **Depends:** T-14, T-16
- **Baca:** 11, 12, 13, 20
- **Output:** Workflow: lint, tes backend (service PostgreSQL), tes frontend; tanpa rahasia.
- **Selesai jika:** CI hijau pada PR; tidak ada panggilan LLM nyata.

#### T-79 Uji performa ringan
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M6 · **Minggu:** 8
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-38.2, T-43.1
- **Baca:** 02 NFR-04
- **Output:** Skrip kirim ±20 keluhan paralel dengan mock dan sedikit penyedia nyata; ukur latensi dan perilaku rate limit.
- **Selesai jika:** Hasil tercatat; tidak ada galat 500 akibat konkurensi.

#### T-50 Uji ujung ke ujung dan bug bash
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 8-9
- **Owner/jam:** Yoga 2j, Haikal 2j, Lukman 2j
- **Depends:** T-38.2, T-76.2, T-47.3
- **Baca:** 11 §6
- **Output:** 8 skenario `docs/11 §6` dijalankan dan dicatat; bug dicatat dan diperbaiki.
- **Selesai jika:** Semua skenario lulus atau keterbatasan tercatat jujur.

#### T-51 Pemeriksaan keamanan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Lukman 2j
- **Depends:** T-43.2, T-50
- **Baca:** 10
- **Output:** Workflow `/cek-keamanan`; riwayat Git bersih dari kunci.
- **Selesai jika:** Tidak ada temuan Kritis/Penting terbuka.

#### T-81 Audit dependensi
- **Tipe:** Agen · **Prioritas:** Penting · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Lukman 1j
- **Depends:** T-14, T-16
- **Baca:** 12
- **Output:** Audit paket Python dan npm; catat kerentanan dan keputusan.
- **Selesai jika:** Temuan serius diperbaiki atau dicatat.

### E7 — Demo, dokumentasi, rilis

#### T-52 README, seed, dan tag rilis
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-50
- **Baca:** 13
- **Output:** README bisa diikuti dari nol; seed demo; tag `v1.0-demo`.
- **Selesai jika:** Orang di luar tim bisa menjalankan dari nol.

#### T-82 Sinkronisasi dokumentasi dengan kode
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-50
- **Baca:** 00, 14, 15
- **Output:** Semua dokumen kontrak dicek terhadap kode (OpenAPI vs `docs/05`, skema DB vs `docs/04`).
- **Selesai jika:** Tidak ada perbedaan tersisa atau dicatat.

#### T-83 Paket reproduksi eksperimen
- **Tipe:** Agen · **Prioritas:** Inti · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Haikal 2j
- **Depends:** T-32.3
- **Baca:** 08
- **Output:** Skrip dan README untuk mengulang semua tabel dari data dan konfigurasi beku.
- **Selesai jika:** Tabel laporan dapat dihasilkan ulang dengan satu urutan perintah.

#### T-84 Rilis dataset anonim
- **Tipe:** Manusia · **Prioritas:** Opsional · **Milestone:** M6 · **Minggu:** 9
- **Owner/jam:** Haikal 1j
- **Depends:** T-63
- **Baca:** 07, 10
- **Output:** Versi dataset anonim untuk lampiran (jika dosen dan etika mengizinkan).
- **Selesai jika:** Tidak memuat data pribadi; izin dicatat.

#### T-53 Persiapan demo dan deployment *(paket; kerjakan sub-tugas)*

##### T-53.1 Skrip demo dan data seed demo
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Yoga 1.5j
- **Depends:** T-52
- **Baca:** 17 §7, 16
- **Output:** Urutan demo 5-7 menit sesuai `docs/17 §7`; data seed demo.
- **Selesai jika:** Skrip demo dijalankan sekali tanpa hambatan.

##### T-53.2 Rekaman layar cadangan
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Lukman 1j
- **Depends:** T-53.1
- **Baca:** —
- **Output:** Rekaman demo penuh.
- **Selesai jika:** Rekaman bisa diputar tanpa internet.

##### T-53.3 Deployment (opsional)
- **Tipe:** Campuran · **Prioritas:** Opsional · **Milestone:** M7 · **Minggu:** 9-10
- **Owner/jam:** Lukman 3j
- **Depends:** T-52
- **Baca:** 13, 10
- **Output:** Frontend hosting statis, backend hosting aplikasi, PostgreSQL terkelola (TLS).
- **Selesai jika:** Akses publik berfungsi; rahasia hanya di env hosting.

##### T-53.4 Latihan demo
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-53.1
- **Baca:** 17 §7
- **Output:** Latihan ≥ 2 kali termasuk skenario internet mati.
- **Selesai jika:** Durasi sesuai batas dosen.

#### T-86 Pengumpulan dan cadangan final
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Yoga 0.5j, Haikal 0.5j, Lukman 0.5j
- **Depends:** T-54.7, T-55.2
- **Baca:** —
- **Output:** Cek berkas pengumpulan, cadangan repo dan dokumen.
- **Selesai jika:** Pengumpulan terkonfirmasi.

### E8 — Proposal, laporan, presentasi

#### T-85 Proposal project
- **Tipe:** Campuran · **Prioritas:** Penting · **Milestone:** M0 · **Minggu:** 2
- **Owner/jam:** Yoga 1.5j, Haikal 1j, Lukman 1j
- **Depends:** T-04, T-05
- **Baca:** 01, 17, Dokumen Konsep (docx)
- **Output:** Proposal dari Dokumen Konsep: judul, latar belakang, rumusan, tujuan, metode, jadwal.
- **Selesai jika:** Proposal terkirim sesuai tanggal dosen.
- **Catatan:** Tanggal sebenarnya mengikuti dosen (T-04). Jika tidak diminta, lewati.

#### T-54 Laporan *(paket; kerjakan sub-tugas)*

##### T-54.1 Bab 1 Pendahuluan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 2
- **Owner/jam:** Yoga 2j
- **Depends:** T-04
- **Baca:** 01, 17, Dokumen Konsep
- **Output:** Latar belakang, rumusan, tujuan, manfaat, batasan.
- **Selesai jika:** Draf bab selesai.

##### T-54.2 Bab 2 Landasan teori dan sitasi
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 1-2
- **Owner/jam:** Lukman 2.5j
- **Depends:** T-04
- **Baca:** Dokumen Konsep §8
- **Output:** Konsep NLP yang dipakai + sitasi **diverifikasi** (penulis, tahun, judul, penerbit).
- **Selesai jika:** Semua sitasi terverifikasi.

##### T-54.3 Bab 3 Metodologi
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 8
- **Owner/jam:** Haikal 2.5j
- **Depends:** T-13
- **Baca:** 07, 08
- **Output:** Data, pelabelan, kappa, split, metode A-E, eksperimen, metrik.
- **Selesai jika:** Draf bab selesai; angka dari file hasil.

##### T-54.4 Bab 4 Rancangan sistem
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 8
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-38.2
- **Baca:** 03-06, 09, 10
- **Output:** Ringkasan arsitektur, pipeline, keamanan, antarmuka.
- **Selesai jika:** Draf bab selesai.

##### T-54.5 Bab 5 Hasil dan pembahasan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 9
- **Owner/jam:** Haikal 3.5j, Lukman 1.5j, Yoga 1.5j
- **Depends:** T-32.3, T-33, T-37
- **Baca:** 08
- **Output:** Tabel, grafik, error analysis, penilaian manusia, biaya/latensi.
- **Selesai jika:** Semua angka berasal dari `experiments/results/`.

##### T-54.6 Bab 6 Keterbatasan, etika, kesimpulan
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Lukman 1.5j
- **Depends:** T-54.5
- **Baca:** 10, 17 §6
- **Output:** Keterbatasan jujur, etika, kesimpulan, saran; klaim sesuai `docs/17 §6`.
- **Selesai jika:** Tidak ada klaim terlarang.

##### T-54.7 Finalisasi: tinjau silang, daftar pustaka, lampiran
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-54.6, T-54.3, T-54.4
- **Baca:** —
- **Output:** Tinjau silang bertiga; format; lampiran (panduan pelabelan, skema JSON, prompt final).
- **Selesai jika:** Laporan final siap kumpul.

#### T-55 Presentasi *(paket; kerjakan sub-tugas)*

##### T-55.1 Slide dan alur cerita
- **Tipe:** Campuran · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 9-10
- **Owner/jam:** Yoga 2.5j
- **Depends:** T-54.5
- **Baca:** 17 §7
- **Output:** Slide: masalah, ide, demo, tabel hasil, error analysis, keterbatasan.
- **Selesai jika:** Satu pesan per slide; angka dari file hasil.

##### T-55.2 Latihan presentasi atau rekaman video
- **Tipe:** Manusia · **Prioritas:** Inti · **Milestone:** M7 · **Minggu:** 10
- **Owner/jam:** Yoga 1.5j, Haikal 1.5j, Lukman 1.5j
- **Depends:** T-55.1
- **Baca:** —
- **Output:** Latihan waktu dan pembagian bicara; rekaman jika diminta.
- **Selesai jika:** Durasi sesuai batas dosen.

## 9. Aturan pemecahan tugas besar

Jika sebuah sub-tugas ternyata melebihi ±15 file atau lebih dari satu sesi agen, **berhenti dan usulkan pemecahan** (pemicu MERAH #10 di `docs/16`). Tambahkan sub-tugas baru dengan nomor `T-xx.n` berikutnya, perbarui dokumen ini dan `PROGRESS.md`.
