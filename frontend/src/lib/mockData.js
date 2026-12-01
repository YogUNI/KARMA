/**
 * Data awal realistis untuk mock API frontend KARMA
 * Mengangkat kasus nyata lingkungan Universitas Mercu Buana (Kampus Meruya & Kampus Menteng)
 * Sesuai taksonomi 6 biro resmi:
 * - BSP (Biro Sarana & Prasarana)
 * - BAP (Biro Administrasi Pembelajaran)
 * - BOP (Biro Operasional Perkuliahan)
 * - BAK (Biro Administrasi Keuangan)
 * - BIRMAWA (Biro Kemahasiswaan)
 * - PPKS (Satgas PPKS UMB)
 */

export const SEED_COMPLAINTS = [
  {
    id: 101,
    ticket_code: 'BSP-D202-9A',
    text_masked: 'AC di Gedung D lantai 2 ruang [KAMPUS_LOC] sudah 3 hari mati total dan bau gosong. Pas kuliah statistik kemarin ruangan panas banget kayak oven, proyektor HDMI juga kedip-kedip terus. Tolong segera diganti teknisi sarpras.',
    is_anonymous: false,
    contact: '[STUDENT_EMAIL]',
    status: 'baru',
    priority: 'Tinggi',
    sensitive: false,
    needs_human_review: false,
    categories: ['FAS'],
    created_at: new Date(Date.now() - 1000 * 60 * 35).toISOString(), // 35 menit lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.96,
      emotion: 'kecewa',
      sarcasm: false,
      priority_reason: 'AC mati total di ruang kuliah utama berpotensi membatalkan perkuliahan tatap muka.',
      summary: 'AC mati total dan proyektor berkedip di ruang kuliah Gedung D lantai 2',
      issues: [
        {
          category: 'FAS',
          detail: 'Pendingin ruangan (AC) mati total dan bau terbakar di Gedung D202.',
          entities: { lokasi: 'Gedung D Lt 2', perangkat: 'AC & Proyektor HDMI' },
          evidence_span: 'AC di Gedung D lantai 2 ruang D202 sudah 3 hari mati total',
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [
      {
        id: 99,
        ticket_code: 'BSP-D201-4F',
        similarity: 0.89,
        summary: 'Proyektor HDMI Gedung D lantai 2 sering kehilangan sinyal display'
      }
    ],
    reply: {
      draft_text: 'Terima kasih atas laporan Anda. Tim teknisi Biro Sarana & Prasarana (BSP) Kampus Meruya telah menjadwalkan pemeriksaan kompresor AC dan perbaikan proyektor di Gedung D lantai 2 hari ini pukul 14.00 WIB.',
      final_text: null,
      approved_at: null
    },
    overrides: []
  },
  {
    id: 102,
    ticket_code: 'BAP-SIA-7X',
    text_masked: 'Portal SIA UMB error 504 saat pengisian KRS semester genap. Jadwal mata kuliah Sistem Terdistribusi bentrok dengan Metodologi Penelitian di sistem tapi di silabus tidak bentrok. Batas bayar dan input tinggal 2 hari lagi tolong admin BAP bantu adjudikasi.',
    is_anonymous: true,
    contact: null,
    status: 'sedang_diproses',
    priority: 'Tinggi',
    sensitive: false,
    needs_human_review: false,
    categories: ['AKD'],
    created_at: new Date(Date.now() - 1000 * 60 * 180).toISOString(), // 3 jam lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.94,
      emotion: 'cemas',
      sarcasm: false,
      priority_reason: 'Batas akhir pengisian KRS tersisa 48 jam; kendala gateway server berdampak massal ke mahasiswa.',
      summary: 'Gateway timeout error 504 pada portal SIA saat input KRS dan bentrok jadwal sistemik',
      issues: [
        {
          category: 'AKD',
          detail: 'Jadwal mata kuliah bentrok di server SIA dan gateway timeout saat jam padat.',
          entities: { sistem: 'Portal SIA Mercu Buana', matkul: 'Sistem Terdistribusi' },
          evidence_span: 'Portal SIA UMB error 504 saat pengisian KRS semester genap',
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: 'Halo Mahasiswa UMB, Biro Administrasi Pembelajaran (BAP) telah berkoordinasi dengan Puskom UMB untuk mengalokasikan server load balancer dan membuka kuota paralel mata kuliah yang bersangkutan.',
      final_text: 'Halo Mahasiswa UMB, BAP telah melakukan sinkronisasi database KRS. Silakan coba login ulang via sia.mercubuana.ac.id.',
      approved_at: new Date(Date.now() - 1000 * 60 * 60).toISOString()
    },
    overrides: []
  },
  {
    id: 103,
    ticket_code: 'BAK-UKT-3M',
    text_masked: 'Pembayaran UKT via Virtual Account Bank [BANK_NAME] sudah berhasil dan saldo terpotong Rp 5.800.000, tapi status tagihan di akun saya masih tertulis belum lunas. Bukti transfer dan mutasi rekening sudah saya simpan.',
    is_anonymous: false,
    contact: '[STUDENT_EMAIL]',
    status: 'baru',
    priority: 'Sedang',
    sensitive: false,
    needs_human_review: true,
    categories: ['ADM'],
    created_at: new Date(Date.now() - 1000 * 60 * 360).toISOString(), // 6 jam lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.88,
      emotion: 'cemas',
      sarcasm: false,
      priority_reason: 'Perlu rekonsiliasi manual dengan mutasi rekening koran bank mitra.',
      review_reasons: ['evidence_tidak_terverifikasi'],
      summary: 'Virtual Account terdebit namun status tagihan UKT di portal belum terverifikasi',
      issues: [
        {
          category: 'ADM',
          detail: 'Delay webhooks integrasi perbankan dengan sistem keuangan BAK UMB.',
          entities: { nominal: 'Rp 5.800.000', metode: 'Virtual Account' },
          evidence_span: 'Pembayaran UKT via Virtual Account Bank sudah berhasil tapi status belum lunas',
          evidence_ok: true
        }
      ],
      missing_info: ['Nomor referensi mutasi perbankan (RRN)']
    },
    similar: [],
    reply: {
      draft_text: 'Yth. Mahasiswa, Biro Administrasi Keuangan (BAK) sedang memverifikasi log transaksi interbank. Mohon lampirkan struk / PDF bukti transaksi ke loket BAK Gedung Rektorat Lt. 1.',
      final_text: null,
      approved_at: null
    },
    overrides: []
  },
  {
    id: 104,
    ticket_code: 'BOP-JDW-8K',
    text_masked: 'Dosen pengampu mata kuliah Kewirausahaan [DOSPEM_NAME] sudah 3 minggu berturut-turut membatalkan kelas tanpa jadwal pengganti dan tidak ada kabar di forum e-learning. Kami khawatir jam pertemuan tidak memenuhi syarat ujian tengah semester.',
    is_anonymous: true,
    contact: null,
    status: 'baru',
    priority: 'Sedang',
    sensitive: false,
    needs_human_review: false,
    categories: ['DSN'],
    created_at: new Date(Date.now() - 1000 * 60 * 720).toISOString(), // 12 jam lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.91,
      emotion: 'kecewa',
      sarcasm: false,
      priority_reason: 'Potensi kekurangan jam tatap muka minimum 75% sebagai syarat ujian semester.',
      summary: 'Ketidakhadiran dosen pengampu 3 sesi berturut-turut tanpa kelas kompensasi',
      issues: [
        {
          category: 'DSN',
          detail: 'Presensi dosen nihil dan tidak ada sinkronisasi jadwal kelas pengganti.',
          entities: { matkul: 'Kewirausahaan', unit: 'Fakultas Ekonomi dan Bisnis' },
          evidence_span: 'Dosen pengampu mata kuliah Kewirausahaan sudah 3 minggu berturut-turut membatalkan kelas',
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: 'Laporan telah diteruskan ke Ketua Program Studi dan Biro Operasional Perkuliahan (BOP) untuk konfirmasi jadwal pengganti (make-up class).',
      final_text: null,
      approved_at: null
    },
    overrides: []
  },
  {
    id: 105,
    ticket_code: 'PPKS-UMB-01',
    text_masked: 'Saya mengalami tindakan pelecehan verbal dan intimidasi secara berulang dari oknum di area parkiran belakang Gedung B saat pulang praktikum malam. Saya sangat cemas dan takut datang ke kampus besok.',
    is_anonymous: false,
    contact: '[STUDENT_EMAIL]',
    status: 'baru',
    priority: 'Tinggi',
    sensitive: true,
    needs_human_review: true,
    categories: ['KSJ'],
    created_at: new Date(Date.now() - 1000 * 60 * 120).toISOString(), // 2 jam lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.99,
      emotion: 'cemas',
      sarcasm: false,
      priority_reason: 'KASUS SENSITIF & INTIMIDASI: Mengaktifkan protokol perlindungan korban Satgas PPKS UMB.',
      review_reasons: ['kasus_sensitif_ksj'],
      summary: 'Laporan dugaan pelecehan verbal dan intimidasi di area parkiran Gedung B malam hari',
      issues: [
        {
          category: 'KSJ',
          detail: 'Insiden intimidasi dan pelecehan verbal di area kampus Meruya.',
          entities: { lokasi: 'Parkiran Gedung B', waktu: 'Malam hari pasca-praktikum' },
          evidence_span: 'Saya mengalami tindakan pelecehan verbal dan intimidasi secara berulang',
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: null, // STRICT RULE: Kasus KSJ tidak pernah dibuatkan draf AI otomatis
      final_text: null,
      approved_at: null
    },
    overrides: []
  },
  {
    id: 106,
    ticket_code: 'BMW-DSP-4L',
    text_masked: 'Surat dispensasi izin lomba debat nasional kemahasiswaan tingkat LLDIKTI III belum ditandatangani Biro Kemahasiswaan padahal lomba mulai lusa pagi. Mohon percepatan legalitas dari BIRMAWA.',
    is_anonymous: false,
    contact: '[STUDENT_EMAIL]',
    status: 'selesai',
    priority: 'Sedang',
    sensitive: false,
    needs_human_review: false,
    categories: ['LLN'],
    created_at: new Date(Date.now() - 1000 * 60 * 1440).toISOString(), // 1 hari lalu
    analysis: {
      provider: 'mock-llm',
      model_name: 'gemini-1.5-flash-mock',
      prompt_version: 'v2',
      confidence: 0.92,
      emotion: 'netral',
      sarcasm: false,
      priority_reason: 'Dispensasi kegiatan resmi perwakilan universitas.',
      summary: 'Permohonan percepatan surat dispensasi delegasi lomba debat nasional BIRMAWA',
      issues: [
        {
          category: 'LLN',
          detail: 'Legalitas dispensasi ormawa untuk kompetisi tingkat wilayah.',
          entities: { instansi: 'LLDIKTI Wilayah III', event: 'Debat Nasional' },
          evidence_span: 'Surat dispensasi izin lomba debat nasional kemahasiswaan tingkat LLDIKTI III',
          evidence_ok: true
        }
      ],
      missing_info: []
    },
    similar: [],
    reply: {
      draft_text: 'Surat dispensasi resmi nomor 142/BIRMAWA/UMB/2026 telah ditandatangani secara digital dan dikirimkan ke email ketua tim.',
      final_text: 'Surat dispensasi resmi nomor 142/BIRMAWA/UMB/2026 telah ditandatangani secara digital dan dikirimkan ke email ketua tim.',
      approved_at: new Date(Date.now() - 1000 * 60 * 300).toISOString()
    },
    overrides: []
  }
];
