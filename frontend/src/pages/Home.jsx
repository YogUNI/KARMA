import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Card from '../components/Card';
import { CategoryBadge, PriorityBadge } from '../components/Badges';
import { CATEGORIES } from '../lib/constants';

// Skenario nyata untuk interactive playground
const SCENARIOS = [
  {
    id: 'fasilitas-portal',
    label: 'Fasilitas & Portal Akademik',
    sublabel: 'Multi-isu campur slang & kepanikan deadline',
    rawText: 'min tolong ac di r.402 mati mulu panas bgt ga konsen belajar algo, trus tugas di portal masa eror pas submit takut bgt telat deadline!!',
    maskedText: 'min tolong ac di [RUANGAN] mati mulu panas bgt ga konsen belajar [MATA_KULIAH], trus tugas di portal masa eror pas submit takut bgt telat [WAKTU]!!',
    stats: { confidence: '94%', responseTime: '320ms', sentiment: 'Frustrasi Tinggi', sarcasm: 'Tidak' },
    issues: [
      {
        id: 1,
        category: 'FAS',
        title: 'Kerusakan Pendingin Udara (AC Ruang 402)',
        evidence: 'ac di r.402 mati mulu panas bgt',
        unit: 'Biro Sarana & Prasarana Kampus',
        verified: true,
      },
      {
        id: 2,
        category: 'AKD',
        title: 'Kegagalan Unggah Tugas pada Portal Akademik',
        evidence: 'tugas di portal masa eror pas submit',
        unit: 'Pusat Teknologi Informasi (PTIK)',
        verified: true,
      },
    ],
  },
  {
    id: 'dosen-sarkasme',
    label: 'Keterlambatan Nilai Dosen',
    sublabel: 'Deteksi sarkasme & resiko KRS terhambat',
    rawText: 'Hebat bgt ya pak dosen ampe skrg nilai uas blm keluar, padahal krsan tinggal 2 hari lagi wkwk mantap betul pelayanannya',
    maskedText: 'Hebat bgt ya [DOSEN] ampe skrg nilai uas blm keluar, padahal krsan tinggal [WAKTU] lagi wkwk mantap betul pelayanannya',
    stats: { confidence: '89%', responseTime: '280ms', sentiment: 'Kecewa / Sinis', sarcasm: 'Terdeteksi (wkwk mantap betul)' },
    issues: [
      {
        id: 1,
        category: 'DSN',
        title: 'Keterlambatan Publikasi Nilai Akhir Semester',
        evidence: 'nilai uas blm keluar padahal krsan tinggal 2 hari lagi',
        unit: 'Fakultas / Program Studi',
        verified: true,
      },
    ],
  },
  {
    id: 'administrasi-ukt',
    label: 'Administrasi Validasi UKT',
    sublabel: 'Keterlambatan sinkronisasi data perbankan',
    rawText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload kemarin siang',
    maskedText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload [WAKTU]',
    stats: { confidence: '96%', responseTime: '240ms', sentiment: 'Cemas / Netral', sarcasm: 'Tidak' },
    issues: [
      {
        id: 1,
        category: 'ADM',
        title: 'Status Pembayaran UKT Belum Tervalidasi',
        evidence: 'status bayar UKT di SIAKAD masih merah belum lunas',
        unit: 'Bagian Keuangan & Kas Kampus',
        verified: true,
      },
    ],
  },
];

