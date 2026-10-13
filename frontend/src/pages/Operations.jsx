import { useState, useEffect } from 'react';
import AdminLayout from '../components/AdminLayout';
import { useAuth } from '../lib/auth';
import {
  getMaintenanceState,
  setMaintenanceState,
  activateMaintenance,
  deactivateMaintenance,
  subscribeMaintenanceState,
  DEFAULT_MAINTENANCE_CONFIG
} from '../lib/maintenanceState';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts';

// Data simulasi telemetri lalu lintas 24 jam terakhir (ala Vercel Edge Analytics)
const HOURLY_TRAFFIC_DATA = [
  { time: '00:00', requests: 120, latency: 32 },
  { time: '02:00', requests: 45, latency: 28 },
  { time: '04:00', requests: 20, latency: 25 },
  { time: '06:00', requests: 85, latency: 30 },
  { time: '08:00', requests: 480, latency: 45 },
  { time: '10:00', requests: 890, latency: 54 },
  { time: '12:00', requests: 1040, latency: 58 },
  { time: '14:00', requests: 960, latency: 51 },
  { time: '16:00', requests: 780, latency: 46 },
  { time: '18:00', requests: 620, latency: 42 },
  { time: '20:00', requests: 510, latency: 39 },
  { time: '22:00', requests: 340, latency: 35 },
];

const TOP_VISITED_PATHS = [
  { path: '/kirim', label: 'Formulir Aspirasi & Proteksi PII', hits: 3420, percent: 46, status: '200 OK' },
  { path: '/status', label: 'Pelacakan Status & Lembar Disposisi', hits: 2310, percent: 31, status: '200 OK' },
  { path: '/', label: 'Beranda Aspirasi Kampus UMB', hits: 1190, percent: 16, status: '200 OK' },
  { path: '/portal-biro-umb', label: 'Gerbang Otoritas Biro (Secret Gate)', hits: 520, percent: 7, status: '200 OK' },
];

const MICROSERVICE_HEALTH = [
  { name: 'Database Supabase (PostgreSQL 15)', status: 'Optimal', latency: '12ms', uptime: '99.98%' },
  { name: 'NLP Model Engine (IndoBERT Fine-Tuned)', status: 'Siap Inferensi', latency: '140ms', uptime: '99.95%' },
  { name: 'Google Gemini Triase 1.5/2.0 API', status: 'Terhubung (DiskCache Aktif)', latency: '850ms', uptime: '99.90%' },
  { name: 'Memory & Session Cache', status: 'Optimal', latency: '2ms', uptime: '100%' },
];

