/**
 * Data awal (Seed) untuk simulasi mock API frontend
 * Diambil dari pola keluhan sintetis resmi (data/synthetic)
 */

export const SEED_COMPLAINTS = [
  {
    id: 1,
    ticket_code: "K7M3QX2P",
    text_masked: "Proyektor di [RUANG_402] rusak sehingga perkuliahan [MATKUL_ALGO] terganggu, dosen harus menjelaskan tanpa slide. Mohon segera diperbaiki teknisi.",
    is_anonymous: true,
    contact: null,
    status: "baru",
    priority: "Sedang",
    sensitive: false,
    needs_human_review: false,
    categories: ["FAS"],
    created_at: new Date(Date.now() - 3600000 * 4).toISOString(),
    analysis: {
      provider: "mock-llm",
      model_name: "gemini-1.5-flash-mock",
      prompt_version: "v1",
      confidence: 0.94,
      emotion: "kecewa",
      sarcasm: false,
      priority_reason: "Mengganggu jalannya perkuliahan tatap muka secara langsung.",
      summary: "Proyektor di ruang 402 rusak saat kuliah Algoritma dan membutuhkan perbaikan teknisi.",
      issues: [
        {
          category: "FAS",
          detail: "Proyektor di [RUANG_402] rusak",
          entities: { ruang: "RUANG_402", matkul: "MATKUL_ALGO" },
          evidence_span: "Proyektor di [RUANG_402] rusak sehingga perkuliahan [MATKUL_ALGO] terganggu",
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [
      { id: 2, ticket_code: "B4N8K19L", score: 0.88, label: "mirip" }
    ],
    reply: {
      draft_text: "Halo, terima kasih atas laporannya. Laporan mengenai proyektor ruang 402 telah kami teruskan ke unit Sarana & Prasarana untuk dilakukan pengecekan teknisi hari ini.",
      final_text: null,
      approved_at: null
    },
    overrides: []
  },
  {
    id: 2,
    ticket_code: "B4N8K19L",
    text_masked: "Lampu tangga di [GEDUNG_BARU] mati total dan sangat gelap saat malam, berbahaya karena mudah terpeleset sudah 1 minggu tidak diganti.",
    is_anonymous: false,
    contact: "mhs@kampus.ac.id",
    status: "diproses",
    priority: "Tinggi",
    sensitive: false,
    needs_human_review: false,
    categories: ["FAS"],
    created_at: new Date(Date.now() - 86400000 * 2).toISOString(),
    analysis: {
      provider: "mock-llm",
      model_name: "gemini-1.5-flash-mock",
      prompt_version: "v1",
      confidence: 0.96,
      emotion: "cemas",
      sarcasm: false,
      priority_reason: "Berpotensi menimbulkan bahaya fisik atau kecelakaan bagi mahasiswa.",
      summary: "Lampu penerangan tangga gedung baru mati total selama 1 minggu dan membahayakan keselamatan.",
      issues: [
        {
          category: "FAS",
          detail: "lampu tangga mati total membahayakan keselamatan",
          entities: { gedung: "GEDUNG_BARU", waktu: "1 minggu" },
          evidence_span: "Lampu tangga di [GEDUNG_BARU] mati total dan sangat gelap saat malam, berbahaya karena mudah terpeleset",
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: "Terima kasih atas laporannya. Tim pemeliharaan gedung telah dijadwalkan mengganti instalasi lampu tangga pada sore ini.",
      final_text: "Terima kasih atas laporannya. Tim pemeliharaan gedung telah dijadwalkan mengganti instalasi lampu tangga pada sore ini.",
      approved_at: new Date(Date.now() - 86400000).toISOString()
    },
    overrides: []
  },
  {
    id: 3,
    ticket_code: "S9Z2KJ1A",
    text_masked: "Saya merasa diintimidasi dan diancam tidak diluluskan oleh oknum di kampus jika tidak mengikuti kemauannya di luar jam akademik.",
    is_anonymous: true,
    contact: null,
    status: "baru",
    priority: "Tinggi",
    sensitive: true,
    needs_human_review: true,
    categories: ["KSJ"],
    created_at: new Date(Date.now() - 3600000 * 1).toISOString(),
    analysis: {
      provider: "mock-llm",
      model_name: "gemini-1.5-flash-mock",
      prompt_version: "v1",
      confidence: 0.98,
      emotion: "cemas",
      sarcasm: false,
      priority_reason: "Terindikasi kasus perundungan/ancaman integritas akademik (KSJ). Wajib penanganan khusus.",
      summary: "Mahasiswa melaporkan dugaan intimidasi dan ancaman kelulusan oleh oknum kampus.",
      issues: [
        {
          category: "KSJ",
          detail: "Dugaan intimidasi dan ancaman tidak diluluskan",
          entities: {},
          evidence_span: "Saya merasa diintimidasi dan diancam tidak diluluskan",
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: null, // SENSITIF: tidak ada draf otomatis
      final_text: null,
      approved_at: null
    },
    overrides: []
  }
];