export default function Home() {
  const [activeScenarioId, setActiveScenarioId] = useState('fasilitas-portal');
  const [simulatedInput, setSimulatedInput] = useState(SCENARIOS[0].rawText);
  const [isProcessing, setIsProcessing] = useState(false);
  const [activeTab, setActiveTab] = useState('structured'); // 'structured' | 'pii'

  const currentScenario = SCENARIOS.find((s) => s.id === activeScenarioId) || SCENARIOS[0];

  const handleSelectScenario = (scenario) => {
    setIsProcessing(true);
    setActiveScenarioId(scenario.id);
    setSimulatedInput(scenario.rawText);
    setTimeout(() => {
      setIsProcessing(false);
    }, 200);
  };

  return (
    <Layout>
      <div className="space-y-28 py-4 sm:py-8 max-w-6xl mx-auto">
        {/* ========================================================================= */}
        {/* SECTION 1: HERO SECTION — HIGH CONTRAST, BESPOKE CRAFT, ZERO AI-SLOP     */}
        {/* ========================================================================= */}
        <section className="relative pt-6 pb-12 sm:pb-16 text-center space-y-8">
          {/* Subtle Ambient Lighting Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-slate-200/90 shadow-soft-sm text-xs font-semibold text-slate-800">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            <span className="font-mono text-[11px] text-slate-500 uppercase tracking-wider">KARMA OS</span>
            <span className="text-slate-300">•</span>
            <span>Intelligent Campus Grievance Triage Pipeline</span>
          </div>

          {/* Typography Hero: Bold, Specific, Authentic */}
          <div className="space-y-4 max-w-4xl mx-auto">
            <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-slate-950 leading-[1.08]">
              Suarakan keresahan kampusmu. <br className="hidden sm:inline" />
              <span className="text-emerald-700 underline decoration-emerald-200 underline-offset-8">
                Tulis bebas
              </span>
              , biar AI yang merapikan.
            </h1>
            <p className="text-base sm:text-xl text-slate-600 max-w-2xl mx-auto leading-relaxed pt-2">
              Ketik dengan bahasa sehari-hari, singkatan gaul, hingga unek-unek campur aduk. Sistem secara otomatis menyamarkan identitas pribadimu, membedah multi-isu, dan mengekstrak bukti kalimat untuk diteruskan ke biro terkait.
            </p>
          </div>

          {/* Direct Action Hub */}
          <div className="flex flex-col sm:flex-row gap-3.5 justify-center items-center pt-2 max-w-md mx-auto">
            <Link to="/kirim" className="w-full sm:w-auto flex-1">
              <Button size="lg" className="w-full text-base py-3.5 shadow-soft-md">
                Tulis Keluhan Bebas →
              </Button>
            </Link>
            <Link to="/status" className="w-full sm:w-auto flex-1">
              <Button variant="secondary" size="lg" className="w-full text-base py-3.5">
                Pantau Kode Tiket
              </Button>
            </Link>
          </div>

          {/* Proof Badges — Real Value Highlights */}
          <div className="pt-6 flex flex-wrap justify-center items-center gap-6 text-xs font-semibold text-slate-500">
            <div className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-[10px] font-bold">✓</span>
              <span>100% Bebas Template Form Kaku</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-[10px] font-bold">✓</span>
              <span>Verifikasi Kutipan Bukti (Evidence Span)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-[10px] font-bold">✓</span>
              <span>Penyamaran PII Terproteksi</span>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* SECTION 2: LIVE INTERACTIVE WORKBENCH — THE HERO PRODUCT DEMO             */}
        {/* ========================================================================= */}
        <section className="space-y-6">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-slate-200 pb-5">
            <div>
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-800 font-mono">
                <span>SIMULASI REAL-TIME</span>
                <span>•</span>
                <span>ENGINE PREVIEW</span>
              </div>
              <h2 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight mt-1">
                Lihat Bagaimana Mesin Bekerja
              </h2>
            </div>
            <p className="text-xs sm:text-sm text-slate-500 max-w-md">
              Pilih contoh keluhan di bawah untuk menyaksikan proses penyamaran privasi dan pembedahan masalah secara langsung.
            </p>
          </div>

          {/* Preset Buttons */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {SCENARIOS.map((sc) => {
              const isSelected = sc.id === activeScenarioId;
              return (
                <button
                  key={sc.id}
                  type="button"
                  onClick={() => handleSelectScenario(sc)}
                  className={`text-left p-4 rounded-2xl border transition-all ${
                    isSelected
                      ? 'bg-slate-900 text-white border-slate-900 shadow-soft-md'
                      : 'bg-white text-slate-700 border-slate-200/90 hover:border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs">{sc.label}</span>
                    {isSelected && (
                      <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                    )}
                  </div>
                  <p className={`text-[11px] mt-1 line-clamp-1 ${isSelected ? 'text-slate-400' : 'text-slate-500'}`}>
                    {sc.sublabel}
                  </p>
                </button>
              );
            })}
          </div>

          {/* Dual-Pane Workbench Terminal Screen */}
          <div className="rounded-3xl border border-slate-800 bg-slate-950 overflow-hidden shadow-2xl">
            {/* Workbench Top Bar */}
            <div className="bg-slate-900/90 border-b border-slate-800 px-6 py-3.5 flex flex-wrap justify-between items-center gap-3">
              <div className="flex items-center gap-3">
                <div className="flex gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-rose-500/80"></span>
                  <span className="w-3 h-3 rounded-full bg-amber-500/80"></span>
                  <span className="w-3 h-3 rounded-full bg-emerald-500/80"></span>
                </div>
                <span className="text-xs font-mono text-slate-400 pl-2 border-l border-slate-800">
                  pipeline/triase-runtime.py
                </span>
              </div>

              <div className="flex items-center gap-4 text-xs font-mono">
                <span className="text-slate-400">
                  Latency: <strong className="text-emerald-400">{currentScenario.stats.responseTime}</strong>
                </span>
                <span className="text-slate-400">
                  Confidence: <strong className="text-emerald-400">{currentScenario.stats.confidence}</strong>
                </span>
              </div>
            </div>

            {/* Workbench Body (2 Kolom) */}
            <div className="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-slate-800">
              {/* Kolom Kiri: Input Mahasiswa & Masking View */}
              <div className="lg:col-span-5 p-6 space-y-6 bg-slate-950/60">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 font-mono">
                      1. Raw Student Text (Input)
                    </span>
                    <span className="text-[10px] text-amber-400 font-mono">Bahasa Santai</span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-slate-200 text-xs sm:text-sm font-sans leading-relaxed italic">
                    "{simulatedInput}"
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-400 font-mono">
                      2. PII Sanitized (Tersamar)
                    </span>
                    <span className="text-[10px] bg-emerald-950 text-emerald-300 font-mono px-2 py-0.5 rounded border border-emerald-800">
                      Privasi Aman
                    </span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-emerald-100 font-mono text-xs leading-relaxed">
                    {currentScenario.maskedText}
                  </div>
                  <p className="text-[11px] text-slate-400 leading-normal">
                    Nama individu, NIM, ruangan kelas, dan waktu disaring secara lokal sebelum dikirimkan ke model LLM.
                  </p>
                </div>
              </div>

              {/* Kolom Kanan: Structured NLP Output */}
              <div className="lg:col-span-7 p-6 space-y-6 bg-slate-900/40">
                <div className="flex justify-between items-center">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-400 font-mono">
                    3. Structured Output & Multi-Issue Breakdown
                  </span>
                  <span className="text-[10px] font-mono text-slate-400">Schema: v1.0 Validated</span>
                </div>

                {/* Metric Summary Ribbon */}
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-400 block font-mono">EMOSI DETEKSI</span>
                    <span className="text-xs font-bold text-slate-100 mt-0.5 block">
                      {currentScenario.stats.sentiment}
                    </span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-400 block font-mono">SARKASME</span>
                    <span className="text-xs font-bold text-amber-400 mt-0.5 block truncate">
                      {currentScenario.stats.sarcasm}
                    </span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800 col-span-2 sm:col-span-1">
                    <span className="text-[10px] text-slate-400 block font-mono">JUMLAH ISU</span>
                    <span className="text-xs font-bold text-emerald-400 mt-0.5 block">
                      {currentScenario.issues.length} Isu Terpisah
                    </span>
                  </div>
                </div>

                {/* Daftar Isu yang Terurai */}
                <div className="space-y-3">
                  <span className="text-[11px] text-slate-400 font-mono block">
                    ISSUES EXTRACTED ({currentScenario.issues.length}):
                  </span>

                  {currentScenario.issues.map((issue) => (
                    <div
                      key={issue.id}
                      className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2 hover:border-slate-700 transition-colors"
                    >
                      <div className="flex justify-between items-start gap-2">
                        <div className="flex items-center gap-2">
                          <span className="px-2 py-0.5 text-[10px] font-mono font-bold rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                            {issue.category}
                          </span>
                          <span className="text-xs font-bold text-slate-100">{issue.title}</span>
                        </div>
                        <span className="text-[10px] font-mono text-emerald-400 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                          ✓ evidence_ok
                        </span>
                      </div>

                      <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800/80 text-xs">
                        <span className="text-slate-400 font-mono text-[10px] block">KUTIPAN BUKTI (EVIDENCE SPAN):</span>
                        <span className="text-amber-300 font-sans font-medium italic">"{issue.evidence}"</span>
                      </div>

                      <div className="text-[11px] text-slate-400 flex items-center justify-between pt-1">
                        <span>Unit Penerus: <strong className="text-slate-200">{issue.unit}</strong></span>
                        <span className="font-mono text-emerald-500">Routing Direct</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* SECTION 3: PERBANDINGAN SEBELUM VS SESUDAH (The Pain Point & Solution)   */}
        {/* ========================================================================= */}
        <section className="space-y-10">
          <div className="text-center max-w-2xl mx-auto space-y-2">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Mengapa Cara Tradisional Selalu Macet?
            </h2>
            <p className="text-sm text-slate-600">
              Perbedaan mendasar antara birokrasi kotak keluhan manual dengan pipa triase modern KARMA.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Kolom Lama: Cara Lama */}
            <div className="p-7 rounded-3xl bg-white border border-rose-200/80 space-y-5 shadow-soft-sm">
              <div className="flex items-center justify-between pb-3 border-b border-rose-100">
                <span className="text-xs font-bold uppercase tracking-wider text-rose-700 font-mono flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
                  Formulir Birokrasi Lama
                </span>
                <span className="text-xs text-rose-600 font-semibold">Bikin Malas Mengadu</span>
              </div>

              <ul className="space-y-4 text-xs sm:text-sm text-slate-600">
                <li className="flex items-start gap-3">
                  <span className="text-rose-500 font-bold mt-0.5">✕</span>
                  <span><strong>Wajib tahu nama biro:</strong> Mahasiswa dipaksa memilih dropdown departemen yang mereka sendiri tidak paham.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-rose-500 font-bold mt-0.5">✕</span>
                  <span><strong>Format kaku:</strong> Harus menggunakan bahasa baku formal seperti menyusun surat keputusan resmi.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-rose-500 font-bold mt-0.5">✕</span>
                  <span><strong>Keluhan campur aduk diabaikan:</strong> Satu form yang berisi keluhan AC dan dosen sekaligus sering membingungkan admin dan berakhir tidak diproses.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-rose-500 font-bold mt-0.5">✕</span>
                  <span><strong>Takut identitas bocor:</strong> Tidak ada jaminan penyamaran data jika mengkritik tenaga pengajar.</span>
                </li>
              </ul>
            </div>

            {/* Kolom Baru: Dengan KARMA */}
            <div className="p-7 rounded-3xl bg-white border border-emerald-300 space-y-5 shadow-soft-md">
              <div className="flex items-center justify-between pb-3 border-b border-emerald-100">
                <span className="text-xs font-bold uppercase tracking-wider text-emerald-800 font-mono flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-emerald-600"></span>
                  Solusi Cerdas KARMA
                </span>
                <span className="text-xs text-emerald-800 font-bold">Transparan & Ramah</span>
              </div>

              <ul className="space-y-4 text-xs sm:text-sm text-slate-700">
                <li className="flex items-start gap-3">
                  <span className="text-emerald-700 font-bold mt-0.5">✓</span>
                  <span><strong>Tulis apa adanya:</strong> Bahasa gaul, curhatan, typo, singkatan santai langsung dipahami secara alami.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-emerald-700 font-bold mt-0.5">✓</span>
                  <span><strong>Pembedahan otomatis multi-isu:</strong> Teks panjang langsung dipisah menjadi tiket-tiket spesifik untuk unit yang tepat.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-emerald-700 font-bold mt-0.5">✓</span>
                  <span><strong>Bukti kutipan persis (Evidence Span):</strong> Menolak halusinasi dengan selalu mencantumkan kalimat asli mahasiswa sebagai acuan.</span>
                </li>
                <li className="flex items-start gap-3">
                  <span className="text-emerald-700 font-bold mt-0.5">✓</span>
                  <span><strong>Proteksi privasi berlapis:</strong> Anonimitas penuh didukung dengan tiket kode acak 8 karakter tanpa butuh login.</span>
                </li>
              </ul>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* SECTION 4: 6 KATEGORI TAKSONOMI (Clarity of Classification)               */}
        {/* ========================================================================= */}
        <section className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 border-b border-slate-200 pb-4">
            <div>
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
                STANDAR UNIVERSITAS
              </span>
              <h2 className="text-2xl font-black text-slate-900 tracking-tight mt-1">
                Taksonomi Masalah Kampus
              </h2>
            </div>
            <p className="text-xs text-slate-500 max-w-sm">
              Sistem secara cerdas mengelompokkan laporan ke salah satu atau kombinasi kategori berikut.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(CATEGORIES).map(([code, cat]) => (
              <div
                key={code}
                className="p-5 rounded-2xl bg-white border border-slate-200/90 hover:border-slate-300 transition-all space-y-2 shadow-soft-sm"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-black px-2.5 py-1 rounded bg-slate-100 text-slate-800">
                    {code}
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">Kode Kategori</span>
                </div>
                <h3 className="text-sm font-bold text-slate-900">{cat.label}</h3>
                <p className="text-xs text-slate-500 leading-relaxed">{cat.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* ========================================================================= */}
        {/* SECTION 5: FAQ & OPERATIONAL INTEGRITY                                     */}
        {/* ========================================================================= */}
        <section className="space-y-6 max-w-3xl mx-auto">
          <div className="text-center space-y-2">
            <h2 className="text-2xl font-black text-slate-900 tracking-tight">
              Keterbukaan & Integritas Sistem
            </h2>
            <p className="text-xs sm:text-sm text-slate-500">
              Prinsip etika yang kami terapkan agar platform ini aman dan adil bagi mahasiswa dan pihak kampus.
            </p>
          </div>

          <div className="space-y-3">
            <Card className="p-5 space-y-1.5">
              <h3 className="text-sm font-bold text-slate-900">
                Bagaimana penanganan laporan kekerasan atau perundungan (KSJ)?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Sesuai protokol keamanan dan etika, sistem <strong>tidak pernah membuat draf balasan otomatis</strong> untuk kasus sensitif (KSJ). Laporan berkategori ini langsung diarahkan ke jalur khusus petugas manusia dan membutuhkan review langsung.
              </p>
            </Card>

            <Card className="p-5 space-y-1.5">
              <h3 className="text-sm font-bold text-slate-900">
                Apakah admin kampus bisa langsung tahu siapa pengirimnya?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Jika Anda memilih opsi anonim, admin hanya akan melihat teks yang telah disamarkan dan kode tiket acak. Tidak ada data akun atau email yang dilampirkan.
              </p>
            </Card>

            <Card className="p-5 space-y-1.5">
              <h3 className="text-sm font-bold text-slate-900">
                Berapa lama laporan ditindaklanjuti?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Karena laporan langsung ditriase berdasarkan prioritas (Tinggi, Sedang, Rendah) dan diteruskan ke unit yang relevan dalam hitungan detik, waktu tanggapan dari tim biro kampus menjadi jauh lebih cepat dibandingkan pengaduan manual.
              </p>
            </Card>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* SECTION 6: BOTTOM ACTION BANNER                                           */}
        {/* ========================================================================= */}
        <section className="rounded-3xl bg-slate-900 text-white p-8 sm:p-12 text-center space-y-6 shadow-soft-lg">
          <div className="max-w-xl mx-auto space-y-3">
            <span className="text-xs font-mono uppercase text-emerald-400 font-bold tracking-wider">
              SUARAKAN KENDALAMU
            </span>
            <h2 className="text-3xl font-black tracking-tight text-white">
              Siap menyampaikan keluhan hari ini?
            </h2>
            <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">
              Kirimkan keluhan fasilitas, akademik, atau dosen tanpa rasa khawatir. Tim kampus siap mendengar dan menindaklanjuti.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 justify-center items-center">
            <Link to="/kirim">
              <Button size="lg" className="w-full sm:w-auto px-8 py-3.5">
                Mulai Tulis Keluhan Sekarang
              </Button>
            </Link>
            <Link to="/status">
              <Button variant="secondary" size="lg" className="w-full sm:w-auto px-8 py-3.5 bg-slate-800 text-slate-200 hover:bg-slate-700 border-slate-700">
                Cek Tiket Pengaduan
              </Button>
            </Link>
          </div>
        </section>
      </div>
    </Layout>
  );
}
