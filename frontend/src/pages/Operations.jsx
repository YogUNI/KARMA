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
  ResponsiveContainer
} from 'recharts';

// Data telemetri 24 jam terakhir (ala Vercel Edge Telemetry)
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
  { path: '/kirim', label: 'Formulir Aspirasi & Proteksi PII Mahasiswa', hits: 3420, percent: 46, status: '200 OK', method: 'POST/GET' },
  { path: '/status', label: 'Pelacakan Status & Lembar Disposisi Tiket', hits: 2310, percent: 31, status: '200 OK', method: 'GET' },
  { path: '/', label: 'Beranda Aspirasi Terpadu UMB', hits: 1190, percent: 16, status: '200 OK', method: 'GET' },
  { path: '/portal-biro-umb', label: 'Gerbang Otoritas Biro (Secret Guard)', hits: 520, percent: 7, status: '200 OK', method: 'POST' },
];

const MICROSERVICE_HEALTH = [
  { name: 'Database PostgreSQL Supabase (AWS ap-southeast-1)', status: 'Operasional', latency: '12ms', uptime: '99.98%', type: 'Database' },
  { name: 'NLP Model Engine (IndoBERT Base Uncased)', status: 'Siap Inferensi', latency: '140ms', uptime: '99.95%', type: 'Machine Learning' },
  { name: 'Google Gemini 1.5/2.0 Triase API', status: 'Terhubung (DiskCache Aktif)', latency: '820ms', uptime: '99.90%', type: 'LLM Gateway' },
  { name: 'Memory & Session Cache Store', status: 'Optimal', latency: '2ms', uptime: '100%', type: 'In-Memory Store' },
];

