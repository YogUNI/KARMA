import { useState, useEffect } from 'react';

/**
 * SplashScreen Component
 * Terinspirasi dari fluid motion Flutter & SwiftUI native:
 * - Staggered entrance (Logo -> Micro-badge -> Progress stream)
 * - Physical spring & blur dissolve curves (cubic-bezier(0.16, 1, 0.3, 1))
 * - Soft curtain reveal exit ke landing page
 */
export default function SplashScreen({ onFinish }) {
  const [stage, setStage] = useState('entering'); // 'entering' | 'ready' | 'exiting'

  useEffect(() => {
    // 1. Durasi animasi masuk & progress pengisian sistem (1.7 detik)
    const progressTimer = setTimeout(() => {
      setStage('ready');
    }, 1700);

    // 2. Mulai transisi keluar halus / curtain reveal (1.85 detik)
    const exitTimer = setTimeout(() => {
      setStage('exiting');
    }, 1850);

    // 3. Selesai dan unmount dari DOM (2.45 detik)
    const finishTimer = setTimeout(() => {
      if (onFinish) onFinish();
    }, 2450);

    return () => {
      clearTimeout(progressTimer);
      clearTimeout(exitTimer);
      clearTimeout(finishTimer);
    };
  }, [onFinish]);

  return (
    <div
      className={`fixed inset-0 z-[100000] flex items-center justify-center bg-slate-950 overflow-hidden select-none ${
        stage === 'exiting' ? 'animate-flutter-exit pointer-events-none' : ''
      }`}
      aria-hidden="true"
    >
      {/* Background Radial Halo Glow Atmosferik */}
      <div className="absolute w-[500px] h-[500px] rounded-full bg-gradient-to-tr from-amber-500/15 via-indigo-500/10 to-transparent blur-3xl pointer-events-none animate-flutter-halo" />

      {/* Grid pattern halus latar belakang */}
      <div className="absolute inset-0 bg-dots-pattern opacity-10 pointer-events-none" />

      {/* Konten Inti Tengah */}
      <div className="relative z-10 flex flex-col items-center text-center px-6 max-w-sm w-full">
        
        {/* Dual Brand Icon Container dengan Efek Glass & Shadow */}
        <div className="animate-flutter-scale mb-7 relative">
          {/* Subtle Outer Ring Glow */}
          <div className="absolute -inset-2.5 rounded-3xl bg-amber-400/20 blur-md pointer-events-none" />
          
          <div className="relative flex items-center gap-3.5 px-4 py-3 rounded-2xl bg-white/[0.08] backdrop-blur-xl border border-white/20 shadow-2xl ring-1 ring-white/10">
            <img
              src="/logo.png"
              alt="Logo KARMA"
              className="w-10 h-10 object-contain drop-shadow-md"
            />
            <span className="w-px h-6 bg-white/20" />
            <img
              src="/logo_mercubuana.png"
              alt="Logo UMB"
              className="w-10 h-10 object-contain drop-shadow-md"
            />
          </div>
        </div>

        {/* Brand Wordmark Title */}
        <div className="animate-flutter-scale space-y-1 mb-5">
          <h1 className="font-heading font-black text-3xl sm:text-4xl text-white tracking-tight flex items-center justify-center gap-2">
            <span>KARMA</span>
            <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
          </h1>
          <p className="text-[11px] font-mono uppercase tracking-[0.22em] text-slate-400 font-semibold animate-flutter-badge">
            UNIVERSITAS MERCU BUANA
          </p>
        </div>

        {/* Liquid Progress Stream Line */}
        <div className="w-48 h-[3px] bg-slate-800/80 rounded-full overflow-hidden p-[0.5px] border border-slate-700/50 mb-3 shadow-inner">
          <div className="h-full bg-gradient-to-r from-amber-400 via-amber-300 to-emerald-400 rounded-full animate-flutter-progress shadow-[0_0_12px_rgba(251,191,36,0.8)]" />
        </div>

        {/* Micro Subtitle Status */}
        <span className="text-[10px] font-mono text-slate-500 tracking-wider">
          {stage === 'ready' || stage === 'exiting' ? 'MEMBUKA PORTAL CIVITAS...' : 'MEMUAT SISTEM TRIASE...'}
        </span>

      </div>
    </div>
  );
}
