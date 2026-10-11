import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function AdminLayout({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { adminUser, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate('/admin/login');
  };

  const navItems = [
    {
      label: 'Inbox Triase',
      path: '/admin/inbox',
      icon: (
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
        </svg>
      ),
    },
    {
      label: 'Dashboard Analitik',
      path: '/admin',
      icon: (
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      ),
    },
    {
      label: 'Klaster Topik',
      path: '/admin/clusters',
      icon: (
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
        </svg>
      ),
    },
  ];

  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 flex flex-col font-sans selection:bg-amber-400 selection:text-slate-950">
      {/* ============================================================== */}
      {/* FLOATING ISLAND GLASS DOCK NAVBAR (MODERN & SPACIOUS) */}
      {/* ============================================================== */}
      <div className="sticky top-0 z-50 pt-3 sm:pt-4 px-3 sm:px-6 pointer-events-none">
        <header className="pointer-events-auto max-w-7xl mx-auto rounded-3xl bg-slate-900/85 backdrop-blur-2xl border border-slate-750/90 shadow-[0_20px_50px_rgba(0,0,0,0.6)] px-4 sm:px-6 py-3 transition-all duration-300">
          <div className="flex items-center justify-between gap-4">
            {/* Left: Dual Brand Logo UMB & KARMA */}
            <div className="flex items-center gap-4 sm:gap-6">
              <Link to="/admin/inbox" className="flex items-center gap-3.5 group shrink-0">
                <div className="flex items-center gap-2 p-1.5 bg-gradient-to-br from-white/10 to-white/5 rounded-2xl border border-white/15 backdrop-blur-md shadow-inner group-hover:border-amber-400/50 transition-all duration-300">
                  <img
                    src="/logo.png"
                    alt="Logo KARMA"
                    className="w-8 h-8 object-contain drop-shadow-md group-hover:scale-105 transition-transform"
                  />
                  <span className="w-px h-5 bg-gradient-to-b from-transparent via-white/25 to-transparent" />
                  <img
                    src="/logo_mercubuana.png"
                    alt="Logo UMB"
                    className="w-8 h-8 object-contain drop-shadow-md group-hover:scale-105 transition-transform"
                  />
                </div>

                <div className="flex flex-col">
                  <div className="flex items-center gap-2">
                    <span className="font-heading font-black tracking-tight text-white text-base sm:text-lg group-hover:text-amber-400 transition-colors">
                      KARMA
                    </span>
                    <span className="text-[10px] font-mono font-bold tracking-wider uppercase px-2.5 py-0.5 rounded-full bg-amber-400/15 text-amber-300 border border-amber-400/30 hidden sm:inline-flex items-center gap-1.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-ping"></span>
                      OTORITAS BIRO UMB
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-400 font-sans tracking-tight hidden md:inline">
                    Konsol Disposisi Aspirasi Civitas
                  </span>
                </div>
              </Link>
            </div>

            {/* Center: Navigation Dock (Floating Pill) */}
            <nav className="hidden md:flex items-center gap-1.5 bg-slate-950/70 p-1.5 rounded-2xl border border-slate-800/80 shadow-inner">
              {navItems.map((item) => {
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-heading transition-all duration-200 ${
                      isActive
                        ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 font-extrabold shadow-lg shadow-amber-500/25 scale-[1.02]'
                        : 'text-slate-400 hover:text-white hover:bg-slate-800/60 font-semibold'
                    }`}
                  >
                    <span className={isActive ? 'text-slate-950' : 'text-slate-400'}>
                      {item.icon}
                    </span>
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Right: Portal Link + User Profile + Logout */}
            <div className="flex items-center gap-3 shrink-0">
              <Link
                to="/"
                target="_blank"
                rel="noreferrer"
                className="hidden xl:inline-flex items-center gap-1.5 text-xs font-heading font-bold text-slate-300 hover:text-white bg-slate-800/60 hover:bg-slate-800 px-3.5 py-2 rounded-xl border border-slate-700/60 transition-all shadow-2xs"
                title="Buka portal publik mahasiswa di tab baru"
              >
                <span>Portal Mahasiswa</span>
                <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                </svg>
              </Link>

              {/* User Capsule */}
              <div className="hidden sm:flex items-center gap-3 bg-slate-950/70 pl-4 pr-2 py-1.5 rounded-2xl border border-slate-800/80">
                <div className="flex flex-col text-right">
                  <span className="text-xs font-heading font-bold text-slate-200 leading-tight">
                    {adminUser?.name || 'Petugas Biro UMB'}
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono truncate max-w-[160px]">
                    {adminUser?.email || 'admin@karma.ac.id'}
                  </span>
                </div>
                <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-400 to-amber-300 text-slate-950 flex items-center justify-center font-heading font-black text-xs shadow-md shadow-amber-400/20">
                  {(adminUser?.name || 'A')[0]}
                </div>
              </div>

              {/* Logout Button */}
              <button
                onClick={handleLogout}
                type="button"
                className="px-3.5 py-2 rounded-xl text-xs font-heading font-bold text-rose-300 hover:text-white bg-rose-950/40 hover:bg-rose-900/80 border border-rose-800/50 hover:border-rose-600 transition-all flex items-center gap-1.5 cursor-pointer shadow-soft-xs"
                title="Keluar dari sesi otoritas"
              >
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
                <span className="hidden sm:inline">Keluar</span>
              </button>
            </div>
          </div>
        </header>
      </div>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 bg-slate-950/80 py-5 px-4 sm:px-6 text-center text-xs text-slate-400 font-sans flex flex-col sm:flex-row items-center justify-between max-w-7xl mx-auto w-full gap-2">
        <span>
          Konsol Administrator &amp; Pejabat Biro • Universitas Mercu Buana
        </span>
        <span className="font-mono text-[11px] text-slate-500">
          KARMA v1.0 • NLP Triase Intelligence Engine
        </span>
      </footer>
    </div>
  );
}