export default function Operations() {
  const { adminUser } = useAuth();
  const [state, setState] = useState(getMaintenanceState());
  const [reasonInput, setReasonInput] = useState(state.reason);
  const [estimatedEndInput, setEstimatedEndInput] = useState(state.estimatedEnd);
  const [emergencyPhoneInput, setEmergencyPhoneInput] = useState(state.emergencyContact?.phone || '+62 811-9876-5432');
  const [emergencyEmailInput, setEmergencyEmailInput] = useState(state.emergencyContact?.email || 'ppks@mercubuana.ac.id');
  const [saveFeedback, setSaveFeedback] = useState('');
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [pendingAction, setPendingAction] = useState(null); // 'activate' | 'deactivate'
  const [activeTab, setActiveTab] = useState('telemetry'); // 'telemetry' | 'killswitch'

  useEffect(() => {
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setState(nextState);
      setReasonInput(nextState.reason);
      setEstimatedEndInput(nextState.estimatedEnd);
      setEmergencyPhoneInput(nextState.emergencyContact?.phone || '+62 811-9876-5432');
      setEmergencyEmailInput(nextState.emergencyContact?.email || 'ppks@mercubuana.ac.id');
    });
    return () => unsubscribe();
  }, []);

  const handleToggleSwitch = () => {
    if (state.isActive) {
      setPendingAction('deactivate');
    } else {
      setPendingAction('activate');
    }
    setShowConfirmModal(true);
  };

  const handleConfirmToggle = () => {
    if (pendingAction === 'activate') {
      const updated = activateMaintenance(
        reasonInput.trim() || DEFAULT_MAINTENANCE_CONFIG.reason,
        estimatedEndInput.trim() || DEFAULT_MAINTENANCE_CONFIG.estimatedEnd,
        adminUser?.email || 'super_admin@karma.ac.id'
      );
      setState(updated);
      setSaveFeedback('🚨 Mode Pemeliharaan Berhasil Diaktifkan! Seluruh portal mahasiswa dialihkan ke /maintenance.');
    } else {
      const updated = deactivateMaintenance();
      setState(updated);
      setSaveFeedback('✅ Server Berhasil Dihidupkan Kembali (ONLINE)! Seluruh portal publik kembali normal.');
    }
    setShowConfirmModal(false);
    setTimeout(() => setSaveFeedback(''), 5000);
  };

  const handleSaveConfig = (e) => {
    e.preventDefault();
    const updated = setMaintenanceState({
      reason: reasonInput.trim(),
      estimatedEnd: estimatedEndInput.trim(),
      emergencyContact: {
        label: 'Satgas PPKS UMB (Kasus Darurat/Sensitif)',
        phone: emergencyPhoneInput.trim(),
        email: emergencyEmailInput.trim()
      }
    });
    setState(updated);
    setSaveFeedback('💾 Maklumat Pemeliharaan Berhasil Disimpan & Tersinkronisasi ke Layar Mahasiswa.');
    setTimeout(() => setSaveFeedback(''), 4000);
  };

  return (
    <AdminLayout>
      <div className="space-y-7 animate-in fade-in duration-300">
        
        {/* ============================================================== */}
        {/* 1. TOP HEADER: TITLE & DUAL NAVIGATION SEGMENT                 */}
        {/* ============================================================== */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse" />
              <span className="text-[10px] font-mono font-bold tracking-widest text-slate-500 uppercase">
                MISSION CONTROL • SYSADMIN &amp; TRAFFIC TELEMETRY
              </span>
            </div>
            <h1 className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
              Pusat Kendali Operasional &amp; Telemetri Lalu Lintas
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 font-sans mt-0.5">
              Pemantauan performa server ala Vercel Edge dan sakelar darurat ketersediaan portal Universitas Mercu Buana.
            </p>
          </div>

          {/* Segmented Controller: Telemetri vs Kill-Switch */}
          <div className="flex items-center gap-2">
            <div className="flex items-center p-1 rounded-2xl bg-slate-100 border border-slate-200 text-xs font-heading font-bold">
              <button
                type="button"
                onClick={() => setActiveTab('telemetry')}
                className={`px-3.5 py-1.5 rounded-xl transition-all cursor-pointer ${
                  activeTab === 'telemetry'
                    ? 'bg-white text-slate-950 shadow-soft-xs font-extrabold'
                    : 'text-slate-600 hover:text-slate-950'
                }`}
              >
                📊 Telemetri Lalu Lintas
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('killswitch')}
                className={`px-3.5 py-1.5 rounded-xl transition-all cursor-pointer ${
                  activeTab === 'killswitch'
                    ? 'bg-white text-slate-950 shadow-soft-xs font-extrabold'
                    : 'text-slate-600 hover:text-slate-950'
                }`}
              >
                ⚡ Sakelar Server (Kill-Switch)
              </button>
            </div>

            <a
              href="/maintenance"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 px-3 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-800 text-xs font-heading font-bold border border-slate-300 transition-all shadow-2xs"
              title="Pratinjau tampilan mahasiswa saat perbaikan"
            >
              <span>Pratinjau /maintenance</span>
              <span>↗</span>
            </a>
          </div>
        </div>

        {/* Notifikasi Feedback Sukses Aksi */}
        {saveFeedback && (
          <div className="p-4 rounded-2xl bg-amber-50 border border-amber-300 text-amber-950 text-xs sm:text-sm font-heading font-bold flex items-center gap-3 animate-in zoom-in-95 duration-200 shadow-soft-xs">
            <span className="p-1 rounded-lg bg-amber-500 text-slate-950 shrink-0">⚡</span>
            <span>{saveFeedback}</span>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 1: TELEMETRI LALU LINTAS & ANALITIK SISTEM (VERCEL STYLE)  */}
        {/* ============================================================== */}
        {activeTab === 'telemetry' && (
          <div className="space-y-6 animate-in fade-in duration-300">
            
            {/* Kartu Metrik KPI (Edge Telemetry Overview) */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-2">
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 block">
                  Total Pageviews (24j)
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                    7.440
                  </span>
                  <span className="text-[11px] font-mono text-emerald-600 font-bold">↑ +14.2%</span>
                </div>
                <span className="text-[11px] text-slate-500 font-sans block">
                  Kunjungan civitas UMB
                </span>
              </div>

              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-2">
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 block">
                  Unique Visitors
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                    1.820
                  </span>
                  <span className="text-[11px] font-mono text-emerald-600 font-bold">↑ Mahasiswa</span>
                </div>
                <span className="text-[11px] text-slate-500 font-sans block">
                  IP / Perangkat terisolasi
                </span>
              </div>

              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-2">
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 block">
                  P95 Server Latency
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="font-heading font-black text-2xl sm:text-3xl text-emerald-600 tracking-tight">
                    42ms
                  </span>
                  <span className="text-[11px] font-mono text-slate-500">Fast Edge</span>
                </div>
                <span className="text-[11px] text-slate-500 font-sans block">
                  Waktu respons API &amp; DB
                </span>
              </div>

              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-2">
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 block">
                  Request Success Rate
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                    99.85%
                  </span>
                  <span className="text-[11px] font-mono text-emerald-600 font-bold">HTTP 200</span>
                </div>
                <span className="text-[11px] text-slate-500 font-sans block">
                  Stabilitas sistem optimal
                </span>
              </div>
            </div>

            {/* Grafik Area Interaktif 24 Jam: Permintaan & Latensi */}
            <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-100">
                <div>
                  <h3 className="font-heading font-bold text-base text-slate-900">
                    Beban Lalu Lintas &amp; Latensi Server (24 Jam Terakhir)
                  </h3>
                  <span className="text-xs text-slate-500">
                    Puncak aktivitas aspirasi mahasiswa tercatat di jam perkuliahan siang (10:00 - 14:00 WIB)
                  </span>
                </div>
                <div className="flex items-center gap-3 text-xs font-mono">
                  <span className="flex items-center gap-1.5 text-amber-700 font-medium">
                    <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
                    Permintaan Web (Req)
                  </span>
                  <span className="flex items-center gap-1.5 text-slate-600 font-medium">
                    <span className="w-2.5 h-2.5 rounded-full bg-slate-400" />
                    Latensi (ms)
                  </span>
                </div>
              </div>

              <div className="h-64 w-full pt-2">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={HOURLY_TRAFFIC_DATA}>
                    <defs>
                      <linearGradient id="trafficGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#f59e0b" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0f172a',
                        border: '1px solid #334155',
                        borderRadius: '12px',
                        color: '#f8fafc',
                        fontSize: '11px',
                        fontFamily: 'monospace'
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="requests"
                      name="Jumlah Permintaan"
                      stroke="#d97706"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#trafficGradient)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Rincian Jalur Terpopuler & Distribusi Civitas */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              
              {/* Jalur Halaman Paling Ramai (Top Visited Paths) */}
              <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-4">
                <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900 flex items-center justify-between">
                  <span>Halaman Paling Banyak Dikunjungi</span>
                  <span className="text-[10px] font-mono text-slate-400">STATUS HTTP</span>
                </h3>

                <div className="space-y-3 pt-1">
                  {TOP_VISITED_PATHS.map((item) => (
                    <div key={item.path} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200/70 space-y-1.5">
                      <div className="flex items-center justify-between text-xs font-heading">
                        <span className="font-mono font-bold text-slate-900 bg-white px-2 py-0.5 rounded-md border border-slate-200">
                          {item.path}
                        </span>
                        <span className="text-amber-800 font-mono font-bold text-[11px]">
                          {item.hits.toLocaleString()} req ({item.percent}%)
                        </span>
                      </div>
                      <div className="w-full h-1.5 rounded-full bg-slate-200 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-amber-500 transition-all duration-500"
                          style={{ width: `${item.percent}%` }}
                        />
                      </div>
                      <div className="flex items-center justify-between text-[10px] text-slate-500">
                        <span>{item.label}</span>
                        <span className="text-emerald-700 font-mono font-bold">{item.status}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Matriks Kesehatan Microservice Layanan */}
              <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-4">
                <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900 flex items-center justify-between">
                  <span>Status Kesehatan Microservice Platform</span>
                  <span className="inline-flex items-center gap-1.5 text-[10px] font-mono text-emerald-600 font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                    ALL SYSTEMS OPERATIONAL
                  </span>
                </h3>

                <div className="space-y-3 pt-1">
                  {MICROSERVICE_HEALTH.map((srv) => (
                    <div key={srv.name} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200/70 flex items-center justify-between gap-3">
                      <div>
                        <span className="font-heading font-bold text-xs text-slate-900 block">
                          {srv.name}
                        </span>
                        <span className="text-[10px] font-mono text-slate-500">
                          Latensi: {srv.latency} • Uptime: {srv.uptime}
                        </span>
                      </div>
                      <span className="px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 font-mono font-bold text-[10px] shrink-0">
                        {srv.status}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="p-3 rounded-2xl bg-amber-50 border border-amber-200 text-[11px] text-amber-900 font-sans leading-relaxed flex items-start gap-2">
                  <span className="text-amber-600 shrink-0">ℹ️</span>
                  <span>
                    Inferensi AI menggunakan disk-cache SHA-256 lokal untuk menghemat kuota token Gemini dan mempercepat waktu tanggap di bawah 2 detik.
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 2: SAKELAR SERVER MASTER & MAKLUMAT PEMELIHARAAN           */}
        {/* ============================================================== */}
        {activeTab === 'killswitch' && (
          <div className="space-y-6 animate-in fade-in duration-300">
            
            {/* The Master Kill-Switch Hero Card */}
            <div className={`rounded-3xl border transition-all duration-300 overflow-hidden shadow-soft-md ${
              state.isActive
                ? 'bg-gradient-to-br from-rose-950 via-slate-900 to-slate-950 border-rose-500/40 text-white'
                : 'bg-gradient-to-br from-slate-900 via-slate-950 to-brand-950 border-slate-800 text-white'
            }`}>
              <div className="p-6 sm:p-8 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                
                {/* Sisi Kiri: Status Indikator Radar & Deskripsi */}
                <div className="space-y-3 max-w-xl">
                  <div className="flex items-center gap-3">
                    <span className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono font-bold tracking-wider uppercase border ${
                      state.isActive
                        ? 'bg-rose-500/20 text-rose-300 border-rose-400/40'
                        : 'bg-emerald-500/20 text-emerald-300 border-emerald-400/40'
                    }`}>
                      <span className={`w-2 h-2 rounded-full animate-ping ${state.isActive ? 'bg-rose-400' : 'bg-emerald-400'}`} />
                      {state.isActive ? 'MAINTENANCE MODE • SERVER OFFLINE' : 'SISTEM ONLINE • FULL OPERATIONAL'}
                    </span>
                    <span className="text-[11px] font-mono text-slate-400 hidden sm:inline">
                      Gateway Guard Aktif
                    </span>
                  </div>

                  <h2 className="font-heading font-black text-2xl sm:text-3xl tracking-tight leading-snug">
                    {state.isActive ? (
                      <span className="text-rose-200">Server Ditutup Sementara untuk Mahasiswa</span>
                    ) : (
                      <span className="text-white">Portal Mahasiswa Berjalan Normal</span>
                    )}
                  </h2>

                  <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-sans">
                    {state.isActive ? (
                      <>Seluruh akses publik mahasiswa ke formulir keluhan dan lacak tiket sedang dialihkan ke halaman maklumat <strong>/maintenance</strong>. Tim KARMA dan staf biro tetap dapat login via pintu gerbang biro.</>
                    ) : (
                      <>Seluruh civitas akademika UMB dapat mengirimkan aspirasi, menerima resi digital, dan melacak disposisi tiket secara lancar tanpa hambatan.</>
                    )}
                  </p>

                  {state.activatedAt && (
                    <div className="text-[11px] font-mono text-slate-400 pt-1 flex items-center gap-2">
                      <span>Diaktifkan pada: {new Date(state.activatedAt).toLocaleString('id-ID')}</span>
                      <span>•</span>
                      <span>Oleh: {state.activatedBy}</span>
                    </div>
                  )}
                </div>

                {/* Sisi Kanan: Master Toggle Switch Tombol Raksasa */}
                <div className="flex flex-col items-start lg:items-end justify-center shrink-0 pt-2 lg:pt-0">
                  <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400 mb-2">
                    Sakelar Kendali Server (Master Switch):
                  </span>
                  <button
                    type="button"
                    onClick={handleToggleSwitch}
                    className={`group relative inline-flex items-center gap-4 px-6 sm:px-7 py-4 rounded-2xl font-heading font-extrabold text-sm sm:text-base tracking-tight transition-all duration-300 cursor-pointer shadow-soft-lg active:scale-98 ${
                      state.isActive
                        ? 'bg-rose-600 hover:bg-rose-500 text-white ring-4 ring-rose-500/30'
                        : 'bg-emerald-600 hover:bg-emerald-500 text-white ring-4 ring-emerald-500/30'
                    }`}
                  >
                    <div className={`w-6 h-6 rounded-xl flex items-center justify-center transition-transform group-hover:scale-110 ${
                      state.isActive ? 'bg-rose-800 text-white' : 'bg-emerald-800 text-white'
                    }`}>
                      {state.isActive ? '⚡' : '✓'}
                    </div>
                    <span>
                      {state.isActive ? 'Matikan Mode Maintenance (Go Online)' : 'Aktifkan Mode Maintenance (Kill-Switch)'}
                    </span>
                  </button>
                </div>
              </div>
            </div>

            {/* Maklumat Configuration Form */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              
              {/* Kolom Kiri: Form Konfigurasi Alasan & Durasi */}
              <div className="lg:col-span-2 bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-5">
                <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                  <div className="flex items-center gap-2.5">
                    <span className="w-8 h-8 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 flex items-center justify-center font-bold text-sm">
                      📝
                    </span>
                    <div>
                      <h3 className="font-heading font-bold text-base text-slate-900 leading-tight">
                        Pengaturan Pesan Maklumat Pemeliharaan
                      </h3>
                      <span className="text-[11px] text-slate-500 font-sans">
                        Informasi yang akan dibaca oleh mahasiswa saat mengakses website dalam mode perbaikan
                      </span>
                    </div>
                  </div>
                </div>

                <form onSubmit={handleSaveConfig} className="space-y-4">
                  <div>
                    <label className="block text-xs font-heading font-bold text-slate-800 mb-1.5">
                      Alasan Teknis Pemeliharaan (Ditampilkan ke Mahasiswa):
                    </label>
                    <textarea
                      rows={3}
                      value={reasonInput}
                      onChange={(e) => setReasonInput(e.target.value)}
                      placeholder="Contoh: Penyelarasan Klaster Model AI & Peningkatan Infrastruktur Triase Biro UMB..."
                      className="w-full p-3.5 rounded-xl border border-slate-300 text-xs sm:text-sm font-sans focus:outline-none focus:border-amber-500 focus:ring-2 focus:ring-amber-500/20 bg-slate-50/50"
                      required
                    />
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1.5">
                        Estimasi Waktu Selesai:
                      </label>
                      <input
                        type="text"
                        value={estimatedEndInput}
                        onChange={(e) => setEstimatedEndInput(e.target.value)}
                        placeholder="Contoh: 30 Menit Kedepan / Pukul 15:00 WIB"
                        className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-xs sm:text-sm font-sans focus:outline-none focus:border-amber-500 focus:ring-2 focus:ring-amber-500/20 bg-slate-50/50"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1.5">
                        Narahubung Darurat (Hotline PPKS):
                      </label>
                      <input
                        type="text"
                        value={emergencyPhoneInput}
                        onChange={(e) => setEmergencyPhoneInput(e.target.value)}
                        placeholder="+62 811-9876-5432"
                        className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-xs sm:text-sm font-mono focus:outline-none focus:border-amber-500 focus:ring-2 focus:ring-amber-500/20 bg-slate-50/50"
                        required
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-end pt-2">
                    <button
                      type="submit"
                      className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-heading font-bold text-xs shadow-soft-xs transition-all cursor-pointer"
                    >
                      <span>Simpan Perubahan Maklumat</span>
                      <span>→</span>
                    </button>
                  </div>
                </form>
              </div>

              {/* Kolom Kanan: Panduan Operasional & Protokol Pengendalian */}
              <div className="bg-slate-50 rounded-3xl p-6 sm:p-7 border border-slate-200/90 space-y-4">
                <h3 className="font-heading font-bold text-sm text-slate-900 flex items-center gap-2">
                  <span className="text-amber-600">🛡️</span>
                  <span>Protokol Pengendalian Platform</span>
                </h3>

                <div className="space-y-3 text-xs text-slate-600 font-sans leading-relaxed">
                  <div className="p-3 bg-white rounded-xl border border-slate-200">
                    <strong className="text-slate-900 block font-heading mb-0.5">1. Kapan Mode Ini Digunakan?</strong>
                    Saat migrasi skema database Supabase, update fine-tuning IndoBERT di GPU, atau perbaikan jaringan server kampus UMB.
                  </div>

                  <div className="p-3 bg-white rounded-xl border border-slate-200">
                    <strong className="text-slate-900 block font-heading mb-0.5">2. Jalur Bypass Staf Biro:</strong>
                    Staf 7 biro UMB tetap bisa memeriksa disposisi tiket dengan login melalui URL gerbang resmi ber-kunci: <code className="text-amber-800 bg-amber-50 px-1 py-0.5 rounded text-[10px]">/portal-biro-umb?auth_key=umb2026</code>.
                  </div>

                  <div className="p-3 bg-white rounded-xl border border-slate-200">
                    <strong className="text-slate-900 block font-heading mb-0.5">3. Kasus Sensitif PPKS:</strong>
                    Layanan konseling darurat PPKS tetap tercantum dengan nomor telepon resmi agar tidak ada laporan bahaya yang terhambat.
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL DIALOG KONFIRMASI KEAMANAN GANDA                         */}
        {/* ============================================================== */}
        {showConfirmModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/60 backdrop-blur-sm animate-in fade-in duration-200">
            <div className="bg-white rounded-3xl p-6 sm:p-7 max-w-md w-full border border-slate-200 shadow-2xl space-y-5 animate-in zoom-in-95">
              <div className="w-12 h-12 rounded-2xl flex items-center justify-center text-xl mx-auto sm:mx-0">
                {pendingAction === 'activate' ? '⚠️' : '🚀'}
              </div>

              <div className="space-y-2 text-center sm:text-left">
                <h3 className="font-heading font-black text-lg text-slate-950">
                  {pendingAction === 'activate'
                    ? 'Konfirmasi Pengaktifan Maintenance Mode'
                    : 'Konfirmasi Pengaktifan Kembali Server'}
                </h3>
                <p className="text-xs text-slate-600 leading-relaxed font-sans">
                  {pendingAction === 'activate'
                    ? 'Tindakan ini akan langsung mengalihkan seluruh mahasiswa yang membuka portal ke halaman pemeliharaan. Apakah Anda yakin?'
                    : 'Tindakan ini akan mengembalikan seluruh akses publik ke keadaan normal. Seluruh formulir aspirasi akan dapat diakses kembali.'}
                </p>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setShowConfirmModal(false)}
                  className="px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 font-heading font-bold text-xs hover:bg-slate-100 transition-all cursor-pointer"
                >
                  Batal
                </button>
                <button
                  type="button"
                  onClick={handleConfirmToggle}
                  className={`px-5 py-2.5 rounded-xl font-heading font-bold text-xs text-white transition-all cursor-pointer shadow-soft-xs ${
                    pendingAction === 'activate'
                      ? 'bg-rose-600 hover:bg-rose-700'
                      : 'bg-emerald-600 hover:bg-emerald-700'
                  }`}
                >
                  {pendingAction === 'activate' ? 'Ya, Kunci Server' : 'Ya, Buka Server (Online)'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
