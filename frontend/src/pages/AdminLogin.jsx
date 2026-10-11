import { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { useAuth } from '../lib/auth';
import { api } from '../lib/api';

export default function AdminLogin() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const [email, setEmail] = useState('admin@karma.ac.id');
  const [password, setPassword] = useState('admin123');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Jika ada redirect dari route yang diproteksi
  const from = location.state?.from?.pathname || '/admin/inbox';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const res = await api.login({ email: email.trim(), password });
      login(res.access_token, {
        email: email.trim(),
        name: email.includes('mercubuana') ? 'Biro Kampus Terpadu UMB' : 'Admin Petugas Triase Kampus',
        role: 'admin',
      });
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
      {/* Background Ambience: Subtle Campus Blueprint Grid */}
      <div className="absolute inset-0 bg-[linear-gradient(to_right,#1e293b12_1px,transparent_1px),linear-gradient(to_bottom,#1e293b12_1px,transparent_1px)] bg-[size:32px_32px] pointer-events-none" />
      <div className="absolute -top-40 -left-40 w-96 h-96 bg-brand-900/25 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute -bottom-40 -right-40 w-96 h-96 bg-amber-500/10 rounded-full blur-[140px] pointer-events-none" />

      {/* Top Header: Navigation back */}
      <header className="relative z-10 max-w-5xl w-full mx-auto flex items-center justify-between">
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-xs font-heading font-semibold text-slate-400 hover:text-white transition-colors group"
        >
          <span className="w-7 h-7 rounded-lg bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-400 group-hover:text-white group-hover:border-slate-700 shadow-2xs">
            ←
          </span>
          <span>Kembali ke Beranda Kampus</span>
        </Link>

        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          <span className="text-[10px] font-mono text-slate-400 uppercase tracking-widest hidden sm:inline">
            GATEWAY DISPOSISI BIRO • SECURE
          </span>
        </div>
      </header>

      {/* Main Container: Executive Login Card */}
      <main className="relative z-10 max-w-md w-full mx-auto my-8 space-y-6 animate-in fade-in zoom-in-95 duration-300">
        {/* Brand & Institution Badge */}
        <div className="text-center space-y-3">
          {/* Dual Logo Kapsul */}
          <div className="inline-flex items-center gap-3 px-4 py-2 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-soft-sm backdrop-blur-md">
            <img
              src="/logo.png"
              alt="Logo KARMA"
              className="h-7 w-auto object-contain"
            />
            <div className="w-px h-5 bg-slate-800" />
            <img
              src="/logo-mercubuana.png"
              alt="Logo UMB"
              className="h-7 w-auto object-contain"
            />
          </div>

          <div className="space-y-1">
            <span className="inline-block text-[10px] font-mono font-bold tracking-widest text-amber-400 uppercase bg-amber-950/40 border border-amber-500/30 px-2.5 py-0.5 rounded">
              PORTAL OTORITAS BIRO &amp; TRIASE
            </span>
            <h1 className="text-2xl sm:text-3xl font-heading font-extrabold text-white tracking-tight">
              Akses Verifikator Kampus
            </h1>
            <p className="text-xs text-slate-400 max-w-sm mx-auto leading-relaxed">
              Masuk untuk menelaah aduan mahasiswa, mengoreksi kategori biro, dan menerbitkan solusi resmi Universitas Mercu Buana.
            </p>
          </div>
        </div>

        {/* Card Form */}
        <div className="bg-slate-900/95 border border-slate-800/90 rounded-3xl p-6 sm:p-8 shadow-2xl backdrop-blur-xl space-y-5 relative">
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
              Pintasan Akun Presentasi &amp; Sidang (Demo):
            </span>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setDemoCredentials('admin@karma.ac.id', 'admin123')}
                className="p-2 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[10px] font-mono text-amber-400 block group-hover:text-amber-300">
                  ● Admin Pusat Triase
                </span>
                <span className="text-[11px] text-slate-300 block truncate">
                  admin@karma.ac.id
                </span>
              </button>

              <button
                type="button"
                onClick={() => setDemoCredentials('biro.umb@mercubuana.ac.id', 'admin123')}
                className="p-2 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 text-left transition-colors cursor-pointer group"
              >
                <span className="text-[10px] font-mono text-emerald-400 block group-hover:text-emerald-300">
                  ● Pejabat Biro Terpadu
                </span>
                <span className="text-[11px] text-slate-300 block truncate">
                  biro.umb@mercubuana.ac.id
                </span>
              </button>
            </div>
            <p className="text-[10px] text-slate-500 text-center pt-1 font-mono">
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

