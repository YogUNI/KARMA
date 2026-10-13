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
      {/* 1. LATAR BELAKANG GELAP SMOKE BOKEH (DEEP LIQUID BACKDROP BLUR) */}
      <div 
        className={`absolute inset-0 bg-slate-950/60 backdrop-blur-md transition-opacity duration-200 ${
          isFadingOut ? 'opacity-0' : 'opacity-100'
        }`} 
      />

      {/* 2. CARD MODAL DIALOG APPLE LIQUID GLASS (SPECULAR REFLECTION & DEEP DEPTH) */}
      <div 
        className={`relative z-10 w-full max-w-md bg-gradient-to-b from-white/90 via-white/85 to-white/80 backdrop-blur-2xl rounded-3xl p-6 sm:p-7 space-y-4.5 transition-all duration-200 ease-out shadow-[0_30px_70px_-15px_rgba(0,0,0,0.45),inset_0_1px_1.5px_rgba(255,255,255,1),inset_0_-1px_1px_rgba(0,0,0,0.05)] border border-white/90 ring-1 ring-slate-950/10 ${
          isFadingOut ? 'scale-[0.98] opacity-0' : 'scale-100 opacity-100 animate-in zoom-in-95'
        }`}
      >
        {/* Teks Pesan Pengguna (Elegan, Tajam & Mudah Dibaca) */}
        <div className="space-y-1.5 text-center sm:text-left">
          <h3 className="font-heading font-extrabold text-sm sm:text-base text-slate-900 leading-snug tracking-tight">
            Mohon tunggu, permintaan Anda sedang diproses...
          </h3>
          <p className="text-xs text-slate-600 font-sans leading-relaxed">
            {statusText}
          </p>
        </div>

        {/* Progress Bar Sutra Biru Navy UMB & Emas dengan Efek Mengalir (Flowing Stream) */}
        <div className="space-y-2 pt-1">
          <div className="w-full h-2.5 rounded-full bg-slate-900/5 backdrop-blur-md overflow-hidden p-0.5 border border-white/90 relative shadow-[inset_0_1px_2px_rgba(0,0,0,0.1)]">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-950 via-amber-500 to-brand-900 shadow-sm transition-all duration-300 ease-out animate-flowing-shimmer relative overflow-hidden"
              style={{ width: `${progress}%` }}
            >
              {/* Garis kilau air sutra bergerak di atas progress bar */}
              <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/50 to-transparent animate-flowing-shimmer" />
            </div>
          </div>
          <div className="flex items-center justify-between text-[11px] font-mono text-slate-500 font-medium tracking-tight">
            <span>Sistem Triase Cerdas Terpadu</span>
            <span className="font-bold text-slate-800 transition-all duration-200">{progress}%</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

