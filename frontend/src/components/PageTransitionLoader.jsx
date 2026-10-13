import { useState, useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * PageTransitionLoader — Dialog Loading Institusional Kampus UMB
 * Gaya: Modal dialog bersih dengan latar belakang smoke gelap (backdrop-blur),
 * logo resmi KARMA x UMB, teks proses akademis, dan progress bar sutra khas SIA UMB.
 * Aliran animasi dibuat bertahap dan halus (ultra smooth flow) dengan fade out lembut.
 */
export default function PageTransitionLoader() {
  const location = useLocation();
  const [isVisible, setIsVisible] = useState(false);
  const [isFadingOut, setIsFadingOut] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusText, setStatusText] = useState('Mohon tunggu, permintaan Anda sedang diproses...');
  const isFirstRender = useRef(true);

  useEffect(() => {
    // Lewatkan saat pertama kali aplikasi dibuka agar tidak mengganggu initial load
    if (isFirstRender.current) {
      isFirstRender.current = false;
      return;
    }

    // Pesan kontekstual sesuai rute tujuan yang sedang dituju mahasiswa
    const path = location.pathname;
    let label = 'Mohon tunggu, data sedang diselaraskan dengan server kampus...';
    if (path === '/') label = 'Membuka portal aspirasi terpadu Universitas Mercu Buana...';
    else if (path === '/kirim') label = 'Menyiapkan lembar formulir aspirasi & proteksi privasi...';
    else if (path === '/status') label = 'Menghubungkan ke buku register pelacakan triase biro...';
    else if (path === '/sukses') label = 'Menerbitkan tanda terima digital & resi tiket resmi...';
    else if (path.startsWith('/portal-biro')) label = 'Memvalidasi kredensial otoritas verifikator biro...';
    else if (path.startsWith('/admin')) label = 'Menyiapkan konsol tindak lanjut & disposisi tiket...';

    setStatusText(label);
    setIsVisible(true);
    setIsFadingOut(false);
    setProgress(15);

    // Timing mengalir sutra bertahap (ultra smooth progressive flow ~720ms total)
    const t1 = setTimeout(() => setProgress(38), 100);
    const t2 = setTimeout(() => setProgress(65), 260);
    const t3 = setTimeout(() => setProgress(88), 440);
    const t4 = setTimeout(() => setProgress(100), 620);
    
    // Mulai fade-out lembut saat progress penuh
    const tFade = setTimeout(() => {
      setIsFadingOut(true);
    }, 720);

    // Selesai & bersihkan unmount
    const tEnd = setTimeout(() => {
      setIsVisible(false);
      setIsFadingOut(false);
      setProgress(0);
    }, 940);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
      clearTimeout(t4);
      clearTimeout(tFade);
      clearTimeout(tEnd);
    };
  }, [location.pathname]);

  if (!isVisible) return null;

  return (
    <aside
      role="status"
      aria-live="polite"
      aria-label="Memuat Halaman"
      className={`fixed inset-0 z-[9999] flex items-center justify-center p-4 select-none transition-opacity duration-200 ease-out ${
        isFadingOut ? 'opacity-0 pointer-events-none' : 'opacity-100'
      }`}
    >
      {/* 1. LATAR BELAKANG GELAP SMOKE (DARK SMOKE BACKDROP BLUR) */}
      <div 
        className={`absolute inset-0 bg-slate-950/45 backdrop-blur-[3.5px] transition-opacity duration-200 ${
          isFadingOut ? 'opacity-0' : 'opacity-100'
        }`} 
      />

      {/* 2. CARD MODAL DIALOG BERSIH BERUKURAN PAS KHAS SISTEM KAMPUS */}
      <div 
        className={`relative z-10 w-full max-w-lg bg-white rounded-2xl shadow-[0_25px_60px_-15px_rgba(15,23,42,0.35)] border border-slate-200/90 p-6 sm:p-7 space-y-5 transition-all duration-200 ease-out ${
          isFadingOut ? 'scale-[0.98] opacity-0' : 'scale-100 opacity-100 animate-in zoom-in-95'
        }`}
      >
        
        {/* Header Dialog: Co-Branding Logo & Indikator */}
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div className="flex items-center gap-2.5">
            <img
              src="/logo.png"
              alt="Logo KARMA"
              className="h-7 w-7 object-contain drop-shadow-2xs"
            />
            <span className="h-4 w-[1.5px] bg-slate-200 rounded-full" />
            <img
              src="/logo_mercubuana.png"
              alt="Logo UMB"
              className="h-6 w-auto object-contain"
            />
            <span className="font-heading font-black text-xs text-brand-950 tracking-tight pl-1">
              KARMA <span className="text-[10px] font-mono font-medium text-slate-400">• UMB</span>
            </span>
          </div>

          <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-amber-50 border border-amber-200/80 text-[10px] font-mono font-bold text-amber-900">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse" />
            MEMPROSES
          </span>
        </div>

        {/* Teks Pesan Pengguna (Sesuai Referensi Pengguna yang Rapi & Ramah) */}
        <div className="space-y-1.5 text-center sm:text-left pt-1">
          <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900 leading-snug">
            Mohon tunggu, permintaan Anda sedang diproses...
          </h3>
          <p className="text-xs text-slate-500 font-sans leading-relaxed">
            {statusText}
          </p>
        </div>

        {/* Progress Bar Sutra Biru Navy UMB & Emas dengan Efek Mengalir (Flowing Stream) */}
        <div className="space-y-1.5 pt-1">
          <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden p-0.5 border border-slate-200/60 relative">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-950 via-amber-500 to-brand-900 shadow-sm transition-all duration-300 ease-out animate-flowing-shimmer relative overflow-hidden"
              style={{ width: `${progress}%` }}
            >
              {/* Garis kilau air sutra bergerak di atas progress bar */}
              <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/35 to-transparent animate-flowing-shimmer" />
            </div>
          </div>
          <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
            <span>Sistem Triase Cerdas Terpadu</span>
            <span className="font-bold text-slate-600 transition-all duration-200">{progress}%</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

