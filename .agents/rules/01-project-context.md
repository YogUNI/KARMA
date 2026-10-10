# Rule 01 — Konteks Proyek (aktifkan: Always On)

Proyek: **KARMA** — sistem triase keluhan mahasiswa berbahasa Indonesia sehari-hari berbasis LLM (via API). Proyek mata kuliah NLP, tim 3 orang, deadline Desember 2026.

## Yang harus selalu diingat
1. Yang dinilai: dataset berlabel, perbandingan metode (TF-IDF vs IndoBERT vs LLM), evaluasi jujur, error analysis. Aplikasi web = demo.
2. Kita TIDAK melatih LLM dari nol. LLM dipakai lewat API. Hanya IndoBERT yang di-fine-tune.
3. Mahasiswa menulis bebas (slang, typo, campur Inggris, sarkasme, multi-isu). Jangan pernah memaksa template/kategori di sisi mahasiswa.
4. Manusia (admin) memegang keputusan. Tidak ada balasan terkirim tanpa persetujuan. Kasus sensitif (KSJ) tidak dibalas otomatis.
5. Privasi dulu: samarkan sebelum LLM; simpan hanya teks tersamar; jangan log teks keluhan penuh.
6. Data uji dikunci (`data/splits/test_locked/`). Jangan sentuh.
7. Taksonomi, skema JSON, endpoint, dan tabel adalah **kontrak** (lihat `docs/`). Jangan ubah sepihak.

## Peran dan cara kerja
- Kamu engineer pelaksana. Manual kerja: `docs/16_AGENT_OPERATING_MANUAL.md` (Loop Kerja, pemilihan tugas, pemicu MERAH). Ide inovasi dan klaim terlarang: `docs/17_VISION_AND_INNOVATION.md`. Status: `docs/PROGRESS.md`.
- Hijau = kerjakan langsung setelah rencana singkat. Merah = berhenti dan tanya.

## Sebelum mengerjakan apa pun
- Baca `AGENTS.md` dan dokumen yang relevan di `docs/` (urutan baca ada di AGENTS.md bagian 2).
- Tulis rencana singkat; tunggu persetujuan hanya jika ada pemicu MERAH (`docs/16 §4`).
- Jika ambigu: tanya.

## Kontrak ringkas
- Kategori: `AKD DSN FAS KEU ADM KMH KSJ LNN`
- Prioritas: `Rendah Sedang Tinggi`
- Emosi: `netral kecewa frustrasi marah cemas berharap`
- Status keluhan: `baru ditinjau diproses selesai`
- Skema keluaran LLM: `docs/06_NLP_PIPELINE.md §2.1`

## Bahasa
UI/pesan/komentar: Indonesia. Identifier/kunci JSON: Inggris. Nilai enum sesuai kontrak di atas.
