import { useState, useRef, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function AdminLayout({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { adminUser, logout } = useAuth();
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const profileRef = useRef(null);

  // Listener untuk menutup dropdown saat klik di luar
  useEffect(() => {
    function handleClickOutside(event) {
      if (profileRef.current && !profileRef.current.contains(event.target)) {
        setIsProfileOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = () => {
    setIsProfileOpen(false);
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
    {
      label: 'Evaluasi & Riset NLP',
      path: '/admin/evaluasi',
      icon: (
        <svg className="w-4 h-4 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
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
      {/* PREMIUM EXECUTIVE NAVBAR (BALANCED, CLEAN, PROPORTIONAL)       */}
      {/* ============================================================== */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200/90 shadow-soft-xs">
        <div className="w-full max-w-[1536px] mx-auto px-4 sm:px-8 h-20 flex items-center justify-between gap-4">
          
          {/* Sisi Kiri: Dual Logo UMB & KARMA yang Berwibawa & Jelas */}
          <Link to="/admin/inbox" className="flex items-center gap-3.5 shrink-0 group">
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

            <div className="flex flex-col text-left">
              <div className="flex items-center gap-2">
                <span className="font-heading font-black tracking-tight text-slate-950 text-lg group-hover:text-amber-600 transition-colors">
                  KARMA
                </span>
                <span className="text-[10px] font-mono font-bold tracking-wider uppercase px-2 py-0.5 rounded-md bg-amber-50 text-amber-900 border border-amber-200 hidden sm:inline-flex items-center gap-1.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                  OTORITAS BIRO
                </span>
              </div>
              <span className="text-[11px] text-slate-500 font-sans tracking-tight hidden md:inline">
                Konsol Disposisi Aspirasi Civitas UMB
              </span>
            </div>
          </Link>

          {/* Navigasi Tab Tengah: Bersih Tanpa Double Shape, dengan Divider Garis Halus */}
          <nav className="hidden lg:flex items-center shrink-0">
            {navItems.map((item, index) => {
              const isActive = location.pathname === item.path;
              return (
                <div key={item.path} className="flex items-center">
                  {/* Garis Divider Tipis di Antara Masing-masing Tombol */}
                  {index > 0 && (
                    <span className="w-px h-4 bg-slate-200/90 mx-1 shrink-0" />
                  )}

                  <Link
                    to={item.path}
                    className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-heading transition-all duration-200 ${
                      isActive
                        ? 'bg-slate-100/90 text-slate-950 font-extrabold border border-slate-200/90 shadow-2xs'
                        : 'text-slate-600 hover:text-slate-950 hover:bg-slate-50 font-semibold'
                    }`}
                  >
                    <span className={isActive ? 'text-amber-600' : 'text-slate-400'}>
                      {item.icon}
                    </span>
                    <span>{item.label}</span>
                  </Link>
                </div>
              );
            })}
          </nav>

          {/* Sisi Kanan: Icon Portal Mahasiswa + Kapsul Profil Pejabat */}
          <div className="flex items-center gap-3 shrink-0">
            {/* Tombol Icon Ringkas: Menuju Portal Publik Mahasiswa */}
            <Link
              to="/"
              target="_blank"
              rel="noreferrer"
              className="w-10 h-10 rounded-2xl bg-slate-50 hover:bg-slate-100 hover:text-amber-600 text-slate-600 border border-slate-200/90 shadow-2xs flex items-center justify-center transition-all duration-200 group relative"
              title="Buka Portal Aspirasi Mahasiswa (Tab Baru)"
              aria-label="Portal Mahasiswa"
            >
              {/* Icon Akademik / Portal Mahasiswa yang Bersih */}
              <svg className="w-5 h-5 text-slate-500 group-hover:text-amber-600 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.8" d="M12 14l9-5-9-5-9 5 9 5z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.8" d="M12 14l6.16-3.422a12.083 12.083 0 01.665 6.479A11.952 11.952 0 0012 20.055a11.952 11.952 0 00-5.824-2.998 12.078 12.078 0 01.665-6.479L12 14z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.8" d="M12 14v7" />
              </svg>

              {/* Panah kecil open external di pojok kanan atas icon */}
              <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 rounded-full bg-amber-500 group-hover:scale-125 transition-transform" />
            </Link>

            {/* User Profile Menu with Smooth Dropdown */}
            <div className="relative" ref={profileRef}>
              <button
                type="button"
                onClick={() => setIsProfileOpen((prev) => !prev)}
                className={`flex items-center gap-3 pl-3.5 pr-2 py-1.5 rounded-2xl border transition-all duration-200 cursor-pointer text-left ${
                  isProfileOpen
                    ? 'bg-amber-50/70 border-amber-300 ring-2 ring-amber-400/20 shadow-soft-xs'
                    : 'bg-slate-50 hover:bg-slate-100 border-slate-200/90 shadow-2xs'
                }`}
                aria-expanded={isProfileOpen}
                title="Buka menu akun & otoritas"
              >
                <div className="flex flex-col text-right">
                  <span className="text-xs font-heading font-bold text-slate-900 leading-tight">
                    {adminUser?.name || 'Petugas Biro UMB'}
                  </span>
                  <span className="text-[10.5px] text-slate-500 font-mono">
                    {adminUser?.email || 'admin@karma.ac.id'}
                  </span>
                </div>

                <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-500 to-amber-300 text-slate-950 flex items-center justify-center font-heading font-black text-xs shadow-2xs shrink-0">
                  {(adminUser?.name || 'A')[0]}
                </div>

                {/* Chevron icon indicator */}
                <svg
                  className={`w-3.5 h-3.5 text-slate-400 transition-transform duration-200 ${
                    isProfileOpen ? 'rotate-180 text-amber-600' : ''
                  }`}
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M19 9l-7 7-7-7" />
                </svg>
              </button>

              {/* Popover Dropdown Menu */}
              {isProfileOpen && (
                <div className="absolute right-0 mt-2.5 w-64 rounded-2xl bg-white border border-slate-200/90 shadow-xl p-2 z-50 animate-in fade-in zoom-in-95 duration-150 text-left">
                  <div className="px-3 py-2.5 bg-slate-50 rounded-xl border border-slate-100 mb-1.5">
                    <div className="flex items-center gap-1.5 text-[10px] font-mono font-bold uppercase text-amber-900 tracking-wider mb-0.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
                      <span>{adminUser?.biro ? `BIRO ${adminUser.biro}` : 'OTORITAS PUSAT'}</span>
                    </div>
                    <span className="font-heading font-bold text-slate-900 text-xs block truncate">
                      {adminUser?.name || 'Petugas Biro UMB'}
                    </span>
                    <span className="font-mono text-[10px] text-slate-500 block truncate">
                      {adminUser?.email || 'admin@karma.ac.id'}
                    </span>
                  </div>

                  <div className="pt-1">
                    <button
                      type="button"
                      onClick={handleLogout}
                      className="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-xs font-heading font-bold text-rose-700 hover:text-rose-800 hover:bg-rose-50 transition-colors cursor-pointer"
                    >
                      <svg className="w-4 h-4 text-rose-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                      </svg>
                      <span>Keluar dari Akun (Logout)</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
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
