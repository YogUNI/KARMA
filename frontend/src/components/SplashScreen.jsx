import { useState, useEffect } from 'react';

/**
 * SplashScreen Component — Real Theatre & Concert Curtain Physics Experience
 * 
 * Fitur Fisika Kain Realistis:
 * 1. Selama tirai tertutup, kain sayap kiri & kanan berombak dan bergoyang lembut tertiup angin (wind flutter ripple).
 * 2. Terdapat lipatan vertikal bayangan beludru 3D berulang yang nyata.
 * 3. Ketika tirai dibuka (stage === 'opening'), kain mengkerut secara akordeon (accordion gather)
 *    dengan distorsi gelombang (skew) alami seperti saat tali penarik panggung ditarik cepat oleh kru teater.
 */
export default function SplashScreen({ onFinish }) {
  const [stage, setStage] = useState('entering'); // 'entering' | 'ready' | 'opening'

  useEffect(() => {
    // 1. Durasi panggung tertutup & presentasi brand (1.55 detik)
    const readyTimer = setTimeout(() => {
      setStage('ready');
    }, 1550);

    // 2. Mulai hordeng teater terbuka ke kiri & kanan (1.80 detik)
    const openTimer = setTimeout(() => {
      setStage('opening');
    }, 1800);

    // 3. Unmount bersih dari DOM setelah gorden mengkerut & terbuka sempurna (2.75 detik)
    const finishTimer = setTimeout(() => {
      if (onFinish) onFinish();
    }, 2750);

    return () => {
      clearTimeout(readyTimer);
      clearTimeout(openTimer);
      clearTimeout(finishTimer);
    };
  }, [onFinish]);

  const isOpening = stage === 'opening';

  return (
    <div
      className="fixed inset-0 z-[100000] overflow-hidden select-none pointer-events-none"
      aria-hidden="true"
    >
      {/* ============================================================== */}
      {/* SAYAP GORDEN KIRI (THEATRE VELVET DRAPE LEFT - WITH WIND SWAY) */}
      {/* ============================================================== */}
      <div
        className={`absolute inset-y-0 left-0 w-1/2 curtain-fabric-texture z-20 border-r border-amber-500/40 will-change-transform ${
          isOpening ? 'animate-curtain-open-left' : 'animate-curtain-flutter-left'
        }`}
      >
        {/* Shadow lipatan vertikal dramatis gorden kiri */}
        <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-transparent to-black/85 pointer-events-none" />
        
        {/* Aksen renda emas tipis di tepian pembuka gorden kiri */}
        <div className="absolute top-0 bottom-0 right-0 w-[3px] bg-gradient-to-b from-amber-400/50 via-amber-300 to-amber-500/50 shadow-[0_0_15px_rgba(251,191,36,0.7)]" />
      </div>

      {/* ============================================================== */}
      {/* SAYAP GORDEN KANAN (THEATRE VELVET DRAPE RIGHT - WITH WIND SWAY)*/}
      {/* ============================================================== */}
      <div
        className={`absolute inset-y-0 right-0 w-1/2 curtain-fabric-texture z-20 border-l border-amber-500/40 will-change-transform ${
          isOpening ? 'animate-curtain-open-right' : 'animate-curtain-flutter-right'
        }`}
      >
        {/* Shadow lipatan vertikal dramatis gorden kanan */}
        <div className="absolute inset-0 bg-gradient-to-l from-black/70 via-transparent to-black/85 pointer-events-none" />

        {/* Aksen renda emas tipis di tepian pembuka gorden kanan */}
        <div className="absolute top-0 bottom-0 left-0 w-[3px] bg-gradient-to-b from-amber-400/50 via-amber-300 to-amber-500/50 shadow-[0_0_15px_rgba(251,191,36,0.7)]" />
      </div>

      {/* ============================================================== */}
      {/* KONTEN LOGO & PRESENTASI PANGGUNG TENGAH                       */}
      {/* ============================================================== */}
      <div
        className={`absolute inset-0 z-30 flex flex-col items-center justify-between py-12 px-6 pointer-events-none ${
          isOpening ? 'animate-curtain-content-fade' : ''
        }`}
      >
        {/* Top Header: Badge Universitas Mercu Buana */}
        <div className="opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.1s_forwards] flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.8)]" />
          <span className="text-[10px] sm:text-[11px] font-mono uppercase tracking-[0.28em] text-amber-200/90 font-semibold drop-shadow">
            Universitas Mercu Buana
          </span>
        </div>

        {/* Middle Stage: Dual Brand Emblem & Title */}
        <div className="flex flex-col items-center text-center max-w-sm w-full my-auto">
          
          {/* Emblem Ganda Melayang di Depan Tirai */}
          <div className="relative mb-6 opacity-0 animate-[flutterHeroSpringEntrance_0.9s_cubic-bezier(0.16,1,0.3,1)_0.15s_forwards]">
            {/* Spotlight Back-Glow */}
            <div className="absolute -inset-4 rounded-3xl bg-amber-500/20 blur-2xl pointer-events-none" />
            
            <div className="relative flex items-center gap-4 px-6 py-4 rounded-2xl bg-slate-900/90 border border-amber-400/30 shadow-[0_20px_50px_rgba(0,0,0,0.8)] backdrop-blur-xl ring-1 ring-white/10">
              <img
                src="/logo.png"
                alt="Logo KARMA"
                className="w-11 h-11 object-contain drop-shadow-[0_4px_10px_rgba(251,191,36,0.5)]"
              />
              <div className="w-[1.5px] h-8 bg-gradient-to-b from-transparent via-amber-400/50 to-transparent" />
              <img
                src="/logo_mercubuana.png"
                alt="Logo UMB"
                className="w-11 h-11 object-contain drop-shadow-[0_4px_10px_rgba(56,189,248,0.5)]"
              />
            </div>
          </div>

          {/* Judul KARMA */}
          <div className="opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.35s_forwards] space-y-1.5 mb-6">
            <h1 className="font-heading font-black text-3xl sm:text-4xl tracking-tight text-white flex items-center justify-center gap-1.5 drop-shadow-lg">
              <span>KARMA</span>
              <span className="text-amber-400 font-sans font-light">.</span>
            </h1>
            <p className="text-xs sm:text-sm text-slate-300 font-sans tracking-normal max-w-[290px] drop-shadow">
              Keluhan Akademik & Respons Mahasiswa Otomatis
            </p>
          </div>

          {/* Garis Progres Emas Mewah */}
          <div className="w-48 opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.5s_forwards]">
            <div className="h-[2px] w-full bg-white/15 rounded-full overflow-hidden relative shadow-inner">
              <div className="h-full bg-gradient-to-r from-amber-400 via-yellow-300 to-amber-500 rounded-full animate-[flutterLiquidProgress_1.5s_cubic-bezier(0.25,1,0.5,1)_forwards] shadow-[0_0_10px_rgba(251,191,36,0.9)]" />
            </div>
          </div>

        </div>

        {/* Bottom Footer: Ekosistem Kampus */}
        <div className="opacity-0 animate-[flutterElementStagger_0.6s_cubic-bezier(0.16,1,0.3,1)_0.6s_forwards] flex items-center gap-3 text-[10px] font-mono text-slate-400 tracking-wider">
          <span>SISTEM TRIASE CERDAS</span>
          <span>•</span>
          <span>MERUYA • MENTENG • PEJATEN</span>
        </div>

      </div>
    </div>
  );
}
