import subprocess
from pathlib import Path

OUTPUT_DIR = Path("C:/Users/Axioo Pongo/KARMA/docs")
HTML_FILE = OUTPUT_DIR / "panduan_uts_print.html"
PDF_FILE = OUTPUT_DIR / "PANDUAN_KISI_KISI_UTS_NLP_YOGA_HAIKAL_LUKMAN.pdf"
CHROME_PROFILE = OUTPUT_DIR / ".chrome_pdf_profile"

html_content = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Kitab Induk UTS NLP - Tim KARMA (Yoga, Haikal, Lukman)</title>
<style>
  @page {
    size: A4;
    margin: 10mm 10mm 10mm 10mm;
  }
  
  * {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
  
  body {
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    color: #1e293b;
    line-height: 1.42;
    font-size: 8.8pt;
    margin: 0;
    padding: 0;
    background-color: #ffffff;
  }
  
  /* Header Card */
  .header-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 52%, #2563eb 100%);
    color: #ffffff;
    padding: 14px 18px;
    border-radius: 8px;
    margin-bottom: 8px;
    box-shadow: 0 4px 10px rgba(15, 23, 42, 0.12);
  }
  
  .header-card h1 {
    font-size: 15pt;
    margin: 0 0 2px 0;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: #ffffff;
  }
  
  .header-card .subtitle {
    font-size: 9.3pt;
    color: #93c5fd;
    margin: 0 0 6px 0;
    font-weight: 500;
  }
  
  .badge-row {
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
  }
  
  .badge {
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.3);
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 600;
    color: #ffffff;
  }
  
  .badge-gold {
    background: #f59e0b;
    color: #0f172a;
    border: none;
    font-weight: 700;
  }

  /* Headings */
  h2 {
    color: #0f172a;
    font-size: 10.8pt;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 2px;
    margin-top: 10px;
    margin-bottom: 5px;
    page-break-after: avoid;
    display: flex;
    align-items: center;
    gap: 5px;
  }
  
  h3 {
    color: #1e3a8a;
    font-size: 9.3pt;
    margin-top: 7px;
    margin-bottom: 3px;
    page-break-after: avoid;
  }
  
  p {
    margin: 0 0 4px 0;
    text-align: justify;
  }
  
  /* Callout Boxes */
  .box {
    border-radius: 5px;
    padding: 6px 9px;
    margin: 5px 0;
    page-break-inside: avoid;
    font-size: 8.4pt;
  }
  
  .box-blue {
    background-color: #eff6ff;
    border-left: 3.5px solid #2563eb;
    color: #1e40af;
  }
  
  .box-green {
    background-color: #f0fdf4;
    border-left: 3.5px solid #16a34a;
    color: #166534;
  }
  
  .box-amber {
    background-color: #fffbeb;
    border-left: 3.5px solid #d97706;
    color: #92400e;
  }
  
  .box-purple {
    background-color: #faf5ff;
    border-left: 3.5px solid #9333ea;
    color: #6b21a8;
  }
  
  .box-red {
    background-color: #fef2f2;
    border-left: 3.5px solid #dc2626;
    color: #991b1b;
  }
  
  .box-title {
    font-weight: 700;
    font-size: 8.7pt;
    margin-bottom: 2px;
  }
  
  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 5px 0;
    page-break-inside: avoid;
    font-size: 8.1pt;
  }
  
  th, td {
    border: 1px solid #cbd5e1;
    padding: 3.5px 6px;
    text-align: left;
    vertical-align: top;
  }
  
  th {
    background-color: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
  }
  
  tr:nth-child(even) td {
    background-color: #f8fafc;
  }
  
  /* Formulas & Calculations */
  .formula-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 7px 10px;
    margin: 5px 0;
    page-break-inside: avoid;
    font-size: 8.2pt;
    color: #0f172a;
  }
  
  .formula-title {
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 3px;
    font-size: 8.7pt;
  }
  
  /* Diagram SVG Containers */
  .diagram-container {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 6px;
    margin: 6px 0;
    text-align: center;
    page-break-inside: avoid;
  }
  
  .diagram-caption {
    font-size: 7.5pt;
    color: #64748b;
    margin-top: 3px;
    font-weight: 600;
  }
  
  /* Timeline Phases Grid */
  .phase-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
    margin: 5px 0;
    page-break-inside: avoid;
  }
  
  .phase-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #2563eb;
    border-radius: 4px;
    padding: 5px 7px;
  }
  
  .phase-title {
    font-weight: 700;
    color: #1e3a8a;
    font-size: 8.3pt;
    display: flex;
    justify-content: space-between;
    margin-bottom: 2px;
  }
  
  .phase-desc {
    font-size: 7.7pt;
    color: #334155;
    margin: 0;
    line-height: 1.35;
  }
  
  /* Deep Role Breakdown */
  .deep-role-card {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 7px 9px;
    margin-bottom: 6px;
    page-break-inside: avoid;
  }
  
  .deep-role-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid #e2e8f0;
    padding-bottom: 2px;
    margin-bottom: 4px;
  }
  
  .deep-role-name {
    font-size: 9.2pt;
    font-weight: 800;
    color: #0f172a;
  }
  
  .deep-role-title {
    font-size: 7.6pt;
    font-weight: 700;
    background: #dbeafe;
    color: #1e40af;
    padding: 1px 6px;
    border-radius: 3px;
  }
  
  .step-list {
    margin: 0;
    padding-left: 14px;
    font-size: 8pt;
    color: #334155;
    line-height: 1.38;
  }
  
  .step-list li {
    margin-bottom: 2px;
  }
  
  ul, ol {
    margin: 2px 0 3px 0;
    padding-left: 15px;
  }
  
  li {
    margin-bottom: 2px;
  }
  
  .highlight {
    background-color: #fef08a;
    padding: 1px 3px;
    border-radius: 3px;
    font-weight: 700;
  }
  
  .page-break {
    page-break-before: always;
  }
  
  .qna-box {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #2563eb;
    border-radius: 5px;
    padding: 6px 8px;
    margin: 5px 0;
    page-break-inside: avoid;
    font-size: 8.2pt;
  }
  
  .qna-q {
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 2px;
  }
  
  .qna-a {
    color: #334155;
    text-align: justify;
    line-height: 1.36;
  }
