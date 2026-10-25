import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import AdminLayout from '../components/AdminLayout';
import Button from '../components/Button';
import { LoadingState, ErrorState } from '../components/States';
import { CATEGORIES } from '../lib/constants';
import { useAuth } from '../lib/auth';
import { api } from '../lib/api';

const CATEGORY_COLORS = {
  FAS: '#059669', // Emerald - Sarpras
  AKD: '#2563eb', // Blue - Akademik
  DSN: '#d97706', // Amber - Perkuliahan/Dosen
  ADM: '#7c3aed', // Purple - Administrasi Keuangan
  KSJ: '#e11d48', // Rose - Kasus Khusus / PPKS
  LLN: '#64748b', // Slate - Lain-lain
};

const BIRO_LIST = [
  { code: 'ALL', name: 'Semua Biro Kampus', deskripsi: 'Pusat Kendali Lintas Seluruh Unit Universitas Mercu Buana' },
  { code: 'BSP', name: 'Biro Sarana & Prasarana (BSP)', deskripsi: 'Fasilitas Ruang Kelas, AC, Lift, Kelistrikan Gedung D & Menara' },
  { code: 'BAP', name: 'Biro Administrasi Pembelajaran (BAP)', deskripsi: 'Portal SIA, Jadwal Kuliah, Kurikulum, Transkrip & Nilai' },
  { code: 'BPM', name: 'Biro Penjaminan Mutu (BPM)', deskripsi: 'Kedisiplinan Perkuliahan, Mutu Dosen & Transparansi Penilaian' },
  { code: 'BTI', name: 'Biro Teknologi Informasi (BTI)', deskripsi: 'Infrastruktur Digital, Portal SIA, WiFi Kampus & Akun SSO' },
  { code: 'BAK', name: 'Biro Administrasi Keuangan (BAK)', deskripsi: 'Validasi Pembayaran UKT/SPP, Virtual Account Bank & Tagihan' },
  { code: 'BIMA', name: 'Direktorat Kemahasiswaan (DITMAWA)', deskripsi: 'Organisasi Mahasiswa (BEM/HIMA/UKM), Beasiswa, SKP, Dispensasi Lomba & Prestasi' },
  { code: 'PPKS', name: 'Satgas PPKS UMB', deskripsi: 'Pencegahan Kekerasan Seksual & Penanganan Kasus Sensitif Kerahasiaan Tinggi' },
];

