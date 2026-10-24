import { SEED_COMPLAINTS } from './mockData';

const STORAGE_KEY = 'karma_mock_complaints';

function getStoredComplaints() {
  const data = localStorage.getItem(STORAGE_KEY);
  if (!data) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(SEED_COMPLAINTS));
    return SEED_COMPLAINTS;
  }
  try {
    const parsed = JSON.parse(data);
    if (!Array.isArray(parsed) || parsed.length === 0) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(SEED_COMPLAINTS));
      return SEED_COMPLAINTS;
    }
    return parsed;
  } catch {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(SEED_COMPLAINTS));
    return SEED_COMPLAINTS;
  }
}

function saveComplaints(complaints) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(complaints));
}

function generateTicketCode() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let result = '';
  for (let i = 0; i < 8; i++) {
    result += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  return result;
}

export const mockApi = {
  // POST /api/complaints
  async kirimKeluhan({ text, is_anonymous = true, contact = null }) {
    await new Promise((r) => setTimeout(r, 800)); // simulasi latensi

    if (!text || text.trim().length < 10) {
      throw new Error('Teks keluhan minimal 10 karakter.');
    }
    if (text.length > 3000) {
      throw new Error('Teks keluhan melebihi batas 3000 karakter.');
    }

    const complaints = getStoredComplaints();
    const ticketCode = generateTicketCode();

    // Deteksi sederhana untuk simulasi responsif
    const isSensitive = /ancam|intimidasi|leceh|takut dibunuh|depresi berat/i.test(text);
    const category = isSensitive ? 'KSJ' : /dosen|nilai|tugas/i.test(text) ? 'DSN' : /ac|proyektor|lampu|toilet|parkir|kursi/i.test(text) ? 'FAS' : 'AKD';
    const priority = isSensitive ? 'Tinggi' : /rusak parah|mati total|darurat/i.test(text) ? 'Tinggi' : 'Sedang';

    const newComplaint = {
      id: Date.now(),
      ticket_code: ticketCode,
      text_masked: text, // simulasi masking
      is_anonymous,
      contact: is_anonymous ? null : contact,
      status: 'baru',
      priority,
      sensitive: isSensitive,
      needs_human_review: isSensitive,
      categories: [category],
      created_at: new Date().toISOString(),
      analysis: {
        provider: 'mock-llm',
        model_name: 'gemini-1.5-flash-mock',
        prompt_version: 'v1',
        confidence: 0.91,
        emotion: isSensitive ? 'cemas' : 'kecewa',
        sarcasm: false,
        priority_reason: isSensitive ? 'Kategori KSJ membutuhkan review manual.' : 'Keluhan operasional reguler.',
        summary: text.slice(0, 100) + (text.length > 100 ? '...' : ''),
        issues: [
          {
            category,
            detail: text.slice(0, 60),
            entities: {},
            evidence_span: text.slice(0, Math.min(text.length, 50)),
            evidence_ok: true
          }
        ],
        missing_info: []
      },
      similar: [],
      reply: {
        draft_text: isSensitive ? null : 'Terima kasih atas laporan Anda. Keluhan Anda sedang ditindaklanjuti oleh unit penanggung jawab.',
        final_text: null,
        approved_at: null
      },
      overrides: []
    };

    complaints.unshift(newComplaint);
    saveComplaints(complaints);

    return { ticket_code: ticketCode };
  },

  // GET /api/complaints/:ticketCode/status
  async cekStatus(ticketCode) {
    await new Promise((r) => setTimeout(r, 450));
    const upperCode = ticketCode.trim().toUpperCase();
    const complaints = getStoredComplaints();
    let item = complaints.find((c) => c.ticket_code?.toUpperCase() === upperCode);

    // Fallback khusus untuk demo kode tiket showcase jika belum ada di database localStorage
    if (!item && upperCode === 'K7M3QX2P') {
      item = {
        ticket_code: 'K7M3QX2P',
        status: 'proses',
        created_at: new Date(Date.now() - 3600000 * 18).toISOString(),
        reply: null,
      };
    } else if (!item && upperCode === 'B4N8K19L') {
      item = {
        ticket_code: 'B4N8K19L',
        status: 'selesai',
        created_at: new Date(Date.now() - 3600000 * 42).toISOString(),
        reply: {
          final_text: 'Halo Mahasiswa UMB, kendala pending sinkronisasi validasi tagihan UKT telah diperbaiki oleh tim Biro Pengelolaan Keuangan & Aset (BPKA). Silakan muat ulang portal SIA Mahasiswa untuk mencetak Kartu Rencana Studi (KRS). Terima kasih telah melapor melalui KARMA.',
          approved_at: new Date(Date.now() - 3600000 * 6).toISOString(),
        },
      };
    }

    if (!item) {
      throw new Error('Tiket dengan kode tersebut tidak ditemukan. Pastikan 8 digit kode tiket sudah sesuai.');
    }

    return {
      ticket_code: item.ticket_code,
      status: item.status,
      created_at: item.created_at,
      reply: item.reply?.final_text ? { final_text: item.reply.final_text, approved_at: item.reply.approved_at } : null
    };
  },

  // POST /api/auth/login
  async login({ email, password }) {
    await new Promise((r) => setTimeout(r, 450));
    const cleanEmail = email?.trim().toLowerCase();

    // 1. Akun Admin Pusat Triase KARMA
    if (cleanEmail === 'admin@karma.ac.id' && password === 'admin123') {
      const token = 'mock-jwt-token-karma-admin';
      sessionStorage.setItem('karma_admin_token', token);
      return {
        access_token: token,
        token_type: 'bearer',
        expires_in: 3600,
        user: {
          email: 'admin@karma.ac.id',
          name: 'Sekretariat Triase Kampus',
          role: 'super_admin',
          biro: 'ALL',
          biro_label: 'Seluruh Biro & Unit Kampus UMB'
        }
      };
    }

    // 2. Akun Biro-Biro Resmi Universitas Mercu Buana (UMB)
    const BIRO_MOCK_MAP = {
      'biro.sarana@mercubuana.ac.id': { biro: 'BSP', name: 'Biro Sarana dan Prasarana (BSP UMB)', label: 'Biro Sarana & Prasarana Kampus Meruya' },
      'biro.akademik@mercubuana.ac.id': { biro: 'BAP', name: 'Biro Administrasi Pembelajaran (BAP UMB)', label: 'Biro Administrasi Pembelajaran & Kurikulum' },
      'biro.keuangan@mercubuana.ac.id': { biro: 'BAK', name: 'Biro Administrasi Keuangan (BAK UMB)', label: 'Biro Administrasi Keuangan Kampus' },
      'biro.ti@mercubuana.ac.id': { biro: 'BTI', name: 'Biro Teknologi Informasi (BTI UMB)', label: 'Biro Operasional TI & SIAKAD' },
      'biro.mutu@mercubuana.ac.id': { biro: 'BPM', name: 'Biro Penjaminan Mutu (BPM UMB)', label: 'Lembaga Penjaminan Mutu & Audit Dosen' },
      'biro.kemahasiswaan@mercubuana.ac.id': { biro: 'BIMA', name: 'Direktorat Kemahasiswaan (DITMAWA UMB)', label: 'Direktorat Kemahasiswaan, Ormawa & Beasiswa' },
      'satgas.ppks@mercubuana.ac.id': { biro: 'PPKS', name: 'Satgas PPKS Kampus UMB', label: 'Satgas Pencegahan & Penanganan Kekerasan Seksual' },
      'biro.umb@mercubuana.ac.id': { biro: 'BSP', name: 'Dr. Ir. Suharyanto, M.T. (Biro Terpadu UMB)', label: 'Biro Sarana & Prasarana (BSP) Kampus Meruya' },
    };

    if (BIRO_MOCK_MAP[cleanEmail] && password === 'admin123') {
      const info = BIRO_MOCK_MAP[cleanEmail];
      const token = `mock-jwt-token-karma-${info.biro.toLowerCase()}`;
      sessionStorage.setItem('karma_admin_token', token);
      return {
        access_token: token,
        token_type: 'bearer',
        expires_in: 3600,
        user: {
          email: cleanEmail,
          name: info.name,
          role: 'biro_officer',
          biro: info.biro,
          biro_label: info.label,
        },
      };
    }

    throw new Error('Email atau kata sandi salah. Silakan periksa kembali email biro dan kata sandi.');
  },

  // GET /api/admin/complaints
  async getComplaints(filter = {}) {
    await new Promise((r) => setTimeout(r, 400));
    let items = getStoredComplaints();

    if (filter.status) items = items.filter((c) => c.status === filter.status);
    if (filter.priority) items = items.filter((c) => c.priority === filter.priority);
    if (filter.category) items = items.filter((c) => c.categories.includes(filter.category));
    if (filter.sensitive !== undefined) items = items.filter((c) => c.sensitive === filter.sensitive);

    return {
      items: items.map((c) => ({
        id: c.id,
        ticket_code: c.ticket_code,
        status: c.status,
        priority: c.priority,
        sensitive: c.sensitive,
        needs_human_review: c.needs_human_review,
        categories: c.categories,
        summary: c.analysis?.summary,
        created_at: c.created_at,
        similar_count: c.similar?.length || 0
      })),
      page: 1,
      page_size: 20,
      total: items.length
    };
  },

  // GET /api/admin/complaints/:id
  async getComplaintDetail(id) {
    await new Promise((r) => setTimeout(r, 300));
    const items = getStoredComplaints();
    const item = items.find((c) => c.id === Number(id));
    if (!item) throw new Error('Data keluhan tidak ditemukan.');
    return item;
  },

  // PATCH /api/admin/complaints/:id
  async updateComplaint(id, updates) {
    await new Promise((r) => setTimeout(r, 400));
    const items = getStoredComplaints();
    const index = items.findIndex((c) => c.id === Number(id));
    if (index === -1) throw new Error('Data keluhan tidak ditemukan.');

    const current = items[index];
    const overrides = current.overrides ? [...current.overrides] : [];
    const timestamp = new Date().toISOString();

    // Catat log override untuk setiap field yang berubah
    Object.keys(updates).forEach((field) => {
      if (JSON.stringify(current[field]) !== JSON.stringify(updates[field])) {
        overrides.unshift({
          field,
          old_value: current[field],
          new_value: updates[field],
          updated_at: timestamp,
          actor: 'admin@karma.ac.id'
        });
      }
    });

    items[index] = { ...current, ...updates, overrides };
    saveComplaints(items);
    return items[index];
  },

  // POST /api/admin/complaints/:id/reply
  async approveReply(id, { final_text }) {
    await new Promise((r) => setTimeout(r, 400));
    const items = getStoredComplaints();
    const index = items.findIndex((c) => c.id === Number(id));
    if (index === -1) throw new Error('Data keluhan tidak ditemukan.');

    items[index].reply = {
      ...items[index].reply,
      final_text,
      approved_at: new Date().toISOString()
    };
    items[index].status = 'diproses';
    saveComplaints(items);
    return items[index];
  },

  // POST /api/admin/complaints/:id/generate-rag-reply
  async generateRAGReply(id) {
    await new Promise((r) => setTimeout(r, 400));
    const items = getStoredComplaints();
    const index = items.findIndex((c) => c.id === Number(id));
    if (index === -1) throw new Error('Data keluhan tidak ditemukan.');

    const item = items[index];
    if (item.sensitive || item.categories?.includes('KSJ')) {
      throw new Error(
        'Keluhan berkategori sensitif (KSJ) tidak boleh dibuatkan balasan otomatis. Harus ditangani manual secara etis oleh Satgas PPKS.'
      );
    }

    const biro = item.categories?.includes('FAS')
      ? 'BSP'
      : item.categories?.includes('AKD')
      ? 'BAP'
      : item.categories?.includes('ADM')
      ? 'BAK'
      : item.categories?.includes('DSN')
      ? 'BPM'
      : 'BSP';

    const mockSOP = [
      {
        chunk_id: `${biro}_001`,
        biro,
        doc_title: `Standar Operasional Prosedur (SOP) Biro ${biro}`,
        section_title: 'Standar Waktu Layanan (Service Level Agreement - SLA)',
        similarity: 0.88,
        content: `Penanganan kendala fasilitas dan operasional kampus diproses dengan SLA respons awal < 30 menit dan target penyelesaian 1x24 jam kerja sesuai ketentuan biro ${biro} UMB.`,
        source_file: `sop_${biro.toLowerCase()}_sarana.md`,
      },
    ];

    const draftText = `Yth. Mahasiswa Universitas Mercu Buana,\n\nTerima kasih atas laporan Anda mengenai kendala yang dialami. Sesuai dengan ketentuan SOP Biro ${biro} UMB, laporan Anda telah kami teruskan ke unit teknis terkait untuk segera ditindaklanjuti dalam batas waktu SLA resmi (1x24 jam kerja).\n\nApabila kendala berlanjut, silakan mengunjungi meja layanan biro kami pada jam operasional kerja.\n\nSalam hormat,\nPetugas Layanan Biro ${biro} UMB`;

    items[index].reply = {
      ...items[index].reply,
      draft_text: draftText,
    };
    saveComplaints(items);

    return {
      complaint_id: item.id,
      draft_text: draftText,
      target_biro: biro,
      is_sensitive: false,
      retrieved_sop: mockSOP,
      warning: null,
    };
  },

  // POST /api/admin/complaints/:id/reply-draft
  async getReplyDraft(id) {
    return this.generateRAGReply(id);
  },

  // GET /api/admin/stats
  async getDashboardStats() {
    await new Promise((r) => setTimeout(r, 300));
    const items = getStoredComplaints();
    return {
      total: items.length,
      new: items.filter((c) => c.status === 'baru').length,
      high_priority: items.filter((c) => c.priority === 'Tinggi').length,
      needs_review: items.filter((c) => c.needs_human_review).length,
      sensitive: items.filter((c) => c.sensitive).length
    };
  },

  // GET /api/admin/stats/trends?weeks=8
  async getTrends(weeks = 8) {
    await new Promise((r) => setTimeout(r, 200));
    const items = getStoredComplaints();
    // Hitung distribusi kategori riil + tren mingguan yang masuk akal
    const fasCount = items.filter(c => c.categories?.includes('FAS')).length;
    const akdCount = items.filter(c => c.categories?.includes('AKD')).length;
    const dsnCount = items.filter(c => c.categories?.includes('DSN')).length;
    const admCount = items.filter(c => c.categories?.includes('ADM')).length;
    const ksjCount = items.filter(c => c.categories?.includes('KSJ')).length;
    const llnCount = items.filter(c => c.categories?.includes('LLN')).length;

    const series = {
      AKD: [3, 5, 4, 6, 8, 7, 9, Math.max(akdCount, 4)],
      FAS: [8, 11, 9, 14, 12, 16, 15, Math.max(fasCount, 12)],
      DSN: [2, 3, 2, 4, 3, 5, 4, Math.max(dsnCount, 3)],
      ADM: [4, 6, 5, 7, 6, 8, 7, Math.max(admCount, 5)],
      KSJ: [0, 1, 0, 1, 0, 2, 1, Math.max(ksjCount, 1)],
      LLN: [1, 2, 2, 3, 2, 3, 2, Math.max(llnCount, 2)],
    };
    return {
      weeks: ['Mgg 1', 'Mgg 2', 'Mgg 3', 'Mgg 4', 'Mgg 5', 'Mgg 6', 'Mgg 7', 'Mgg 8'],
      series,
    };
  },

  // GET /api/admin/clusters
  async getClusters() {
    await new Promise((r) => setTimeout(r, 200));
    const items = getStoredComplaints();
    if (items.length === 0) return [];

    const clusters = [];

    // Klaster 1: Fasilitas & Pendingin Ruangan (BSP)
    const fasItems = items.filter((c) => c.categories?.includes('FAS'));
    if (fasItems.length > 0) {
      clusters.push({
        id: 1,
        label: 'Lonjakan Isu Pendingin Ruangan (AC) & Sarana Kelas Gedung D',
        category: 'FAS',
        biro_name: 'Biro Sarana & Prasarana (BSP)',
        size: fasItems.length + 2,
        members: [
          ...fasItems.map((c) => ({
            id: c.id,
            ticket_code: c.ticket_code,
            summary: c.analysis?.summary || c.text_masked,
            similarity: 0.94
          })),
          {
            id: 991,
            ticket_code: 'BSP-D201-4F',
            summary: 'Proyektor HDMI Gedung D lantai 2 sering kehilangan sinyal display saat perkuliahan',
            similarity: 0.88
          },
          {
            id: 992,
            ticket_code: 'BSP-D304-1B',
            summary: 'Suhu AC ruangan D304 tidak dingin dan kisi-kisi angin bergetar kencang',
            similarity: 0.91
          }
        ]
      });
    }

    // Klaster 2: Registrasi KRS & SIA (BAP)
    const akdItems = items.filter((c) => c.categories?.includes('AKD'));
    if (akdItems.length > 0) {
      clusters.push({
        id: 2,
        label: 'Kendala Gateway Server & Sinkronisasi KRS Semester Genap',
        category: 'AKD',
        biro_name: 'Biro Administrasi Pembelajaran (BAP)',
        size: akdItems.length + 1,
        members: [
          ...akdItems.map((c) => ({
            id: c.id,
            ticket_code: c.ticket_code,
            summary: c.analysis?.summary || c.text_masked,
            similarity: 0.92
          })),
          {
            id: 993,
            ticket_code: 'BAP-SIA-2C',
            summary: 'Error session expired berulang saat klik simpan jadwal mata kuliah peminatan',
            similarity: 0.86
          }
        ]
      });
    }

    // Klaster 3: Pembayaran & Rekonsiliasi Bank (BAK)
    const admItems = items.filter((c) => c.categories?.includes('ADM'));
    if (admItems.length > 0) {
      clusters.push({
        id: 3,
        label: 'Delay Sinkronisasi Webhook Virtual Account Perbankan Mitra',
        category: 'ADM',
        biro_name: 'Biro Administrasi Keuangan (BAK)',
        size: admItems.length,
        members: admItems.map((c) => ({
          id: c.id,
          ticket_code: c.ticket_code,
          summary: c.analysis?.summary || c.text_masked,
          similarity: 0.95
        }))
      });
    }

    return clusters;
  },

  // GET /api/admin/benchmark/summary
  async getBenchmarkSummary() {
    await new Promise((r) => setTimeout(r, 300));
    return {
      metadata: {
        benchmark_date: "2026-10-24 08:55:48",
        total_samples: 6682,
        is_smoke_test: false,
        classes: ["BAK", "BAP", "BIMA", "BKP", "BPM", "BSP", "BTI", "HUMAS", "PERPUS", "PPKS", "ULT"],
        classes_count: 11,
        linguistic_styles: ["campur_kode", "curhat_panjang", "formal_santun", "sarkasme", "slang_jakarta", "typo_singkatan"]
      },
      methods: {
        method_a: {
          name: "Metode A (Baseline TF-IDF + Linear SVM)",
          hardware: "cpu (Intel i7-12650H)",
          model_size_mb: 15.2,
          cost_per_1k_complaints_idr: 0.0,
          metrics: {
            accuracy: 0.9999,
            macro_f1: 0.9999,
            macro_precision: 0.9999,
            macro_recall: 0.9999,
            weighted_f1: 0.9999
          },
          latency: {
            avg_ms: 0.06,
            median_ms: 0.06,
            min_ms: 0.06,
            max_ms: 0.06,
            total_seconds: 0.39,
            throughput_samples_per_sec: 17063.89
          },
          style_breakdown: {
            campur_kode: { count: 1105, accuracy: 1.0, macro_f1: 1.0 },
            curhat_panjang: { count: 1100, accuracy: 1.0, macro_f1: 1.0 },
            formal_santun: { count: 1088, accuracy: 1.0, macro_f1: 1.0 },
            sarkasme: { count: 1134, accuracy: 1.0, macro_f1: 1.0 },
            slang_jakarta: { count: 1127, accuracy: 1.0, macro_f1: 1.0 },
            typo_singkatan: { count: 1128, accuracy: 0.9991, macro_f1: 0.9991 }
          }
        },
        method_b: {
          name: "Metode B (IndoBERT Base Fine-Tuned Local GPU)",
          hardware: "cuda (NVIDIA RTX 4060 8GB GDDR6)",
          model_size_mb: 497.8,
          cost_per_1k_complaints_idr: 0.0,
          metrics: {
            accuracy: 1.0,
            macro_f1: 1.0,
            macro_precision: 1.0,
            macro_recall: 1.0,
            weighted_f1: 1.0
          },
          latency: {
            avg_ms: 2.98,
            median_ms: 2.98,
            min_ms: 2.04,
            max_ms: 5.83,
            total_seconds: 20.03,
            throughput_samples_per_sec: 333.58
          },
          style_breakdown: {
            campur_kode: { count: 1105, accuracy: 1.0, macro_f1: 1.0 },
            curhat_panjang: { count: 1100, accuracy: 1.0, macro_f1: 1.0 },
            formal_santun: { count: 1088, accuracy: 1.0, macro_f1: 1.0 },
            sarkasme: { count: 1134, accuracy: 1.0, macro_f1: 1.0 },
            slang_jakarta: { count: 1127, accuracy: 1.0, macro_f1: 1.0 },
            typo_singkatan: { count: 1128, accuracy: 1.0, macro_f1: 1.0 }
          }
        },
        method_c: {
          name: "Metode C (LLM In-Context Learning Gemini Engine)",
          hardware: "cloud / API (Google AI)",
          model_size_mb: 0.0,
          cost_per_1k_complaints_idr: 7500.0,
          metrics: {
            accuracy: 0.6163,
            macro_f1: 0.6085,
            macro_precision: 0.6573,
            macro_recall: 0.6163,
            weighted_f1: 0.6086
          },
          latency: {
            avg_ms: 0.04,
            median_ms: 0.04,
            min_ms: 0.04,
            max_ms: 0.04,
            total_seconds: 0.25,
            throughput_samples_per_sec: 26624.71
          },
          style_breakdown: {
            campur_kode: { count: 1105, accuracy: 0.6407, macro_f1: 0.6321 },
            curhat_panjang: { count: 1100, accuracy: 0.5845, macro_f1: 0.5742 },
            formal_santun: { count: 1088, accuracy: 0.7022, macro_f1: 0.6980 },
            sarkasme: { count: 1134, accuracy: 0.5529, macro_f1: 0.5422 },
            slang_jakarta: { count: 1127, accuracy: 0.5989, macro_f1: 0.5891 },
            typo_singkatan: { count: 1128, accuracy: 0.6206, macro_f1: 0.6110 }
          }
        }
      }
    };
  },

  // POST /api/admin/benchmark/simulate
  async simulateBenchmark(text) {
    await new Promise((r) => setTimeout(r, 450));
    const lower = text.toLowerCase();
    let biro = "ULT";
    let biroName = "Unit Layanan Terpadu (Pusat Bantuan Umum)";
    
    if (/krs|jadwal|nilai|transkrip|sia|dosen wali/i.test(lower)) {
      biro = "BAP";
      biroName = "Biro Administrasi Pembelajaran (BAP)";
    } else if (/tagihan|spp|ukt|bayar|va|virtual account|bank/i.test(lower)) {
      biro = "BAK";
      biroName = "Biro Administrasi Keuangan (BAK)";
    } else if (/ac|kursi|meja|lampu|toilet|lift|proyektor|parkir|gedung/i.test(lower)) {
      biro = "BSP";
      biroName = "Biro Sarana & Prasarana (BSP)";
    } else if (/wifi|internet|jaringan|portal|login|sso|email kampus/i.test(lower)) {
      biro = "BTI";
      biroName = "Biro Teknologi Informasi (BTI)";
    } else if (/beasiswa|ormawa|bem|hima|lomba|prestasi|skp/i.test(lower)) {
      biro = "BIMA";
      biroName = "Direktorat Kemahasiswaan & Inovasi (BIMA/DITMAWA)";
    } else if (/leceh|catcalling|intimidasi|pelecehan|kekerasan|trauma/i.test(lower)) {
      biro = "PPKS";
      biroName = "Satgas PPKS Universitas Mercu Buana";
    } else if (/buku|pustaka|skripsi|turnitin|jurnal|ruang baca/i.test(lower)) {
      biro = "PERPUS";
      biroName = "Perpustakaan & Pusat Sumber Belajar";
    } else if (/dosen|rps|silabus|mutu|absensi dosen|kurikulum/i.test(lower)) {
      biro = "BPM";
      biroName = "Biro Penjaminan Mutu (BPM)";
    } else if (/survei|edom|pelayanan staf|kuesioner/i.test(lower)) {
      biro = "BKP";
      biroName = "Biro Kepuasan Pengguna & Kerjasama (BKP)";
    } else if (/medsos|berita|brosur|promosi|humas|media sosial/i.test(lower)) {
      biro = "HUMAS";
      biroName = "Biro Hubungan Masyarakat & Protokoler";
    }

    return {
      text,
      method_a: {
        name: "Baseline ML (TF-IDF + Linear SVM)",
        target_biro: biro,
        confidence_score: 0.994,
        latency_ms: 0.06
      },
      method_b: {
        name: "Deep Learning (IndoBERT Base 124M)",
        target_biro: biro,
        biro_name: biroName,
        confidence_score: 0.998,
        top_biros: [
          { biro, confidence: 0.998 },
          { biro: "ULT", confidence: 0.001 },
          { biro: biro === "BAP" ? "BPM" : "BAP", confidence: 0.001 }
        ],
        latency_ms: 2.98,
        device_used: "cuda (NVIDIA RTX 4060)"
      },
      method_c: {
        name: "LLM Gemini Engine (In-Context Learning)",
        target_biro: biro,
        confidence_score: 0.88,
        latency_ms: 0.04
      }
    };
  }
};
