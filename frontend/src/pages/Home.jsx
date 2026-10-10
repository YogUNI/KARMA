import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Card from '../components/Card';
import { CATEGORIES } from '../lib/constants';

// Skenario nyata untuk simulator interaktif
const SCENARIOS = [
  {
    id: 'fasilitas-portal',
    label: 'Fasilitas & Portal Kuliah',
    tag: 'Multi-Isu (FAS + AKD)',
    rawText: 'min tolong ac di r.402 mati mulu panas bgt ga konsen belajar algo, trus tugas di portal masa eror pas submit takut bgt telat deadline!!',
    maskedText: 'min tolong ac di [RUANGAN] mati mulu panas bgt ga konsen belajar [MATA_KULIAH], trus tugas di portal masa eror pas submit takut bgt telat [WAKTU]!!',
    stats: { confidence: '94%', speed: '320ms', emotion: 'Frustrasi Tinggi', sarcasm: 'Tidak Ada' },
    issues: [
      {
        category: 'FAS',
        title: 'Kerusakan Pendingin AC (Ruang 402)',
        evidence: 'ac di r.402 mati mulu panas bgt',
        unit: 'Biro Sarana Prasarana Kampus',
        icon: '❄️',
      },
      {
        category: 'AKD',
        title: 'Kegagalan Unggah Berkas Portal Akademik',
        evidence: 'tugas di portal masa eror pas submit',
        unit: 'Pusat Teknologi Informasi (PTIK)',
        icon: '💻',
      },
    ],
  },
  {
    id: 'dosen-sarkasme',
    label: 'Nilai Dosen & Sarkasme',
    tag: 'Sarkasme (DSN)',
    rawText: 'Hebat bgt ya pak dosen ampe skrg nilai uas blm keluar, padahal krsan tinggal 2 hari lagi wkwk mantap betul pelayanannya',
    maskedText: 'Hebat bgt ya [DOSEN] ampe skrg nilai uas blm keluar, padahal krsan tinggal [WAKTU] lagi wkwk mantap betul pelayanannya',
    stats: { confidence: '89%', speed: '280ms', emotion: 'Kecewa / Sinis', sarcasm: 'Terdeteksi ("wkwk mantap betul")' },
    issues: [
      {
        category: 'DSN',
        title: 'Keterlambatan Publikasi Nilai Akhir Semester',
        evidence: 'nilai uas blm keluar padahal krsan tinggal 2 hari lagi',
        unit: 'Ketua Program Studi / Fakultas',
        icon: '👨‍🏫',
      },
    ],
  },
  {
    id: 'administrasi-ukt',
    label: 'Kendala Verifikasi UKT',
    tag: 'Administrasi (ADM)',
    rawText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload kemarin siang',
    maskedText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload [WAKTU]',
    stats: { confidence: '96%', speed: '240ms', emotion: 'Cemas / Butuh Kepastian', sarcasm: 'Tidak Ada' },
    issues: [
      {
        category: 'ADM',
        title: 'Status Pembayaran UKT Belum Tersinkronisasi',
        evidence: 'status bayar UKT di SIAKAD masih merah belum lunas',
        unit: 'Bagian Keuangan & Kas Universitas',
        icon: '💳',
      },
    ],
  },
];

// SVG Icon Helpers
function IconShieldCheck() {
  return (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
    </svg>
  );
}

function IconSparkles() {
  return (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
    </svg>
  );
}

function IconCpu() {
  return (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
    </svg>
  );
}

function IconUsers() {
  return (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
    </svg>
  );
}

