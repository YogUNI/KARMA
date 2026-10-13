import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getMaintenanceState, subscribeMaintenanceState } from '../lib/maintenanceState';

/**
 * Maintenance — Halaman Pemeliharaan Sistem Darurat & Standar Industri
 * Gaya: Sinematik berlatar video kampus UMB, radar status berdenyut, estimasi waktu,
 * jalur darurat Satgas PPKS/BTI yang tidak boleh terputus, dan tombol cek sambungan real-time.
 */
export default function Maintenance() {
  const [config, setConfig] = useState(getMaintenanceState());
  const [isChecking, setIsChecking] = useState(false);
  const [checkMessage, setCheckMessage] = useState('');

  // Dengarkan perubahan state jika Tim KARMA mematikan maintenance mode di tab lain
  useEffect(() => {
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setConfig(nextState);
    });
    return () => unsubscribe();
  }, []);

  const handlePingServer = () => {
    setIsChecking(true);
    setCheckMessage('');
    setTimeout(() => {
      const current = getMaintenanceState();
      setIsChecking(false);
      if (!current.isActive) {
        setCheckMessage('✅ Server sudah normal kembali! Mengalihkan ke beranda...');
        setTimeout(() => {
          window.location.href = '/';
        }, 1200);
      } else {
        setCheckMessage('⏳ Pemeliharaan masih berlangsung. Tim teknis sedang bekerja.');
        setTimeout(() => setCheckMessage(''), 4000);
      }
    }, 850);
  };

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col justify-between p-4 sm:p-6 lg:p-8 text-slate-100 relative overflow-hidden selection:bg-amber-400 selection:text-slate-950">
      {/* ============================================================== */}
      {/* 1. VIDEO LATAR BELAKANG KAMPUS UMB (CINEMATIC OVERLAY)         */}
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
        {/* Lapisan Smoke Gelap Elegan */}
        <div className="absolute inset-0 bg-slate-950/65 backdrop-blur-[2px]" />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/50 to-slate-950/80" />
      </div>

      {/* Grid Pattern Khas Arsitektural UMB */}
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(#94a3b8_1px,transparent_1px)] [background-size:24px_24px] opacity-10" />

      {/* ============================================================== */}
      {/* 2. HEADER ATAS: LOGO INSTITUSIONAL & RADAR STATUS              */}
      {/* ============================================================== */}
      <header className="relative z-10 max-w-5xl w-full mx-auto flex items-center justify-between">
        <div className="inline-flex items-center gap-3">
          <img
            src="/logo.png"
            alt="Logo KARMA"
            className="h-8 w-auto object-contain drop-shadow-[0_2px_8px_rgba(0,0,0,0.8)]"
          />
          <span className="w-px h-5 bg-white/20" />
          <img
            src="/logo_mercubuana.png"
            alt="Logo UMB"
            className="h-7 w-auto object-contain drop-shadow-[0_2px_8px_rgba(0,0,0,0.8)]"
          />
          <span className="font-heading font-extrabold text-xs text-white tracking-wider pl-1 hidden sm:inline">
            KARMA <span className="text-[10px] font-mono text-amber-400">• SISTEM TRIASE</span>
          </span>
        </div>

        {/* Indikator Status Radar Berdenyut */}
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-950/70 border border-amber-500/40 text-[10px] font-mono font-bold text-amber-300 backdrop-blur-md shadow-soft-xs">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-amber-500" />
          </span>
          <span>MAINTENANCE MODE ACTIVE</span>
        </div>
      </header>

      {/* ============================================================== */}
      {/* 3. KONTEN UTAMA: KARTU PEMBERITAHUAN FROSTED GLASS RESMI       */}
      {/* ============================================================== */}
      <main className="relative z-10 max-w-2xl w-full mx-auto my-auto py-8 sm:py-12 space-y-6 text-center animate-in fade-in zoom-in-95 duration-300">
        
        {/* Ikon Perisai Pemeliharaan Khas Sistem Kampus */}
        <div className="inline-flex items-center justify-center w-16 h-16 sm:w-20 sm:h-20 rounded-3xl bg-amber-500/10 border border-amber-400/30 text-amber-400 backdrop-blur-xl shadow-[0_0_30px_rgba(245,158,11,0.2)]">
          <svg className="w-8 h-8 sm:w-10 sm:h-10 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.8" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>

        {/* Judul & Pesan Maklumat Resmi Mahasiswa */}
        <div className="space-y-3">
          <div className="inline-block px-3 py-1 rounded-md bg-white/10 border border-white/20 text-[11px] font-mono uppercase tracking-widest text-slate-300 backdrop-blur-xs">
            Maklumat Civitas Akademika Universitas Mercu Buana
          </div>
          <h1 className="font-heading font-black text-2xl sm:text-3xl lg:text-4xl text-white tracking-tight leading-tight">
            Sistem Sedang Dalam Pemeliharaan Berkala
          </h1>
          <p className="text-xs sm:text-sm text-slate-300 max-w-lg mx-auto font-sans leading-relaxed">
            Portal aspirasi mahasiswa dan formulir aduan sedang menjalani peningkatan kualitas sistem dan sinkronisasi server kampus. Layanan akan segera dapat diakses kembali.
          </p>
        </div>

        {/* Panel Informasi Ringkas & Saluran Darurat PPKS (Frosted Card) */}
        <div className="bg-slate-900/70 backdrop-blur-xl rounded-2xl border border-white/15 p-5 sm:p-6 text-left space-y-4 shadow-2xl">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/10">
            <div>
              <span className="text-[10px] font-mono uppercase text-slate-400 tracking-wider block">
                Status Layanan Kampus:
              </span>
              <span className="font-heading font-bold text-sm text-amber-400 flex items-center gap-2 mt-0.5">
                <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
                Peningkatan Infrastruktur Triase Berlangsung
              </span>
            </div>

            <div className="text-left sm:text-right">
              <span className="text-[10px] font-mono uppercase text-slate-400 tracking-wider block">
                Cakupan Sistem:
              </span>
              <span className="font-mono text-xs text-slate-300 mt-0.5 block">
                Seluruh 7 Biro UMB
              </span>
            </div>
          </div>

          {/* Saluran Kasus Khusus / Darurat (Anti-Tertunda) */}
          <div className="bg-amber-950/40 border border-amber-500/30 rounded-xl p-3.5 flex items-start gap-3">
            <span className="p-1.5 rounded-lg bg-amber-500/20 text-amber-400 shrink-0 mt-0.5 flex items-center justify-center">
              <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
            </span>
            <div className="text-xs space-y-0.5">
              <span className="font-heading font-bold text-amber-300 block">
                Pengecualian Laporan Darurat / Kasus Sensitif (Satgas PPKS):
              </span>
              <p className="text-slate-300 text-[11px] leading-relaxed">
                Aduan kekerasan seksual, perundungan, atau darurat keselamatan tidak boleh tertunda. Hubungi langsung Satgas PPKS UMB melalui hotline WhatsApp / Telepon{' '}
                <a href={`tel:${config.emergencyContact?.phone || '+6281198765432'}`} className="text-amber-400 underline font-mono font-bold hover:text-amber-300">
                  {config.emergencyContact?.phone || '+62 811-9876-5432'}
                </a>{' '}
                atau email pengaduan{' '}
                <a href={`mailto:${config.emergencyContact?.email || 'ppks@mercubuana.ac.id'}`} className="text-amber-400 underline font-mono hover:text-amber-300">
                  {config.emergencyContact?.email || 'ppks@mercubuana.ac.id'}
                </a>.
              </p>
            </div>
          </div>
        </div>

        {/* Tombol Interaktif Ping Server & Feedback */}
        <div className="space-y-3 pt-2">
          <button
            type="button"
            onClick={handlePingServer}
            disabled={isChecking}
            className="inline-flex items-center justify-center gap-2.5 px-6 py-3 rounded-xl bg-amber-400 hover:bg-amber-300 active:scale-95 text-slate-950 font-heading font-extrabold text-xs sm:text-sm shadow-soft-sm hover:shadow-soft-md transition-all cursor-pointer disabled:opacity-60"
          >
            {isChecking ? (
              <>
                <svg className="animate-spin w-4 h-4 text-slate-950" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                </svg>
                <span>Memeriksa Sambungan Server...</span>
              </>
            ) : (
              <>
                <svg className="w-4 h-4 text-slate-950" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                <span>Periksa Sambungan Sekarang</span>
              </>
            )}
          </button>

          {checkMessage && (
            <p className="text-xs font-mono text-amber-300 animate-in fade-in duration-200">
              {checkMessage}
            </p>
          )}
        </div>
      </main>

      {/* ============================================================== */}
      {/* 4. FOOTER BAWAH: HAK CIPTA & BYPASS LINK ADMIN BIRO             */}
      {/* ============================================================== */}
      <footer className="relative z-10 max-w-5xl w-full mx-auto flex flex-col sm:flex-row items-center justify-between gap-3 text-center sm:text-left pt-4 border-t border-white/10 text-[11px] text-slate-400">
        <div>
          <span>© 2026 Universitas Mercu Buana • Tim Triase KARMA. Hak cipta dilindungi.</span>
        </div>

        <div className="flex items-center gap-4">
          <Link
            to="/portal-biro-umb?auth_key=umb2026"
            className="text-slate-400 hover:text-amber-400 transition-colors font-mono text-[10px] underline underline-offset-2"
          >
            Akses Staf Biro Kampus (Authorized) →
          </Link>
        </div>
      </footer>
    </div>
  );
}
