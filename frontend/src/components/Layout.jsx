import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';

export function Navbar() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith('/admin');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 w-full bg-white/95 backdrop-blur-md border-b border-slate-200/90 shadow-soft-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
        {/* Brand Identity */}
        <div className="flex items-center gap-8 lg:gap-10">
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
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-200 hidden sm:inline-block">
                  Aspirasi Kampus
                </span>
              </div>
              <span className="text-xs text-slate-500 font-medium tracking-normal mt-1">
                Sistem Respon & Triase Mahasiswa
              </span>
            </div>
          </Link>

          {/* Institutional Nav Links (Desktop) */}
          <nav className="hidden lg:flex items-center gap-1.5 text-sm font-medium text-slate-600">
            <Link
              to="/kirim"
              className={`px-3.5 py-2 rounded-lg transition-all ${
                location.pathname === '/kirim'
                  ? 'bg-slate-100 text-brand-950 font-bold'
                  : 'hover:text-brand-950 hover:bg-slate-50'
              }`}
            >
              Kirim Aspirasi
            </Link>
            <Link
              to="/status"
              className={`px-3.5 py-2 rounded-lg transition-all ${
                location.pathname === '/status'
                  ? 'bg-slate-100 text-brand-950 font-bold'
                  : 'hover:text-brand-950 hover:bg-slate-50'
              }`}
            >
              Pantau Berkas
            </Link>
            <a
              href="#cara-kerja"
              className="px-3.5 py-2 rounded-lg transition-all hover:text-brand-950 hover:bg-slate-50"
            >
              Alur Perlindungan
            </a>
            <a
              href="#klaster"
              className="px-3.5 py-2 rounded-lg transition-all hover:text-brand-950 hover:bg-slate-50"
            >
              Mading Kategori
            </a>
          </nav>
        </div>

        {/* Right Action Controls (Desktop) */}
        <div className="hidden sm:flex items-center gap-3">
          <Link
            to="/status"
            className="text-xs font-heading font-bold px-4 py-2.5 text-slate-700 hover:text-brand-950 hover:bg-slate-100 rounded-xl transition-all border border-slate-300"
          >
            Lacak Kode Tiket
          </Link>
          <Link
            to="/kirim"
            className="text-xs font-heading font-bold px-4.5 py-2.5 bg-brand-900 text-white hover:bg-brand-950 rounded-xl transition-all shadow-soft-sm flex items-center gap-2"
          >
            <span>Tulis Keluhan</span>
            <span className="text-amber-300">✍️</span>
          </Link>
          <div className="h-5 w-px bg-slate-200 mx-1"></div>
          <Link
            to="/admin/login"
            className="text-xs font-medium text-slate-500 hover:text-brand-950 px-2.5 py-1.5 rounded-lg hover:bg-slate-100 transition-all"
            title="Masuk ke portal biro / admin kampus"
          >
            Portal Petugas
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

      {/* Mobile Drawer Navigation */}
      {mobileMenuOpen && (
        <div className="sm:hidden border-t border-slate-200 bg-white px-5 py-5 space-y-3.5 shadow-lg animate-in fade-in duration-150">
          <Link
            to="/kirim"
            onClick={() => setMobileMenuOpen(false)}
            className="flex items-center justify-between text-sm font-heading font-bold text-slate-900 py-2 border-b border-slate-100"
          >
            <span>Kirim Aspirasi Mahasiswa</span>
            <span className="text-brand-900">→</span>
          </Link>
          <Link
            to="/status"
            onClick={() => setMobileMenuOpen(false)}
            className="flex items-center justify-between text-sm font-heading font-bold text-slate-900 py-2 border-b border-slate-100"
          >
            <span>Pantau Status Berkas Tiket</span>
            <span className="text-brand-900">→</span>
          </Link>
          <a
            href="#cara-kerja"
            onClick={() => setMobileMenuOpen(false)}
            className="block text-sm font-medium text-slate-600 py-1.5"
          >
            Alur Penanganan Laporan
          </a>
          <a
            href="#klaster"
            onClick={() => setMobileMenuOpen(false)}
            className="block text-sm font-medium text-slate-600 py-1.5"
          >
            Mading Kategori Kampus
          </a>
          <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
            <Link
              to="/admin/login"
              onClick={() => setMobileMenuOpen(false)}
              className="text-xs text-brand-900 font-bold"
            >
              Masuk Portal Petugas Admin →
            </Link>
          </div>
        </div>
      )}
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
                KARMA • Sistem Aspirasi Akademik
              </span>
            </div>
            <p className="text-slate-500 text-xs leading-relaxed max-w-sm">
              Saluran aspirasi resmi civitas akademika berlandaskan keamanan data, transparansi pelacakan, dan perlindungan privasi penuh bagi pelapor.
            </p>
          </div>

          <div className="space-y-2">
            <span className="font-heading font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Layanan Utama
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li><Link to="/kirim" className="hover:text-slate-900">Formulir Bebas Mahasiswa</Link></li>
              <li><Link to="/status" className="hover:text-slate-900">Lacak Tiket Berkas</Link></li>
              <li><Link to="/admin/login" className="hover:text-slate-900">Portal Petugas Triase</Link></li>
            </ul>
          </div>

          <div className="space-y-2">
            <span className="font-heading font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Jaminan Sistem
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li>Penyamaran Identitas Lokal (PII)</li>
              <li>Jalur Khusus Kasus Sensitif (KSJ)</li>
              <li>Verifikasi Bukti Tanpa Halusinasi</li>
              <li>Keputusan di Tangan Petugas Kampus</li>
            </ul>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row justify-between items-center gap-4 text-slate-500 text-[11px]">
          <p>© 2026 KARMA System. Riset Evaluasi Natural Language Processing.</p>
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