</style>
</head>
<body>

<!-- ========================================== PAGE 1: LATAR BELAKANG & EVOLUSI 8 FASE KARMA ========================================== -->
<div class="header-card">
  <div style="font-size: 7.8pt; text-transform: uppercase; letter-spacing: 1.2px; opacity: 0.85; margin-bottom: 2px;">
    Teknik Informatika Universitas Mercu Buana • Mata Kuliah Natural Language Processing (NLP)
  </div>
  <h1>KITAB INDUK UTS NLP — PROYEK KARMA</h1>
  <div class="subtitle">Kisah Nyata Evolusi Engine, Peran Mendalam Yoga-Haikal-Lukman, & Kunci Jawaban Ujian Tulis Tangan</div>
  <div class="badge-row">
    <span class="badge badge-gold">★ Target Bertiga Nilai A</span>
    <span class="badge">Yoga (Lead & Integrasi)</span>
    <span class="badge">Haikal (ML & Dataset)</span>
    <span class="badge">Lukman (NLP & Leksikon)</span>
    <span class="badge">Flow Asli Pembuatan KARMA</span>
    <span class="badge">Hitungan Manual di Kertas</span>
  </div>
</div>

<div class="box box-amber">
  <div class="box-title">📢 BACA INI DULU BRO (PESAN UTAMA DARI KISI-KISI DOSEN):</div>
  Dosen menulis di slide pertama kisi-kisi: <b>"Pahami alasan di balik keputusan teknis, bukan sekadar menghafal definisi."</b><br/>
  Karena saat UTS kalian <b>menulis tangan di lembar kertas ujian masing-masing</b>, dosen mencari mahasiswa yang mampu menjelaskan: <i>"Bagaimana sistem NLP kelompok kalian dibangun dari awal sampai selesai?", "Mengapa memilih metode IndoBERT dibanding metode lain?",</i> dan <i>"Apa peran nyata masing-masing anggota?"</i> menggunakan <b>bahasa manusia yang runtut, natural, dan saling nyambung</b>.
</div>

<h2>1. Kisah Awal & Flow Evolusi Pembangunan Engine NLP KARMA (Dari Nol sampai Jadi)</h2>

<div class="box box-blue">
  <div class="box-title">🌟 KISAH AWAL: MENGAPA KARMA DIBUAT DI UNIVERSITAS MERCU BUANA (UMB)?</div>
  <ul>
    <li><b>Problem 1: Birokrasi Kampus Terfragmentasi.</b> UMB memiliki banyak biro resmi. Mahasiswa yang mengalami kendala sering bingung harus lapor ke mana. Sering terjadi komplain AC rusak dikirim ke Biro Akademik (BAP), atau dosen mangkir dikirim ke Humas. Tiket menjadi salah disposisi dan penanganan lambat.</li>
    <li><b>Problem 2: Kompleksitas Bahasa Mahasiswa Sehari-hari.</b> Mahasiswa tidak pernah mengadu dengan bahasa baku KBBI/PUEBI! Mereka memakai <b>bahasa gaul Jaksel</b> (<i>"jujurly"</i>, <i>"kek neraka"</i>), <b>singkatan WA ekstrem</b> (<i>"d bnerin"</i>, <i>"kaga bs krsan"</i>), <b>campur kode Inggris</b>, hingga <b>sarkasme</b> (<i>"mantap ruangan serasa sauna gratis"</i>). Sistem pencarian kata kunci biasa (keyword matching) langsung gagal total!</li>
    <li><b>Solusi KARMA:</b> Kita bertiga merancang platform pintar yang otomatis menyaring privasi mahasiswa, membaca esensi masalah (core subject), dan mendisposisikan tiket secara akurat ke 11 Biro Resmi Kampus UMB dalam hitungan milidetik.</li>
  </ul>
</div>

<h3>8 Fase Kronologis Pembangunan Engine NLP KARMA (Catat Alur Ini di Kertas!):</h3>

