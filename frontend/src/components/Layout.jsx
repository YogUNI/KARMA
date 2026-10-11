import { useState, useEffect, useRef } from 'react';
import { Link, useLocation } from 'react-router-dom';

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
    return (
      <nav className="hidden lg:flex items-center gap-1.5 text-sm font-medium">
        <Link
          to="/"
          className="px-3.5 py-2 rounded-xl text-slate-600 hover:text-brand-950 hover:bg-slate-100/80 transition-all"
        >
          ← Kembali ke Beranda
        </Link>
        <Link
          to="/kirim"
          className={`px-3.5 py-2 rounded-xl transition-all ${
            location.pathname === '/kirim'
              ? 'bg-slate-100 text-brand-950 font-bold border border-slate-200'
              : 'text-slate-600 hover:text-brand-950 hover:bg-slate-50'
          }`}
        >
          Kirim Aspirasi
        </Link>
        <Link
          to="/status"
          className={`px-3.5 py-2 rounded-xl transition-all ${
            location.pathname === '/status'
              ? 'bg-slate-100 text-brand-950 font-bold border border-slate-200'
              : 'text-slate-600 hover:text-brand-950 hover:bg-slate-50'
          }`}
        >
          Pantau Berkas
        </Link>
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
    <nav className="relative hidden lg:flex items-center gap-1 text-sm font-medium">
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
            className={`relative z-10 px-3.5 py-1.5 rounded-xl transition-colors duration-200 select-none ${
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
        <div className="bg-white/85 sm:bg-white/80 backdrop-blur-xl sm:rounded-2xl border-b sm:border border-slate-200/80 shadow-[0_8px_30px_rgb(15,23,42,0.06)] px-4 sm:px-6 lg:px-7 h-20 flex items-center justify-between transition-all">
          {/* Brand Identity */}
          <div className="flex items-center gap-6 lg:gap-8">
            <Link to="/" className="flex items-center gap-3.5 group">
              <img
                src="/logo.png"
                alt="Logo KARMA"
                className="w-11 h-11 object-contain shrink-0 transition-transform duration-200 group-hover:scale-105"
              />
              <div className="flex flex-col">
                <div className="flex items-center gap-2">
                  <span className="font-heading font-extrabold text-xl tracking-tight text-brand-950 leading-none">
                    KARMA
                  </span>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-200/80 hidden sm:inline-block">
                    UMB MERUYA • MENTENG
                  </span>
                </div>
                <span className="text-xs text-slate-500 font-medium tracking-normal mt-1">
                  Aspirasi Mahasiswa Universitas Mercu Buana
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
          <div className="hidden sm:flex items-center gap-3">
            <Link
              to="/status"
              className="inline-flex items-center justify-center text-xs font-heading font-bold px-4 py-2.5 text-slate-700 hover:text-brand-950 hover:bg-slate-100/90 rounded-xl transition-all border border-slate-300/90 whitespace-nowrap leading-none shadow-2xs hover:shadow-xs"
            >
              Lacak Kode Tiket
            </Link>
            <Link
              to="/kirim"
              className="inline-flex items-center justify-center gap-2 text-xs font-heading font-bold px-5 py-2.5 bg-brand-900 text-white hover:bg-brand-950 rounded-xl transition-all shadow-soft-sm hover:shadow-soft-md group whitespace-nowrap leading-none"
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
          </div>

          {/* Mobile Hamburger Toggle */}
          <div className="flex sm:hidden items-center gap-2">
            <Link
              to="/kirim"
              className="text-xs font-heading font-bold px-3 py-2 bg-brand-900 text-white rounded-lg shadow-soft-xs"
            >
              Tulis Keluhan
            </Link>
            <button
              type="button"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2.5 text-slate-700 hover:text-brand-950 rounded-xl hover:bg-slate-100 focus:outline-none border border-slate-200"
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
          <div className="sm:hidden mt-2 bg-white/95 backdrop-blur-xl rounded-2xl border border-slate-200/90 px-5 py-4 space-y-2 shadow-lg animate-in fade-in duration-150 mx-2">
            {isHomePage ? (
              navItems.map((item) => {
                const isActive = activeSection === item.id;
                return (
                  <a
                    key={item.id}
                    href={`#${item.id}`}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center justify-between text-sm py-2 px-3 rounded-xl transition-all ${
                      isActive
                        ? 'bg-amber-100/80 text-brand-950 font-bold border border-amber-200'
                        : 'text-slate-700 hover:bg-slate-100 hover:text-brand-950'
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
                className="block text-sm font-semibold text-brand-950 py-2 border-b border-slate-100"
              >
                ← Kembali ke Beranda
              </Link>
            )}

            <div className="pt-3 border-t border-slate-100 space-y-2">
              <Link
                to="/kirim"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-between text-sm font-heading font-bold text-brand-950 py-1.5"
              >
                <span>Tulis Aspirasi Baru</span>
                <span>→</span>
              </Link>
              <Link
                to="/status"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-between text-sm font-medium text-slate-700 py-1.5"
              >
                <span>Lacak Status Tiket</span>
                <span>→</span>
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
    <footer className="border-t border-slate-200 bg-slate-50 text-slate-600 text-xs mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8 pb-8 border-b border-slate-200">
          <div className="md:col-span-2 space-y-3">
            <div className="flex items-center gap-2">
              <img
                src="/logo.png"
                alt="Logo KARMA"
                className="w-5 h-5 object-contain shrink-0"
              />
              <span className="font-heading font-bold text-sm text-slate-900">
                KARMA • Universitas Mercu Buana
              </span>
            </div>
            <p className="text-slate-500 text-xs leading-relaxed max-w-sm">
              Saluran resmi penyampaian aspirasi dan keluhan mahasiswa Universitas Mercu Buana (Kampus Meruya, Menteng, Pejaten). Menghubungkan suara mahasiswa secara cepat dan aman dengan BAA, BIMA, Sarpras, BIAKU, dan Satgas PPKS UMB.
            </p>
          </div>

          <div className="space-y-2">
            <span className="font-heading font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Layanan Utama UMB
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li><Link to="/kirim" className="hover:text-slate-900">Formulir Bebas Mahasiswa</Link></li>
              <li><Link to="/status" className="hover:text-slate-900">Lacak Tiket Berkas</Link></li>
              <li><a href="#klaster" className="hover:text-slate-900">Mading Disposisi Biro UMB</a></li>
            </ul>
          </div>

          <div className="space-y-2">
            <span className="font-heading font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Jaminan Sistem
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li>Penyamaran Identitas Lokal (PII)</li>
              <li>Jalur Khusus Satgas PPKS UMB</li>
              <li>Verifikasi Berkas Tanpa Halusinasi</li>
              <li>Keputusan di Tangan Petugas Biro Kampus</li>
            </ul>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row justify-between items-center gap-4 text-slate-500 text-[11px]">
          <p>© 2026 KARMA System. Riset Evaluasi Natural Language Processing • Universitas Mercu Buana.</p>
          <div className="flex items-center gap-4 text-slate-400">
            <span>Yoga (Fullstack Lead)</span>
            <span>•</span>
            <span>Haikal (Data & ML)</span>
            <span>•</span>
            <span>Lukman (NLP & QA)</span>
          </div>
        </div>
      </div>
    </footer>
  );
}

export function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50/50 text-slate-900 font-sans">
      <Navbar />
      <main className="flex-1 w-full">
        {children}
      </main>
      <Footer />
    </div>
  );
}
