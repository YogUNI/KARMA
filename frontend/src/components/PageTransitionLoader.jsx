import { useState, useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * PageTransitionLoader — Dialog Loading Institusional Kampus UMB
 * Gaya: Modal dialog bersih dengan latar belakang smoke gelap (backdrop-blur),
 * logo resmi KARMA x UMB, teks proses akademis, dan progress bar sutra khas SIA UMB.
 */
export default function PageTransitionLoader() {
  const location = useLocation();
  const [isLoading, setIsLoading] = useState(false);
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
    setIsLoading(true);
    setProgress(15);

    // Animasi progress line mulus bertahap
    const t1 = setTimeout(() => setProgress(50), 90);
    const t2 = setTimeout(() => setProgress(85), 200);
    const t3 = setTimeout(() => setProgress(100), 320);
    const tEnd = setTimeout(() => {
      setIsLoading(false);
      setProgress(0);
    }, 450);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
      clearTimeout(tEnd);
    };
  }, [location.pathname]);

  if (!isLoading) return null;

  return (
    <aside
      role="status"
      aria-live="polite"
      aria-label="Memuat Halaman"
      className="fixed inset-0 z-[9999] flex items-center justify-center p-4 select-none"
    >
      {/* 1. LATAR BELAKANG GELAP SMOKE (DARK SMOKE BACKDROP BLUR) */}
      <div className="absolute inset-0 bg-slate-950/45 backdrop-blur-[3px] transition-opacity duration-300 animate-in fade-in" />

      {/* 2. CARD MODAL DIALOG BERSIH BERUKURAN PAS KHAS SISTEM KAMPUS */}
      <div className="relative z-10 w-full max-w-lg bg-white rounded-2xl shadow-[0_25px_60px_-15px_rgba(15,23,42,0.35)] border border-slate-200/90 p-6 sm:p-7 space-y-5 animate-in zoom-in-95 fade-in duration-200">
        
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

        {/* Progress Bar Sutra Biru Navy UMB & Emas */}
        <div className="space-y-1.5 pt-1">
          <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden p-0.5 border border-slate-200/60">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-950 via-brand-900 to-amber-500 shadow-sm transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
            <span>Sistem Triase Cerdas Terpadu</span>
            <span className="font-bold text-slate-600">{progress}%</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
