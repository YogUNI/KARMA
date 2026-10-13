import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function AdminLayout({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { adminUser, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate('/portal-biro-umb');
  };

  const isSuperAdmin = 
    adminUser?.role === 'super_admin' || 
    adminUser?.biro === 'ALL' || 
    adminUser?.email === 'admin@karma.ac.id' ||
    !adminUser?.email?.includes('mercubuana');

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
    ...(isSuperAdmin
      ? [
          {
            label: 'Pengendalian Server',
            path: '/admin/operations',
            icon: (
              <svg className="w-4 h-4 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            ),
          },
        ]
      : []),
  ];

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-slate-900 flex flex-col font-sans selection:bg-amber-400 selection:text-slate-950">
      {/* ============================================================== */}
      {/* PREMIUM EXECUTIVE NAVBAR (CLEAN, SPACIOUS & COHESIVE WITH LIGHT THEME) */}
      {/* ============================================================== */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200/90 shadow-soft-xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-20 flex items-center justify-between gap-4">
          {/* Sisi Kiri: Dual Logo UMB & KARMA yang Bersih dan Terang */}
          <div className="flex items-center gap-6">
            <Link to="/admin/inbox" className="flex items-center gap-3.5 group">
              <div className="flex items-center gap-2 px-2.5 py-1.5 bg-slate-50 hover:bg-slate-100 rounded-2xl border border-slate-200 transition-all duration-200 shadow-2xs">
                <img
                  src="/logo.png"
                  alt="Logo KARMA"
                  className="w-7 h-7 object-contain group-hover:scale-105 transition-transform"
                />
                <span className="w-px h-5 bg-slate-300" />
                <img
                  src="/logo_mercubuana.png"
                  alt="Logo UMB"
                  className="w-7 h-7 object-contain group-hover:scale-105 transition-transform"
                />
              </div>

              <div className="flex flex-col">
                <div className="flex items-center gap-2">
                  <span className="font-heading font-black tracking-tight text-slate-950 text-base sm:text-lg group-hover:text-amber-600 transition-colors">
                    KARMA
                  </span>
                  <span className="text-[10px] font-mono font-bold tracking-wider uppercase px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-900 border border-amber-200 hidden sm:inline-flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                    OTORITAS BIRO UMB
                  </span>
                </div>
                <span className="text-[11px] text-slate-500 font-sans tracking-tight hidden md:inline">
                  Konsol Disposisi Aspirasi Civitas
                </span>
              </div>
            </Link>

            {/* Navigasi Tab Tengah: Bersih, Rapi, Kontras Menawan */}
            <nav className="hidden md:flex items-center gap-1 bg-slate-100/80 p-1.5 rounded-2xl border border-slate-200/80">
              {navItems.map((item) => {
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-heading transition-all duration-200 ${
                      isActive
                        ? 'bg-white text-slate-950 font-extrabold shadow-soft-xs border border-slate-200/80'
                        : 'text-slate-600 hover:text-slate-950 hover:bg-white/60 font-medium'
                    }`}
                  >
                    <span className={isActive ? 'text-amber-600' : 'text-slate-400'}>
                      {item.icon}
                    </span>
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </div>

          {/* Sisi Kanan: Portal Mahasiswa + Kapsul Akun Pejabat + Keluar */}
          <div className="flex items-center gap-3 shrink-0">
            <Link
              to="/"
              target="_blank"
              rel="noreferrer"
              className="hidden xl:inline-flex items-center gap-1.5 text-xs font-heading font-bold text-slate-600 hover:text-slate-950 bg-slate-50 hover:bg-slate-100 px-3.5 py-2 rounded-xl border border-slate-200 transition-all shadow-2xs"
              title="Buka portal publik mahasiswa di tab baru"
            >
              <span>Portal Mahasiswa</span>
              <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
            </Link>

            {/* User Profile Capsule */}
            <div className="hidden sm:flex items-center gap-3 bg-slate-50 pl-3.5 pr-2 py-1.5 rounded-2xl border border-slate-200/90 shadow-2xs">
              <div className="flex flex-col text-right">
                <span className="text-xs font-heading font-bold text-slate-900 leading-tight">
                  {adminUser?.name || 'Petugas Biro UMB'}
                </span>
                <span className="text-[10px] text-slate-500 font-mono truncate max-w-[170px]">
                  {adminUser?.email || 'admin@karma.ac.id'}
                </span>
              </div>
              <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-500 to-amber-300 text-slate-950 flex items-center justify-center font-heading font-black text-xs shadow-2xs">
                {(adminUser?.name || 'A')[0]}
              </div>
            </div>

            {/* Logout Button */}
            <button
              onClick={handleLogout}
              type="button"
              className="px-3.5 py-2 rounded-xl text-xs font-heading font-bold text-rose-700 hover:text-rose-800 bg-rose-50 hover:bg-rose-100 border border-rose-200 transition-all flex items-center gap-1.5 cursor-pointer shadow-2xs"
              title="Keluar dari sesi otoritas"
            >
              <svg className="w-3.5 h-3.5 text-rose-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
              <span className="hidden sm:inline">Keluar</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200/80 bg-white py-5 px-4 sm:px-6 text-center text-xs text-slate-500 font-sans flex flex-col sm:flex-row items-center justify-between max-w-7xl mx-auto w-full gap-2">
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