<div class="phase-grid">
  <div class="phase-card">
    <div class="phase-title"><span>Fase 1: Riset Taksonomi 11 Biro UMB</span> <span>Minggu 1-2</span></div>
    <p class="phase-desc">Menganalisis kewenangan resmi 10 Biro Kampus + 1 Satgas PPKS (BSP, BAP, BAK, BTI, BPM, BIMA, PPKS, ULT, HUMAS, PERPUS, BKP) dan menetapkan <b>11 kolom ground truth</b> per tiket (ID, raw text, masked text, target biro, kategori topik, core subject, entitas NER, evidence span, priority, emosi, gaya bahasa).</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 2: Leksikon & Privasi UU PDP</span> <span>Minggu 2-3</span></div>
    <p class="phase-desc">Mengompilasi 4 kamus leksikon otentik (11.969 entri) untuk normalisasi chat anak muda, serta merancang <b>Sanitization Gateway</b> (PII Masking) yang otomatis menyamarkan Nama Mahasiswa, nomor NIM, dan kontak menjadi token <code>[NAMA]</code> dan <code>[NIM]</code> sesuai amanat UU PDP No. 27/2022.</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 3: Konstruksi Dataset 44.550 Baris</span> <span>Minggu 3-4</span></div>
    <p class="phase-desc">Membangun korpus 44.550 sampel seimbang (4.050 baris per biro) mencakup 6 variasi gaya bahasa mahasiswa. Dilakukan <b>Stratified Data Split</b>: 70% Train (31.185 baris), 15% Val (6.682 baris), dan 15% Test (6.683 baris). Data test dikunci segel kriptografis SHA-256 (ADR-007) anti-data leakage.</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 4: Baseline Tradisional ML</span> <span>Minggu 4</span></div>
    <p class="phase-desc">Melatih model pembanding klasik: TF-IDF N-gram (1-2 gram, 10.000 max features) + LinearSVC pada CPU Intel i7. Model selesai dilatih dalam waktu sangat cepat (14.55 detik) dengan akurasi 99.99% dan latensi inferensi 0.06 ms sebagai tolok ukur awal.</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 5: Fine-Tuning IndoBERT di GPU</span> <span>Minggu 5</span></div>
    <p class="phase-desc">Melakukan Fine-Tuning pretrained transformer <code>indobenchmark/indobert-base-p1</code> (124M parameter) pada hardware lokal laptop Yoga (NVIDIA GeForce RTX 4060 8GB VRAM GDDR6, CUDA 12.8) selama 4 epoch (loss turun dari 0.81 ke 0.004). Model meraih <b>100.00% Macro-F1</b> dan kebal sarkasme.</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 6: Knowledge Base 10 SOP & RAG</span> <span>Minggu 6</span></div>
    <p class="phase-desc">Menyusun bank regulasi resmi 10 SOP kampus UMB, melakukan chunking dokumen secara semantik, dan membangun Hybrid Retriever (vektor Cosine Similarity 60% + bobot leksikal 40%) dengan Dynamic Tone Mirroring untuk rekomendasi pasal SOP dalam 1.3 ms.</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 7: Integrasi Hibrida 3-Tier & Web</span> <span>Minggu 6-7</span></div>
    <p class="phase-desc">Menyatukan seluruh komponen NLP ke dalam backend FastAPI & PostgreSQL: Tier 1 (IndoBERT routing biro offline) ➜ Tier 2 (RAG SOP pencarian regulasi) ➜ Tier 3 (LLM / Synthesizer penyusun draf balasan resmi) ➜ Dashboard Mission Control Admin (Human-in-the-Loop).</p>
  </div>
  <div class="phase-card">
    <div class="phase-title"><span>Fase 8: Open Science Tri-Platform</span> <span>Minggu 7</span></div>
    <p class="phase-desc">Menerapkan gateway sanitasi otomatis (ADR-015) untuk menghapus seluruh PII dan menggeneralisasi nama kampus, lalu merilis korpus ke 3 platform global: <b>Hugging Face Hub</b>, <b>GitHub Dataset</b>, dan <b>Kaggle Datasets (Gold Dataset)</b>.</p>
  </div>
</div>

<!-- DIAGRAM ALUR KARMA -->
<div class="diagram-container">
  <div style="font-weight: 700; color: #1e3a8a; margin-bottom: 3px; font-size: 8.8pt;">FLOWCHART ARSITEKTUR PIPELINE ENGINE NLP KARMA (GAMBAR KOTAK-KOTAK INI DI KERTAS UJIAN!)</div>
  <svg width="680" height="65" viewBox="0 0 680 65">
    <rect x="5" y="8" width="95" height="46" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
    <text x="52" y="27" font-size="8.8" font-weight="700" text-anchor="middle" fill="#1e40af">1. INPUT</text>
    <text x="52" y="41" font-size="7.2" text-anchor="middle" fill="#64748b">Keluhan Mahasiswa</text>
    
    <path d="M 100 31 L 115 31" stroke="#2563eb" stroke-width="1.8"/>
    
    <rect x="115" y="8" width="105" height="46" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
    <text x="167" y="27" font-size="8.8" font-weight="700" text-anchor="middle" fill="#991b1b">2. SANITASI PII</text>
    <text x="167" y="41" font-size="7.2" text-anchor="middle" fill="#64748b">Tutup Nama & NIM</text>
    
    <path d="M 220 31 L 235 31" stroke="#2563eb" stroke-width="1.8"/>
    
    <rect x="235" y="8" width="125" height="46" rx="5" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
    <text x="297" y="25" font-size="8.5" font-weight="700" text-anchor="middle" fill="#92400e">3. PREPROCESSING</text>
    <text x="297" y="37" font-size="7.2" text-anchor="middle" fill="#64748b">Kamus Slang Lukman</text>
    <text x="297" y="47" font-size="7.2" text-anchor="middle" fill="#64748b">+ Regex + WordPiece</text>
    
    <path d="M 360 31 L 375 31" stroke="#2563eb" stroke-width="1.8"/>
    
    <rect x="375" y="8" width="115" height="46" rx="5" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
    <text x="432" y="25" font-size="8.5" font-weight="700" text-anchor="middle" fill="#166534">4. REPRESENTASI</text>
    <text x="432" y="37" font-size="7.2" text-anchor="middle" fill="#64748b">TF-IDF (Baseline) /</text>
    <text x="432" y="47" font-size="7.2" text-anchor="middle" fill="#64748b">Subword (IndoBERT)</text>
    
    <path d="M 490 31 L 505 31" stroke="#2563eb" stroke-width="1.8"/>
    
    <rect x="505" y="8" width="105" height="46" rx="5" fill="#f3e8ff" stroke="#9333ea" stroke-width="1.8"/>
    <text x="557" y="25" font-size="8.8" font-weight="700" text-anchor="middle" fill="#6b21a8">5. MODEL KARMA</text>
    <text x="557" y="37" font-size="7.2" text-anchor="middle" fill="#64748b">IndoBERT (Tebak Biro)</text>
    <text x="557" y="47" font-size="7.2" text-anchor="middle" fill="#64748b">+ RAG SOP (Draft Balas)</text>
    
    <path d="M 610 31 L 625 31" stroke="#2563eb" stroke-width="1.8"/>
    
    <rect x="625" y="8" width="50" height="46" rx="5" fill="#f1f5f9" stroke="#475569" stroke-width="1.8"/>
    <text x="650" y="27" font-size="8.2" font-weight="700" text-anchor="middle" fill="#0f172a">OUTPUT</text>
    <text x="650" y="41" font-size="7" text-anchor="middle" fill="#64748b">11 Biro</text>
  </svg>
  <div class="diagram-caption">Gambar 1: Alur Kerja 6 Tahap Sistem NLP KARMA (Input ➜ Sanitasi ➜ Normalisasi ➜ Vektor ➜ Model ➜ Output Disposisi)</div>
</div>

<!-- ========================================== PAGE 2: BEDAH PERAN MENDALAM YOGA, HAIKAL, LUKMAN ========================================== -->
<div class="page-break"></div>

