import { useState, useEffect, useRef } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { getMaintenanceState } from '../lib/maintenanceState';

function DesktopNav({ isHomePage, navItems, activeSection, location }) {
  const [bubbleStyle, setBubbleStyle] = useState({ left: 0, width: 0, opacity: 0 });
  const [splashKey, setSplashKey] = useState(0);
  const [splashDirection, setSplashDirection] = useState('right'); // arah gerak bubble
  const itemRefs = useRef({});
  const prevLeftRef = useRef(null);

  useEffect(() => {
    if (!isHomePage) return;
    const activeEl = itemRefs.current[activeSection];
    if (activeEl) {
      const newLeft = activeEl.offsetLeft;
      const newWidth = activeEl.offsetWidth;

      // Deteksi arah pergerakan: jika prevLeftRef sudah terisi dan berbeda dengan newLeft
      if (prevLeftRef.current !== null && prevLeftRef.current !== newLeft) {
        const direction = newLeft > prevLeftRef.current ? 'right' : 'left';
        setSplashDirection(direction);
        setSplashKey((k) => k + 1);
      }

      prevLeftRef.current = newLeft;
      setBubbleStyle({
        left: newLeft,
        width: newWidth,
        opacity: 1,
      });
    }
  }, [activeSection, isHomePage]);

  if (!isHomePage) {
    const isKirimPage = location.pathname === '/kirim';
    const isStatusPage = location.pathname === '/status';

    return (
      <nav className="hidden lg:flex items-center gap-3 text-xs font-heading font-medium">
        <Link
          to="/"
          onClick={() => {
            if (typeof window !== 'undefined') sessionStorage.setItem('karma_internal_nav', '1');
          }}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-slate-500 hover:text-brand-950 hover:bg-slate-100 transition-colors"
        >
          <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          <span>Beranda Kampus</span>
        </Link>

        {/* Segmented Dual Tab: Portal Layanan Mahasiswa (1 Lapak yang Menyatu) */}
        <div className="flex items-center p-1 bg-slate-100/90 border border-slate-200/90 rounded-xl shadow-2xs">
          <Link
            to="/kirim"
            className={`px-3 py-1.5 rounded-lg text-xs font-heading transition-all duration-200 flex items-center gap-1.5 ${
              isKirimPage
                ? 'bg-white text-brand-950 font-bold shadow-xs border border-slate-200/60'
                : 'text-slate-600 hover:text-brand-950 hover:bg-white/50'
            }`}
          >
            {isKirimPage ? (
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
            ) : (
              <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
              </svg>
            )}
            <span>Formulir Aspirasi</span>
          </Link>

          <Link
            to="/status"
            className={`px-3 py-1.5 rounded-lg text-xs font-heading transition-all duration-200 flex items-center gap-1.5 ${
              isStatusPage
                ? 'bg-white text-brand-950 font-bold shadow-xs border border-slate-200/60'
                : 'text-slate-600 hover:text-brand-950 hover:bg-white/50'
            }`}
          >
            {isStatusPage ? (
              <span className="w-1.5 h-1.5 rounded-full bg-brand-950"></span>
            ) : (
              <svg className="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            )}
            <span>Pantau Status Tiket</span>
          </Link>
        </div>
      </nav>
    );
  }

  // Droplet percikan air alami yang menyembur ke belakang arah gerakan dengan jangkauan jelas
  const dropletsRightMove = [
    { dx: '-24px', dy: '-18px', size: 'w-2.5 h-2.5', bg: 'bg-amber-400' },
    { dx: '-36px', dy: '-8px', size: 'w-2 h-2', bg: 'bg-sky-400' },
    { dx: '-28px', dy: '6px', size: 'w-2.5 h-2.5', bg: 'bg-amber-300' },
    { dx: '-44px', dy: '14px', size: 'w-1.5 h-1.5', bg: 'bg-sky-300' },
    { dx: '-16px', dy: '-26px', size: 'w-2 h-2', bg: 'bg-amber-400' },
    { dx: '-20px', dy: '22px', size: 'w-1.5 h-1.5', bg: 'bg-amber-200' },
    { dx: '-32px', dy: '-20px', size: 'w-1.5 h-1.5', bg: 'bg-sky-400' },
    { dx: '-48px', dy: '2px', size: 'w-1 h-1', bg: 'bg-amber-300' },
  ];

  const dropletsLeftMove = [
    { dx: '24px', dy: '-18px', size: 'w-2.5 h-2.5', bg: 'bg-amber-400' },
    { dx: '36px', dy: '-8px', size: 'w-2 h-2', bg: 'bg-sky-400' },
    { dx: '28px', dy: '6px', size: 'w-2.5 h-2.5', bg: 'bg-amber-300' },
    { dx: '44px', dy: '14px', size: 'w-1.5 h-1.5', bg: 'bg-sky-300' },
    { dx: '16px', dy: '-26px', size: 'w-2 h-2', bg: 'bg-amber-400' },
    { dx: '20px', dy: '22px', size: 'w-1.5 h-1.5', bg: 'bg-amber-200' },
    { dx: '32px', dy: '-20px', size: 'w-1.5 h-1.5', bg: 'bg-sky-400' },
    { dx: '48px', dy: '2px', size: 'w-1 h-1', bg: 'bg-amber-300' },
  ];

  const currentDroplets = splashDirection === 'right' ? dropletsRightMove : dropletsLeftMove;

  return (
    <nav className="relative hidden xl:flex items-center gap-0.5 text-xs font-heading font-medium shrink-0 whitespace-nowrap">
      {/* Gelembung Animasi Meluncur Mulus (Smooth Sliding Bubble) */}
      <div
        className="pointer-events-none absolute top-0 bottom-0 bg-amber-100/85 border border-amber-200/80 rounded-xl shadow-xs transition-all duration-300 ease-[cubic-bezier(0.25,1,0.5,1)] flex items-center overflow-visible"
        style={{
          left: `${bubbleStyle.left}px`,
          width: `${bubbleStyle.width}px`,
          opacity: bubbleStyle.opacity,
        }}
      >
        {/* Percikan Air Asli: Berlawanan dengan arah gerak dengan cincin ripple */}
        {splashKey > 0 && (
          <div
            key={splashKey}
            className={`absolute top-1/2 -translate-y-1/2 pointer-events-none ${
              splashDirection === 'right' ? '-left-1' : '-right-1'
            }`}
          >
            {/* Cincin riak gelombang air (Water Ripple) */}
            <span className="absolute -top-3 -left-3 w-6 h-6 rounded-full border-2 border-amber-300/80 water-ripple" />
            <span className="absolute -top-2 -left-2 w-4 h-4 rounded-full border border-sky-300/80 water-ripple" />

            {/* Butiran tetesan air memancar melengkung */}
            {currentDroplets.map((d, i) => (
              <span
                key={i}
                className={`absolute rounded-full droplet-splash ${d.size} ${d.bg} shadow-xs`}
                style={{
                  '--dx': d.dx,
                  '--dy': d.dy,
                  top: '0px',
                  left: '0px',
                }}
              />
            ))}
          </div>
        )}
      </div>

      {navItems.map((item) => {
        const isActive = activeSection === item.id;
        return (
          <a
            key={item.id}
            ref={(el) => (itemRefs.current[item.id] = el)}
            href={`#${item.id}`}
            className={`relative z-10 px-3 py-1.5 rounded-xl transition-colors duration-200 select-none whitespace-nowrap ${
              isActive
                ? 'text-brand-950 font-bold'
                : 'text-slate-600 hover:text-brand-950'
            }`}
          >
            {item.label}
          </a>
        );
      })}
    </nav>
  );
}

export function Navbar() {
  const location = useLocation();
  const isHomePage = location.pathname === '/';
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [activeSection, setActiveSection] = useState('hero');

  useEffect(() => {
    if (!isHomePage) return;

    const sections = ['hero', 'klaster', 'cara-kerja', 'keamanan', 'faq'];
    const handleScroll = () => {
      const scrollPosition = window.scrollY + 120;
      for (const sectionId of [...sections].reverse()) {
        const el = document.getElementById(sectionId);
        if (el && el.offsetTop <= scrollPosition) {
          setActiveSection(sectionId);
          break;
        }
      }
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll();
    return () => window.removeEventListener('scroll', handleScroll);
  }, [isHomePage]);

  const navItems = [
    { label: 'Beranda', id: 'hero', href: '/#hero' },
    { label: 'Mading Kategori', id: 'klaster', href: '/#klaster' },
    { label: 'Alur Penanganan', id: 'cara-kerja', href: '/#cara-kerja' },
    { label: 'Privasi & KSJ', id: 'keamanan', href: '/#keamanan' },
    { label: 'Tanya Jawab', id: 'faq', href: '/#faq' },
  ];

  return (
    <header className="sticky top-0 sm:top-3 z-50 w-full px-0 sm:px-4 md:px-6 lg:px-8 transition-all duration-300">
      <div className="max-w-7xl mx-auto">
        <div className="bg-white/95 sm:bg-white/80 backdrop-blur-xl sm:rounded-2xl border-b sm:border border-slate-200/80 shadow-[0_4px_20px_rgb(15,23,42,0.04)] sm:shadow-[0_8px_30px_rgb(15,23,42,0.06)] px-3 sm:px-6 lg:px-7 h-16 sm:h-20 flex items-center justify-between transition-all">
          {/* Brand Identity */}
          <div className="flex items-center gap-2.5 sm:gap-4 xl:gap-7 shrink-0 min-w-0">
            <Link to="/" className="flex items-center gap-2 sm:gap-3 group shrink-0 min-w-0">
              {/* Dual Co-Branding Logos: KARMA | Universitas Mercu Buana */}
              <div className="flex items-center gap-1.5 sm:gap-2.5 shrink-0">
                <img
                  src="/logo.png"
                  alt="Logo KARMA"
                  className="h-8 w-8 sm:h-11 sm:w-11 object-contain shrink-0 transition-transform duration-200 group-hover:scale-105 drop-shadow-2xs"
                />
                <span className="h-5 sm:h-7 w-[1.5px] bg-slate-300 rounded-full select-none" />
                <img
                  src="/logo_mercubuana.png"
                  alt="Logo Universitas Mercu Buana"
                  className="h-7 w-auto sm:h-10 sm:w-auto object-contain shrink-0 transition-transform duration-200 group-hover:scale-105 drop-shadow-2xs"
                />
              </div>

              <div className="flex flex-col min-w-0">
                <div className="flex items-center gap-1.5 sm:gap-2">
                  <span className="font-heading font-extrabold text-lg sm:text-xl tracking-tight text-brand-950 leading-none">
                    KARMA
                  </span>
                  <span className="text-[9px] sm:text-[10px] font-mono font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-200/80 hidden xs:inline-block">
                    UMB
                  </span>
                </div>
                <span className="text-[10px] sm:text-xs text-slate-500 font-medium tracking-tight mt-0.5 truncate max-w-[130px] xs:max-w-[200px] sm:max-w-none">
                  <span className="hidden sm:inline">Aspirasi Mahasiswa Universitas Mercu Buana</span>
                  <span className="sm:hidden">Aspirasi Kampus UMB</span>
                </span>
              </div>
            </Link>

            {/* Institutional Nav Links (Desktop) */}
            <DesktopNav
              isHomePage={isHomePage}
              navItems={navItems}
              activeSection={activeSection}
              location={location}
            />
          </div>

          {/* Right Action Controls (Desktop) */}
          <div className="hidden sm:flex items-center gap-2.5">
            {isHomePage ? (
              <>
                <Link
                  to="/status"
                  className="inline-flex items-center justify-center gap-1.5 text-xs font-heading font-bold px-3.5 py-2.5 text-slate-700 hover:text-brand-950 hover:bg-slate-100 rounded-xl transition-all border border-slate-300/90 whitespace-nowrap leading-none shadow-2xs hover:shadow-xs"
                >
                  <svg className="w-3.5 h-3.5 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                  <span>Lacak Kode Tiket</span>
                </Link>

                <Link
                  to="/kirim"
                  className="inline-flex items-center justify-center gap-2 text-xs font-heading font-bold px-4 py-2.5 bg-brand-900 text-white hover:bg-brand-950 rounded-xl transition-all shadow-soft-sm hover:shadow-soft-md group whitespace-nowrap leading-none"
                >
                  <span>Tulis Keluhan</span>
                  <svg
                    className="w-3.5 h-3.5 text-amber-300 transition-transform duration-200 group-hover:translate-x-0.5 shrink-0"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth="2.5"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                  </svg>
                </Link>
              </>
            ) : (
              /* Indikator Status Portal Mahasiswa Terintegrasi UMB (1 Lapak Bersih Tanpa Dobel) */
              <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200/90 text-slate-700 text-xs font-mono font-medium shadow-2xs">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                <span className="font-heading font-bold text-slate-900">Portal Layanan Terhubung</span>
                <span className="text-[10px] text-slate-400 font-mono hidden xl:inline">• Civitas UMB</span>
              </div>
            )}
          </div>

          {/* Mobile Action Controls & Hamburger Toggle */}
          <div className="flex sm:hidden items-center gap-1.5 shrink-0">
            {location.pathname !== '/kirim' ? (
              <Link
                to="/kirim"
                className="text-xs font-heading font-bold px-2.5 py-1.5 bg-brand-900 text-white hover:bg-brand-950 rounded-xl shadow-soft-xs flex items-center gap-1 min-h-[38px] active:scale-95 transition-all"
              >
                <svg className="w-3.5 h-3.5 text-amber-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 4v16m8-8H4" />
                </svg>
                <span>Lapor</span>
              </Link>
            ) : (
              <Link
                to="/status"
                className="text-xs font-heading font-bold px-2.5 py-1.5 bg-slate-100 text-slate-800 border border-slate-300 rounded-xl shadow-soft-xs min-h-[38px] flex items-center active:scale-95 transition-all"
              >
                Cek Tiket
              </Link>
            )}
            <button
              type="button"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 text-slate-700 hover:text-brand-950 rounded-xl hover:bg-slate-100 focus:outline-none border border-slate-200 min-w-[38px] min-h-[38px] flex items-center justify-center cursor-pointer"
              aria-label="Toggle menu"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                {mobileMenuOpen ? (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
                ) : (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M4 6h16M4 12h16M4 18h16" />
                )}
              </svg>
            </button>
          </div>
        </div>

        {/* Mobile Drawer Navigation (Melayang juga di mobile) */}
        {mobileMenuOpen && (
          <div className="sm:hidden mt-2 bg-white/95 backdrop-blur-xl rounded-2xl border border-slate-200/90 px-4 py-3 space-y-1.5 shadow-lg animate-in fade-in duration-150 mx-2">
            {isHomePage ? (
              navItems.map((item) => {
                const isActive = activeSection === item.id;
                return (
                  <a
                    key={item.id}
                    href={`#${item.id}`}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center justify-between text-xs sm:text-sm py-2.5 px-3 rounded-xl transition-all min-h-[44px] ${
                      isActive
                        ? 'bg-amber-100/80 text-brand-950 font-bold border border-amber-200'
                        : 'text-slate-700 hover:bg-slate-100 hover:text-brand-950 font-medium'
                    }`}
                  >
                    <span>{item.label}</span>
                    {isActive && <span className="text-xs text-brand-900 font-bold">●</span>}
                  </a>
                );
              })
            ) : (
              <Link
                to="/"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center gap-2 text-xs font-heading font-semibold text-brand-950 py-2.5 px-3 rounded-xl hover:bg-slate-100 min-h-[44px]"
              >
                <span>← Kembali ke Beranda</span>
              </Link>
            )}

            <div className="pt-2 border-t border-slate-100 space-y-1">
              <Link
                to="/kirim"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-between text-xs font-heading font-bold text-brand-950 py-2.5 px-3 rounded-xl hover:bg-amber-50 min-h-[44px]"
              >
                <span>Tulis Aspirasi Mahasiswa</span>
                <span className="text-amber-600 font-bold">→</span>
              </Link>
              <Link
                to="/status"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-between text-xs font-heading font-medium text-slate-700 py-2.5 px-3 rounded-xl hover:bg-slate-100 min-h-[44px]"
              >
                <span>Lacak Status Tiket</span>
                <span className="text-slate-400">→</span>
              </Link>
            </div>
          </div>
        )}
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-[#0F172A] text-slate-300 text-xs mt-auto">
      {/* Bagian Atas Footer: Co-Branding & Direktori Kampus */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-12 pb-10">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-8 lg:gap-10 pb-10 border-b border-slate-800">
          
          {/* Kolom 1 (5 Kolom): Identitas Resmi & Kontak Kampus UMB */}
          <div className="lg:col-span-5 space-y-4">
            {/* Dual Logo Institusional dengan Light Capsule Container agar Kontras & Jelas */}
            <div className="flex items-center gap-3.5">
              {/* Badge Pod Putih Elegan untuk Kedua Logo */}
              <div className="inline-flex items-center gap-2.5 px-3 py-1.5 rounded-xl bg-white border border-slate-200/80 shadow-xs shrink-0">
                <img
                  src="/logo.png"
                  alt="Logo KARMA"
                  className="w-7 h-7 object-contain shrink-0"
                />
                <span className="h-5 w-[1.5px] bg-slate-300 rounded-full" />
                <img
                  src="/logo_mercubuana.png"
                  alt="Logo Universitas Mercu Buana"
                  className="h-6 w-auto object-contain shrink-0"
                />
              </div>

              <div className="space-y-0.5">
                <span className="font-heading font-extrabold text-sm text-white block leading-tight tracking-tight">
                  KARMA • UMB
                </span>
                <span className="font-mono text-[9px] text-amber-400 font-semibold uppercase tracking-wider block">
                  Sistem Triase Cerdas Aspirasi Civitas
                </span>
              </div>
            </div>

            <p className="text-slate-400 text-xs leading-relaxed max-w-md font-normal">
              Platform tata kelola aspirasi dan penyampaian kendala mahasiswa Universitas Mercu Buana yang terintegrasi langsung dengan loket operasional BAP, BSP, BAK, BIRMAWA, dan Satgas PPKS UMB secara transparan, adil, dan terproteksi.
            </p>

            {/* Lokasi Kampus Resmi UMB */}
            <div className="space-y-1.5 pt-1 text-[11px] text-slate-400">
              <div className="flex items-start gap-2">
                <span className="text-slate-500 font-mono text-[10px] uppercase font-bold shrink-0 mt-0.5">KAMPUS MERUYA:</span>
                <span>Jl. Meruya Selatan No. 1, Kembangan, Jakarta Barat 11650</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-slate-500 font-mono text-[10px] uppercase font-bold shrink-0 mt-0.5">KAMPUS MENTENG:</span>
                <span>Jl. Menteng Raya No. 29, Jakarta Pusat 10340</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-slate-500 font-mono text-[10px] uppercase font-bold shrink-0 mt-0.5">KAMPUS PEJATEN:</span>
                <span>Jl. Warung Buncit No. 98, Pasar Minggu, Jakarta Selatan 12510</span>
              </div>
            </div>
          </div>

          {/* Kolom 2 (2 Kolom): Layanan Civitas */}
          <div className="lg:col-span-2 space-y-3">
            <span className="font-heading font-bold text-white uppercase tracking-wider text-[11px] block border-b border-slate-800 pb-1.5">
              Layanan Civitas
            </span>
            <ul className="space-y-2 text-slate-400 text-xs">
              <li>
                <Link to="/kirim" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Formulir Aspirasi</span>
                </Link>
              </li>
              <li>
                <Link to="/status" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Lacak Kode Tiket</span>
                </Link>
              </li>
              <li>
                <a href="#klaster" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Mading Disposisi Biro</span>
                </a>
              </li>
              <li>
                <a href="#cara-kerja" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Standar Alur &amp; SLA</span>
                </a>
              </li>
              <li>
                <a href="#faq" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Pusat Bantuan Biro</span>
                </a>
              </li>
            </ul>
          </div>

          {/* Kolom 3 (2 Kolom): Portal Resmi Mitra */}
          <div className="lg:col-span-2 space-y-3">
            <span className="font-heading font-bold text-white uppercase tracking-wider text-[11px] block border-b border-slate-800 pb-1.5">
              Portal Kampus UMB
            </span>
            <ul className="space-y-2 text-slate-400 text-xs">
              <li>
                <a href="https://mercubuana.ac.id" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Website Utama UMB</span>
                </a>
              </li>
              <li>
                <a href="https://portal.mercubuana.ac.id" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>SIA Mahasiswa</span>
                </a>
              </li>
              <li>
                <a href="https://el-post.mercubuana.ac.id" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>E-Learning Post UMB</span>
                </a>
              </li>
              <li>
                <a href="https://perpus.mercubuana.ac.id" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition-colors flex items-center gap-1.5">
                  <span className="text-slate-600">›</span>
                  <span>Perpustakaan Pusat</span>
                </a>
              </li>
            </ul>
          </div>

          {/* Kolom 4 (3 Kolom): Jam Kerja & Akreditasi */}
          <div className="lg:col-span-3 space-y-3">
            <span className="font-heading font-bold text-white uppercase tracking-wider text-[11px] block border-b border-slate-800 pb-1.5">
              Jam Operasional &amp; Satgas
            </span>
            <div className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
              <div className="flex items-center justify-between text-[11px]">
                <span className="text-slate-400">Senin – Jumat:</span>
                <span className="font-mono text-white font-semibold">08.00 – 16.30 WIB</span>
              </div>
              <div className="flex items-center justify-between text-[11px]">
                <span className="text-slate-400">Sabtu (Kelas Karyawan):</span>
                <span className="font-mono text-white font-semibold">08.00 – 14.00 WIB</span>
              </div>
              <div className="pt-2 border-t border-slate-800 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                <span className="text-[10px] text-emerald-300 font-medium">Layanan Daring Tiket 24 Jam</span>
              </div>
            </div>

            <div className="pt-1 flex items-center gap-2 text-[10px] text-slate-400">
              <span className="px-2 py-0.5 rounded bg-slate-800 text-amber-300 font-mono font-bold border border-slate-700">
                UNGGUL
              </span>
              <span>Terakreditasi BAN-PT • Universitas Mercu Buana</span>
            </div>
          </div>
        </div>

        {/* Bagian Bawah Footer: Hak Cipta & Tim Pengembang */}
        <div className="pt-8 flex flex-col md:flex-row justify-between items-center gap-4 text-slate-400 text-[11px]">
          <p>© 2026 KARMA System. Riset Evaluasi Natural Language Processing • Universitas Mercu Buana.</p>
          <div className="flex items-center gap-3 font-mono text-[10px] text-slate-400">
            <span className="hover:text-slate-200">Yoga (Fullstack Lead)</span>
            <span>•</span>
            <span className="hover:text-slate-200">Haikal (Data &amp; ML)</span>
            <span>•</span>
            <span className="hover:text-slate-200">Lukman (NLP &amp; QA)</span>
          </div>
        </div>
      </div>
    </footer>
  );
}

export function MobileBottomDock() {
  const location = useLocation();
  if (
    location.pathname.startsWith('/admin') ||
    location.pathname.startsWith('/portal-biro') ||
    location.pathname === '/maintenance'
  ) {
    return null;
  }

  const isKirim = location.pathname === '/kirim';
  const isStatus = location.pathname === '/status';
  const isHome = location.pathname === '/';

  return (
    <div className="sm:hidden fixed bottom-3 left-3 right-3 z-40 animate-fade-in-up">
      <div className="bg-white/92 backdrop-blur-xl border border-slate-200/90 shadow-[0_12px_36px_rgba(15,23,42,0.16)] rounded-2xl p-1.5 px-3 flex items-center justify-around ring-1 ring-black/5">
        {/* Tab 1: Beranda */}
        <Link
          to="/"
          className={`flex flex-col items-center gap-1 py-1 px-3 rounded-xl transition-all duration-200 min-w-[64px] active:scale-95 ${
            isHome
              ? 'text-brand-950 font-bold'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          <svg className={`w-5 h-5 ${isHome ? 'text-amber-500 stroke-[2.5]' : 'text-slate-400 stroke-2'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
          <span className="text-[10px] font-heading leading-none">Beranda</span>
        </Link>

        {/* Center Primary Action: Tulis Aspirasi */}
        <Link
          to="/kirim"
          className="flex flex-col items-center -mt-5 group"
        >
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-brand-950 via-brand-900 to-slate-900 border-2 border-white shadow-[0_6px_20px_rgba(15,23,42,0.35)] flex items-center justify-center text-amber-300 group-active:scale-95 transition-transform">
            <svg className="w-6 h-6 stroke-[2.5]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
            </svg>
          </div>
          <span className={`text-[10px] font-heading font-extrabold mt-1 leading-none ${isKirim ? 'text-brand-950' : 'text-slate-700'}`}>
            Lapor
          </span>
        </Link>

        {/* Tab 3: Cek Status Tiket */}
        <Link
          to="/status"
          className={`flex flex-col items-center gap-1 py-1 px-3 rounded-xl transition-all duration-200 min-w-[64px] active:scale-95 ${
            isStatus
              ? 'text-brand-950 font-bold'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          <svg className={`w-5 h-5 ${isStatus ? 'text-amber-500 stroke-[2.5]' : 'text-slate-400 stroke-2'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <span className="text-[10px] font-heading leading-none">Cek Tiket</span>
        </Link>
      </div>
    </div>
  );
}

export function Layout({ children }) {
  const location = useLocation();
  const maintenance = getMaintenanceState();

  // Jika maintenance mode sedang aktif dan halaman bukan bypass/bukan /maintenance,
  // langsung redirect secara instan di level Layout
  if (maintenance.isActive) {
    const path = location.pathname;
    const isMaintenancePage = path === '/maintenance';
    const isBypass = path.startsWith('/portal-biro') || path.startsWith('/admin') || path === '/404';
    if (!isMaintenancePage && !isBypass) {
      if (typeof window !== 'undefined') {
        window.location.replace('/maintenance');
      }
      return null;
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50/50 text-slate-900 font-sans w-full overflow-x-hidden">
      <Navbar />
      <main className="flex-1 w-full overflow-x-hidden pb-24 sm:pb-0">
        {children}
      </main>
      <Footer />
      <MobileBottomDock />
    </div>
  );
}
