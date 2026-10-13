import { Link } from 'react-router-dom';

export default function NotFound() {
  return (
    <div className="relative min-h-screen w-full flex flex-col items-center justify-between p-6 sm:p-10 overflow-hidden bg-slate-950 text-slate-100 select-none">
      {/* ============================================================== */}
      {/* VIDEO LATAR BELAKANG KAMPUS UMB (SAMA DENGAN HERO LANDING PAGE) */}
      {/* ============================================================== */}
      <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
        <video
          autoPlay
          loop
          muted
          playsInline
          poster="/images/umb_kampus_asli.jpg"
          className="w-full h-full object-cover object-[center_35%] lg:object-[60%_30%] select-none scale-105"
        >
          <source src="/videos/umb_campus_bg.mp4" type="video/mp4" />
          <img
            src="/images/umb_kampus_asli.jpg"
            alt="Latar Belakang Kampus Universitas Mercu Buana"
            className="w-full h-full object-cover"
          />
        </video>
        {/* Cinematic Film Overlay Seimbang: Video tampak hidup, terang & jelas bergerak */}
        <div className="absolute inset-0 bg-slate-950/40"></div>
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950/85 via-slate-950/20 to-slate-950/60"></div>
        <div className="absolute inset-0 bg-[radial-gradient(#ffffff_1px,transparent_1px)] [background-size:28px_28px] opacity-[0.04]"></div>
      </div>

      {/* Header Kecil Atas: Co-Branding Logo KARMA & UMB */}
      <header className="relative z-10 w-full max-w-4xl flex items-center justify-between">
        <Link to="/" className="inline-flex items-center gap-3 group">
          <img
            src="/logo.png"
            alt="Logo KARMA"
            className="h-9 w-9 sm:h-10 sm:w-10 object-contain drop-shadow-md transition-transform group-hover:scale-105"
          />
          <span className="h-5 w-[1.5px] bg-slate-600 rounded-full" />
          <img
            src="/logo_mercubuana.png"
            alt="Logo Universitas Mercu Buana"
            className="h-8 w-auto sm:h-9 sm:w-auto object-contain drop-shadow-md brightness-0 invert opacity-90 transition-transform group-hover:scale-105"
          />
          <div className="hidden sm:flex flex-col text-left pl-1">
            <span className="font-heading font-black text-sm tracking-tight text-white leading-none">
              KARMA
            </span>
            <span className="text-[10px] text-slate-400 font-mono mt-0.5">
              Universitas Mercu Buana
            </span>
          </div>
        </Link>

        {/* Status Indikator Server */}
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-900/80 border border-slate-700/80 text-[10px] font-mono text-slate-300 backdrop-blur-md">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
          <span>SISTEM AKTIF</span>
        </div>
      </header>

      {/* Konten Utama 404 Ditengah Halaman */}
      <main className="relative z-10 max-w-xl mx-auto my-auto text-center space-y-6 py-10">
        {/* Badge Institusi */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-slate-900/90 border border-slate-700/80 text-amber-300 text-[11px] font-mono shadow-2xs backdrop-blur-md">
          <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
          <span>KODE STATUS: 404 • BERKAS TIDAK DITEMUKAN</span>
        </div>

        {/* Nomor 404 Besar & Gagah */}
        <div className="space-y-3">
          <h1 className="font-heading text-7xl sm:text-8xl md:text-9xl font-black text-white tracking-tighter drop-shadow-lg">
            404
          </h1>
          <h2 className="font-heading text-xl sm:text-2xl md:text-3xl font-extrabold text-white tracking-tight leading-snug">
            Lembar Halaman Tidak Terdaftar
          </h2>
          <p className="text-xs sm:text-sm text-slate-300 max-w-md mx-auto leading-relaxed font-sans font-normal">
            Rute berkas atau halaman yang Anda akses tidak tersedia dalam direktori publik sistem KARMA Universitas Mercu Buana.
          </p>
        </div>

        {/* Tombol Kembali ke Beranda Kampus */}
        <div className="pt-3">
          <Link
            to="/"
            className="inline-flex items-center justify-center gap-2.5 px-7 py-3.5 rounded-xl bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-slate-950 font-heading font-black text-xs sm:text-sm shadow-lg shadow-amber-500/20 hover:shadow-amber-500/30 transition-all duration-200 group active:scale-98"
          >
            <span>Kembali ke Beranda Kampus</span>
            <svg
              className="w-4 h-4 text-slate-950 transition-transform duration-200 group-hover:translate-x-1"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth="2.5"
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </Link>
        </div>
      </main>

      {/* Footer Minimalis */}
      <footer className="relative z-10 w-full text-center">
        <p className="text-[11px] font-mono text-slate-400 tracking-wide">
          Sistem Triase Cerdas Terpadu &bull; Universitas Mercu Buana Jakarta &bull; 2026
        </p>
      </footer>
    </div>
  );
}