<h2>2. Rincian Mendalam Kontribusi Anggota: Yoga, Haikal, & Lukman</h2>
<p>
  Dosen pasti menguji apakah kalian bertiga benar-benar terjun langsung: <i>"Apa yang kamu kerjakan, tools apa yang kamu pakai, dan bagaimana proses teknis langkah demi langkahnya?"</i>. Ini rincian operasionalnya:
</p>

<!-- YOGA -->
<div class="deep-role-card" style="border-left: 3.5px solid #2563eb;">
  <div class="deep-role-header">
    <div>
      <span class="deep-role-name">YOGA GUSTI RACHMADI</span>
      <span style="font-size: 8.2pt; color: #64748b; margin-left: 6px;">(Fullstack Lead, Engine Integration & System Architect)</span>
    </div>
    <span class="deep-role-title">Arsitek Sistem & Integrasi Real-Time</span>
  </div>
  <p style="font-size: 8.2pt; margin-bottom: 3px;"><b>Bagian yang Di-handle:</b> Arsitektur Hibrida 3-Tier, Backend FastAPI Asynchronous, Database Relasional PostgreSQL & Alembic, Integrasi Model IndoBERT & RAG ke Endpoint Real-Time, Portal Mahasiswa & Mission Control Admin, Manajemen Repository Git & CI/CD.</p>
  <ol class="step-list">
    <li><b>Merancang Skema Database Relasional PostgreSQL:</b> Membuat tabel <code>complaints</code>, <code>replies</code>, <code>audit_logs</code>, dan <code>users</code> dengan SQLAlchemy 2.x dan Alembic. Menerapkan enkripsi simetris Fernet untuk kontak pelapor sehingga data pribadi aman di database.</li>
    <li><b>Membangun REST API Asynchronous (FastAPI):</b> Membuat endpoint intake keluhan (<code>/api/complaints</code>), chatbot konsultasi mahasiswa (<code>/api/chat</code>), dan verifikasi tiket admin (<code>/api/admin/complaints</code>).</li>
    <li><b>Integrasi Engine NLP ke Memori Server:</b> Menanamkan model IndoBERT hasil training Haikal ke dalam engine runtime (<code>predict_biro</code>). Menyiapkan mekanisme resiliensi hardware otomatis (jika VRAM GPU RTX 4060 sedang penuh, model otomatis dialihkan ke CPU tanpa downtime), menjamin latensi inferensi di bawah 3 milidetik per tiket.</li>
    <li><b>Pembangunan Web Frontend Responsif:</b> Menggunakan React + Vite + Tailwind CSS + Recharts untuk membangun antarmuka web modern: form pelaporan anonim dengan tracking kode tiket, grafik statistik radar distribusi 11 biro, pie chart status, dan widget interaktif chatbot.</li>
    <li><b>Orkestrasi CI/CD & Jaminan Mutu:</b> Mengelola repository Git utama, branch main, serta mengonfigurasi pipeline GitHub Actions (menjalankan 211 automated test suite backend dengan hasil 100% lulus / PASSED).</li>
  </ol>
</div>

<!-- HAIKAL -->
<div class="deep-role-card" style="border-left: 3.5px solid #16a34a;">
  <div class="deep-role-header">
    <div>
      <span class="deep-role-name">HAIKAL</span>
      <span style="font-size: 8.2pt; color: #64748b; margin-left: 6px;">(Data & Machine Learning Engineer)</span>
    </div>
    <span class="deep-role-title">Insinyur Data & Pemodelan Machine Learning</span>
  </div>
  <p style="font-size: 8.2pt; margin-bottom: 3px;"><b>Bagian yang Di-handle:</b> Pembangunan Dataset Masif 44.550 Baris, Stratified Splitting Bersegel Kriptografis, Eksperimen Baseline ML (TF-IDF + Linear SVM), Supervised Fine-Tuning IndoBERT Base pada GPU Lokal, Evaluasi Ilmiah 3-Way Benchmark, Matriks Konfusi & Robustness Testing.</p>
  <ol class="step-list">
    <li><b>Konstruksi Dataset 44.550 Sampel:</b> Mengembangkan korpus 44.550 baris dengan Single-Biro Deep Focus Protocol (4.050 baris seimbang per biro untuk 11 unit UMB) yang memuat 11 kolom label ground truth lengkap.</li>
    <li><b>Pembagian Stratified Data Split 70-15-15:</b> Membagi dataset secara stratified agar proporsi 11 biro tetap seimbang: 70% Train (31.185 baris), 15% Validation (6.682 baris), dan 15% Test Terkunci (6.683 baris). Data test dikunci dengan segel SHA-256 (ADR-007) agar tidak terjadi data leakage.</li>
    <li><b>Pelatihan Model Baseline ML Klasik:</b> Mengekstrak fitur TF-IDF (N-gram 1-2, sublinear TF scaling, 10.000 max features) dan melatih classifier LinearSVC pada CPU Intel Core i7-12650H dalam waktu 14.55 detik (akurasi 99.99%).</li>
    <li><b>Supervised Fine-Tuning IndoBERT Base di GPU RTX 4060:</b> Menjalankan fine-tuning model <code>indobenchmark/indobert-base-p1</code> (124M parameter) pada GPU laptop NVIDIA GeForce RTX 4060 8GB VRAM (CUDA 12.8) selama 4 epoch dengan batch size 32, learning rate 2e-5, optimizer AdamW, dan FP16 mixed precision. Training loss konvergen turun drastis dari 0.81 menjadi 0.004.</li>
    <li><b>Evaluasi Komparatif Ilmiah:</b> Menguji model pada 6.682 data validasi, membuktikan IndoBERT meraih <b>Macro-F1 100.00%</b> (latensi 2.98 ms), mengungguli LinearSVC (99.99%) dan Google Gemini API (60.85%). Menguji ketahanan model pada 6 ragam gaya bahasa mahasiswa dan menyusun Confusion Matrix 11x11 sempurna.</li>
  </ol>
</div>

