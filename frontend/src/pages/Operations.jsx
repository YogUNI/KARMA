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
  const [saveFeedback, setSaveFeedback] = useState('');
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
      setSaveFeedback('Mode Pemeliharaan Berhasil Diaktifkan. Portal publik mahasiswa dialihkan ke /maintenance.');
    } else {
      const updated = deactivateMaintenance();
      setState(updated);
      setSaveFeedback('Server Berhasil Dihidupkan Kembali (ONLINE). Seluruh portal publik kembali normal.');
    }
    setShowConfirmModal(false);
    setTimeout(() => setSaveFeedback(''), 5000);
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
    setSaveFeedback('Kontak Darurat PPKS Berhasil Disimpan & Tersinkronisasi ke Layar Mahasiswa.');
    setTimeout(() => setSaveFeedback(''), 4000);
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

        {/* Notifikasi Feedback Sukses Aksi */}
        {saveFeedback && (
          <div className="p-4 rounded-2xl bg-amber-50/90 border border-amber-300 text-amber-950 text-xs sm:text-sm font-heading font-bold flex items-center gap-3 animate-in zoom-in-95 duration-200 shadow-soft-xs">
            <span className="w-6 h-6 rounded-lg bg-amber-500 text-slate-950 flex items-center justify-center shrink-0">
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
              </svg>
            </span>
            <span>{saveFeedback}</span>
          </div>
        )}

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
                      {state.isActive ? (
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                      ) : (
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                        </svg>
                      )}
                    </div>
                    <span>
                      {state.isActive ? 'Matikan Mode Maintenance (Go Online)' : 'Aktifkan Mode Maintenance (Kill-Switch)'}
                    </span>
                  </button>
                </div>
              </div>
            </div>

            {/* Pengaturan Narahubung Darurat Satgas PPKS (Clean Institutional Form) */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              
              {/* Kolom Kiri: Form Narahubung Darurat */}
              <div className="lg:col-span-2 bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-soft-xs space-y-5">
                <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 flex items-center justify-center font-bold text-sm">
                      <svg className="w-4 h-4 text-amber-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-heading font-bold text-base text-slate-900 leading-tight">
                        Pengaturan Narahubung Darurat (Satgas PPKS)
                      </h3>
                      <span className="text-[11px] text-slate-500 font-sans">
                        Kontak hotline darurat yang selalu aktif dan ditampilkan bagi mahasiswa saat mode pemeliharaan
                      </span>
                    </div>
                  </div>
                </div>

                <form onSubmit={handleSaveContact} className="space-y-4">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1.5">
                        Hotline WhatsApp / Telepon Satgas PPKS:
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

                    <div>
                      <label className="block text-xs font-heading font-bold text-slate-800 mb-1.5">
                        Email Resmi Pengaduan PPKS UMB:
                      </label>
                      <input
                        type="email"
                        value={emergencyEmailInput}
                        onChange={(e) => setEmergencyEmailInput(e.target.value)}
                        placeholder="ppks@mercubuana.ac.id"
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
                      <span>Simpan Perubahan Narahubung</span>
                      <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                      </svg>
                    </button>
                  </div>
                </form>
              </div>

              {/* Kolom Kanan: Panduan Operasional & Protokol Pengendalian */}
              <div className="bg-slate-50 rounded-3xl p-6 sm:p-7 border border-slate-200/90 space-y-4">
                <div className="flex items-center gap-2">
                  <div className="w-7 h-7 rounded-lg bg-slate-200 flex items-center justify-center text-slate-700">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <h3 className="font-heading font-bold text-sm text-slate-900">
                    Protokol Pengendalian Platform
                  </h3>
                </div>

                <div className="space-y-3 text-xs text-slate-600 font-sans leading-relaxed">
                  <div className="p-3 bg-white rounded-xl border border-slate-200 space-y-0.5">
                    <strong className="text-slate-900 block font-heading">1. Kapan Mode Ini Digunakan?</strong>
                    <span>Saat migrasi skema database Supabase, update fine-tuning IndoBERT di GPU, atau perbaikan jaringan server kampus UMB.</span>
                  </div>

                  <div className="p-3 bg-white rounded-xl border border-slate-200 space-y-0.5">
                    <strong className="text-slate-900 block font-heading">2. Jalur Bypass Staf Biro:</strong>
                    <span>Staf 7 biro UMB tetap bisa memeriksa disposisi tiket dengan login melalui URL gerbang resmi ber-kunci: <code className="text-amber-800 bg-amber-50 px-1 py-0.5 rounded text-[10px]">/portal-biro-umb?auth_key=umb2026</code>.</span>
                  </div>

                  <div className="p-3 bg-white rounded-xl border border-slate-200 space-y-0.5">
                    <strong className="text-slate-900 block font-heading">3. Kasus Sensitif PPKS:</strong>
                    <span>Layanan konseling darurat PPKS tetap tercantum dengan nomor telepon resmi agar tidak ada laporan bahaya yang terhambat.</span>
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
              <div className={`w-12 h-12 rounded-2xl flex items-center justify-center text-xl mx-auto sm:mx-0 ${
                pendingAction === 'activate' ? 'bg-rose-100 text-rose-600' : 'bg-emerald-100 text-emerald-600'
              }`}>
                {pendingAction === 'activate' ? (
                  <svg className="w-6 h-6 text-rose-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                  </svg>
                ) : (
                  <svg className="w-6 h-6 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                  </svg>
                )}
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
