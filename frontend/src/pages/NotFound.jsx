import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';

export default function NotFound() {
  return (
    <Layout>
      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-12 sm:py-20 text-center space-y-6">
        {/* Badge Institusi */}
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-600 text-[11px] font-mono">
          <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
          <span>KODE STATUS: 404 • BERKAS TIDAK DITEMUKAN</span>
        </div>

        {/* Nomor 404 Elegan */}
        <div className="space-y-2">
          <h1 className="font-heading text-6xl sm:text-7xl font-black text-brand-950 tracking-tighter">
            404
          </h1>
          <h2 className="font-heading text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
            Lembar Halaman Tidak Terdaftar
          </h2>
          <p className="text-xs sm:text-sm text-slate-500 max-w-md mx-auto leading-relaxed font-sans">
            Rute berkas atau halaman yang Anda akses tidak tersedia dalam direktori publik sistem KARMA Universitas Mercu Buana.
          </p>
        </div>

        {/* Tombol Kembali ke Beranda */}
        <div className="pt-2">
          <Link
            to="/"
            className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-brand-950 hover:bg-slate-900 text-white font-heading font-extrabold text-xs shadow-sm hover:shadow transition-all"
          >
            <span>Kembali ke Beranda Kampus</span>
            <svg className="w-3.5 h-3.5 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </Link>
        </div>

        {/* Catatan Kaki Integritas Privasi */}
        <p className="text-[10px] font-mono text-slate-400 pt-8 border-t border-slate-100">
          Sistem Triase Cerdas Terpadu &bull; Universitas Mercu Buana Jakarta
        </p>
      </div>
    </Layout>
  );
}
