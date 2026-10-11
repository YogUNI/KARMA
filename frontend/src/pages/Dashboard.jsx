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
import Card from '../components/Card';
import Button from '../components/Button';
import { LoadingState, ErrorState } from '../components/States';
import { CATEGORIES } from '../lib/constants';
import { api } from '../lib/api';

const CATEGORY_COLORS = {
  FAS: '#059669', // Emerald
  AKD: '#2563eb', // Blue
  DSN: '#d97706', // Amber
  ADM: '#7c3aed', // Purple
  KSJ: '#e11d48', // Rose
  LLN: '#64748b', // Slate
};

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [trends, setTrends] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError('');
    try {
      const [statsData, trendsData] = await Promise.all([
        api.getDashboardStats(),
        api.getTrends(8),
      ]);
      setStats(statsData);
      setTrends(trendsData);
    } catch (err) {
      setError(err.message || 'Gagal memuat data dashboard statistik.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Memuat metrik ringkasan & grafik tren..." />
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

  // Transformasi data series trends untuk Recharts
  const chartData = (trends?.weeks || []).map((week, idx) => {
    const row = { week };
    if (trends?.series) {
      Object.keys(trends.series).forEach((cat) => {
        row[cat] = trends.series[cat][idx] || 0;
      });
    }
    return row;
  });

  return (
    <AdminLayout>
      <div className="space-y-8 animate-in fade-in duration-300">
        {/* ============================================================== */}
        {/* EXECUTIVE BANNER & ACTION HEADER */}
        {/* ============================================================== */}
        <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-4 bg-white border border-slate-200/90 rounded-2xl p-5 sm:p-6 shadow-soft-xs">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="font-mono text-[10px] font-bold uppercase tracking-widest text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded">
                LIVE ACADEMIC TRIASE RADAR
              </span>
              <span className="text-slate-300 font-mono text-xs hidden sm:inline">•</span>
              <span className="text-slate-500 text-xs font-mono hidden sm:inline">
                Semester Ganjil 2026/2027
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-heading font-black text-slate-900 tracking-tight">
              Pusat Analitik &amp; Intelijen Aspirasi Civitas
            </h1>
            <p className="text-xs sm:text-sm text-slate-500 leading-relaxed max-w-2xl">
              Agregasi volume laporan mahasiswa secara riil, deteksi anomali fasilitas, evaluasi sentimen publik, dan efektivitas resolusi biro Universitas Mercu Buana.
            </p>
          </div>

          <div className="flex items-center gap-2.5 w-full sm:w-auto">
            <Link to="/admin/clusters" className="flex-1 sm:flex-initial">
              <Button variant="outline" size="sm" className="w-full gap-2 text-xs font-heading font-semibold border-slate-200 hover:bg-slate-50">
                <svg className="w-4 h-4 text-brand-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
                <span>Klaster Masalah (FR-23)</span>
              </Button>
            </Link>
            <Link to="/admin/inbox" className="flex-1 sm:flex-initial">
              <Button size="sm" className="w-full gap-2 text-xs font-heading font-bold bg-brand-900 hover:bg-brand-950 text-white shadow-soft-xs">
                <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
                <span>Kelola Inbox Triase</span>
                <span>→</span>
              </Button>
            </Link>
          </div>
        </div>

        {/* ============================================================== */}
        {/* 5 KARTU METRIK UTAMA BERGAYA ENTERPRISE DASHBOARD */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* Total Keluhan */}
          <div className="bg-white border border-slate-200/90 rounded-2xl p-5 shadow-soft-xs hover:border-slate-300 transition-all space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-bold text-slate-500 uppercase tracking-wider">
                Total Masuk
              </span>
              <span className="w-8 h-8 rounded-xl bg-slate-100 text-slate-700 flex items-center justify-center text-sm font-bold border border-slate-200/60">
                📑
              </span>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-black text-slate-900 tracking-tight font-mono">
                  {stats.total}
                </span>
                <span className="text-[10px] font-mono text-emerald-700 bg-emerald-50 px-1.5 py-0.2 rounded font-bold border border-emerald-200">
                  +100% Valid
                </span>
              </div>
              <p className="text-[11px] text-slate-400 mt-1 font-sans">
                Aspirasi mahasiswa terdata
              </p>
            </div>
          </div>

          {/* Keluhan Baru */}
          <div className="bg-white border border-blue-200/80 rounded-2xl p-5 shadow-soft-xs hover:border-blue-300 transition-all space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-bold text-blue-800 uppercase tracking-wider">
                Perlu Ditinjau
              </span>
              <span className="w-8 h-8 rounded-xl bg-blue-50 text-blue-700 flex items-center justify-center text-sm font-bold border border-blue-200/60">
                🆕
              </span>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-black text-blue-900 tracking-tight font-mono">
                  {stats.new}
                </span>
                <span className="text-[10px] font-mono text-blue-700 bg-blue-50 px-1.5 py-0.2 rounded font-bold border border-blue-200">
                  Antrean Baru
                </span>
              </div>
              <p className="text-[11px] text-blue-600/80 mt-1 font-sans">
                Belum didisposisi biro
              </p>
            </div>
          </div>

          {/* Prioritas Tinggi */}
          <div className="bg-white border border-amber-200/90 rounded-2xl p-5 shadow-soft-xs hover:border-amber-300 transition-all space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-bold text-amber-800 uppercase tracking-wider">
                Prioritas Tinggi
              </span>
              <span className="w-8 h-8 rounded-xl bg-amber-50 text-amber-800 flex items-center justify-center text-sm font-bold border border-amber-200/60">
                ⚡
              </span>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-black text-amber-900 tracking-tight font-mono">
                  {stats.high_priority}
                </span>
                <span className="text-[10px] font-mono text-amber-800 bg-amber-100/70 px-1.5 py-0.2 rounded font-bold border border-amber-300">
                  SLA &lt; 24 Jam
                </span>
              </div>
              <p className="text-[11px] text-amber-700/80 mt-1 font-sans">
                Butuh tindakan cepat
              </p>
            </div>
          </div>

          {/* Review Manual */}
          <div className="bg-white border border-purple-200/80 rounded-2xl p-5 shadow-soft-xs hover:border-purple-300 transition-all space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-bold text-purple-800 uppercase tracking-wider">
                Review Manual
              </span>
              <span className="w-8 h-8 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center text-sm font-bold border border-purple-200/60">
                👁️
              </span>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-black text-purple-900 tracking-tight font-mono">
                  {stats.needs_review}
                </span>
                <span className="text-[10px] font-mono text-purple-700 bg-purple-50 px-1.5 py-0.2 rounded font-bold border border-purple-200">
                  Anomali AI
                </span>
              </div>
              <p className="text-[11px] text-purple-600/80 mt-1 font-sans">
                Keyakinan model rendah
              </p>
            </div>
          </div>

          {/* Kasus Sensitif (KSJ) */}
          <div className="bg-white border border-rose-200 rounded-2xl p-5 shadow-soft-xs hover:border-rose-300 transition-all space-y-3 sm:col-span-2 lg:col-span-1">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-heading font-bold text-rose-800 uppercase tracking-wider">
                Sensitif (KSJ)
              </span>
              <span className="w-8 h-8 rounded-xl bg-rose-50 text-rose-700 flex items-center justify-center text-sm font-bold border border-rose-200/60">
                🛡️
              </span>
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-black text-rose-900 tracking-tight font-mono">
                  {stats.sensitive}
                </span>
                <span className="text-[10px] font-mono text-rose-800 bg-rose-100 px-1.5 py-0.2 rounded font-bold border border-rose-300">
                  Satgas PPKS
                </span>
              </div>
              <p className="text-[11px] text-rose-700/80 mt-1 font-sans">
                Jalur rahasia &amp; no auto-reply
              </p>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* GRAFIK TREN KELUHAN PER BIRO UMB (RECHARTS ENTERPRISE) */}
        {/* ============================================================== */}
        <div className="bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-7 shadow-soft-xs space-y-5">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 border-b border-slate-100 pb-4">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-base font-heading font-extrabold text-slate-900 tracking-tight">
                  Tren Akumulasi Laporan per Kategori Biro UMB
                </h2>
                <span className="text-[10px] font-mono text-slate-400 bg-slate-100 px-2 py-0.5 rounded border border-slate-200 hidden sm:inline">
                  TIME-SERIES
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Visualisasi frekuensi keluhan 8 minggu terakhir untuk mendeteksi lonjakan isu pada loket BAP, BSP, BAK, BIRMAWA, atau BTI.
              </p>
            </div>
            
            <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 p-1.5 rounded-xl text-xs">
              <span className="text-slate-500 px-2 font-medium">Periode:</span>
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

        {/* ============================================================== */}
        {/* EXECUTIVE INSIGHT & PROTOKOL AUDIT RESMI */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs space-y-3">
            <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
              <span className="w-7 h-7 rounded-lg bg-amber-100 text-amber-800 flex items-center justify-center text-sm font-bold">
                💡
              </span>
              <div>
                <h3 className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider">
                  Analisis Intelijen AI &amp; Anomali
                </h3>
                <span className="text-[10px] text-slate-400 font-mono">Biro Sarpras (BSP) &amp; Akademik (BAP)</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Kategori <strong>BSP (Sarana &amp; Prasarana Kampus Meruya)</strong> dan <strong>BAP (Registrasi SIA UMB)</strong> menunjukkan konsentrasi tertinggi. Disarankan pejabat biro terkait segera merespons tiket dengan SLA &lt; 24 jam untuk menjaga kepuasan civitas akademika.
            </p>
          </div>

          <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs space-y-3">
            <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
              <span className="w-7 h-7 rounded-lg bg-emerald-100 text-emerald-800 flex items-center justify-center text-sm font-bold">
                🛡️
              </span>
              <div>
                <h3 className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider">
                  Protokol Keamanan &amp; Audit Data PII
                </h3>
                <span className="text-[10px] text-slate-400 font-mono">ISO/IEC 27001 Standard Aligned</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Seluruh teks aduan mahasiswa yang masuk telah disanitasi secara deterministik oleh modul <code>masking.py</code>. Identitas NIM, email kampus, nomor telepon, dan nama dosen tidak pernah terekspos ke publik maupun LLM pihak ketiga.
            </p>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
}
