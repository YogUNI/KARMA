# START HERE — Hanya 2 Prompt untuk Antigravity

Semua konteks, aturan, ide inovasi, dan cara kerja agen sudah ada di folder ini. Manusia cukup memberi dua prompt.

**Sebelum prompt:** buka folder `karma/` sebagai workspace di Antigravity (seluruh folder, bukan satu file). Atur agen agar meminta persetujuan sebelum menjalankan perintah terminal (cek menu pengaturan versi kalian). Isi `.env` sendiri secara manual (password PostgreSQL, API key, `JWT_SECRET`), jangan paste ke chat. Nyalakan database lokal sebelum agen mengerjakan tugas backend: `docker compose up -d db` (atau PostgreSQL native; lihat `docs/13`).

---

## PROMPT 1 — Onboarding (sekali di awal; ulangi hanya jika agen terasa "lupa" konteks)

```text
Kamu adalah engineer pelaksana di proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis), proyek mata kuliah Natural Language Processing, tim 3 orang (Yoga, Haikal, Lukman), deadline Desember 2026.

Saya: [Yoga | Haikal | Lukman]  (sesi ini kamu bekerja untuk orang ini)

Semua konteks proyek ada di folder workspace ini.

LANGKAH 0: pastikan kamu bisa melihat AGENTS.md serta folder docs/, .agents/, prompts/, data/. Jika ada yang tidak terlihat, laporkan dan berhenti.

LANGKAH 1: baca berurutan, jangan ada yang dilewati:
1. AGENTS.md
2. docs/16_AGENT_OPERATING_MANUAL.md  (ini deskripsi pekerjaanmu)
3. docs/17_VISION_AND_INNOVATION.md  (ide inovasi dan klaim yang boleh/tidak boleh)
4. docs/01_PROJECT_CONTEXT.md, docs/02_REQUIREMENTS.md, docs/20_TECH_STACK.md, docs/21_PREREQUISITES_AND_LIMITS.md
5. docs/14_ROADMAP_TASKS.md bagian 0 sampai 7 dan bagian 9 (daftar tugas rinci di bagian 8 dibaca saat tugasnya dikerjakan), docs/18_MILESTONES_AND_QUALITY_GATES.md, docs/19_TEAM_ROLES_AND_GIT_WORKFLOW.md, docs/PROGRESS.md, docs/15_DECISIONS_AND_GLOSSARY.md
6. Semua file di .agents/rules/ dan .agents/workflows/
Dokumen teknis lain (docs/03 s.d. docs/13, docs/templates/, prompts/, data/synthetic/README.md) kamu baca saat tugasnya membutuhkan.

LANGKAH 2: tuliskan (a) daftar file yang berhasil kamu baca dan yang tidak ditemukan, lalu (b) kerjakan "Uji Pemahaman" di docs/16 bagian 9 (11 pertanyaan), dijawab dengan kata-katamu sendiri.

Jangan menulis kode, jangan mengubah file apa pun, jangan menjalankan perintah terminal selain membaca file.

Setelah selesai menjawab: BERHENTI dan tunggu Prompt 2.
```

Cek jawaban agen: dia harus bisa menyebut (a) data uji dikunci dan tidak boleh disentuh, (b) teks mentah tidak pernah ke LLM, (c) KSJ tanpa balasan otomatis, (d) data sintetis bukan val/test, (e) pemicu MERAH, (f) 3 klaim yang tidak boleh dibuat. Kalau ada yang meleset, suruh baca ulang bagian itu sebelum lanjut.

---

## PROMPT 2 — Mulai / lanjutkan bekerja (dipakai di awal setiap sesi kerja)

```text
Mulai atau lanjutkan bekerja sesuai docs/16_AGENT_OPERATING_MANUAL.md (Loop Kerja bagian 2).

Saya: [Yoga | Haikal | Lukman]  (sesi ini kamu bekerja untuk orang ini; kerjakan hanya tugas dan folder miliknya sesuai docs/19)
Fokus area sesi ini: [semua area milik saya | atau sebutkan, mis. frontend | api | nlp | data | ml]
Batas sesi: maksimal [3] tugas.

Jalankan Loop Kerja: baca docs/PROGRESS.md dan git log, tentukan milestone aktif (docs/18), pilih tugas berikutnya sesuai aturan pemilihan (bagian 3; kerjakan sub-tugas, patuhi kolom Tipe dan time-box), baca dokumen terkait, tulis rencana singkat, lalu kerjakan jika tidak ada pemicu MERAH (bagian 4). Berhenti dan tanyakan jika ada pemicu MERAH atau hambatan. Perbarui docs/PROGRESS.md setiap selesai atau terhenti, dan laporkan memakai format di bagian 7. Pekerjaan milik manusia (data, pelabelan, evaluasi akhir, laporan) jangan diambil sendiri.
```

Isi `[...]` sesuai kebutuhan. **Nama (Yoga/Haikal/Lukman) wajib diisi** karena agen hanya mengambil tugas milik orang itu. Contoh Yoga: *"Saya: Yoga. Fokus area: frontend. Batas sesi: 2 tugas."* Contoh Lukman: *"Saya: Lukman. Fokus area: nlp. Batas sesi: 2 tugas."* Contoh Haikal: *"Saya: Haikal. Fokus area: data. Batas sesi: 3 tugas."* Kalau area tidak diubah, agen memakai semua area milik orang itu (default 3 tugas).

**Git (ringkas):** agen hanya commit lokal di cabang `feat/T-xx-...`. Kamu yang membaca diff, `git push`, membuka PR, lalu merge setelah CI hijau. Teman satu tim menarik dengan `git pull --ff-only` di `main` lalu `git rebase main` di cabang mereka. Perintah lengkap: `docs/19 §3`.

---

## Hanya jika diperlukan (bukan prompt ketiga, cuma saran)

- **Sesi baru/percakapan baru:** cukup Prompt 2 (status ada di `docs/PROGRESS.md`). Pakai Prompt 1 lagi hanya jika agen mulai melanggar aturan.
- **Agen berhenti minta persetujuan:** jawab langsung di chat ("setuju, lanjut" atau pilih opsi). Itu bukan prompt baru, hanya jawaban.
- **Evaluasi akhir (T-32.2):** hanya kalau kalian bertiga sepakat; bilang eksplisit di chat bahwa konfigurasi sudah dibekukan.
