import { useState, useEffect } from 'react';

/**
 * SplashScreen Component — Clean Industrial Mobile Motion (Flutter / SwiftUI Precision)
 * 
 * Filosofi Desain:
 * - Clean, cinematic, zero-slop UI (tanpa radar murahan, tanpa persentase palsu).
 * - Entrance: Flutter Spring Physics (Scale-up + Soft Unblur) pada emblem utama.
 * - Staggered choreography: Emblem -> Title -> Subtitle -> Micro line progress.
 * - Exit: Natural optical expansion dissolve langsung menembus ke landing page hero.
 */
export default function SplashScreen({ onFinish }) {
  const [stage, setStage] = useState('entering'); // 'entering' | 'ready' | 'exiting'

  useEffect(() => {
    // 1. Tampilan tenang berwibawa (1.5 detik)
    const readyTimer = setTimeout(() => {
      setStage('ready');
    }, 1500);

    // 2. Mulai transisi keluar mulus (1.75 detik)
    const exitTimer = setTimeout(() => {
      setStage('exiting');
    }, 1750);

    // 3. Unmount bersih dari DOM setelah animasi exit selesai (2.25 detik)
    const finishTimer = setTimeout(() => {
      if (onFinish) onFinish();
    }, 2250);

    return () => {
      clearTimeout(readyTimer);
      clearTimeout(exitTimer);
      clearTimeout(finishTimer);
    };
  }, [onFinish]);

  return (
    <div
      className={`fixed inset-0 z-[100000] flex flex-col items-center justify-between py-12 px-6 bg-[#060a12] text-white overflow-hidden select-none ${
        stage === 'exiting' ? 'animate-flutter-warp-exit pointer-events-none' : ''
      }`}
      aria-hidden="true"
    >
      {/* Subtle atmospheric vignette */}
      <div className="absolute inset-0 bg-radial-gradient from-transparent via-[#060a12]/70 to-[#03060a] pointer-events-none" />

      {/* Top Bar: Label Pengenal Resmi UMB */}
      <div className="relative z-10 opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.1s_forwards] flex items-center gap-2">
        <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
        <span className="text-[10px] sm:text-[11px] font-mono uppercase tracking-[0.25em] text-slate-400 font-medium">
          Universitas Mercu Buana
        </span>
      </div>

      {/* Middle Stage: Dual Brand Identity & Wordmark */}
      <div className="relative z-10 flex flex-col items-center text-center max-w-sm w-full my-auto">
        
        {/* Brand Emblem Container — Hero Spring Entrance Physics */}
        <div className="relative mb-6 opacity-0 animate-[flutterHeroSpringEntrance_0.9s_cubic-bezier(0.16,1,0.3,1)_0.15s_forwards]">
          {/* Subtle Ambient Back-Glow */}
          <div className="absolute -inset-3 rounded-3xl bg-amber-500/10 blur-xl pointer-events-none" />
          
          <div className="relative flex items-center gap-4 px-6 py-4 rounded-2xl bg-white/[0.04] border border-white/10 shadow-[0_16px_36px_rgba(0,0,0,0.5)] backdrop-blur-md">
            <img
              src="/logo.png"
              alt="Logo KARMA"
              className="w-11 h-11 object-contain drop-shadow"
            />
            <div className="w-[1px] h-8 bg-white/15" />
            <img
              src="/logo_mercubuana.png"
              alt="Logo UMB"
              className="w-11 h-11 object-contain drop-shadow"
            />
          </div>
        </div>

        {/* Brand Title: KARMA */}
        <div className="opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.35s_forwards] space-y-1.5 mb-6">
          <h1 className="font-heading font-black text-3xl sm:text-4xl tracking-tight text-white flex items-center justify-center gap-1.5">
            <span>KARMA</span>
            <span className="text-amber-400 font-sans font-light">.</span>
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 font-sans tracking-normal max-w-[280px]">
            Keluhan Akademik & Respons Mahasiswa Otomatis
          </p>
        </div>

        {/* Minimal Precision Progress Track */}
        <div className="w-44 opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.5s_forwards]">
          <div className="h-[2px] w-full bg-white/10 rounded-full overflow-hidden relative">
            <div className="h-full bg-gradient-to-r from-amber-400 to-amber-300 rounded-full animate-[flutterLiquidProgress_1.5s_cubic-bezier(0.25,1,0.5,1)_forwards]" />
          </div>
        </div>

      </div>

      {/* Bottom Footer: Ekosistem Kampus */}
      <div className="relative z-10 opacity-0 animate-[flutterElementStagger_0.6s_cubic-bezier(0.16,1,0.3,1)_0.6s_forwards] flex items-center gap-3 text-[10px] font-mono text-slate-500 tracking-wider">
        <span>SISTEM TRIASE CERDAS</span>
        <span>•</span>
        <span>MERUYA • MENTENG • PEJATEN</span>
      </div>

    </div>
  );
}