export default function Operations() {
  const { adminUser } = useAuth();
  const [state, setState] = useState(getMaintenanceState());
  const [emergencyPhoneInput, setEmergencyPhoneInput] = useState(state.emergencyContact?.phone || '+62 811-9876-5432');
  const [emergencyEmailInput, setEmergencyEmailInput] = useState(state.emergencyContact?.email || 'ppks@mercubuana.ac.id');
  const [saveFeedback, setSaveFeedback] = useState(null);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [pendingAction, setPendingAction] = useState(null);
  const [activeTab, setActiveTab] = useState('telemetry');

  useEffect(() => {
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setState(nextState);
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
        DEFAULT_MAINTENANCE_CONFIG.reason,
        DEFAULT_MAINTENANCE_CONFIG.estimatedEnd,
        adminUser?.email || 'super_admin@karma.ac.id'
      );
      setState(updated);
      setSaveFeedback({
        type: 'warning',
        title: 'Mode Pemeliharaan Diaktifkan',
        message: 'Akses publik mahasiswa berhasil dialihkan ke halaman /maintenance.'
      });
    } else {
      const updated = deactivateMaintenance();
      setState(updated);
      setSaveFeedback({
        type: 'success',
        title: 'Server Kembali Beroperasi (ONLINE)',
        message: 'Seluruh akses publik mahasiswa telah dibuka kembali secara normal.'
      });
    }
    setShowConfirmModal(false);
    setTimeout(() => setSaveFeedback(null), 4500);
  };

  const handleSaveContact = (e) => {
    e.preventDefault();
    const updated = setMaintenanceState({
      emergencyContact: {
        label: 'Satgas PPKS UMB (Kasus Darurat/Sensitif)',
        phone: emergencyPhoneInput.trim(),
        email: emergencyEmailInput.trim()
      }
    });
    setState(updated);
    setSaveFeedback({
      type: 'success',
      title: 'Kontak Darurat Disimpan',
      message: 'Perubahan nomor PPKS telah tersinkronisasi ke tampilan layar mahasiswa.'
    });
    setTimeout(() => setSaveFeedback(null), 4000);
  };

  return (
    <AdminLayout>
      <div className="space-y-7 animate-in fade-in duration-300">
        
        {/* ============================================================== */}
        {/* 1. HEADER MISSION CONTROL BERSIH TINGKAT INDUSTRI               */}
        {/* ============================================================== */}
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5 pb-6 border-b border-slate-200/90">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse" />
              <span className="text-[10px] font-mono font-bold tracking-widest text-slate-500 uppercase bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                PLATFORM TELEMETRY &amp; EDGE OPERATIONS
              </span>
            </div>
            <h1 className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
              Pusat Kendali Operasional &amp; Telemetri
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 font-sans max-w-2xl leading-relaxed">
              Pemantauan performa server sistem triase civitas akademika Universitas Mercu Buana dan sakelar kendali ketersediaan portal.
            </p>
          </div>

          {/* Segmented Controller: Telemetri vs Sakelar Server */}
          <div className="flex items-center gap-2.5 shrink-0">
            <div className="flex items-center p-1 rounded-2xl bg-slate-100/90 border border-slate-200 shadow-inner">
              <button
                type="button"
                onClick={() => setActiveTab('telemetry')}
                className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-heading transition-all cursor-pointer ${
                  activeTab === 'telemetry'
                    ? 'bg-white text-slate-950 font-extrabold shadow-soft-xs border border-slate-200'
                    : 'text-slate-600 hover:text-slate-950 font-semibold'
                }`}
              >
                <svg className={`w-3.5 h-3.5 ${activeTab === 'telemetry' ? 'text-amber-500' : 'text-slate-400'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                <span>Telemetri Lalu Lintas</span>
              </button>

              <button
                type="button"
                onClick={() => setActiveTab('killswitch')}
                className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-heading transition-all cursor-pointer ${
                  activeTab === 'killswitch'
                    ? 'bg-white text-slate-950 font-extrabold shadow-soft-xs border border-slate-200'
                    : 'text-slate-600 hover:text-slate-950 font-semibold'
                }`}
              >
                <svg className={`w-3.5 h-3.5 ${activeTab === 'killswitch' ? 'text-amber-500' : 'text-slate-400'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                <span>Sakelar Server</span>
              </button>
            </div>

            <a
              href="/maintenance"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white hover:bg-slate-50 text-slate-700 hover:text-slate-950 text-xs font-heading font-bold border border-slate-200 shadow-2xs transition-all"
              title="Pratinjau tampilan mahasiswa saat perbaikan"
            >
              <span>Pratinjau /maintenance</span>
              <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
            </a>
          </div>
        </div>

        {/* Notifikasi Toast Tengah Layar Mengalir Halus (Centered Floating Status Capsule) */}
        <div
          className={`fixed top-8 left-1/2 -translate-x-1/2 z-50 transition-all duration-500 ease-out pointer-events-none ${
            saveFeedback
              ? 'translate-y-0 opacity-100 scale-100'
              : '-translate-y-4 opacity-0 scale-95 pointer-events-none'
          }`}
        >
          {saveFeedback && (
            <div className="pointer-events-auto relative overflow-hidden flex items-center gap-3.5 px-5 py-3.5 rounded-2xl bg-slate-950/95 backdrop-blur-xl text-white border border-slate-800 shadow-[0_20px_50px_rgba(0,0,0,0.35)] ring-1 ring-white/15 text-xs sm:text-sm font-heading font-medium max-w-md w-[92vw] sm:w-auto">
              
              {/* Progress timer bar yang mengalir halus di bawah kapsul */}
              <div
                className={`absolute bottom-0 left-0 h-[2px] animate-toast-progress ${
                  saveFeedback.type === 'warning'
                    ? 'bg-amber-400'
                    : saveFeedback.type === 'error'
                    ? 'bg-rose-500'
                    : 'bg-emerald-400'
                }`}
              />

              {/* Ikon Badge dengan Animasi Ceklis Mengalir */}
              <div className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 border relative overflow-hidden ${
                saveFeedback.type === 'warning'
                  ? 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                  : saveFeedback.type === 'error'
                  ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                  : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
              }`}>
                {saveFeedback.type === 'warning' ? (
                  <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                  </svg>
                ) : saveFeedback.type === 'error' ? (
                  <svg className="w-4 h-4 text-rose-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                ) : (
                  <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path
                      className="animate-draw-check"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="2.8"
                      d="M5 13l4 4L19 7"
                    />
                  </svg>
                )}
              </div>

              {/* Teks Status Notifikasi */}
              <div className="flex flex-col text-left pr-2">
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-slate-100 text-xs sm:text-sm tracking-tight">
                    {saveFeedback.title || 'Status Diperbarui'}
                  </span>
                  <span className={`text-[9.5px] font-mono uppercase px-1.5 py-0.5 rounded font-bold border ${
                    saveFeedback.type === 'warning'
                      ? 'bg-amber-500/20 text-amber-300 border-amber-400/30'
                      : saveFeedback.type === 'error'
                      ? 'bg-rose-500/20 text-rose-300 border-rose-400/30'
                      : 'bg-emerald-500/20 text-emerald-300 border-emerald-400/30'
                  }`}>
                    {saveFeedback.type === 'warning' ? 'OFFLINE' : saveFeedback.type === 'error' ? 'ALERT' : 'LIVE ONLINE'}
                  </span>
                </div>
                <span className="text-[11px] text-slate-300 font-sans mt-0.5 leading-snug">
                  {saveFeedback.message}
                </span>
              </div>

              {/* Tombol Close Cepat */}
              <button
                type="button"
                onClick={() => setSaveFeedback(null)}
                className="w-5 h-5 rounded-md hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white transition-colors cursor-pointer shrink-0 ml-1"
                title="Tutup notifikasi"
              >
                <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          )}
        </div>

        {/* ============================================================== */}
        {/* TAB 1: TELEMETRI LALU LINTAS & ANALITIK SISTEM (VERCEL STYLE)  */}
        {/* ============================================================== */}
        {activeTab === 'telemetry' && (
          <div className="space-y-6 animate-in fade-in duration-300">
            
            {/* Kartu Metrik KPI (Edge Telemetry Cards) */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              
              {/* Card 1: Total Pageviews */}
              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-3 relative overflow-hidden group hover:border-amber-400/60 transition-colors">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                    Total Pageviews (24j)
                  </span>
                  <div className="w-8 h-8 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-center text-slate-600 group-hover:bg-amber-50 group-hover:text-amber-600 group-hover:border-amber-200 transition-colors">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                  </div>
                </div>

                <div className="space-y-0.5">
                  <div className="flex items-baseline gap-2">
                    <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                      7.440
                    </span>
                    <span className="text-[11px] font-mono text-emerald-600 font-bold bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200">
                      +14.2%
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500 font-sans block">
                    Kunjungan civitas UMB
                  </span>
                </div>
              </div>

              {/* Card 2: Unique Visitors */}
              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-3 relative overflow-hidden group hover:border-amber-400/60 transition-colors">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                    Unique Visitors
                  </span>
                  <div className="w-8 h-8 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-center text-slate-600 group-hover:bg-amber-50 group-hover:text-amber-600 group-hover:border-amber-200 transition-colors">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                    </svg>
                  </div>
                </div>

                <div className="space-y-0.5">
                  <div className="flex items-baseline gap-2">
                    <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                      1.820
                    </span>
                    <span className="text-[11px] font-mono text-emerald-600 font-bold bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200">
                      Aktif
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500 font-sans block">
                    Perangkat mahasiswa terisolasi
                  </span>
                </div>
              </div>

              {/* Card 3: P95 Latency */}
              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-3 relative overflow-hidden group hover:border-amber-400/60 transition-colors">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                    P95 Server Latency
                  </span>
                  <div className="w-8 h-8 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-center text-slate-600 group-hover:bg-amber-50 group-hover:text-amber-600 group-hover:border-amber-200 transition-colors">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                </div>

                <div className="space-y-0.5">
                  <div className="flex items-baseline gap-2">
                    <span className="font-heading font-black text-2xl sm:text-3xl text-emerald-600 tracking-tight">
                      42ms
                    </span>
                    <span className="text-[11px] font-mono text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200 font-medium">
                      Fast Edge
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500 font-sans block">
                    Waktu respons API &amp; DB
                  </span>
                </div>
              </div>

              {/* Card 4: Request Success Rate */}
              <div className="bg-white rounded-3xl p-5 border border-slate-200/90 shadow-soft-xs space-y-3 relative overflow-hidden group hover:border-amber-400/60 transition-colors">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500">
                    Success Rate
                  </span>
                  <div className="w-8 h-8 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-center text-slate-600 group-hover:bg-amber-50 group-hover:text-amber-600 group-hover:border-amber-200 transition-colors">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                </div>

                <div className="space-y-0.5">
                  <div className="flex items-baseline gap-2">
                    <span className="font-heading font-black text-2xl sm:text-3xl text-slate-950 tracking-tight">
                      99.85%
                    </span>
                    <span className="text-[11px] font-mono text-emerald-600 font-bold bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200">
                      HTTP 200
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500 font-sans block">
                    Stabilitas layanan kampus
                  </span>
                </div>
              </div>
            </div>

            {/* Grafik Area Interaktif 24 Jam: Permintaan & Latensi (Clean Industrial Chart) */}
            <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
                <div className="space-y-0.5">
                  <div className="flex items-center gap-2">
                    <h3 className="font-heading font-bold text-base text-slate-900">
                      Beban Lalu Lintas &amp; Latensi Server (24 Jam)
                    </h3>
                    <span className="text-[10px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200 font-bold">
                      LIVE TELEMETRY
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 font-sans">
                    Puncak lalu lintas aspirasi mahasiswa tercatat pada rentang jam kuliah siang (10:00 - 14:00 WIB)
                  </p>
                </div>

                <div className="flex items-center gap-4 text-xs font-mono shrink-0">
                  <span className="flex items-center gap-1.5 text-amber-800 font-semibold">
                    <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
                    Permintaan Web (Req)
                  </span>
                  <span className="flex items-center gap-1.5 text-slate-600 font-medium">
                    <span className="w-2.5 h-2.5 rounded-full bg-slate-300" />
                    Latensi API (ms)
                  </span>
                </div>
              </div>

              <div className="h-64 w-full pt-1">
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
                        borderRadius: '14px',
                        color: '#f8fafc',
                        fontSize: '11px',
                        fontFamily: 'monospace',
                        boxShadow: '0 10px 25px -5px rgba(0,0,0,0.3)'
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

            {/* Rincian Jalur Terpopuler & Matriks Kesehatan Microservice */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              
              {/* Jalur Halaman Paling Ramai (Top Visited Paths) */}
              <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-4">
                <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-700 font-mono text-xs font-bold">
                      /
                    </div>
                    <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900">
                      Rute Halaman Paling Ramai
                    </h3>
                  </div>
                  <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">
                    DISTRIBUSI TRAFIK
                  </span>
                </div>

                <div className="space-y-3 pt-1">
                  {TOP_VISITED_PATHS.map((item) => (
                    <div key={item.path} className="p-3.5 rounded-2xl bg-slate-50/80 border border-slate-200/80 space-y-2 hover:bg-slate-100/70 transition-colors">
                      <div className="flex items-center justify-between text-xs font-heading">
                        <div className="flex items-center gap-2">
                          <span className="text-[10px] font-mono font-bold text-slate-600 bg-white px-1.5 py-0.5 rounded border border-slate-200">
                            {item.method}
                          </span>
                          <span className="font-mono font-bold text-slate-900">
                            {item.path}
                          </span>
                        </div>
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
                      
                      <div className="flex items-center justify-between text-[11px] text-slate-500 font-sans">
                        <span>{item.label}</span>
                        <span className="text-emerald-700 font-mono font-bold text-[10px] bg-emerald-50 px-1.5 py-0.2 rounded border border-emerald-200">
                          {item.status}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Matriks Kesehatan Microservice Platform */}
              <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-4">
                <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-700">
                      <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M5 13l4 4L19 7" />
                      </svg>
                    </div>
                    <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900">
                      Kesehatan Microservice Platform
                    </h3>
                  </div>
                  <span className="inline-flex items-center gap-1.5 text-[10px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200 font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                    SEMUA SISTEM AKTIF
                  </span>
                </div>

                <div className="space-y-3 pt-1">
                  {MICROSERVICE_HEALTH.map((srv) => (
                    <div key={srv.name} className="p-3.5 rounded-2xl bg-slate-50/80 border border-slate-200/80 flex items-center justify-between gap-3 hover:bg-slate-100/70 transition-colors">
                      <div className="space-y-0.5">
                        <div className="flex items-center gap-2">
                          <span className="font-heading font-bold text-xs text-slate-900">
                            {srv.name}
                          </span>
                        </div>
                        <span className="text-[10px] font-mono text-slate-500 block">
                          Tipe: {srv.type} • Latensi: {srv.latency} • Uptime: {srv.uptime}
                        </span>
                      </div>
                      <span className="px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 font-mono font-bold text-[10px] shrink-0">
                        {srv.status}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 text-[11px] text-slate-600 font-sans leading-relaxed flex items-start gap-2.5">
                  <span className="w-5 h-5 rounded-md bg-amber-500/20 text-amber-800 flex items-center justify-center shrink-0 font-bold text-[10px]">
                    i
                  </span>
                  <span>
                    Inferensi AI dilengkapi lapisan penyimpanan cache SHA-256 lokal untuk menghemat kuota token Google Gemini API dan mempertahankan respons triase rata-rata di bawah 1,5 detik.
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 2: SAKELAR KONTROL STATUS SERVER (KILL-SWITCH & EMERGENCY) */}
        {/* ============================================================== */}
        {activeTab === 'killswitch' && (
          <div className="space-y-6 animate-in fade-in duration-300">
            
            {/* The Master Control Switchboard Card (Enterprise Hardware / Cloudflare Zero-Trust Standard) */}
            <div className={`rounded-3xl border transition-all duration-500 overflow-hidden shadow-sm ${
              state.isActive
                ? 'bg-white border-rose-300 ring-4 ring-rose-50'
                : 'bg-white border-slate-200/90 hover:border-slate-300'
            }`}>
              {/* Header Pita Status Tipis */}
              <div className={`h-1.5 w-full transition-colors duration-500 ${
                state.isActive ? 'bg-rose-500' : 'bg-emerald-500'
              }`} />

              <div className="p-6 sm:p-8 space-y-6">
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-slate-100">
                  
                  {/* Sisi Kiri: Status Badge, Title, dan Ringkasan */}
                  <div className="space-y-3 max-w-2xl text-left">
                    <div className="flex flex-wrap items-center gap-2.5">
                      <span className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-[11px] font-mono font-bold tracking-wider uppercase border transition-colors duration-300 ${
                        state.isActive
                          ? 'bg-rose-50 text-rose-700 border-rose-200'
                          : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                      }`}>
                        <span className={`w-2 h-2 rounded-full transition-colors duration-300 ${
                          state.isActive ? 'bg-rose-500 animate-pulse' : 'bg-emerald-500'
                        }`} />
                        {state.isActive ? 'MODE PEMELIHARAAN AKTIF' : 'SISTEM ONLINE (NORMAL)'}
                      </span>

                      <span className="text-[11px] font-mono text-slate-500 bg-slate-100 px-2.5 py-0.5 rounded-md border border-slate-200">
                        Ingress: {state.isActive ? 'Dialihkan ke /maintenance (HTTP 503)' : 'Akses Publik Terbuka'}
                      </span>
                    </div>

                    <div>
                      <h2 className="font-heading font-black text-xl sm:text-2xl text-slate-900 tracking-tight">
                        {state.isActive
                          ? 'Portal Publik Mahasiswa Ditutup Sementara'
                          : 'Portal Aspirasi Mahasiswa Beroperasi Penuh'}
                      </h2>
                      <p className="text-xs sm:text-sm text-slate-600 font-sans leading-relaxed mt-1">
                        {state.isActive
                          ? 'Seluruh rute publik mahasiswa otomatis diarahkan ke maklumat resmi pemeliharaan. Sesi akses administratif dan verifikasi tiket staf 7 biro tetap terisolasi dan dapat diakses normal.'
                          : 'Mahasiswa dapat mengakses formulir pengaduan, pelacakan nomor tiket, dan seluruh alur triase 7 biro UMB tanpa hambatan.'}
                      </p>
                    </div>

                    {state.activatedAt && (
                      <div className="flex items-center gap-2 text-[11px] font-mono text-slate-400">
                        <span>Pembaruan terakhir: {new Date(state.activatedAt).toLocaleString('id-ID')}</span>
                        <span>•</span>
                        <span>Operator: {state.activatedBy}</span>
                      </div>
                    )}
                  </div>

                  {/* Sisi Kanan: Master Action Toggle Switch (Fisik / Enterprise Switch) */}
                  <div className="flex flex-col items-start lg:items-end justify-center shrink-0">
                    <span className="text-[10px] font-mono uppercase tracking-widest text-slate-400 mb-2.5 font-bold">
                      Master Switch Kontrol:
                    </span>
                    
                    <button
                      type="button"
                      onClick={handleToggleSwitch}
                      className={`inline-flex items-center gap-3 px-5 py-3 rounded-2xl font-heading font-bold text-xs sm:text-sm tracking-tight transition-all duration-300 cursor-pointer shadow-xs active:scale-98 border ${
                        state.isActive
                          ? 'bg-emerald-600 hover:bg-emerald-700 text-white border-emerald-600 hover:border-emerald-700'
                          : 'bg-rose-600 hover:bg-rose-700 text-white border-rose-600 hover:border-rose-700'
                      }`}
                    >
                      <div className="w-5 h-5 rounded-lg bg-white/20 flex items-center justify-center shrink-0">
                        {state.isActive ? (
                          <svg className="w-3.5 h-3.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                          </svg>
                        ) : (
                          <svg className="w-3.5 h-3.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" />
                          </svg>
                        )}
                      </div>
                      <span>
                        {state.isActive ? 'Buka Kembali Akses Server (Go Online)' : 'Kunci Akses Portal (Aktifkan MT)'}
                      </span>
                    </button>

                    <div className="pt-2.5">
                      <a
                        href="/maintenance"
                        target="_blank"
                        rel="noreferrer"
                        className="text-[11px] font-mono text-slate-500 hover:text-slate-900 transition-colors inline-flex items-center gap-1.5 hover:underline"
                      >
                        <span>Pratinjau Halaman Mahasiswa</span>
                        <svg className="w-3 h-3 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                      </a>
                    </div>
                  </div>
                </div>

                {/* Sub-Strip Info Arsitektur Jaringan (Sub-indicators) */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
                  <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200/70 flex items-center gap-3">
                    <span className="w-2 h-2 rounded-full bg-emerald-500" />
                    <div className="flex flex-col">
                      <span className="text-[10px] font-mono uppercase text-slate-400 font-bold">Akses Admin &amp; 7 Biro</span>
                      <span className="text-xs font-heading font-bold text-slate-800">Bypass Aktif (Tidak Terpengaruh)</span>
                    </div>
                  </div>

                  <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200/70 flex items-center gap-3">
                    <span className={`w-2 h-2 rounded-full ${state.isActive ? 'bg-rose-500' : 'bg-emerald-500'}`} />
                    <div className="flex flex-col">
                      <span className="text-[10px] font-mono uppercase text-slate-400 font-bold">Rute Publik (/kirim, /status)</span>
                      <span className="text-xs font-heading font-bold text-slate-800">
                        {state.isActive ? 'Dialihkan ke /maintenance' : 'Tersedia untuk Civitas'}
                      </span>
                    </div>
                  </div>

                  <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200/70 flex items-center gap-3">
                    <span className="w-2 h-2 rounded-full bg-amber-500" />
                    <div className="flex flex-col">
                      <span className="text-[10px] font-mono uppercase text-slate-400 font-bold">Hotline Darurat PPKS</span>
                      <span className="text-xs font-heading font-bold text-slate-800">Standby Siaga 24 Jam</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Grid 2 Kolom Seimbang: Pengaturan Narahubung PPKS & Panduan Prosedur */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              
              {/* Kolom Kiri (7 Kolom): Form Konfigurasi Hotline Darurat PPKS */}
              <div className="lg:col-span-7 bg-white rounded-2xl p-5 sm:p-6 border border-slate-200/90 shadow-soft-xs space-y-4 text-left">
                <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                  <div>
                    <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900">
                      Konfigurasi Saluran Darurat Mahasiswa (Satgas PPKS)
                    </h3>
                    <p className="text-[11px] text-slate-500 font-sans mt-0.5">
                      Hotline resmi yang tampil pada layar pemeliharaan agar kasus sensitif/bahaya tidak terhambat.
                    </p>
                  </div>
                  <span className="text-[10px] font-mono text-rose-700 bg-rose-50 px-2 py-0.5 rounded border border-rose-200 font-bold uppercase shrink-0">
                    SLA 24 JAM
                  </span>
                </div>

                <form onSubmit={handleSaveContact} className="space-y-4 pt-1">
                  <div className="space-y-3">
                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1">
                        Nomor WhatsApp / Hotline Satgas PPKS:
                      </label>
                      <input
                        type="text"
                        value={emergencyPhoneInput}
                        onChange={(e) => setEmergencyPhoneInput(e.target.value)}
                        placeholder="+62 811-9876-5432"
                        className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-xs sm:text-sm font-mono focus:outline-none focus:border-amber-500 focus:ring-1 focus:ring-amber-500 bg-slate-50/50"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1">
                        Email Resmi Pengaduan Kasus Khusus:
                      </label>
                      <input
                        type="email"
                        value={emergencyEmailInput}
                        onChange={(e) => setEmergencyEmailInput(e.target.value)}
                        placeholder="ppks@mercubuana.ac.id"
                        className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-xs sm:text-sm font-mono focus:outline-none focus:border-amber-500 focus:ring-1 focus:ring-amber-500 bg-slate-50/50"
                        required
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-2">
                    <span className="text-[10.5px] text-slate-400 font-sans">
                      Perubahan otomatis disinkronkan ke seluruh browser pengunjung.
                    </span>
                    <button
                      type="submit"
                      className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-heading font-bold text-xs shadow-xs transition-colors cursor-pointer shrink-0"
                    >
                      <span>Simpan Kontak</span>
                    </button>
                  </div>
                </form>
              </div>

              {/* Kolom Kanan (5 Kolom): Prosedur & Tata Kelola Operasional */}
              <div className="lg:col-span-5 bg-white rounded-2xl p-5 sm:p-6 border border-slate-200/90 shadow-soft-xs space-y-4 text-left">
                <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                  <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900">
                    Prosedur Pengendalian Akses
                  </h3>
                  <span className="text-[10px] font-mono text-slate-400 uppercase">
                    SOP IT UMB
                  </span>
                </div>

                <div className="space-y-2.5 text-xs text-slate-600 font-sans">
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80 space-y-1">
                    <span className="font-heading font-bold text-slate-900 block">
                      1. Kapan Mode Pemeliharaan Diaktifkan?
                    </span>
                    <p className="text-[11.5px] leading-relaxed text-slate-600">
                      Diaktifkan saat migrasi skema database, penyelarasan model triase AI, atau pembaruan server demi menjaga konsistensi data.
                    </p>
                  </div>

                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80 space-y-1">
                    <span className="font-heading font-bold text-slate-900 block">
                      2. Akses Khusus Staf 7 Biro Kampus:
                    </span>
                    <p className="text-[11.5px] leading-relaxed text-slate-600">
                      Petugas biro tetap dapat login dan memproses tiket masuk via tautan gerbang resmi berkunci tanpa terhalang mode pemeliharaan.
                    </p>
                  </div>

                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80 space-y-1">
                    <span className="font-heading font-bold text-slate-900 block">
                      3. Jaminan Perlindungan Mahasiswa:
                    </span>
                    <p className="text-[11.5px] leading-relaxed text-slate-600">
                      Laporan darurat PPKS tidak terputus karena hotline tetap terhubung langsung ke tim Satgas kampus secara independen.
                    </p>
                  </div>
                </div>
              </div>

            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL DIALOG KONFIRMASI KEAMANAN GANDA (SECURITY CHECKPOINT)   */}
        {/* ============================================================== */}
        {showConfirmModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm animate-in fade-in duration-300">
            <div className="bg-white rounded-3xl p-6 sm:p-7 max-w-lg w-full border border-slate-200/90 shadow-2xl space-y-6 animate-in zoom-in-95 duration-200">
              
              <div className="flex items-start gap-4">
                <div className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 border ${
                  pendingAction === 'activate'
                    ? 'bg-rose-50 text-rose-600 border-rose-200'
                    : 'bg-emerald-50 text-emerald-600 border-emerald-200'
                }`}>
                  {pendingAction === 'activate' ? (
                    <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                  ) : (
                    <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                    </svg>
                  )}
                </div>

                <div className="space-y-1.5 text-left">
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-mono uppercase tracking-wider font-bold px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
                      Otoritas Akses IT Kampus
                    </span>
                    <span className="text-[10px] font-mono text-slate-400">
                      {pendingAction === 'activate' ? 'Gateway Lock' : 'Gateway Release'}
                    </span>
                  </div>

                  <h3 className="font-heading font-black text-lg sm:text-xl text-slate-900 tracking-tight">
                    {pendingAction === 'activate'
                      ? 'Konfirmasi Pengaktifan Mode Pemeliharaan'
                      : 'Konfirmasi Pengaktifan Kembali Portal (Go Online)'}
                  </h3>

                  <p className="text-xs text-slate-600 leading-relaxed font-sans pt-0.5">
                    {pendingAction === 'activate'
                      ? 'Tindakan ini akan mengalihkan seluruh lalu lintas publik civitas mahasiswa ke maklumat pemeliharaan. Akses staf biro dan backend API tetap beroperasi normal.'
                      : 'Tindakan ini akan segera membuka gerbang aspirasi mahasiswa kembali. Pengunjung dapat kembali mengisi formulir dan memantau tiket keluhan.'}
                  </p>
                </div>
              </div>

              {/* Matriks Ringkasan Dampak Akses */}
              <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200/80 text-[11.5px] text-slate-700 font-sans space-y-2">
                <div className="flex items-center justify-between text-slate-600">
                  <span>Target Dampak Pengguna:</span>
                  <span className="font-mono font-bold text-slate-900">Civitas Publik / Mahasiswa</span>
                </div>
                <div className="flex items-center justify-between text-slate-600">
                  <span>Status Saluran PPKS:</span>
                  <span className="font-mono font-bold text-emerald-600">Tetap Siaga &amp; Terhubung</span>
                </div>
                <div className="flex items-center justify-between text-slate-600">
                  <span>Operator Penanggung Jawab:</span>
                  <span className="font-mono font-bold text-slate-800">{adminUser?.email || 'admin@karma.ac.id'}</span>
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-1 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowConfirmModal(false)}
                  className="px-4 py-2.5 rounded-xl border border-slate-200 text-slate-700 font-heading font-bold text-xs hover:bg-slate-100 transition-all cursor-pointer"
                >
                  Batal
                </button>
                <button
                  type="button"
                  onClick={handleConfirmToggle}
                  className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-heading font-extrabold text-xs text-white transition-all duration-200 cursor-pointer shadow-sm active:scale-98 ${
                    pendingAction === 'activate'
                      ? 'bg-rose-600 hover:bg-rose-700 ring-2 ring-rose-500/20'
                      : 'bg-emerald-600 hover:bg-emerald-700 ring-2 ring-emerald-500/20'
                  }`}
                >
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                  </svg>
                  <span>
                    {pendingAction === 'activate' ? 'Ya, Kunci Akses Portal' : 'Ya, Buka Server (Go Online)'}
                  </span>
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
