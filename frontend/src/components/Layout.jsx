import { Link, useLocation } from 'react-router-dom';

export function Navbar() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith('/admin');

  return (
    <header className="sticky top-0 z-50 w-full bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Identity */}
        <div className="flex items-center gap-8">
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-8 h-8 rounded-lg bg-slate-900 flex items-center justify-center text-white font-black text-sm tracking-tighter">
              K
            </div>
            <div className="flex items-baseline gap-2">
              <span className="font-extrabold text-base tracking-tight text-slate-900">
                KARMA
              </span>
              <span className="text-xs text-slate-500 font-medium hidden sm:inline">
                / Sistem Layanan Aspirasi Kampus
              </span>
            </div>
          </Link>

          {/* Institutional Nav Links */}
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
            <Link
              to="/kirim"
              className={`transition-colors hover:text-slate-900 ${
                location.pathname === '/kirim' ? 'text-emerald-700 font-semibold' : ''
              }`}
            >
              Kirim Laporan
            </Link>
            <Link
              to="/status"
              className={`transition-colors hover:text-slate-900 ${
                location.pathname === '/status' ? 'text-emerald-700 font-semibold' : ''
              }`}
            >
              Pantau Tiket
            </Link>
            <a
              href="#alur-kerja"
              className="transition-colors hover:text-slate-900"
            >
              Alur Verifikasi
            </a>
            <a
              href="#spesifikasi"
              className="transition-colors hover:text-slate-900"
            >
              Standar Layanan
            </a>
          </nav>
        </div>

        {/* Right Action Controls */}
        <div className="flex items-center gap-3">
          <Link
            to="/status"
            className="hidden sm:inline-flex text-xs font-semibold px-3 py-2 text-slate-700 hover:text-slate-900 hover:bg-slate-100 rounded-lg transition-colors border border-slate-200"
          >
            Lacak Status Tiket
          </Link>
          <Link
            to="/kirim"
            className="inline-flex text-xs font-semibold px-4 py-2 bg-emerald-700 text-white hover:bg-emerald-800 rounded-lg transition-colors shadow-sm"
          >
            Sampaikan Aspirasi
          </Link>
          <div className="h-4 w-px bg-slate-200 mx-1 hidden sm:block"></div>
          <Link
            to="/admin/login"
            className="text-xs font-medium text-slate-500 hover:text-slate-800 px-2.5 py-1.5 rounded transition-colors hidden sm:inline-block"
          >
            Portal Petugas
          </Link>
        </div>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-slate-50 text-slate-600 text-xs mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8 pb-8 border-b border-slate-200">
          <div className="md:col-span-2 space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="w-6 h-6 rounded bg-slate-900 text-white flex items-center justify-center font-bold text-xs">
                K
              </div>
              <span className="font-extrabold text-sm tracking-tight text-slate-900">
                KARMA • Universitas
              </span>
            </div>
            <p className="text-slate-500 text-xs leading-relaxed max-w-sm">
              Sistem triase pengaduan mahasiswa berbasis pengolahan bahasa alami (NLP). Dirancang untuk mempercepat perbaikan fasilitas, transparansi akademik, dan tata kelola universitas.
            </p>
          </div>

          <div className="space-y-2">
            <span className="font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Akses Layanan
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li><Link to="/kirim" className="hover:text-slate-900">Formulir Laporan Mandiri</Link></li>
              <li><Link to="/status" className="hover:text-slate-900">Pelacakan Status Berkas</Link></li>
              <li><Link to="/admin/login" className="hover:text-slate-900">Dashboard Biro & Staf</Link></li>
            </ul>
          </div>

          <div className="space-y-2">
            <span className="font-bold text-slate-900 uppercase tracking-wider text-[11px] block">
              Prinsip & Keamanan
            </span>
            <ul className="space-y-1.5 text-slate-500">
              <li>Penyamaran Identitas Lokal (PII)</li>
              <li>Protokol Kasus Sensitif (KSJ)</li>
              <li>Verifikasi Bukti Faktual</li>
              <li>Evaluasi Tim Riset NLP 2026</li>
            </ul>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row justify-between items-center gap-4 text-slate-500 text-[11px]">
          <p>© 2026 KARMA System. Hak Cipta Dilindungi Undang-Undang.</p>
          <div className="flex items-center gap-6">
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
    <div className="min-h-screen flex flex-col bg-white text-slate-900 font-sans">
      <Navbar />
      <main className="flex-1 w-full">
        {children}
      </main>
      <Footer />
    </div>
  );
}
