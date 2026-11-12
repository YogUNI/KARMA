import { useState, useEffect } from 'react';
import { useNavigate, useLocation, useSearchParams, Link, Navigate } from 'react-router-dom';
import { useAuth } from '../lib/auth';
import { api } from '../lib/api';

const SECRET_GATEWAY_KEY = 'umb2026';

export default function AdminLogin() {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const { login, isAuthenticated } = useAuth();

  // Validasi Kunci Gerbang Rahasia (Secret Key via URL atau Session)
  const queryKey = searchParams.get('auth_key');
  const storedGate = typeof window !== 'undefined' ? sessionStorage.getItem('karma_gate_unlocked') : null;
  const isGateUnlocked = queryKey === SECRET_GATEWAY_KEY || storedGate === 'true' || isAuthenticated;

  useEffect(() => {
    if (queryKey === SECRET_GATEWAY_KEY) {
      sessionStorage.setItem('karma_gate_unlocked', 'true');
    }
  }, [queryKey]);

  // Jika kunci tidak valid, tolak dan alihkan ke 404 (menyamar seolah rute tidak ada)
  if (!isGateUnlocked) {
    return <Navigate to="/404" replace />;
  }

  // Jika ada redirect dari route yang diproteksi
  const from = location.state?.from?.pathname || '/admin/inbox';

  // Jika sudah terotentikasi (sudah login), langsung teruskan ke halaman admin
  if (isAuthenticated) {
    return <Navigate to={from} replace />;
  }

  const [email, setEmail] = useState('admin@karma.ac.id');
  const [password, setPassword] = useState('admin123');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const res = await api.login({ email: email.trim(), password });
      const userData = res.user || {
        email: email.trim(),
        name: email.includes('mercubuana') ? 'Dr. Ir. Suharyanto, M.T. (Biro Terpadu UMB)' : 'Sekretariat Triase Kampus',
        role: email.includes('mercubuana') ? 'biro_officer' : 'super_admin',
        biro: email.includes('mercubuana') ? 'BSP' : 'ALL',
        biro_label: email.includes('mercubuana') ? 'Biro Sarana & Prasarana Kampus Meruya' : 'Seluruh Biro & Unit Kampus UMB'
      };
      
      // Buka gate dan simpan token
      sessionStorage.setItem('karma_gate_unlocked', 'true');
      login(res.access_token, userData);
      
      // Arahkan langsung ke dashboard/inbox
      navigate(from, { replace: true });
    } catch (err) {
      setError(err.message || 'Kredensial tidak valid. Pastikan email biro dan kata sandi sudah benar.');
    } finally {
      setIsLoading(false);
    }
  };

  const setDemoCredentials = (demoEmail, demoPass) => {
    setEmail(demoEmail);
    setPassword(demoPass);
    setError('');
  };

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col justify-between p-4 sm:p-6 text-slate-100 relative overflow-hidden selection:bg-amber-400 selection:text-slate-950">
      {/* ============================================================== */}
      {/* VIDEO LATAR BELAKANG KAMPUS UMB (LEBIH TERANG & JELAS KELIHATAN) */}
      {/* ============================================================== */}
      <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
        <video
          autoPlay
          loop
          muted
          playsInline
          poster="/images/umb_kampus_asli.jpg"
          className="w-full h-full object-cover object-[center_35%] lg:object-[60%_30%] select-none scale-105"
        >
          <source src="/videos/umb_campus_bg.mp4" type="video/mp4" />
          <img
            src="/images/umb_kampus_asli.jpg"
            alt="Latar Belakang Kampus Universitas Mercu Buana"
            className="w-full h-full object-cover"
          />
        </video>
        {/* Cinematic Film Overlay Seimbang: Video tampak hidup & jelas bergerak */}
        <div className="absolute inset-0 bg-slate-950/45"></div>
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950/90 via-slate-950/30 to-slate-950/60"></div>
      </div>

      {/* Grid Blueprint Halus Institusional */}
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(#94a3b8_1px,transparent_1px)] [background-size:24px_24px] opacity-10"></div>

      {/* Top Header: Navigation back */}
      <header className="relative z-10 max-w-5xl w-full mx-auto flex items-center justify-between">
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-xs font-heading font-semibold text-white/90 hover:text-white transition-colors group drop-shadow-md"
        >
          <span className="w-7 h-7 rounded-lg bg-slate-900/80 border border-white/20 flex items-center justify-center text-white group-hover:bg-slate-900 group-hover:border-white/40 shadow-soft-xs backdrop-blur-md">
            ←
          </span>
          <span>Kembali ke Beranda Kampus</span>
        </Link>

        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          <span className="text-[10px] font-mono text-white/90 uppercase tracking-widest hidden sm:inline bg-slate-900/80 px-2.5 py-1 rounded-full border border-white/20 backdrop-blur-md shadow-soft-xs">
            GATEWAY DISPOSISI BIRO • SECURE
          </span>
        </div>
      </header>

      {/* Main Container: Executive Login Card */}
      <main className="relative z-10 max-w-md w-full mx-auto my-6 sm:my-8 space-y-5 sm:space-y-6 animate-in fade-in zoom-in-95 duration-300">
        {/* Brand & Institution Badge */}
        <div className="text-center space-y-3">
          {/* Dual Logo Transparan Elegan (Tanpa Shape Putih) */}
          <div className="inline-flex items-center gap-3.5 px-3 py-1 bg-transparent">
            <img
              src="/logo.png"
              alt="Logo KARMA"
              className="h-9 w-auto object-contain drop-shadow-[0_4px_10px_rgba(0,0,0,0.6)]"
            />
            <div className="w-px h-6 bg-white/30" />
            <img
              src="/logo_mercubuana.png"
              alt="Logo Universitas Mercu Buana"
              className="h-9 w-auto object-contain drop-shadow-[0_4px_10px_rgba(0,0,0,0.6)]"
            />
          </div>

          <div className="space-y-1">
            <span className="inline-block text-[10px] font-mono font-bold tracking-widest text-amber-300 uppercase bg-slate-900/80 border border-amber-400/40 px-2.5 py-0.5 rounded backdrop-blur-md shadow-soft-xs">
              PORTAL OTORITAS BIRO &amp; TRIASE
            </span>
            <h1 className="text-2xl sm:text-3xl font-heading font-extrabold text-white tracking-tight drop-shadow-md">
              Akses Verifikator Kampus
            </h1>
            <p className="text-xs text-white/85 max-w-sm mx-auto leading-relaxed drop-shadow-sm font-normal">
              Masuk untuk menelaah aduan mahasiswa, mengoreksi kategori biro, dan menerbitkan solusi resmi Universitas Mercu Buana.
            </p>
          </div>
        </div>

        {/* Card Form */}
        <div className="bg-slate-950/85 border border-slate-700/80 rounded-3xl p-6 sm:p-8 shadow-2xl backdrop-blur-xl space-y-5 relative">
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Input Email */}
            <div className="space-y-1.5">
              <label className="block text-[11px] font-heading font-bold uppercase tracking-wider text-slate-300">
                Email Otoritas / Pejabat Biro
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M16 12a4 4 0 10-8 0 4 4 0 008 0zm0 0v1.5a2.5 2.5 0 005 0V12a9 9 0 10-9 9m4.5-1.206a8.959 8.959 0 01-4.5 1.206" />
                  </svg>
                </div>
                <input
                  id="admin-email-input"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="admin@karma.ac.id"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-700 bg-slate-950/80 text-white placeholder:text-slate-600 text-xs sm:text-sm font-sans focus:outline-none focus:border-amber-400 focus:ring-2 focus:ring-amber-400/20 transition-all shadow-inner"
                />
              </div>
            </div>

            {/* Input Password */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="block text-[11px] font-heading font-bold uppercase tracking-wider text-slate-300">
                  Kata Sandi Akses
                </label>
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="text-[11px] text-slate-400 hover:text-amber-300 transition-colors cursor-pointer"
                >
                  {showPassword ? 'Sembunyikan' : 'Perlihatkan'}
                </button>
              </div>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                  </svg>
                </div>
                <input
                  id="admin-password-input"
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-700 bg-slate-950/80 text-white placeholder:text-slate-600 text-xs sm:text-sm font-mono focus:outline-none focus:border-amber-400 focus:ring-2 focus:ring-amber-400/20 transition-all shadow-inner"
                />
              </div>
            </div>

            {/* Error Banner */}
            {error && (
              <div className="p-3 bg-rose-950/80 border border-rose-800 rounded-xl text-xs text-rose-300 flex items-start gap-2 animate-in fade-in duration-200">
                <svg className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
                <span>{error}</span>
              </div>
            )}

            {/* Submit Button */}
            <button
              id="admin-login-submit-btn"
              type="submit"
              disabled={isLoading}
              className="w-full inline-flex justify-center items-center gap-2 py-3 px-4 rounded-xl bg-gradient-to-r from-amber-500 to-amber-400 hover:from-amber-400 hover:to-amber-300 active:scale-[0.98] text-slate-950 font-heading font-extrabold text-sm shadow-soft-sm hover:shadow-soft-md transition-all cursor-pointer disabled:opacity-60"
            >
              {isLoading ? (
                <>
                  <svg className="animate-spin w-4 h-4 text-slate-950" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
                  </svg>
                  <span>Mengautentikasi...</span>
                </>
              ) : (
                <>
                  <span>Masuk ke Konsol Otoritas</span>
                  <span>→</span>
                </>
              )}
            </button>
          </form>

          {/* Quick-Fill Demo Credentials untuk Evaluasi Dosen / Sidang */}
          <div className="pt-4 border-t border-slate-800/80 space-y-2">
            <span className="text-[10px] font-heading font-bold uppercase tracking-wider text-slate-400 block">
              Pintasan Akun Pejabat Biro &amp; Verifikator (Demo):
            </span>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-1.5 max-h-36 overflow-y-auto pr-1">
              <button
                type="button"
                onClick={() => setDemoCredentials('admin@karma.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-amber-400 block font-bold truncate">
                  ● Super Admin
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  admin@karma.ac.id
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.sarana@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-emerald-400 block font-bold truncate">
                  ● Sarpras (BSP)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.sarana@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.akademik@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-sky-400 block font-bold truncate">
                  ● Akademik (BAP)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.akademik@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.keuangan@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-emerald-400 block font-bold truncate">
                  ● Keuangan (BAK)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.keuangan@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.ti@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-cyan-400 block font-bold truncate">
                  ● TI & SIA (BTI)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.ti@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.mutu@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-purple-400 block font-bold truncate">
                  ● Mutu Dosen (BPM)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.mutu@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.kemahasiswaan@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-amber-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-rose-400 block font-bold truncate">
                  ● Kemahasiswaan (DITMAWA)
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  biro.kemahasiswaan@...
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('satgas.ppks@mercubuana.ac.id', 'admin123')}
                className="p-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-rose-400/50 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[9px] font-mono text-rose-400 block font-bold truncate">
                  ● Satgas PPKS
                </span>
                <span className="text-[10px] text-slate-300 block truncate font-mono">
                  satgas.ppks@...
                </span>
              </button>
            </div>
            <p className="text-[10px] text-slate-500 text-center pt-0.5 font-mono">
              Kata sandi default: <span className="text-slate-300 font-bold">admin123</span>
            </p>
          </div>
        </div>
      </main>

      {/* Footer Branding */}
      <footer className="relative z-10 max-w-md w-full mx-auto text-center space-y-1">
        <p className="text-[11px] text-slate-500 font-sans">
          Universitas Mercu Buana • Kampus Meruya &amp; Menteng, Jakarta
        </p>
        <p className="text-[10px] font-mono text-slate-600">
          KARMA v1.0 • Natural Language Processing Triase System
        </p>
      </footer>
    </div>
  );
}

