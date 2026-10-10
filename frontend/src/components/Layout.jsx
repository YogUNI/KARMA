import { Link, useLocation } from 'react-router-dom';

export function Navbar() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith('/admin');

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-200/80 bg-white/80 backdrop-blur-md">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center text-white font-extrabold shadow-soft-sm shadow-brand-500/20 group-hover:scale-105 transition-transform">
            K
          </div>
          <div className="flex flex-col">
            <span className="font-extrabold text-base tracking-tight text-slate-900 group-hover:text-brand-700 transition-colors">
              KARMA
            </span>
            <span className="text-[10px] text-slate-500 font-medium -mt-1 hidden sm:block">
              Keluhan Akademik Mahasiswa
            </span>
          </div>
        </Link>

        <nav className="flex items-center gap-1.5 sm:gap-3 text-sm font-semibold">
          {isAdmin ? (
            <>
              <Link
                to="/admin/inbox"
                className={`px-3 py-1.5 rounded-lg transition-colors ${
                  location.pathname === '/admin/inbox' ? 'bg-slate-100 text-slate-900 font-bold' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Inbox Triase
              </Link>
              <Link
                to="/"
                className="px-3 py-1.5 text-xs text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
              >
                Keluar Admin
              </Link>
            </>
          ) : (
            <>
              <Link
                to="/kirim"
                className={`px-3.5 py-2 rounded-xl transition-all ${
                  location.pathname === '/kirim'
                    ? 'bg-brand-50 text-brand-700 font-bold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`}
              >
                Tulis Keluhan
              </Link>
              <Link
                to="/status"
                className={`px-3.5 py-2 rounded-xl transition-all ${
                  location.pathname === '/status'
                    ? 'bg-brand-50 text-brand-700 font-bold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`}
              >
                Cek Status
              </Link>
              <Link
                to="/admin/login"
                className="ml-2 px-3 py-1.5 rounded-lg border border-slate-200 text-xs text-slate-500 hover:text-slate-800 hover:border-slate-300 transition-all hidden sm:block"
              >
                Admin
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-slate-200/80 bg-white py-8 text-xs text-slate-500 mt-auto">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row justify-between items-center gap-4 text-center sm:text-left">
        <div>
          <p className="font-semibold text-slate-700">KARMA • Natural Language Processing Team</p>
          <p className="mt-0.5 text-slate-400">Yoga (Fullstack Lead) • Haikal (Data & ML) • Lukman (NLP/LLM & Platform)</p>
        </div>
        <div className="flex items-center gap-4 text-slate-400">
          <span>Privasi Terjaga • Data Disamarkan</span>
          <span>•</span>
          <span>Desember 2026</span>
        </div>
      </div>
    </footer>
  );
}

export function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50/60 font-sans text-slate-900">
      <Navbar />
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8">
        {children}
      </main>
      <Footer />
    </div>
  );
}