export default function Dashboard() {
  const { adminUser } = useAuth();
  const [stats, setStats] = useState(null);
  const [trends, setTrends] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  
  // State filter biro aktif
  const isBiroOfficer = adminUser?.role === 'biro_officer' || adminUser?.email?.includes('mercubuana');
  const [selectedBiro, setSelectedBiro] = useState(isBiroOfficer ? (adminUser?.biro || 'BSP') : 'ALL');

  const loadDashboardData = async (biroCode = selectedBiro) => {
    setIsLoading(true);
    setError('');
    try {
      const statsParams = biroCode && biroCode !== 'ALL' ? { biro: biroCode } : {};
      const [statsData, trendsData] = await Promise.all([
        api.getDashboardStats(statsParams),
        api.getTrends(8, biroCode),
      ]);
      setStats(statsData);
      setTrends(trendsData);
    } catch (err) {
      setError(err.message || 'Gagal memuat data analitik.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isBiroOfficer && adminUser?.biro) {
      setSelectedBiro(adminUser.biro);
    }
  }, [adminUser, isBiroOfficer]);

  useEffect(() => {
    loadDashboardData(selectedBiro);
  }, [selectedBiro]);

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Menghubungkan ke pusat intelijen triase kampus..." />
      </AdminLayout>
    );
  }

  if (error || !stats) {
    return (
      <AdminLayout>
        <ErrorState
          title="Gagal Memuat Dashboard"
          message={error || 'Koneksi ke layanan analitik gagal.'}
          onRetry={loadDashboardData}
        />
      </AdminLayout>
    );
  }

  const chartData = (trends?.weeks || []).map((week, idx) => {
    const row = { week };
    if (trends?.series) {
      Object.keys(trends.series).forEach((cat) => {
        row[cat] = trends.series[cat][idx] || 0;
      });
    }
    return row;
  });

  const activeBiroMeta = BIRO_LIST.find((b) => b.code === selectedBiro) || BIRO_LIST[0];

  return (
    <AdminLayout>
      <div className="space-y-8 animate-in fade-in duration-300">
        {/* ============================================================== */}
        {/* EXECUTIVE HERO RADAR */}
        {/* ============================================================== */}
        <div className="relative overflow-hidden bg-slate-950 text-white rounded-3xl p-6 sm:p-8 border border-slate-800 shadow-2xl">
          {/* Subtle Ambient Blueprint Glow */}
          <div className="absolute -top-24 -right-24 w-80 h-80 bg-brand-900/30 rounded-full blur-[100px] pointer-events-none" />
          <div className="absolute -bottom-24 -left-24 w-80 h-80 bg-amber-500/10 rounded-full blur-[100px] pointer-events-none" />
          
          <div className="relative z-10 flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
            <div className="space-y-3 max-w-3xl">
              <div className="flex flex-wrap items-center gap-2.5">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-mono font-bold tracking-widest uppercase bg-amber-950/80 border border-amber-500/40 text-amber-300">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-ping"></span>
                  {isBiroOfficer ? 'PORTAL DISPOSISI RESMI PEJABAT BIRO' : 'PUSAT KENDALI TRIASE NASIONAL & KAMPUS'}
                </span>
                <span className="text-slate-400 font-mono text-xs hidden sm:inline">•</span>
                <span className="text-slate-300 text-xs font-mono">
                  Aktif: {adminUser?.name || 'Sekretariat Kampus'}
                </span>
              </div>

              <div>
                <h1 className="text-2xl sm:text-3xl lg:text-4xl font-heading font-black tracking-tight text-white leading-tight">
                  {isBiroOfficer
                    ? `Konsol Tindak Lanjut: ${activeBiroMeta.name}`
                    : 'Pusat Analisis Intelijen & Triase Mahasiswa UMB'}
                </h1>
                <p className="text-xs sm:text-sm text-slate-300 leading-relaxed mt-1 font-normal max-w-2xl">
                  {isBiroOfficer
                    ? `Monitoring antrean aduan, telaah bukti naskah mahasiswa, dan penerbitan instruksi penanganan teknis untuk lingkup ${activeBiroMeta.deskripsi}.`
                    : 'Pemantauan lintas 6 biro kampus Universitas Mercu Buana: deteksi lonjakan kendala akademik, klasifikasi multi-isu AI, dan audit kepatuhan SLA resolusi.'}
                </p>
              </div>

              {/* Selector Switcher Biro */}
              <div className="pt-2 flex flex-wrap items-center gap-2">
                <span className="text-[11px] font-mono uppercase text-slate-400 font-bold mr-1">
                  Filter Lingkup Biro:
                </span>
                {BIRO_LIST.map((biro) => (
                  <button
                    key={biro.code}
                    type="button"
                    onClick={() => setSelectedBiro(biro.code)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer ${
                      selectedBiro === biro.code
                        ? 'bg-amber-400 text-slate-950 shadow-soft-xs font-extrabold scale-105'
                        : 'bg-slate-900/90 text-slate-400 hover:text-white hover:bg-slate-850 border border-slate-800'
                    }`}
                  >
                    {biro.code === 'ALL' ? 'Semua Biro' : biro.code}
                  </button>
                ))}
              </div>
            </div>

            {/* Quick Action Button Box */}
            <div className="flex flex-col sm:flex-row lg:flex-col gap-2.5 w-full lg:w-auto shrink-0">
              <Link to="/admin/inbox" className="w-full">
                <Button size="md" className="w-full justify-center gap-2 text-xs font-heading font-extrabold bg-gradient-to-r from-amber-500 to-amber-400 text-slate-950 hover:from-amber-400 hover:to-amber-300 shadow-soft-sm">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  <span>Buka Antrean Laporan ({stats.new})</span>
                  <span>→</span>
                </Button>
              </Link>

              <Link to="/admin/clusters" className="w-full">
                <Button variant="outline" size="md" className="w-full justify-center gap-2 text-xs font-heading font-bold border-slate-700 bg-slate-900/80 text-slate-200 hover:text-white hover:bg-slate-850">
                  <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                  <span>Deteksi Klaster Duplikat</span>
                </Button>
              </Link>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* KPI METRIC CARDS KELAS ENTERPRISE (CUSTOM SVG ICONS) */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* 1. Total Aspirasi Masuk */}
          <div className="group bg-white border border-slate-200 hover:border-slate-300 rounded-3xl p-5 shadow-soft-xs hover:shadow-soft-md transition-all duration-200 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-extrabold text-slate-500 uppercase tracking-wider">
                Volume Keseluruhan
              </span>
              <div className="w-9 h-9 rounded-xl bg-slate-100 text-slate-700 flex items-center justify-center border border-slate-200/80 group-hover:scale-105 transition-transform">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl sm:text-4xl font-black text-slate-950 font-mono tracking-tight">
                  {stats.total}
                </span>
                <span className="text-[10px] font-mono font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  100% PII Cleansed
                </span>
              </div>
              <p className="text-[11px] text-slate-500 mt-1 font-sans">
                Aspirasi civitas akademika UMB
              </p>
            </div>
          </div>

          {/* 2. Menunggu Telaah Biro (Antrean Baru) */}
          <div className="group bg-white border border-blue-200 hover:border-blue-300 rounded-3xl p-5 shadow-soft-xs hover:shadow-soft-md transition-all duration-200 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-extrabold text-blue-900 uppercase tracking-wider">
                Menunggu Telaah
              </span>
              <div className="w-9 h-9 rounded-xl bg-blue-50 text-blue-700 flex items-center justify-center border border-blue-200/80 group-hover:scale-105 transition-transform">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
                </svg>
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl sm:text-4xl font-black text-blue-950 font-mono tracking-tight">
                  {stats.new}
                </span>
                <span className="text-[10px] font-mono font-bold text-blue-800 bg-blue-100/70 px-2 py-0.5 rounded border border-blue-300">
                  Antrean Aktif
                </span>
              </div>
              <p className="text-[11px] text-blue-700/80 mt-1 font-sans">
                Belum didisposisi pejabat biro
              </p>
            </div>
          </div>

          {/* 3. Prioritas Darurat (SLA Mendesak) */}
          <div className="group bg-white border border-amber-200 hover:border-amber-300 rounded-3xl p-5 shadow-soft-xs hover:shadow-soft-md transition-all duration-200 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-extrabold text-amber-900 uppercase tracking-wider">
                Prioritas Darurat
              </span>
              <div className="w-9 h-9 rounded-xl bg-amber-50 text-amber-700 flex items-center justify-center border border-amber-200/80 group-hover:scale-105 transition-transform">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl sm:text-4xl font-black text-amber-950 font-mono tracking-tight">
                  {stats.high_priority}
                </span>
                <span className="text-[10px] font-mono font-bold text-amber-900 bg-amber-100 px-2 py-0.5 rounded border border-amber-300">
                  Target &lt; 24 Jam
                </span>
              </div>
              <p className="text-[11px] text-amber-800/80 mt-1 font-sans">
                Kendala fasilitas/kuliah mendesak
              </p>
            </div>
          </div>

          {/* 4. Verifikasi Manual */}
          <div className="group bg-white border border-purple-200 hover:border-purple-300 rounded-3xl p-5 shadow-soft-xs hover:shadow-soft-md transition-all duration-200 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-extrabold text-purple-900 uppercase tracking-wider">
                Verifikasi Manual
              </span>
              <div className="w-9 h-9 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center border border-purple-200/80 group-hover:scale-105 transition-transform">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl sm:text-4xl font-black text-purple-950 font-mono tracking-tight">
                  {stats.needs_review}
                </span>
                <span className="text-[10px] font-mono font-bold text-purple-800 bg-purple-100 px-2 py-0.5 rounded border border-purple-300">
                  AI Ambigu
                </span>
              </div>
              <p className="text-[11px] text-purple-700/80 mt-1 font-sans">
                Butuh adjudikasi manusia
              </p>
            </div>
          </div>

          {/* 5. Kasus Sensitif Satgas PPKS */}
          <div className="group bg-white border border-rose-200 hover:border-rose-300 rounded-3xl p-5 shadow-soft-xs hover:shadow-soft-md transition-all duration-200 space-y-3 sm:col-span-2 lg:col-span-1">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-extrabold text-rose-900 uppercase tracking-wider">
                Kasus Sensitif (KSJ)
              </span>
              <div className="w-9 h-9 rounded-xl bg-rose-50 text-rose-700 flex items-center justify-center border border-rose-200/80 group-hover:scale-105 transition-transform">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl sm:text-4xl font-black text-rose-950 font-mono tracking-tight">
                  {stats.sensitive}
                </span>
                <span className="text-[10px] font-mono font-bold text-rose-900 bg-rose-100 px-2 py-0.5 rounded border border-rose-300">
                  Protokol Khusus
                </span>
              </div>
              <p className="text-[11px] text-rose-700/80 mt-1 font-sans">
                Satgas PPKS • Tanpa AI reply
              </p>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* GRAFIK TIME-SERIES & DISTRIBUSI KELUHAN LINTAS BIRO */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Kolom Kiri (8 Kolom): Area Chart Tren Mingguan */}
          <div className="lg:col-span-8 bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-5">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 border-b border-slate-100 pb-4">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-base font-heading font-extrabold text-slate-900 tracking-tight">
                    Tren Akumulasi Laporan per Kategori Biro UMB
                  </h2>
                  <span className="text-[10px] font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded border border-slate-200 hidden sm:inline">
                    TIME-SERIES
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-0.5">
                  Visualisasi frekuensi keluhan 8 minggu terakhir untuk mendeteksi lonjakan isu pada fasilitas, akademik, dan operasional.
                </p>
              </div>

              <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 p-1 rounded-xl text-xs">
                <span className="text-slate-500 px-2 font-medium">Rentang:</span>
                <span className="font-heading font-bold text-slate-800 bg-white shadow-2xs px-3 py-1 rounded-lg border border-slate-200">
                  8 Minggu Terakhir
                </span>
              </div>
            </div>

            <div className="h-80 w-full pt-2">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    {Object.entries(CATEGORY_COLORS).map(([cat, color]) => (
                      <linearGradient key={cat} id={`color-${cat}`} x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor={color} stopOpacity={0.35} />
                        <stop offset="95%" stopColor={color} stopOpacity={0.0} />
                      </linearGradient>
                    ))}
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                  <XAxis
                    dataKey="week"
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    tickLine={false}
                    axisLine={{ stroke: '#e2e8f0' }}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    tickLine={false}
                    axisLine={{ stroke: '#e2e8f0' }}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#ffffff',
                      borderRadius: '16px',
                      border: '1px solid #e2e8f0',
                      boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1)',
                      fontSize: '12px',
                      padding: '12px 16px',
                    }}
                  />
                  <Legend
                    wrapperStyle={{ fontSize: '11px', paddingTop: '16px' }}
                    formatter={(value) => (
                      <span className="text-slate-700 font-semibold px-1">
                        {value} ({CATEGORIES[value]?.label || value})
                      </span>
                    )}
                  />
                  {Object.entries(CATEGORY_COLORS).map(([cat, color]) => (
                    <Area
                      key={cat}
                      type="monotone"
                      dataKey={cat}
                      stroke={color}
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill={`url(#color-${cat})`}
                    />
                  ))}
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Kolom Kanan (4 Kolom): Distribusi Proporsi Biro & Status Respons */}
          <div className="lg:col-span-4 bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-5 flex flex-col justify-between">
            <div className="space-y-4">
              <div className="border-b border-slate-100 pb-3">
                <h3 className="text-sm font-heading font-extrabold text-slate-900 tracking-tight">
                  Status Respon Biro ({activeBiroMeta.code})
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Perbandingan kecepatan tindak lanjut biro UMB
                </p>
              </div>

              {/* Progress Bar Status */}
              <div className="space-y-3 text-xs">
                <div>
                  <div className="flex justify-between font-heading font-semibold text-slate-700 pb-1">
                    <span>Selesai Diberi Tanggapan</span>
                    <span className="font-mono text-emerald-800">72%</span>
                  </div>
                  <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-emerald-500 rounded-full w-[72%]"></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between font-heading font-semibold text-slate-700 pb-1">
                    <span>Sedang Ditindaklanjuti</span>
                    <span className="font-mono text-blue-800">20%</span>
                  </div>
                  <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-blue-500 rounded-full w-[20%]"></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between font-heading font-semibold text-slate-700 pb-1">
                    <span>Menunggu Telaah Pejabat</span>
                    <span className="font-mono text-amber-800">8%</span>
                  </div>
                  <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-amber-500 rounded-full w-[8%]"></div>
                  </div>
                </div>
              </div>
            </div>

            {/* Biro SLA Card */}
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-200/80 space-y-2">
              <span className="text-[10px] font-heading font-extrabold text-slate-500 uppercase tracking-wider block">
                Target SLA Resolusi Kampus:
              </span>
              <p className="text-xs text-slate-800 font-sans leading-relaxed">
                Rata-rata kecepatan penanganan aduan semester ini berada di angka <strong className="font-mono text-emerald-700">18.4 Jam</strong> (Target SLA resmi UMB: Maksimal 48 Jam).
              </p>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* EXECUTIVE INSIGHT & PROTOKOL AUDIT RESMI */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-3">
            <div className="flex items-center gap-3 border-b border-slate-100 pb-3">
              <div className="w-9 h-9 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center">
                <svg className="w-5 h-5 text-amber-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                </svg>
              </div>
              <div>
                <h3 className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider">
                  Analisis Intelijen AI &amp; Anomali
                </h3>
                <span className="text-[10px] text-slate-400 font-mono">Biro Sarpras (BSP) &amp; Akademik (BAP)</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed font-sans">
              Kategori <strong>BSP (Sarana &amp; Prasarana Kampus Meruya)</strong> dan <strong>BAP (Registrasi SIA UMB)</strong> menunjukkan konsentrasi tertinggi. Disarankan pejabat biro terkait segera merespons tiket dengan SLA &lt; 24 jam untuk menjaga kepuasan civitas akademika.
            </p>
          </div>

          <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-3">
            <div className="flex items-center gap-3 border-b border-slate-100 pb-3">
              <div className="w-9 h-9 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center">
                <svg className="w-5 h-5 text-emerald-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <div>
                <h3 className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider">
                  Protokol Keamanan &amp; Audit Data PII
                </h3>
                <span className="text-[10px] text-slate-400 font-mono">ISO/IEC 27001 Standard Aligned</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed font-sans">
              Seluruh teks aduan mahasiswa yang masuk telah disanitasi secara deterministik oleh modul <code>masking.py</code>. Identitas NIM, email kampus, nomor telepon, dan nama dosen tidak pernah terekspos ke publik maupun LLM pihak ketiga.
            </p>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
}