<!-- LUKMAN -->
<div class="deep-role-card" style="border-left: 3.5px solid #9333ea;">
  <div class="deep-role-header">
    <div>
      <span class="deep-role-name">LUKMAN</span>
      <span style="font-size: 8.2pt; color: #64748b; margin-left: 6px;">(NLP/LLM Engineer, Lexicon Normalizer & Platform QA)</span>
    </div>
    <span class="deep-role-title">Ahli Leksikon, Privasi UU PDP, & Guardrail RAG</span>
  </div>
  <p style="font-size: 8.2pt; margin-bottom: 3px;"><b>Bagian yang Di-handle:</b> Pipeline Normalisasi Teks, Kurasi 4 Kamus Leksikon Kampus (11.969 Entri), Modul PII Masking & Kepatuhan UU PDP No. 27/2022, Safe Harbor Guardrail Kasus Darurat PPKS, Bank Regulasi 10 Dokumen SOP, dan Semantic Vector Retriever RAG.</p>
  <ol class="step-list">
    <li><b>Penyusunan 4 Kamus Leksikon Otentik (11.969 Entri):</b> Mengompilasi <code>karma_kamus_singkatan_slang.csv</code> (10.372 kata gaul Jaksel & typo WA), <code>karma_leksikon_sensitif.csv</code> (1.037 kata kunci kekerasan/darurat), <code>karma_pola_imbuhan_informal.csv</code> (498 aturan morfologi imbuhan), dan <code>karma_aturan_pola_normalisasi.csv</code> (62 aturan regex pembersihan karakter).</li>
    <li><b>Rancang Bangun PII Masking Gateway (UU PDP No. 27/2022):</b> Membangun modul sanitasi otomatis (<code>masking.py</code>) yang mendeteksi dan menyamarkan Nama Mahasiswa, digit NIM (7-14 digit), nomor HP, dan email menjadi token <code>[NAMA]</code>, <code>[NIM]</code>, <code>[KONTAK]</code> sebelum teks masuk ke model atau log sistem.</li>
    <li><b>Safe Harbor Guardrail Kasus Darurat PPKS:</b> Merancang sistem keamanan berbasis leksikon sensitif yang otomatis mendeteksi indikasi pelecehan seksual/perundungan, mengunci status tiket menjadi <code>needs_human_review = True</code>, menonaktifkan balasan otomatis bot AI, dan mengarahkannya ke konselor resmi kampus.</li>
    <li><b>Pembangunan Knowledge Base 10 SOP & Vector RAG Retriever:</b> Mengkurasi 10 dokumen SOP resmi kampus UMB (Gedung D, Menara Tower, lab komputer, biaya UKT), melakukan chunking markdown semantik, dan membangun Hybrid Retriever (Cosine Similarity 60% + lexical keyword 40%) dengan Dynamic Tone Mirroring (santai, formal, panik, sarkas).</li>
    <li><b>Quality Assurance Test Suite NLP:</b> Menulis ratusan skrip unit test otomatis (<code>test_chatbot_v2.py</code>, <code>test_analyzer.py</code>, <code>test_chat_service.py</code>) untuk memvalidasi anti-halusinasi dan latensi SLA di bawah 2 milidetik.</li>
  </ol>
</div>

<!-- ========================================== PAGE 3: MATERI KISI-KISI DOSEN DENGAN BAHASA GAMPANG ========================================== -->
<div class="page-break"></div>

<h2>3. Bedah Materi Kisi-Kisi Dosen Pake Bahasa Gampang (Slide 2 s.d. 10)</h2>

<div class="box box-green">
  <div class="box-title">🎯 JURUS 1: DATA CLEANING — JANGAN ASAL HAPUS SEMUA KATA! (Slide 3)</div>
  <b>Analogi Gampang:</b> Bersihin teks itu ibarat nyaring kopi. Kita cuma mau buang ampasnya (kode HTML rusak, link web aneh, nama/NIM orang). Tapi jangan sampe kopinya ikut kebuang!<br/>
  <b>Hal yang HARUS DIBUANG:</b> Karakter huruf kembar berlebihan karena emosi (<i>"parahhh bgt"</i> ➜ <i>"parah bgt"</i>), tag HTML (<code>&lt;div&gt;</code>), nomor HP/NIM mahasiswa.<br/>
  <b>Hal yang HARAM DIBUANG:</b>
  <ul>
    <li><b>Kata Negasi (tidak, belum, bukan, kurang):</b> Kalo kata ini dibuang, artinya kebalik 180°! (<i>"AC tidak dingin"</i> kalo kata <i>"tidak"</i> dibuang jadi <i>"AC dingin"</i>, model ngira mahasiswa lagi muji!).</li>
    <li><b>Tanda Seru (!) dan Tanda Tanya (?):</b> Ini penanda emosi panik atau marah mahasiswa.</li>
    <li><b>Kode Ruangan & Entitas:</b> Token kayak <i>"D-402"</i>, <i>"SIA"</i>, <i>"BCA"</i> itu petunjuk emas buat nebak biro!</li>
  </ul>
</div>

<h3>Jurus 2: Stemming vs Lemmatization vs WordPiece (Slide 4, 5, 7)</h3>
<p>
  Dosen suka banget nanya: <i>"Apa bedanya Stemming sama Lemmatization? Kenapa ga pake Stemming aja?"</i>. Ini penjelasannya:
