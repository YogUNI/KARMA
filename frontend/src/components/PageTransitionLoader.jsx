import { useState, useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';

/**
 * PageTransitionLoader — Transisi Antar Halaman Tingkat Industri
 * Memberikan feedback visual yang halus, mewah, dan otentik dengan identitas UMB & KARMA.
 * Menghindari spinner generic AI dengan konsep:
 * 1. Progress Bar Sutra di paling atas (Top Pace Bar)
 * 2. Glassmorphism Hub Capsule di tengah layar dengan dual-logo berdenyut & radar ring
 * 3. Teks status protokol triase yang dinamis dan berwibawa
 */
export default function PageTransitionLoader() {
  const location = useLocation();
  const [isLoading, setIsLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusText, setStatusText] = useState('Menghubungkan Sentra Triase...');
  const isFirstRender = useRef(true);

  useEffect(() => {
    // Lewatkan saat pertama kali aplikasi dibuka agar tidak mengganggu initial load
    if (isFirstRender.current) {
      isFirstRender.current = false;
      return;
    }

    // Tentukan pesan status berdasarkan rute tujuan
    const path = location.pathname;
    let label = 'Memuat Layanan Civitas...';
    if (path === '/') label = 'Membuka Beranda Terpadu UMB...';
    else if (path === '/kirim') label = 'Menyiapkan Lembar Aspirasi Mahasiswa...';
    else if (path === '/status') label = 'Menghubungkan Buku Register Triase...';
    else if (path === '/sukses') label = 'Menerbitkan Tanda Terima Digital...';
    else if (path.startsWith('/portal-biro')) label = 'Verifikasi Otoritas Konsol Biro...';
    else if (path.startsWith('/admin')) label = 'Menyelaraskan Dashboard Biro UMB...';

    setStatusText(label);
    setIsLoading(true);
    setProgress(15);

    // Timeline animasi transisi halus (smooth pacing curve)
    const t1 = setTimeout(() => setProgress(55), 70);
    const t2 = setTimeout(() => setProgress(88), 160);
    const t3 = setTimeout(() => setProgress(100), 240);
    const tEnd = setTimeout(() => {
      setIsLoading(false);
      setProgress(0);
    }, 340);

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
      className="fixed inset-0 z-[9999] pointer-events-none select-none flex flex-col justify-between"
    >
      {/* 1. TOP PROGRESS PACE BAR (Emas Amber UMB) */}
      <div className="w-full h-[3px] bg-transparent overflow-hidden">
        <div
          className="h-full bg-gradient-to-r from-amber-500 via-amber-400 to-amber-300 shadow-[0_0_12px_rgba(245,158,11,0.85)] transition-all duration-200 ease-out"
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* 2. CENTER INDUSTRIAL GLASS CAPSULE */}
      <div className="mx-auto my-auto flex flex-col items-center animate-in fade-in zoom-in-95 duration-200">
        <div className="relative px-5 py-4 rounded-2xl bg-slate-950/85 backdrop-blur-xl border border-slate-700/80 shadow-[0_20px_50px_rgba(15,23,42,0.45)] flex items-center gap-4 text-white">
          
          {/* Dual Ring Radar & Shield Emblem */}
          <div className="relative w-11 h-11 flex items-center justify-center shrink-0">
            {/* Spinning Orbital Dash Ring */}
            <div className="absolute inset-0 rounded-full border-2 border-dashed border-amber-400/60 animate-spin [animation-duration:3s]" />
            {/* Ambient Pulse Aura */}
            <div className="absolute inset-1 rounded-full bg-amber-500/15 animate-ping [animation-duration:2s]" />
            {/* Inner Shield Logo Emblem */}
            <div className="relative w-8 h-8 rounded-xl bg-gradient-to-br from-brand-950 to-slate-900 border border-amber-400/40 flex items-center justify-center shadow-inner">
              <img
                src="/logo.png"
                alt="KARMA Emblem"
                className="w-5 h-5 object-contain"
              />
            </div>
          </div>

          {/* Institutional Status Typography */}
          <div className="text-left space-y-0.5 pr-2">
            <div className="flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              <span className="font-mono text-[9px] font-bold uppercase tracking-widest text-amber-300">
                KARMA • SISTEM TRIASE UMB
              </span>
            </div>
            <p className="font-heading font-extrabold text-xs text-white tracking-wide">
              {statusText}
            </p>
          </div>
        </div>
      </div>

      {/* Bottom Spacer agar posisi center benar-benar simetris */}
      <div className="h-6" />
    </aside>
  );
}
