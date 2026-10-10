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
      <div className="space-y-8">
        {/* Header Dashboard */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <h1 className="text-2xl font-black text-slate-900 tracking-tight">
              Dashboard Analitik & Tren Keluhan
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Pantau volume keluhan masuk, deteksi lonjakan kategori fasilitas/akademik, dan status eskalasi.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link to="/admin/clusters">
              <Button variant="outline" size="sm" className="gap-1.5">
                <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
                Klaster Masalah (FR-23)
              </Button>
            </Link>
            <Link to="/admin/inbox">
              <Button size="sm" className="gap-1.5">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
                Buka Inbox Triase
              </Button>
            </Link>
          </div>
        </div>

        {/* 5 Kartu Metrik Utama (FR-24) */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
          {/* Total Keluhan */}
          <Card className="p-4 bg-gradient-to-br from-white to-slate-50 border-slate-200">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total Laporan</span>
              <span className="w-7 h-7 rounded-lg bg-slate-100 text-slate-600 flex items-center justify-center text-sm font-bold">
                📑
              </span>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-black text-slate-900 tracking-tight font-mono">{stats.total}</span>
              <span className="text-[10px] text-slate-400 font-medium">terdata</span>
            </div>
          </Card>

          {/* Keluhan Baru */}
          <Card className="p-4 bg-gradient-to-br from-white to-blue-50/30 border-blue-200/80">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-blue-700 uppercase tracking-wider">Perlu Ditinjau</span>
              <span className="w-7 h-7 rounded-lg bg-blue-100 text-blue-700 flex items-center justify-center text-sm font-bold">
                🆕
              </span>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-black text-blue-900 tracking-tight font-mono">{stats.new}</span>
              <span className="text-[10px] text-blue-600 font-medium">status baru</span>
            </div>
          </Card>

          {/* Prioritas Tinggi */}
          <Card className="p-4 bg-gradient-to-br from-white to-amber-50/40 border-amber-200/90">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-amber-800 uppercase tracking-wider">Prioritas Tinggi</span>
              <span className="w-7 h-7 rounded-lg bg-amber-100 text-amber-800 flex items-center justify-center text-sm font-bold">
                ⚡
              </span>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-black text-amber-900 tracking-tight font-mono">{stats.high_priority}</span>
              <span className="text-[10px] text-amber-700 font-medium">butuh cepat</span>
            </div>
          </Card>

          {/* Perlu Review Manual */}
          <Card className="p-4 bg-gradient-to-br from-white to-purple-50/30 border-purple-200/80">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-purple-700 uppercase tracking-wider">Review Manual</span>
              <span className="w-7 h-7 rounded-lg bg-purple-100 text-purple-700 flex items-center justify-center text-sm font-bold">
                👁️
              </span>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-black text-purple-900 tracking-tight font-mono">{stats.needs_review}</span>
              <span className="text-[10px] text-purple-600 font-medium">anomali/ragu</span>
            </div>
          </Card>

          {/* Kasus Sensitif (KSJ) */}
          <Card className="p-4 bg-gradient-to-br from-white to-rose-50/40 border-rose-200 col-span-2 sm:col-span-1">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-rose-800 uppercase tracking-wider">Sensitif (KSJ)</span>
              <span className="w-7 h-7 rounded-lg bg-rose-100 text-rose-700 flex items-center justify-center text-sm font-bold">
                🛡️
              </span>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-3xl font-black text-rose-900 tracking-tight font-mono">{stats.sensitive}</span>
              <span className="text-[10px] text-rose-700 font-medium">jalur khusus</span>
            </div>
          </Card>
        </div>

        {/* Grafik Tren Keluhan per Minggu (FR-24 Recharts AreaChart) */}
        <Card className="p-6 space-y-4">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 border-b border-slate-100 pb-4">
            <div>
              <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
                </svg>
                Tren Frekuensi Keluhan Berdasarkan Kategori (8 Minggu Terakhir)
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Grafik akumulasi mingguan untuk mendeteksi lonjakan isu fasilitas atau kalender akademik.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-semibold text-slate-400">Rentang Waktu:</span>
              <span className="text-xs font-bold bg-slate-100 text-slate-700 px-2.5 py-1 rounded-lg border border-slate-200">
                8 Minggu Terakhir
              </span>
            </div>
          </div>

          <div className="h-72 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  {Object.entries(CATEGORY_COLORS).map(([cat, color]) => (
                    <linearGradient key={cat} id={`color-${cat}`} x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={color} stopOpacity={0.4} />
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
                    borderRadius: '12px',
                    border: '1px solid #e2e8f0',
                    boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                    fontSize: '12px',
                  }}
                />
                <Legend
                  wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }}
                  formatter={(value) => (
                    <span className="text-slate-700 font-semibold">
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
                    strokeWidth={2}
                    fillOpacity={1}
                    fill={`url(#color-${cat})`}
                  />
                ))}
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {/* Ringkasan Insight & Panduan Operasional */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card className="p-6 space-y-3">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-800 uppercase tracking-wider border-b border-slate-100 pb-2">
              <span>💡</span>
              <span>Insight Kategori Terbanyak</span>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Kategori <strong>FAS (Fasilitas & Sarana Prasarana)</strong> menunjukkan tren volume tertinggi secara konsisten. Disarankan bagi biro sarana untuk melakukan inspeksi rutin mingguan terutama pada ruangan kelas dan fasilitas pendingin AC.
            </p>
          </Card>

          <Card className="p-6 space-y-3">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-800 uppercase tracking-wider border-b border-slate-100 pb-2">
              <span>🛡️</span>
              <span>Protokol Perlindungan Privasi (PII)</span>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Semua teks keluhan yang dianalisis oleh AI telah disaring dari nama orang, NIM, email, nomor ponsel, dan nomor ruangan melalui pipeline masking terenkripsi sebelum disimpan ke dalam database.
            </p>
          </Card>
        </div>
      </div>
    </AdminLayout>
  );
}
