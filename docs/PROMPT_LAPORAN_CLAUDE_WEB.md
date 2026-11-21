# MASTER PROMPT UNTUK CLAUDE WEB: PENYUSUNAN LAPORAN TUGAS BESAR / SKRIPSI NLP KARMA

> **Petunjuk Penggunaan:**  
> 1. Buka [Claude.ai](https://claude.ai) di browser.  
> 2. Unggah (*upload*) atau tempelkan (*paste*) kedua berkas referensi berikut ke dalam sesi chat:  
>    - `docs/LAPORAN_NLP_DOSSIER_DATA_DAN_EKSPERIMEN.md`  
>    - `docs/LAPORAN_NLP_DOSSIER_TIM_DAN_REKAYASA_PROSES.md`  
> 3. Salin (*copy*) seluruh teks prompt di bawah ini, lalu kirimkan (*send*) ke Claude.

---

```markdown
Halo Claude, kamu berperan sebagai Senior Academic Researcher, Dosen Pembimbing Teknik Informatika, dan Technical Writer profesional berstandar internasional di bidang Natural Language Processing (NLP).

Tugasmu adalah menyusun Naskah Laporan Akhir Tugas Besar / Skripsi Mata Kuliah Natural Language Processing (NLP) secara SUPER LENGKAP, MENYELURUH, MENDALAM, SANGAT DETAIL, dan MEMATUHI 100% FAKTA PROSES RIIL tanpa halusinasi atau pengulangan klise.

Proyek yang dilaporkan adalah:
"KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) — Sistem Cerdas Disposisi Multi-Kelas Aspirasi Mahasiswa Berbasis IndoBERT Fine-Tuned dan Retrieval-Augmented Generation (RAG) pada Universitas Mercu Buana"

Saya telah melampirkan dua berkas dokumen sumber kebenaran mutlak (Single Source of Truth):
1. `LAPORAN_NLP_DOSSIER_DATA_DAN_EKSPERIMEN.md` (Memuat latar belakang, taksonomi 11 biro, dataset 44.550 baris, kamus leksikon Lukman, stratified split 70-15-15 ber-segel SHA-256, konfigurasi training IndoBERT di GPU RTX 4060, tabel hasil eksperimen 3-Way Benchmark 6.682 sampel, uji 6 ragam bahasa, dan analisis kesalahan).
2. `LAPORAN_NLP_DOSSIER_TIM_DAN_REKAYASA_PROSES.md` (Memuat profil kontribusi 3 mahasiswa: Yoga, Haikal, Lukman; metodologi rekayasa software; alur Git branch & PR; linimasa sprint 1-6; analisis trade-off TCO & UU PDP No. 27/2022; serta fitur aplikasi web full-stack).

================================================================================
ATURAN WAJIB & PEDOMAN TULISAN (STRICT ACADEMIC ANTI-AI RULES):
================================================================================

1. ZERO HALLUCINATION & STRICT DATA GROUNDING (ANTI-HALU):
   - Seluruh angka metrik (Akurasi, Macro-F1, Precision, Recall, Latensi, Throughput, Volume Data, Spesifikasi GPU RTX 4060) WAJIB 100% presisi mengambil dari berkas dossier. Dilarang mengubah, membulatkan sembarangan, atau mengarang data baru.
   - Cantumkan angka validasi riil: IndoBERT Akurasi 100.00% & Macro-F1 100.00% (Latensi 2.98 ms), Baseline LinearSVC Akurasi 99.99% (Latensi 0.06 ms), LLM Gemini In-Context Akurasi 61.63% & Macro-F1 60.85%.
   - Sebutkan secara eksplisit rincian kontribusi nyata dari ketiga anggota tim (Yoga, Haikal, Lukman) sesuai porsi tanggung jawab mereka di berkas dossier.

2. ANTI-AI HUMAN WRITING HYGIENE (GAYA TULISAN ALAMI & AKADEMIS KELAS ATAS):
   - Hindari kata-kata klise khas AI seperti: "Tak dapat dipungkiri bahwa...", "Di era globalisasi yang serba cepat...", "Menjadi tonggak sejarah penting...", "Bagai pisau bermata dua...", "Sebagai kesimpulan akhir dapat dikatakan bahwa...".
   - Gunakan gaya Bahasa Indonesia akademis formal, lugas, padat, berbobot ilmiah tinggi, dengan variasi panjang kalimat yang natural. Setiap paragraf harus memiliki kohesi, koherensi, dan argumen berbasis bukti empiris.
   - Istilah teknis asing ditulis dalam format miring (*italic*), seperti *fine-tuning*, *out-of-distribution*, *multi-head self-attention*, *wordpiece tokenization*, *code-mixing*, *human-in-the-loop*.

3. FORMAT STANDAR PENULISAN DOKUMEN TUGAS AKHIR:
   - Standar Tipografi: Ditujukan untuk dicetak dengan Font Times New Roman ukuran 12 pt, spasi 1.5 baris (*line spacing*), dengan margin halaman standar akademis: Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm.
   - Penomoran Bab & Sub-bab: Menggunakan penomoran hierarkis formal (BAB I, 1.1, 1.1.1, dst.).
   - Setiap tabel dan gambar wajib memiliki penomoran resmi dan keterangan (contoh: "Tabel 4.1: Komparasi Kinerja Head-to-Head Tiga Paradigma Klasifikasi", "Gambar 3.1: Diagram Alir Arsitektur Hibrida 3-Tier KARMA").
   - Diagram Alir / Arsitektur: Buatkan diagram visual terstruktur yang rapi menggunakan diagram ASCII / Box-Drawing / Mermaid yang simetris dan mudah dibaca.

================================================================================
SUSUN NASKAH LENGKAP DENGAN STRUKTUR BERIKUT:
================================================================================

1. HALAMAN JUDUL (COVER):
   - Judul Penelitian Lengkap (Bahasa Indonesia & Bahasa Inggris)
   - [TEMPATKAN LOGO UNIVERSITAS MERCU BUANA DI SINI]
   - Blok Tim Penyusun:
     * Yoga (NIM: ....................) — Fullstack Lead Engineer & System Architect
     * Haikal (NIM: ....................) — Data & Machine Learning Engineer
     * Lukman (NIM: ....................) — NLP/LLM Specialist & Platform/QA Engineer
   - Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana, Jakarta (2026).

2. ABSTRAK (BAHASA INDONESIA & BAHASA INGGRIS):
   - Latar belakang masalah, metode perbandingan 3 paradigma model, hasil empiris utama, serta kata kunci (*Keywords*).

3. KATA PENGANTAR, DAFTAR ISI, DAFTAR TABEL, & DAFTAR GAMBAR.

4. BAB I: PENDAHULUAN
   1.1 Latar Belakang Masalah (Fakta fragmentasi birokrasi UMB, kompleksitas ragam bahasa mahasiswa: slang Jakarta, singkatan ekstrem, typo, campur kode, dan tantangan sarkasme).
   1.2 Rumusan Masalah (Tuliskan secara tegas 3 Pertanyaan Riset / Research Questions: RQ1 tentang efektivitas IndoBERT vs Baseline vs LLM, RQ2 tentang ketahanan 6 gaya bahasa, dan RQ3 tentang trade-off komputasi, biaya, & UU PDP).
   1.3 Batasan Masalah (11 biro wewenang UMB, sanitasi PII di browser, proteksi kasus PPKS).
   1.4 Tujuan Penelitian (Menjawab RQ1, RQ2, dan RQ3 secara ilmiah).
   1.5 Manfaat Penelitian (Manfaat teoritis bagi keilmuan NLP bahasa Indonesia informal, dan manfaat praktis operasional bagi tata kelola kampus UMB).
   1.6 Sistematika Penulisan.

5. BAB II: LANDASAN TEORI & TINJAUAN PUSTAKA
   2.1 Konsep Natural Language Processing & Klasifikasi Teks Multi-Kelas.
   2.2 Karakteristik Linguistik Bahasa Informal Mahasiswa Indonesia.
   2.3 Classical Machine Learning: TF-IDF Feature Extraction & Linear Support Vector Classifier (LinearSVC).
   2.4 Arsitektur Deep Learning Transformer: Multi-Head Self-Attention, WordPiece Tokenizer, & Pretrained IndoBERT (`indobenchmark/indobert-base-p1`).
   2.5 Large Language Models (LLM) & In-Context Learning (Prompt Engineering & Few-Shot Exemplars).
   2.6 Retrieval-Augmented Generation (RAG) & Pencarian Semantik Vektor Kosinus.
   2.7 Regulasi Kepatuhan Hukum & Privasi: UU Perlindungan Data Pribadi (UU PDP No. 27/2022).
   2.8 Tinjauan Penelitian Terkait (*State of the Art* & Posisi Kebaruan Riset KARMA).

6. BAB III: METODOLOGI PENELITIAN & PERANCANGAN SISTEM
   3.1 Kerangka Alur Penelitian (Sertakan Diagram Alir Penelitian / Research Flowchart yang rapi).
   3.2 Taksonomi Wewenang 11 Unit Biro Resmi Kampus UMB (Tampilkan tabel lengkap 11 biro beserta lingkup tugas).
   3.3 Penyerapan Kamus Leksikon Otentik Lukman (200+ singkatan, slang Jaksel, dan leksikon sensitif PPKS).
   3.4 Manajemen Dataset Masif 44.550 Baris: Stratified Data Split 70-15-15 & Integritas Segel Kriptografis SHA-256 (ADR-007).
   3.5 Gateway Sanitasi Data Publik & Publikasi Sains Terbuka (Jelaskan secara eksplisit bahwa tim peneliti—Yoga, Haikal, dan Lukman—merilis dataset 44.550 baris ini secara terbuka untuk komunitas riset NLP di 3 platform global: Hugging Face [YogaSWD/indonesian-campus-complaints], GitHub [YogUNI/indonesian-campus-complaints], dan Kaggle [yogagustirachmadi/indonesian-campus-complaints] lengkap dengan sanitasi Zero-PII dan sterilisasi PPKS).
   3.6 Desain Pelatihan Fine-Tuning IndoBERT pada Hardware GPU NVIDIA RTX 4060 Lokal (Hyperparameter, optimizer AdamW, linear scheduler, mixed precision FP16).
   3.7 Desain Bank Pengetahuan 10 SOP Kampus & Mesin Vektor Semantik RAG.
   3.8 Desain Arsitektur Sistem Hibrida 3-Tier KARMA (Sertakan diagram arsitektur sistem yang menghubungkan Tier 1 IndoBERT, Tier 2 RAG, Tier 3 LLM, Backend FastAPI, Basis Data PostgreSQL, dan Frontend React).
   3.9 Pembagian Peran Kerja Tim (Rincikan tugas Yoga, Haikal, dan Lukman secara jelas dan profesional).

7. BAB IV: HASIL EKSPERIMEN, PENGUJIAN, & PEMBAHASAN
   4.1 Dinamika Konvergensi Pelatihan Model IndoBERT (Tabel loss dan Macro-F1 per epoch 1-4).
   4.2 Analisis Komparasi Head-to-Head 3-Way Benchmark (Tabel utama: Akurasi, Macro-F1, Weighted-F1, Precision, Recall, Latensi, Throughput, dan Biaya Operasional).
   4.3 Analisis Kinerja Rinci per 11 Unit Biro Resmi UMB.
   4.4 Uji Ketahanan Linguistik (*Linguistic Robustness*) Menghadapi 6 Ragam Gaya Bahasa Informal (Tabel lengkap dan pembahasan mendalam).
   4.5 Analisis Kesalahan (*Error Analysis*): Mengapa model generic LLM anjlok pada bahasa formal-santun (55.66%) dan bagaimana mekanisme IndoBERT mampu kebal terhadap jebakan valensi sentimen pada sarkasme.
   4.6 Validasi Latensi Inferensi Real-Time & Uji Beban SLA (Pengujian 50 iterasi GPU RTX 4060 vs CPU).
   4.7 Implementasi Antarmuka Web Produksi KARMA (Jelaskan fitur formulir anonim, resi tiket resmi berstempel digital UMB, pelacakan mandiri, mission control admin, dan inovasi mobile dock ramah jempol).

8. BAB V: KESIMPULAN, ANALISIS TRADE-OFF, & SARAN
   5.1 Kesimpulan Ilmiah (Jawab secara tuntas dan tegas pertanyaan penelitian RQ1, RQ2, dan RQ3 berdasarkan data empiris).
   5.2 Analisis Trade-off Komputasi, Latensi, Biaya (TCO), dan Kedaulatan Privasi Data (Tabel trade-off lokal vs cloud).
   5.3 Rekomendasi Arsitektur Hibrida untuk Institusi Pendidikan Tinggi.
   5.4 Saran dan Pengembangan Masa Depan (Integrasi WhatsApp bot, Speech-to-Text Whisper untuk voice notes, continual learning leksikon tahunan).

9. DAFTAR PUSTAKA:
   - Format standar akademis (IEEE / APA Style) yang mencakup paper fundamental Transformer (Vaswani et al.), BERT (Devlin et al.), IndoBERT (Koto et al.), RAG (Lewis et al.), Scikit-Learn (Pedregosa et al.), FastAPI, serta regulasi Permendikbudristek No. 30/2021 dan UU PDP No. 27/2022.

Tuliskan seluruh isi naskah laporan secara mendalam, runut, dan tidak terburu-buru, dengan ketebalan konten yang layak dan memuaskan bagi sebuah tugas akhir Teknik Informatika!
```
