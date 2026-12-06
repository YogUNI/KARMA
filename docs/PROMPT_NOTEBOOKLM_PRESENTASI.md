# PANDUAN SUMBER & MASTER PROMPT NOTEBOOKLM (GEMINI NOTEBOOK)
## Untuk Menghasilkan Slide Presentasi NLP Kelompok 4 (KARMA) yang Super Kreatif & Visual

---

## 1. FILE APA SAJA YANG HARUS DIUNGGAH KE NOTEBOOKLM?

Cukup unggah **3 File Markdown (.md)** berikut yang sudah tersedia di proyek KARMA kamu:

| No | Nama File di Proyek | Peran Sumber di NotebookLM |
|:---:|---|---|
| **1** | `docs/SLIDES_PRESENTASI_KELOMPOK_4_KARMA.md` | **Blueprint Utama Slide:** Struktur 14 slide, alur waktu, naskah pembicara kata demi kata, dan 7 panduan Q&A dosen. |
| **2** | `docs/LAPORAN_NLP_DOSSIER_DATA_DAN_EKSPERIMEN.md` | **Fakta Ilmiah & Angka Mutlak:** Dataset 44.550 baris, tabel 3-Way Benchmark, evaluasi 6 gaya bahasa, GPU RTX 4060, dan link 3 platform dunia. |
| **3** | `docs/LAPORAN_NLP_DOSSIER_TIM_DAN_REKAYASA_PROSES.md` | **Arsitektur Sistem & Peran Tim:** Pembagian tugas Yoga, Haikal, Lukman, 3-Tier Architecture, React + FastAPI stack, dan UU PDP. |

> **Cara Unggah di NotebookLM:**  
> 1. Klik tombol **"+ Notebook baru"** (seperti pada screenshot kamu).  
> 2. Beri nama notebook: `Presentasi NLP Kelompok 4 - KARMA`.  
> 3. Klik tombol **"Upload sumber"** / seret ketiga file `.md` di atas ke dalam NotebookLM.

---

## 2. MASTER PROMPT UNTUK CHATBOX NOTEBOOKLM

Salin teks prompt di bawah ini seluruhnya, lalu tempelkan (*paste*) ke kolom chat / prompt NotebookLM setelah ketiga sumber selesai diunggah:

```markdown
Halo NotebookLM! Kamu adalah Principal Presentation Designer & NLP Academic Coach kelas dunia. 

Berdasarkan seluruh dokumen sumber yang saya unggah mengenai proyek "KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis)" karya Kelompok 4 (Teknik Informatika Universitas Mercu Buana), tolong buatkan Rancangan Slide Presentasi yang SANGAT KREATIF, MODERN, VISUAL, dan MUDAH DIPAHAMI oleh dosen serta mahasiswa lain.

KONTEKS PRESENTASI:
- Jadwal Presentasi: Senin, 30 November 2026.
- Kelompok: Kelompok 4 (Mendapat URUTAN PERTAMA / 01).
- Tim (3 Orang): Yoga (Fullstack Lead & System Architect), Haikal (Data & ML Engineer), dan Lukman (NLP Specialist & QA).
- Kondisi Proyek: Sudah 100% SELESAI PENUH melintasi seluruh 5 materi yang diminta dosen (A.1 Background, A.2 Core, A.3 Data Prep, A.4 Model Development, dan A.5 Application Development).

ATURAN DESAIN & LAYOUTING (STRICT ANTI-TEXT WALL):
1. JANGAN PERNAH membuat slide berisi paragraf teks panjang yang membosankan. Audiens akan pusing dan mengantuk.
2. Setiap slide HARUS dirancang dengan tata letak visual berbasis KARTU (Card-Based), DIAGRAM, TABEL KOMPARATIF, atau ANGKA STATISTIK BESAR.
3. Di setiap slide, sertakan:
   - [JUDUL SLIDE & BADGE KATEGORI MATERI] (Misal: Materi 1, Materi 2, dst.)
   - [PEMBICARA] (Tentukan secara proporsional antara Yoga, Haikal, atau Lukman)
   - [PANDUAN LAYOUT VISUAL] (Jelaskan tata letak visualnya, misal: "Grid 3 Kolom", "Split Screen Before-After", "Diagram Alur Horizontal 4 Langkah", "Tabel Perbandingan Glowing")
   - [KONTEN DI SLIDE (ON-SLIDE COPY)] (Teks yang tampil di slide: PUNCHY, ringkas, maksimal 3-4 bullet point per kartu, gunakan ikon/emoji relevan)
   - [VISUAL ASSET DIRECTIVE] (Grafik, chart, mockup antarmuka, diagram attention, atau logo apa yang harus ditampilkan di slide tersebut)
   - [SPEAKER SCRIPT (APA YANG DIUCAPKAN)] (Naskah berbicara yang mengalir alami, santai namun akademis, berfokus menjelaskan maknanya sehingga mahasiswa lain paham tanpa bingung).

STRUKTUR SLIDE YANG HARUS KAMU SUSUN (14 SLIDE):
- Slide 1: Cover Judul & Identitas Tim (Kelompok 4, Urutan 1, UMB, Profil Yoga, Haikal, Lukman).
- Slide 2: Project Background (Materi 1) — Masalah riil disorientasi 11 biro UMB & bahasa informal mahasiswa.
- Slide 3: Related Works & Keunggulan Komparatif (Materi 1) — Perbandingan SP4N-LAPOR!, Chatbot Kampus Klasik, Cloud LLM, vs KARMA.
- Slide 4: Core Project Explanation: What It Does (Materi 2) — Transformasi Before & After (curhat berantakan -> tiket rapi ber-SLA).
- Slide 5: System Flowchart: How It Works (Materi 2) — Arsitektur Hibrida 3-Tier (Client Sanitizer -> IndoBERT GPU -> Vector RAG -> Admin Approval + Rute Darurat PPKS).
- Slide 6: Data Preparation (Materi 3) — Dataset 44.550 baris seimbang, SHA-256 seal, dan Rilis Sains Terbuka di Hugging Face, GitHub, & Kaggle.
- Slide 7: EDA & Preprocessing (Materi 3) — Mengapa MENOLAK Stemming Sastrawi & memakai WordPiece Subword Tokenizer.
- Slide 8: Model Development: Training RTX 4060 (Materi 4) — Pelatihan mandiri di laptop GPU lokal (Zero Colab) & bukti konvergensi loss 4 epoch.
- Slide 9: Model Development: 3-Way Benchmark (Materi 4) — Tabel Head-to-Head (LinearSVC 99.99% vs IndoBERT 100.00% vs Gemini 60.85%).
- Slide 10: Model Development: Ketahanan 6 Gaya & Sarkasme (Materi 4) — Analisis atensi pada sindiran "sauna gratis" & kelemahan LLM pada teks formal.
- Slide 11: Application Development: Full-Stack Stack (Materi 5) — Decoupled React 18, FastAPI, PostgreSQL 16, PyTorch runtime (< 25 ms).
- Slide 12: Application Development: Prototype & User Flow (Materi 5) — Walkthrough 4 antarmuka nyata (/kirim, /sukses, /status, /admin).
- Slide 13: AI Ethics, UU PDP & RAG SOP (Materi 5 & Etika) — Kepatuhan privasi UU PDP No. 27/2022, anti-halusinasi 10 SOP UMB, dan safe guard PPKS.
- Slide 14: Roadmap, Kesimpulan Ilmiah & Sesi Tanya Jawab — 3 Roadmap lanjutan, 3 kesimpulan kunci, dan pembukaan Q&A.

Pastikan gaya bahasa informatif, berwibawa, sangat meyakinkan dosen, dan membuat seluruh teman sekelas kagum pada pencapaian tim kami!
```

---

## 3. CARA MEMANFAATKAN FITUR KREATIF NOTEBOOKLM

Setelah kamu memasukkan prompt di atas dan NotebookLM menghasilkan rancangan slidenya:
1. **Fitur "Audio Overview" (Podcast Deep Dive AI):**  
   Di panel kanan atas NotebookLM, ada tombol **"Generate Audio Overview"**. Klik itu! Dua AI host NotebookLM akan berbincang seru dalam bentuk podcast radio membahas proyek KARMA kalian. Ini gokil banget buat kalian dengarkan bareng-bareng di mobil / tongkrongan untuk pemanasan sebelum hari Senin!
2. **Kustomisasi Layout:**  
   Jika ada slide yang kamu rasa kurang visual, kamu bisa ketik di chatbox:  
   *"Tolong perbaiki Slide 5 agar diagram alurnya digambarkan dengan skema kotak-kotak visual yang lebih simpel untuk orang awam."*
3. **Penyelarasan ke Canva / PowerPoint:**  
   Tinggal salin teks ringkas dan arahan layout dari NotebookLM ke slide PPTX yang sudah kita buat sebelumnya di `presentation/KARMA_Presentasi_Kelompok_4_NLP.pptx`!