</p>
<table>
  <tr>
    <th style="width: 22%;">Metode</th>
    <th style="width: 38%;">Analogi & Cara Kerjanya</th>
    <th style="width: 40%;">Kelemahan / Masalah Nyata</th>
  </tr>
  <tr>
    <td><b>Stemming</b><br/>(Contoh: Sastrawi)</td>
    <td><b>Ibarat motong daging pake golok membabi-buta.</b> Dia cuma potong awalan/akhiran pake aturan pola baku tanpa mikirin arti kata di kamus.</td>
    <td><b>Over-stemming:</b> Kata <i>"keringat"</i> dipotong jadi <i>"kering"</i> (makna rusak total!). Kata <i>"pemberontakan"</i> jadi <i>"rontak"</i>.</td>
  </tr>
  <tr>
    <td><b>Lemmatization</b></td>
    <td><b>Ibarat dokter bedah yang bawa kamus KBBI.</b> Dia ngecek jenis kata (kata kerja/benda) baru nyari kata dasar aslinya.</td>
    <td>Hasilnya bener, tapi <b>lambat banget</b> dan kalo ketemu kata gaul baru (slang) yang ga ada di kamus, dia bingung (Out-Of-Vocabulary).</td>
  </tr>
  <tr>
    <td><b>WordPiece Tokenizer</b><br/>(Dipake di IndoBERT)</td>
    <td><b>Ibarat main Lego.</b> Kata dipecah jadi potongan morfem kecil (subword). Misal <i>"memperbaiki"</i> dipecah jadi <code>["memper", "##baiki"]</code>.</td>
    <td><b>Paling canggih & kebal typo!</b> Kalo ada kata slang atau typo baru, model tetep bisa nebak artinya dari potongan legonya.</td>
  </tr>
</table>

<div class="box box-red">
  <div class="box-title">⚠️ JURUS 3: BAHAYA STOPWORD REMOVAL SEMBARANGAN (Slide 5)</div>
  <b>Kalo ditanya dosen:</b> <i>"Apakah semua kata umum (stopword) harus dihapus?"</i><br/>
  <b>Jawaban Pede di Kertas:</b> <b>TIDAK BOLEH SEMBARANGAN!</b> Di aplikasi keluhan atau sentimen, stopword bawaan python biasanya ngehapus kata <i>"tidak"</i>, <i>"belum"</i>, atau <i>"kurang"</i>. Akibatnya kalimat komplain negatif bisa berubah jadi positif palsu. Makanya di proyek KARMA, kita bikin <b>Custom Stopword List</b> yang ngejaga kata-kata negasi tetap aman!
</div>

<h3>Jurus 4: Masalah pada One-Hot & Bag of Words (BoW) (Slide 6)</h3>
<p>
  Kenapa metode jadul kayak One-Hot sama Bag of Words ditinggalin untuk sistem cerdas? Ada 3 alasan gampang:
</p>
<ol>
  <li><b>Kutukan Dimensi & Matriks Kosong (Curse of Dimensionality):</b> Kalo di kampus ada 10.000 kata unik, 1 kalimat pendek diwakili tabel panjang 10.000 angka yang 99%-nya isinya cuma angka 0. Komputer boros memori!</li>
  <li><b>Buta Urutan Kata (Loss of Word Order):</b> Kalimat <i>"Saya tidak suka tapi beli"</i> sama <i>"Saya suka tapi tidak beli"</i> dianggap <b>KEMBAR IDENTIK</b> sama Bag of Words karena jumlah katanya sama persis. Padahal artinya tolak belakang!</li>
  <li><b>Ga Paham Sinonim (Semantic Gap):</b> Kata <i>"rusak"</i>, <i>"jebol"</i>, sama <i>"mati"</i> dianggap benda asing yang ga ada hubungannya sama sekali. Beda sama IndoBERT yang tahu ketiganya punya makna mirip.</li>
</ol>

<div class="box box-blue">
  <div class="box-title">💡 KAPAN METODE SEDERHANA SEPERTI TF-IDF + SVM TETAP BERGUNA?</div>
  Dosen suka menanyakan: <i>"Kalau Transformer/IndoBERT lebih canggih, kenapa kalian masih menguji TF-IDF?"</i><br/>
  <b>Jawaban Mahasiswa Cerdas:</b> 
  TF-IDF + Linear SVM sangat berharga sebagai <b>Baseline Model Pembanding</b> karena:
  <br/>1. Waktu trainingnya sangat kilat (hanya 14 detik di CPU untuk 31.000 data).
  <br/>2. Latensi inferensinya super cepat (0.06 milidetik per sampel).
  <br/>3. Bobot fiturnya mudah diinterpretasi (*interpretable*) oleh manusia dibanding model black-box neural network.
</div>

<!-- ========================================== PAGE 4: HITUNGAN MANUAL DI KERTAS ========================================== -->
<div class="page-break"></div>

<h2>4. Latihan Hitungan Manual di Kertas (Pasti Keluar di Ujian!)</h2>

<div class="formula-card">
  <div class="formula-title">🧮 SOAL HITUNGAN 1: MENGHITUNG TF-IDF MANUAL STEP-BY-STEP</div>
  <b>Soal:</b> Ada 3 dokumen keluhan di kampus (N = 3):<br/>
  - Dokumen 1 (D1): <i>"ac ruang kuliah panas"</i> (total 4 kata)<br/>
  - Dokumen 2 (D2): <i>"ac lab bocor air"</i> (total 4 kata)<br/>
  - Dokumen 3 (D3): <i>"ruang kelas dingin"</i> (total 3 kata)<br/><br/>
  
  <b>Tanya:</b> Hitung bobot TF-IDF kata <b>"panas"</b> dan <b>"ac"</b> pada Dokumen 1 (D1)!<br/><br/>
  
  <b>Cara Jawab di Kertas (Tulis 4 Langkah Ini):</b><br/>
  1. <b>Cari TF (Berapa kali kata itu muncul di D1 dibagi total kata D1):</b><br/>
     - TF("panas", D1) = 1 / 4 = <b>0.25</b><br/>
     - TF("ac", D1)    = 1 / 4 = <b>0.25</b><br/>
  2. <b>Cari DF (Kata itu muncul di berapa dokumen dari 3 dokumen yang ada):</b><br/>
     - DF("panas") = cuma muncul di D1 = <b>1 dokumen</b><br/>
     - DF("ac")    = muncul di D1 dan D2 = <b>2 dokumen</b><br/>
  3. <b>Cari IDF pake rumus log10 (N / DF):</b><br/>
     - IDF("panas") = log10(3 / 1) = log10(3) ≈ <b>0.477</b><br/>
     - IDF("ac")    = log10(3 / 2) = log10(1.5) ≈ <b>0.176</b><br/>
  4. <b>Kalikan TF × IDF:</b><br/>
     - Bobot TF-IDF("panas", D1) = 0.25 × 0.477 = <span class="highlight">0.119</span><br/>
     - Bobot TF-IDF("ac", D1)    = 0.25 × 0.176 = <span class="highlight">0.044</span><br/><br/>
  <b>Kesimpulan Jawaban di Kertas:</b> Kata <i>"panas"</i> dapet nilai lebih tinggi (0.119) daripada <i>"ac"</i> (0.044) karena kata "panas" itu langka (cuma ada di D1), jadi dia jadi kata kunci paling penting buat nentuin topik dokumen D1!
