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
    <div className="min-h-screen bg-[#F8FAFC] flex flex-col font-sans text-slate-900 selection:bg-amber-400 selection:text-slate-950">
      {/* ============================================================== */}
      {/* HIGH-AESTHETIC EXECUTIVE ADMIN NAVBAR WITH AURORA GRADIENTS */}
      {/* ============================================================== */}
      <header className="sticky top-0 z-40 relative border-b border-slate-800/80 shadow-2xl backdrop-blur-xl bg-slate-950/90 overflow-hidden">
        {/* Subtle Aurora Ambient Radial Glow in Header */}
        <div className="absolute -top-12 left-1/4 w-96 h-28 bg-gradient-to-r from-amber-500/15 via-blue-600/10 to-indigo-600/15 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-8 right-10 w-72 h-20 bg-amber-400/10 blur-2xl pointer-events-none" />

        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-18 flex items-center justify-between relative z-10">
          <div className="flex items-center gap-7">
            {/* Dual Brand Logo UMB & KARMA with Glass Container */}
            <Link to="/admin/inbox" className="flex items-center gap-3.5 group">
              <div className="flex items-center gap-2 px-2.5 py-1.5 bg-gradient-to-br from-white/12 via-white/8 to-white/4 rounded-2xl border border-white/20 shadow-inner backdrop-blur-md group-hover:border-amber-400/40 group-hover:from-white/15 transition-all duration-300">
                <img
                  src="/logo.png"
                  alt="Logo KARMA"
                  className="w-7 h-7 object-contain drop-shadow-sm group-hover:scale-105 transition-transform"
                />
                <span className="w-px h-4.5 bg-gradient-to-b from-transparent via-white/30 to-transparent" />
                <img
                  src="/logo_mercubuana.png"
                  alt="Logo UMB"
                  className="w-7 h-7 object-contain drop-shadow-sm group-hover:scale-105 transition-transform"
                />
              </div>

              <div className="flex flex-col">
                <div className="flex items-center gap-2">
                  <span className="font-heading font-black tracking-tight text-white text-base group-hover:text-amber-400 transition-colors">
                    KARMA
                  </span>
                  <span className="text-[9px] font-mono font-bold tracking-widest uppercase px-2 py-0.5 rounded-full bg-gradient-to-r from-amber-500/20 to-amber-600/10 text-amber-300 border border-amber-500/35 shadow-2xs hidden sm:inline-flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse"></span>
                    OTORITAS BIRO UMB
                  </span>
                </div>
                <span className="text-[10px] text-slate-400 font-mono tracking-tight hidden md:inline">
                  Konsol Disposisi Aspirasi Civitas
                </span>
              </div>
            </Link>

            {/* Navigation Tabs with Modern Pill Styling */}
            <nav className="hidden md:flex items-center gap-2 text-xs font-heading font-semibold ml-1 bg-slate-900/70 p-1.5 rounded-2xl border border-slate-800/90 shadow-inner">
              {navItems.map((item) => {
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl transition-all duration-200 ${
                      isActive
                        ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 font-extrabold shadow-md shadow-amber-500/20 scale-[1.02]'
                        : 'text-slate-400 hover:text-white hover:bg-slate-800/70'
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
          </div>

          {/* Right Action: User Profile & Controls */}
          <div className="flex items-center gap-3 sm:gap-4">
            <Link
              to="/"
              target="_blank"
              rel="noreferrer"
              className="hidden lg:inline-flex items-center gap-1.5 text-[11px] font-heading font-bold text-slate-300 hover:text-white bg-gradient-to-b from-slate-900 to-slate-950 hover:from-slate-850 hover:to-slate-900 px-3.5 py-2 rounded-xl border border-slate-800 hover:border-slate-700 transition-all shadow-2xs"
              title="Buka portal publik mahasiswa di tab baru"
            >
              <span>Portal Mahasiswa</span>
              <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
            </Link>

            {/* User Info Capsule */}
            <div className="hidden sm:flex items-center gap-3 bg-slate-900/60 pl-3.5 pr-2 py-1.5 rounded-2xl border border-slate-800/80">
              <div className="flex flex-col text-right">
                <span className="text-xs font-heading font-bold text-slate-200 leading-tight">
                  {adminUser?.name || 'Petugas Biro UMB'}
                </span>
                <span className="text-[10px] text-slate-400 font-mono truncate max-w-[170px]">
                  {adminUser?.email || 'admin@karma.ac.id'}
                </span>
              </div>
              <div className="w-7 h-7 rounded-xl bg-gradient-to-tr from-amber-500 to-amber-300 text-slate-950 flex items-center justify-center font-heading font-black text-xs shadow-soft-xs">
                {(adminUser?.name || 'A')[0]}
              </div>
            </div>

            {/* Logout Button with Subtle Crimson Gradient Glow */}
            <button
              onClick={handleLogout}
              type="button"
              className="px-3.5 py-2 rounded-xl text-xs font-heading font-extrabold text-rose-300 hover:text-white bg-gradient-to-b from-rose-950/60 to-rose-950/90 hover:from-rose-900 hover:to-rose-800 border border-rose-800/60 hover:border-rose-600 transition-all flex items-center gap-1.5 cursor-pointer shadow-soft-xs"
              title="Keluar dari sesi otoritas"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
              <span>Keluar</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200/80 bg-white py-4 px-4 sm:px-6 text-center text-xs text-slate-500 font-sans flex flex-col sm:flex-row items-center justify-between max-w-7xl mx-auto w-full gap-2">
        <span>
          Konsol Administrator &amp; Pejabat Biro • Universitas Mercu Buana
        </span>
        <span className="font-mono text-[11px] text-slate-400">
          KARMA v1.0 • NLP Triase Intelligence Engine
        </span>
      </footer>
    </div>
  );
}