export default function Home() {
  const [activeScenarioId, setActiveScenarioId] = useState('fasilitas-portal');
  const currentScenario = SCENARIOS.find((s) => s.id === activeScenarioId) || SCENARIOS[0];

  return (
    <Layout>
      <div className="space-y-28 py-4 sm:py-8 max-w-6xl mx-auto">
        {/* ========================================================================= */}
        {/* 1. HERO SECTION DENGAN 3D ARTWORK VISUAL & GLASS CARDS                    */}
        {/* ========================================================================= */}
        <section className="relative pt-4 pb-12 sm:pb-16">
          {/* Header Typography */}
          <div className="text-center space-y-6 max-w-3xl mx-auto mb-12">
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-50 border border-emerald-200/80 shadow-soft-sm text-xs font-bold text-emerald-800">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="font-mono text-[11px] uppercase tracking-wider text-emerald-900">KARMA INTELLIGENT SYSTEM</span>
              <span className="text-emerald-300">•</span>
              <span>Platform Triase Keluhan Kampus</span>
            </div>

            <h1 className="text-4xl sm:text-6xl font-black tracking-tight text-slate-950 leading-[1.08]">
              Suarakan keresahan kampus. <br />
              <span className="bg-gradient-to-r from-emerald-600 via-teal-600 to-brand-600 bg-clip-text text-transparent">
                Tulis bebas apa adanya.
              </span>
            </h1>

            <p className="text-base sm:text-lg text-slate-600 leading-relaxed font-normal">
              Bahasa gaul, curhatan campur aduk, singkatan santai, hingga typo—mesin kami secara otomatis menyamarkan identitas pelapor, memisahkan multi-isu, dan meneruskannya ke unit biro kampus yang tepat.
            </p>

            <div className="flex flex-col sm:flex-row gap-3.5 justify-center items-center pt-2 max-w-md mx-auto">
              <Link to="/kirim" className="w-full sm:w-auto flex-1">
                <Button size="lg" className="w-full text-base py-3.5 shadow-soft-md gap-2">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                  </svg>
                  Tulis Keluhan Sekarang
                </Button>
              </Link>
              <Link to="/status" className="w-full sm:w-auto flex-1">
                <Button variant="secondary" size="lg" className="w-full text-base py-3.5 gap-2">
                  <svg className="w-5 h-5 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                  Pantau Kode Tiket
                </Button>
              </Link>
            </div>
          </div>

          {/* 3D Visual Showcase Box */}
          <div className="relative rounded-3xl overflow-hidden border border-slate-200/90 shadow-2xl bg-slate-950 group">
            <img
              src="/images/karma_hero.jpg"
              alt="Visual 3D Mahasiswa Menyuarakan Masalah Kampus lewat KARMA"
              className="w-full h-auto max-h-[480px] object-cover object-center transition-transform duration-700 group-hover:scale-105 opacity-90"
            />
            {/* Gradient Overlay */}
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/20 to-transparent"></div>

            {/* Floating Glass Indicators */}
            <div className="absolute bottom-6 left-6 right-6 flex flex-wrap justify-between items-end gap-4 text-white">
              <div className="space-y-1">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/20 backdrop-blur-md border border-emerald-400/30 text-emerald-300 text-xs font-bold font-mono">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span>
                  LIVE ENGINE DEPLOYED
                </span>
                <p className="text-lg sm:text-xl font-bold tracking-tight text-white drop-shadow">
                  Triase Cerdas Multi-Isu dengan Verifikasi Fakta Otomatis
                </p>
              </div>

              <div className="flex items-center gap-3">
                <div className="px-4 py-2 rounded-xl bg-slate-900/80 backdrop-blur-md border border-slate-700/80 text-xs">
                  <span className="text-slate-400 block text-[10px] font-mono">DATA PRIVACY</span>
                  <strong className="text-emerald-400">100% PII Masked</strong>
                </div>
                <div className="px-4 py-2 rounded-xl bg-slate-900/80 backdrop-blur-md border border-slate-700/80 text-xs">
                  <span className="text-slate-400 block text-[10px] font-mono">CLASSIFICATION</span>
                  <strong className="text-amber-400">Multi-Label Aware</strong>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 2. INTERACTIVE SIMULATOR WORKBENCH (Bukan Teks Biasa)                     */}
        {/* ========================================================================= */}
        <section className="space-y-6">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-3 border-b border-slate-200 pb-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-widest font-mono">
                <IconSparkles />
                <span>SIMULATOR INTERAKTIF TRISE</span>
              </div>
              <h2 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight mt-1">
                Uji Pemrosesan Keluhan Secara Langsung
              </h2>
            </div>
            <p className="text-xs text-slate-500 max-w-sm">
              Klik salah satu skenario nyata di bawah untuk menyaksikan mesin membongkar teks santai menjadi tiket resmi.
            </p>
          </div>

          {/* Skenario Selector Tabs */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {SCENARIOS.map((sc) => {
              const isSelected = sc.id === activeScenarioId;
              return (
                <button
                  key={sc.id}
                  type="button"
                  onClick={() => setActiveScenarioId(sc.id)}
                  className={`p-4 rounded-2xl border text-left transition-all ${
                    isSelected
                      ? 'bg-slate-900 text-white border-slate-900 shadow-soft-md'
                      : 'bg-white text-slate-700 border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex justify-between items-center">
                    <span className="font-bold text-xs">{sc.label}</span>
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded ${isSelected ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-slate-100 text-slate-600'}`}>
                      {sc.tag}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>

          {/* Simulator Console 2 Kolom */}
          <div className="rounded-3xl border border-slate-800 bg-slate-950 text-white overflow-hidden shadow-2xl">
            <div className="px-6 py-3.5 bg-slate-900/90 border-b border-slate-800 flex justify-between items-center text-xs font-mono">
              <div className="flex items-center gap-3">
                <div className="flex gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-rose-500/80"></span>
                  <span className="w-3 h-3 rounded-full bg-amber-500/80"></span>
                  <span className="w-3 h-3 rounded-full bg-emerald-500/80"></span>
                </div>
                <span className="text-slate-400 pl-2 border-l border-slate-800">
                  karma-nlp-runtime // parser
                </span>
              </div>
              <div className="flex items-center gap-4 text-slate-400">
                <span>Latency: <strong className="text-emerald-400">{currentScenario.stats.speed}</strong></span>
                <span>Confidence: <strong className="text-emerald-400">{currentScenario.stats.confidence}</strong></span>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-slate-800">
              {/* Kolom Kiri: Input Mahasiswa */}
              <div className="lg:col-span-5 p-6 space-y-6 bg-slate-950/70">
                <div className="space-y-2">
                  <div className="flex justify-between items-center text-[11px] font-mono">
                    <span className="text-amber-400 font-bold uppercase">1. INPUT TEKS MAHASISWA</span>
                    <span className="text-slate-500">Bahasa Santai</span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-slate-200 text-xs sm:text-sm font-sans leading-relaxed italic">
                    "{currentScenario.rawText}"
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center text-[11px] font-mono">
                    <span className="text-emerald-400 font-bold uppercase">2. HASIL PENYAMARAN PII</span>
                    <span className="bg-emerald-950 text-emerald-300 px-2 py-0.5 rounded border border-emerald-800 text-[10px]">
                      PII Protected
                    </span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-emerald-100 font-mono text-xs leading-relaxed">
                    {currentScenario.maskedText}
                  </div>
                  <p className="text-[11px] text-slate-400 leading-normal">
                    Nama dosen, NIM, nomor HP, dan ruangan otomatis disamarkan ke token protektif sebelum dikirim ke API kecerdasan buatan.
                  </p>
                </div>
              </div>

              {/* Kolom Kanan: Output Terstruktur */}
              <div className="lg:col-span-7 p-6 space-y-6 bg-slate-900/30">
                <div className="flex justify-between items-center text-[11px] font-mono">
                  <span className="text-emerald-400 font-bold uppercase">3. EKSTRAKSI TERSTRUKTUR & BUKTI</span>
                  <span className="text-slate-400">Multi-Issue Parser</span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-400 font-mono block">SENTIMEN EMOSI</span>
                    <span className="text-xs font-bold text-slate-100 mt-0.5 block">{currentScenario.stats.emotion}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-400 font-mono block">SARKASME</span>
                    <span className="text-xs font-bold text-amber-400 mt-0.5 block truncate">{currentScenario.stats.sarcasm}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900 border border-slate-800 col-span-2 sm:col-span-1">
                    <span className="text-[10px] text-slate-400 font-mono block">JUMLAH ISU</span>
                    <span className="text-xs font-bold text-emerald-400 mt-0.5 block">{currentScenario.issues.length} Tiket Terpisah</span>
                  </div>
                </div>

                <div className="space-y-3">
                  {currentScenario.issues.map((issue, idx) => (
                    <div key={idx} className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2 hover:border-slate-700 transition-colors">
                      <div className="flex justify-between items-start gap-2">
                        <div className="flex items-center gap-2">
                          <span className="text-base">{issue.icon}</span>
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
                        <span className="text-slate-400 font-mono text-[10px] block">KUTIPAN BUKTI ASLI (EVIDENCE SPAN):</span>
                        <span className="text-amber-300 italic font-medium">"{issue.evidence}"</span>
                      </div>

                      <div className="text-[11px] text-slate-400 flex items-center justify-between pt-1">
                        <span>Unit Tindak Lanjut: <strong className="text-slate-200">{issue.unit}</strong></span>
                        <span className="font-mono text-emerald-400">Direct Route</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 3. ARSITEKTUR KECERDASAN NLP DENGAN GAMBAR 3D CORE                       */}
        {/* ========================================================================= */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center bg-slate-900 text-white p-8 sm:p-12 rounded-3xl border border-slate-800">
          <div className="lg:col-span-7 space-y-5">
            <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-emerald-950 text-emerald-300 text-xs font-bold font-mono border border-emerald-800">
              <IconCpu />
              <span>TEKNOLOGI NLP & INDOBERT</span>
            </div>
            <h2 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-white leading-tight">
              Model Cerdas yang Memahami Bahasa Sehari-hari Kampus
            </h2>
            <p className="text-sm text-slate-300 leading-relaxed">
              Mahasiswa tidak perlu berbicara formal seperti surat dinas. Pipa NLP KARMA dilatih menggunakan korpus keluhan riil berbahasa Indonesia—mengenali slang, singkatan nama gedung, singkatan mata kuliah, dan emosi frustrasi mahasiswa.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
              <div className="p-4 rounded-2xl bg-slate-800/70 border border-slate-700/80 space-y-1">
                <span className="text-emerald-400 font-bold text-xs uppercase font-mono">Ekstraksi Evidence Span</span>
                <p className="text-xs text-slate-300">Setiap klasifikasi selalu menyertakan kalimat bukti persis dari pelapor untuk menghindari halusinasi model.</p>
              </div>
              <div className="p-4 rounded-2xl bg-slate-800/70 border border-slate-700/80 space-y-1">
                <span className="text-emerald-400 font-bold text-xs uppercase font-mono">Deteksi Sarkasme Kampus</span>
                <p className="text-xs text-slate-300">Mampu membedakan pujian palsu (contoh: "mantap betul pelayanannya wkwk") menjadi sentimen kecewa yang membutuhkan penanganan.</p>
              </div>
            </div>
          </div>

          <div className="lg:col-span-5 flex justify-center">
            <div className="relative rounded-2xl overflow-hidden border border-emerald-500/30 shadow-2xl shadow-emerald-500/10">
              <img
                src="/images/karma_core.jpg"
                alt="Modul 3D Inti Kecerdasan Buatan NLP KARMA"
                className="w-full h-auto object-cover max-w-sm rounded-2xl"
              />
              <div className="absolute bottom-3 left-3 right-3 bg-slate-950/80 backdrop-blur-md px-3 py-2 rounded-xl text-center text-[11px] font-mono text-emerald-300 border border-emerald-800/80">
                Core Architecture: Transformer + IndoBERT + LLM API
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 4. PERAN ADMIN & HUMAN-IN-THE-LOOP DENGAN ILUSTRASI 3D TRIASE             */}
        {/* ========================================================================= */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-5 order-2 lg:order-1 flex justify-center">
            <div className="relative rounded-2xl overflow-hidden border border-slate-200/90 shadow-xl shadow-slate-200/50">
              <img
                src="/images/karma_admin_triage.jpg"
                alt="Ilustrasi 3D Tim Admin Triase Kampus Menangani Keluhan"
                className="w-full h-auto object-cover max-w-md rounded-2xl"
              />
              <div className="absolute bottom-3 left-3 right-3 bg-white/90 backdrop-blur-md px-3 py-2 rounded-xl text-center text-[11px] font-semibold text-slate-800 border border-slate-200 shadow-sm">
                Petugas Kampus Meninjau & Menyetujui Solusi Resmi
              </div>
            </div>
          </div>

          <div className="lg:col-span-7 order-1 lg:order-2 space-y-5">
            <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-blue-50 text-blue-800 text-xs font-bold font-mono border border-blue-200">
              <IconUsers />
              <span>HUMAN-IN-THE-LOOP GOVERNANCE</span>
            </div>
            <h2 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-slate-900 leading-tight">
              Bukan AI Liar: Setiap Tanggapan Resmi Diverifikasi Manusia
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Kami memegang prinsip etika yang ketat. Sistem kecerdasan buatan hanya membantu menyusun draf dan mengelompokkan prioritas; seluruh keputusan resmi dan tindakan lapangan dipegang penuh oleh petugas kampus.
            </p>

            <div className="space-y-3 pt-2">
              <div className="flex items-start gap-3 p-3.5 rounded-2xl bg-white border border-slate-200/90 shadow-soft-sm">
                <span className="w-6 h-6 rounded-lg bg-rose-100 text-rose-700 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">🚨</span>
                <div>
                  <strong className="text-xs font-bold text-slate-900 block">Jalur Khusus Kasus Sensitif (KSJ)</strong>
                  <p className="text-xs text-slate-600 mt-0.5">
                    Laporan kekerasan atau perundungan <strong>tidak pernah dibalas secara otomatis</strong> oleh mesin demi menjaga etika dan keamanan pelapor.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3.5 rounded-2xl bg-white border border-slate-200/90 shadow-soft-sm">
                <span className="w-6 h-6 rounded-lg bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">✅</span>
                <div>
                  <strong className="text-xs font-bold text-slate-900 block">Audit Log & Override Transparan</strong>
                  <p className="text-xs text-slate-600 mt-0.5">
                    Admin dapat mengoreksi kategori dan prioritas kapan saja, dan setiap koreksi dicatat secara rapi dalam riwayat jejak audit sistem.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 5. 6 KATEGORI RESMI TAKSONOMI UNIVERSITAS                                */}
        {/* ========================================================================= */}
        <section className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 border-b border-slate-200 pb-4">
            <div>
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
                TAKSONOMI TERSTANDAR
              </span>
              <h2 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight mt-1">
                Cakupan Masalah yang Ditangani
              </h2>
            </div>
            <p className="text-xs text-slate-500 max-w-sm">
              Sistem secara otomatis mengarahkan keluhan ke unit yang relevan berdasarkan taksonomi berikut.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(CATEGORIES).map(([code, cat]) => {
              const icons = {
                AKD: '📚',
                FAS: '🏢',
                DSN: '👨‍🏫',
                ADM: '📑',
                KSJ: '🛡️',
                LLN: '💬',
              };
              return (
                <div
                  key={code}
                  className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 transition-all space-y-2 shadow-soft-sm hover:shadow-soft-md"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-2xl">{icons[code] || '📌'}</span>
                    <span className="font-mono text-xs font-black px-2.5 py-1 rounded bg-slate-100 text-slate-800">
                      {code}
                    </span>
                  </div>
                  <h3 className="text-sm font-bold text-slate-900">{cat.label}</h3>
                  <p className="text-xs text-slate-500 leading-relaxed">{cat.desc}</p>
                </div>
              );
            })}
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 6. CALL TO ACTION FINAL                                                   */}
        {/* ========================================================================= */}
        <section className="rounded-3xl bg-slate-900 text-white p-8 sm:p-12 text-center space-y-6 shadow-soft-lg">
          <div className="max-w-xl mx-auto space-y-3">
            <span className="text-xs font-mono uppercase text-emerald-400 font-bold tracking-wider">
              SUARAKAN KENDALAMU SEKARANG
            </span>
            <h2 className="text-3xl font-black tracking-tight text-white">
              Punya keluhan seputar kampus hari ini?
            </h2>
            <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">
              Jangan dipendam sendirian. Tulis masalahmu apa adanya sekarang—sistem KARMA memastikan suaramu didengar dan ditindaklanjuti.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 justify-center items-center">
            <Link to="/kirim">
              <Button size="lg" className="w-full sm:w-auto px-8 py-3.5">
                Tulis Keluhan Bebas Sekarang →
              </Button>
            </Link>
            <Link to="/status">
              <Button variant="secondary" size="lg" className="w-full sm:w-auto px-8 py-3.5 bg-slate-800 text-slate-200 hover:bg-slate-700 border-slate-700">
                Pantau Tiket Keluhan
              </Button>
            </Link>
          </div>
        </section>
      </div>
    </Layout>
  );
}