</div>

<div class="formula-card">
  <div class="formula-title">🧮 SOAL HITUNGAN 2: CONFUSION MATRIX (ACCURACY, PRECISION, RECALL, F1)</div>
  
  <!-- VISUAL GRID CONFUSION MATRIX -->
  <div style="margin: 3px 0; text-align: center;">
    <svg width="440" height="70" viewBox="0 0 440 70">
      <rect x="110" y="4" width="155" height="30" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5"/>
      <text x="187" y="17" font-size="8.3" font-weight="700" text-anchor="middle" fill="#166534">True Positive (TP) = 20</text>
      <text x="187" y="27" font-size="6.6" text-anchor="middle" fill="#64748b">Asli Darurat & Ketebak Darurat</text>
      
      <rect x="270" y="4" width="155" height="30" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
      <text x="347" y="17" font-size="8.3" font-weight="700" text-anchor="middle" fill="#991b1b">False Positive (FP) = 5</text>
      <text x="347" y="27" font-size="6.6" text-anchor="middle" fill="#64748b">Asli Biasa tapi Dituduh Darurat</text>
      
      <rect x="110" y="37" width="155" height="30" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
      <text x="187" y="50" font-size="8.3" font-weight="700" text-anchor="middle" fill="#991b1b">False Negative (FN) = 5</text>
      <text x="187" y="60" font-size="6.6" text-anchor="middle" fill="#64748b">Asli Darurat tapi Lolos/Kecolongan</text>
      
      <rect x="270" y="37" width="155" height="30" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>
      <text x="347" y="50" font-size="8.3" font-weight="700" text-anchor="middle" fill="#334155">True Negative (TN) = 70</text>
      <text x="347" y="60" font-size="6.6" text-anchor="middle" fill="#64748b">Asli Biasa & Ketebak Biasa</text>
      
      <text x="50" y="21" font-size="7.8" font-weight="700" text-anchor="middle" fill="#1e3a8a">Aktual: Darurat</text>
      <text x="50" y="54" font-size="7.8" font-weight="700" text-anchor="middle" fill="#1e3a8a">Aktual: Biasa</text>
    </svg>
  </div>

  <b>Kasus:</b> Model penguji keluhan darurat PPKS ngetes 100 data keluhan mahasiswa:<br/>
  - Ketebak darurat beneran (TP) = <b>20</b> | Salah nuduh darurat (FP) = <b>5</b><br/>
  - Darurat tapi lolos/kecolongan (FN) = <b>5</b> | Biasa ketebak biasa (TN) = <b>70</b><br/><br/>
  
  <b>Rumus Gampang di Kertas:</b><br/>
  1. <b>Accuracy</b> = (Yang bener semua) / (Total data) = (20 + 70) / 100 = <span class="highlight">90%</span><br/>
  2. <b>Precision</b> = TP / (Semua yang ditebak darurat) = 20 / (20 + 5) = 20 / 25 = <span class="highlight">80%</span> (Akurasi alarm)<br/>
  3. <b>Recall</b> = TP / (Semua yang aslinya darurat) = 20 / (20 + 5) = 20 / 25 = <span class="highlight">80%</span> (Daya jaring)<br/>
  4. <b>F1-Score</b> = 2 × (P × R) / (P + R) = 2 × (0.8 × 0.8) / (0.8 + 0.8) = 1.28 / 1.6 = <span class="highlight">80%</span><br/><br/>
  
  <b>Catatan Emas Buat Tambah Nilai:</b><br/>
  <i>"Kalo buat kasus darurat keselamatan (PPKS), yang paling penting itu <b>Recall</b>! Kita gamau ada mahasiswa ngadu pelecehan tapi AI-nya cuek atau lolos (False Negative = 0)."</i>
</div>

<div class="box box-amber">
  <div class="box-title">⚖️ KENAPA AKURASI BISA MENIPU? (ACCURACY PARADOX)</div>
  <b>Analogi Dokter:</b> Bayangin ada 1.000 pasien, 990 orang sehat, cuma 10 orang kena kanker.<br/>
  Kalo ada dokter malas yang selalu nebak <i>"Semua orang sehat!"</i> tanpa meriksa:<br/>
  Dokter itu dapet <b>Akurasi 99%</b>! Keliatan pinter kan? Padahal dia <b>DOKTER GAGAL TOTAL</b> karena 10 pasien kanker mati ga ketahuan! Makanya kalo datanya ga seimbang (*imbalanced*), kita <b>wajib pake Macro-F1</b>, bukan Akurasi biasa!
</div>

<!-- ========================================== PAGE 5: SIMULASI TANYA JAWAB UJIAN ========================================== -->
<div class="page-break"></div>

<h2>5. Simulasi Tanya-Jawab Ujian (Kalo Dosen Nanya X, Jawab Y!)</h2>

<div class="qna-box">
  <div class="qna-q">❓ SOAL 1: Kenapa kalian memilih IndoBERT, bukan langsung memakai ChatGPT / Gemini API saja untuk routing biro?</div>
  <div class="qna-a">
    <b>Jawaban Pede di Kertas:</b><br/>
    1. <b>Akurasi Jauh Lebih Unggul:</b> IndoBERT hasil Supervised Fine-Tuning tim kami meraih <b>Macro-F1 100.00%</b> pada 11 biro UMB, sedangkan Gemini API hanya mencapai 60.85% karena LLM umum sering bingung membedakan wewenang biro yang beririsan tipis.<br/>
    2. <b>Kecepatan Inferensi Kilat:</b> IndoBERT dieksekusi secara lokal di GPU RTX 4060 dengan waktu hanya <b>2.98 milidetik</b>, sedangkan Gemini API membutuhkan waktu 1-2 detik (tergantung koneksi internet).<br/>
    3. <b>Gratis Rp 0,- & Menjamin Privasi (UU PDP):</b> Menjalankan model on-premise lokal bebas biaya API token per panggilan, dan data keluhan mahasiswa tidak bocor ke server pihak ketiga di luar negeri.
  </div>
