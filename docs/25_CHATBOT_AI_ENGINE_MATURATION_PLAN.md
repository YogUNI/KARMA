# 25_CHATBOT_AI_ENGINE_MATURATION_PLAN.md — Rencana Pematangan Engine Chatbot AI KARMA ("Sobat Kampus UMB")

> **Status:** Aktif / Dalam Pengembangan  
> **Target Kualitas:** State-of-the-Art Conversational AI (Setara ChatGPT / Claude)  
> **Arsitektur Inti:** Dense Vector Embeddings (128-Dim) + Hybrid RAG Retrieval (11 SOP Biro UMB) + Dynamic In-Context Learning + Semantic Fallback

---

## 1. Latar Belakang & Urgensi

Asisten virtual pada landing page KARMA ("Sobat Kampus UMB") adalah pintu gerbang interaksi pertama bagi seluruh civitas akademika Universitas Mercu Buana. Sebelumnya, chatbot masih memiliki keterbatasan:
1. **Pengetahuan Terbatas pada 7 Biro**: Belum mengenal wewenang 4 unit biro baru (ULT Gedung D, Perpustakaan Menara Tower, Humas Rektorat, dan BKP/Pusat Karir & Konseling Psikologi).
2. **Belum Terhubung ke Vektor Semantik RAG**: Chatbot belum memanfaatkan bank pengetahuan 11 dokumen SOP resmi di `backend/app/knowledge_base/` melalui pencarian vektor angka embedding.
3. **Fallback Masih Bersifat If-Else Kaku**: Saat terjadi kegagalan JSON parsing atau kendala API, respon lokal masih menggunakan percabangan kata kunci manual yang terasa robotik.

---

## 2. Roadmap Sub-Step Pematangan Engine Chatbot (C-1 s.d. C-5)

Untuk menjamin eksekusi yang mendalam, teruji, dan tidak ada langkah yang terlewat, pengembangan dibagi menjadi **5 Sub-Step Terfokus**:

| Kode Sub-Step | Nama Tugas | Ruang Lingkup & Deliverable | Status |
|---|---|---|---|
| **C-1** | **Jupyter Notebook Eksplorasi AI & Matriks Vektor** | Membuat `notebooks/chatbot_engine_exploration.ipynb` untuk eksplorasi pra-pemrosesan slang, visualisasi vektor embedding 128 dimensi, heatmap kemiripan semantik, dan pengujian RAG interaktif. | Siap Eksekusi |
| **C-2** | **Upgrade Pengetahuan & Persona Prompt v2** | Menyusun `prompts/chatbot_v2.txt` (menguasai 11 Biro UMB, panduan bahasa humanis mengalir) dan `prompts/chatbot_fewshot_v2.json` (12 contoh multi-turn realistis). | Siap Eksekusi |
| **C-3** | **Integrasi Dynamic RAG Vector Grounding** | Menghubungkan `backend/app/services/chat_service.py` ke engine RAG (`retrieve_relevant_sop`) agar LLM otomatis disuntik fakta resmi SOP (lokasi gedung, jam layanan, syarat dokumen). | Siap Eksekusi |
| **C-4** | **Maturasi Semantic Fallback Engine (Anti-Kaku)** | Mengganti if-else hardcoded pada `_smart_knowledge_grounding()` dengan pencarian vektor semantik lokal berbasis matriks Cosine Similarity untuk 11 biro. | Siap Eksekusi |
| **C-5** | **Test Suite Komprehensif & Verifikasi End-to-End** | Mengembangkan `backend/tests/test_chatbot_v2.py` untuk menguji ketahanan bahasa slang, curhat, typo, akurasi disposisi 11 biro, dan kelancaran widget di frontend. | Siap Eksekusi |

---

## 3. Detail Teknis Tiap Sub-Step

### Sub-Step C-1: Jupyter Notebook Eksplorasi (`notebooks/chatbot_engine_exploration.ipynb`)
- **Tujuan**: Menyediakan media eksplorasi visual akademis untuk memahami representasi angka/matriks di balik pemrosesan bahasa alami (NLP) chatbot.
- **Isi Notebook**:
  1. *Text Pipeline*: Normalisasi slang mahasiswa, pembersihan karakter kontrol, dan PII masking.
  2. *Vector Embeddings*: Mengubah teks keluhan menjadi vektor angka numerik 128 dimensi.
  3. *Cosine Similarity Matrix*: Menghitung sudut kemiripan antara pertanyaan mahasiswa dan 11 dokumen SOP biro.
  4. *Visual Heatmap*: Plot visualisasi matriks kemiripan menggunakan `matplotlib`/`seaborn`.
  5. *Live RAG Simulator*: Menguji berbagai variasi input mahasiswa (slang, typo, formal, sarkas) dan mengamati akurasi retrieval dokumen SOP.

### Sub-Step C-2: Persona & In-Context Learning (`chatbot_v2.txt` & `fewshot_v2.json`)
- **Katalog 11 Biro Resmi UMB**:
  - `BAP`: KRS, kuota kelas, nilai KHS, transkrip, wisuda (Gedung B Lt. 2)
  - `ULT`: Surat aktif kuliah cap basah, legalisir ijazah fisik, peminjaman ruang (Gedung D Lt. Dasar)
  - `BPM`: EDOM dosen, transparansi nilai, kepuasan mutu perkuliahan (Gedung Rektorat Lt. 3)
  - `BSP`: AC kelas, lift Menara Tower, meja kursi, toilet, parkir, satpam (Gedung C Lt. 1, Ext 2301)
  - `BTI`: Server SIA, portal SSO, WiFi @UMB-Hotspot, reset password (Gedung Rektorat Lt. 2)
  - `BAK`: Pembayaran SPP/UKT, Virtual Account Bank, dispensasi cicilan (Gedung Rektorat Lt. 2)
  - `DITMAWA`: Ormawa/BEM/UKM, dana kegiatan, dispensasi lomba, SKP (Gedung D Lt. 1)
  - `PPKS`: Pencegahan & penanganan kekerasan seksual, catcalling, intimidasi (Ruang Aman UMB, Hotline 24 Jam)
  - `HUMAS`: Informasi resmi kampus, jadwal wisuda, customer care (Gedung Rektorat Lt. 2, Ruang R 213)
  - `PERPUS`: Uji Turnitin resmi (20-25%), Surat Bebas Pustaka SKBP, e-journal (Menara Tower Lt. 5-6)
  - `BKP`: Bimbingan karir, magang MSIB, konseling stres/burnout (Gedung Doktoral Lt. 1)

### Sub-Step C-3: Dynamic RAG Vector Grounding
- Menghubungkan `ChatService.process_chat()` dengan fungsi `retrieve_relevant_sop()`.
- Menghitung embedding query mahasiswa dalam waktu < 20ms.
- Mengambil 2 potongan regulasi paling relevan dan menyuntikkannya sebagai konteks fakta.

### Sub-Step C-4: Semantic Fallback Engine
- Menyingkirkan kode if-else string manual.
- Menggunakan pencarian vektor semantik berbasis Cosine Similarity untuk mencocokkan intensi mahasiswa dengan 11 biro UMB.
- Merangkai jawaban secara dinamis dengan menyebutkan nama gedung, lantai, dan jam operasional nyata.

### Sub-Step C-5: Test Suite & Validasi
- Pengujian unit otomatis dengan pytest.
- Target: 100% test lulus, latensi stabil, zero hallucination.