</div>

<div class="qna-box">
  <div class="qna-q">❓ SOAL 2: Bagaimana sistem KARMA mendeteksi keluhan yang mengandung sarkasme (sindiran halus)?</div>
  <div class="qna-a">
    <b>Jawaban Pede di Kertas:</b><br/>
    Contoh kalimat: <i>"Keren banget kampus kita, ruangan serasa sauna bintang lima AC nya hangat alami."</i><br/>
    Model klasik (Naive Bayes atau kamus sentimen leksikon) akan tertipu mengira kalimat ini adalah pujian karena memuat kata <i>"Keren banget"</i> dan <i>"bintang lima"</i>. Namun <b>IndoBERT memiliki mekanisme Multi-Head Self-Attention dua arah</b>: model tidak membaca kata secara terpisah, melainkan menimbang bobot hubungan antar-kata secara simultan. Bobot atensi IndoBERT secara otomatis mengaitkan kata <i>"sauna"</i> dengan <i>"ruangan"</i> dan <i>"AC hangat"</i>. Karena representasi konteksnya memahami bahwa sauna di ruang kuliah adalah kondisi fisik yang tidak wajar, model langsung mengarahkannya dengan tepat ke <b>Biro Sarana dan Prasarana (BSP)</b>.
  </div>
</div>

<div class="qna-box">
  <div class="qna-q">❓ SOAL 3: Bagaimana pembagian dataset 44.550 keluhan kalian? Mengapa data uji (test set) harus dikunci?</div>
  <div class="qna-a">
    <b>Jawaban Pede di Kertas:</b><br/>
    Dataset dibagi menggunakan metode <b>Stratified Split seimbang pada 11 biro</b>: 70% Training (31.185 baris), 15% Validation (6.682 baris), dan 15% Test Terkunci (6.683 baris).<br/>
    <b>Alasan Data Uji Dikunci (Segel SHA-256):</b> Untuk mencegah kecurangan kebocoran data (<i>Data Leakage / Data Snooping</i>). Data latih digunakan untuk melatih bobot model, data validasi untuk evaluasi eksperimen, dan data uji sama sekali tidak boleh dilihat atau diotak-atik hingga pengujian final menjelang sidang tugas akhir. Ini membuktikan integritas riset kita jujur secara ilmiah.
  </div>
</div>

<div class="qna-box">
  <div class="qna-q">❓ SOAL 4: Apa yang kelompok kalian terapkan terkait privasi data mahasiswa sesuai UU PDP No. 27/2022?</div>
  <div class="qna-a">
    <b>Jawaban Pede di Kertas:</b><br/>
    1. <b>Zero Real PII (Data Minimization):</b> Semua Nama Mahasiswa, nomor NIM (7-14 digit), nomor WhatsApp, dan email secara otomatis disamarkan menggunakan modul Sanitization Gateway menjadi token anonim (<code>[NAMA]</code>, <code>[NIM]</code>, <code>[KONTAK]</code>) sebelum teks diolah oleh model AI atau disimpan ke log database.<br/>
    2. <b>Safe Harbor Kasus Sensitif PPKS:</b> Laporan yang terindikasi kekerasan seksual atau perundungan darurat <b>DILARANG KERAS dijawab otomatis oleh bot AI</b>. Sistem otomatis mengunci status tiket menjadi <code>needs_human_review = True</code> agar ditangani langsung oleh konselor manusia resmi kampus.
  </div>
</div>

<div class="qna-box">
  <div class="qna-q">❓ SOAL 5: Bagaimana cara kerja pipeline RAG (Retrieval-Augmented Generation) pada chatbot KARMA?</div>
  <div class="qna-a">
    <b>Jawaban Pede di Kertas:</b><br/>
    Ketika mahasiswa bertanya tentang prosedur kampus di chatbot: 1. <b>Retrieval (Pencarian):</b> Pertanyaan mahasiswa diubah menjadi representasi vektor numerik, lalu dicocokkan menggunakan <b>Cosine Similarity</b> (pembobotan 60% semantik + 40% kata kunci) ke 10 dokumen SOP resmi kampus UMB dalam waktu 1.3 ms. 2. <b>Augmentation (Pengayaan):</b> Potongan pasal SOP resmi (lokasi loket, lantai gedung, SLA hari kerja) disuntikkan ke dalam prompt konteks AI. 3. <b>Generation (Pembuatan Respons):</b> Generator AI merumuskan jawaban yang ramah, berempati, dan <b>100% anti-halusinasi</b> karena seluruh rujukan prosedural berakar langsung dari pasal SOP universitas.
  </div>
</div>

<!-- FOOTER -->
<div style="text-align: center; margin-top: 10px; border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.3pt; color: #64748b;">
  <b>Kitab Induk UTS NLP 2026 — Tim KARMA Universitas Mercu Buana</b> • Khusus Yoga, Haikal, & Lukman • Pahami Konsepnya, Tulis Pake Bahasa Sendiri, Raih Nilai A!
</div>

</body>
</html>
"""

HTML_FILE.write_text(html_content, encoding="utf-8")
print(f"HTML updated: {HTML_FILE}")

# Konversi via Chrome Headless
chrome_bin = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
cmd = [
    chrome_bin,
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--user-data-dir={CHROME_PROFILE.resolve()}",
    f"--print-to-pdf={PDF_FILE.resolve()}",
    str(HTML_FILE.resolve())
]

print("Menjalankan konversi Chrome Headless ke PDF...")
result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
print(f"Result code: {result.returncode}")
if PDF_FILE.exists():
    print(f"PDF berhasil diperbarui! Ukuran: {PDF_FILE.stat().st_size} bytes")
