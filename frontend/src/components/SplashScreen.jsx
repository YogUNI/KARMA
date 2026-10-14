import { useState, useEffect } from 'react';

/**
 * SplashScreen Component — World-Class Flutter/Dart Kinetic Animation Experience
 * 
 * Terinspirasi dari motion graphics Flutter tingkat tinggi:
 * 1. Deep Space Ambient Glow & Dynamic Dual-tone Laser Cones
 * 2. Rotating Concentric HUD Gyroscope Rings (Flutter CustomPainter feel)
 * 3. 3D Floating Glass Deck with Dual Brands & Shimmer Light Ray
 * 4. Staggered Kinetic Typography (K • A • R • M • A letter-by-letter spring physics)
 * 5. Multi-Phase Telemetry Pipeline Status (Engine NLP, Triase 7 Biro, Portal Civitas)
 * 6. Precision Micro-Tick Progress with Quantum Amber/Cyan Hue
 * 7. Cinematic Hyper-Drive Aperture Expansion Exit
 */
export default function SplashScreen({ onFinish }) {
  const [telemetryIndex, setTelemetryIndex] = useState(0);
  const [percent, setPercent] = useState(12);
  const [stage, setStage] = useState('entering'); // 'entering' | 'ready' | 'exiting'

  const telemetrySteps = [
    { text: 'MEMUAT ARSITEKTUR TRIASE...', sub: 'NLP Multi-Stage Engine v2.4' },
    { text: 'MENGHUBUNGKAN 7 BIRO UMB...', sub: 'BSP • BAP • BPM • BTI • BAK • BIMA • PPKS' },
    { text: 'KALIBRASI MODEL KLASIFIKASI...', sub: 'IndoBERT & Gemini Pipeline Ready' },
    { text: 'PORTAL KARMA TERVERIFIKASI', sub: 'Selamat Datang Civitas Mercu Buana' },
  ];

  useEffect(() => {
    // 1. Telemetry status stepper
    const step1 = setTimeout(() => {
      setTelemetryIndex(1);
      setPercent(48);
    }, 550);

    const step2 = setTimeout(() => {
      setTelemetryIndex(2);
      setPercent(82);
    }, 1150);

    const step3 = setTimeout(() => {
      setTelemetryIndex(3);
      setPercent(100);
      setStage('ready');
    }, 1750);

    // 2. Mulai Cinematic Smooth Aperture Exit
    const exitTimer = setTimeout(() => {
      setStage('exiting');
    }, 2000);

    // 3. Selesai dan unmount dari DOM tepat saat animasi exit selesai
    const finishTimer = setTimeout(() => {
      if (onFinish) onFinish();
    }, 2650);

    return () => {
      clearTimeout(step1);
      clearTimeout(step2);
      clearTimeout(step3);
      clearTimeout(exitTimer);
      clearTimeout(finishTimer);
    };
  }, [onFinish]);

  const brandChars = ['K', 'A', 'R', 'M', 'A'];

  return (
    <div
      className={`fixed inset-0 z-[100000] flex items-center justify-center bg-[#030712] overflow-hidden select-none ${
        stage === 'exiting' ? 'animate-flutter-warp-exit pointer-events-none' : ''
      }`}
      aria-hidden="true"
    >
      {/* ============================================================== */}
      {/* 1. ATMOSPHERIC AMBIENT & GLOW PARTICLES (Flutter Shader style) */}
      {/* ============================================================== */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {/* Deep ambient energy orb 1 (Amber / Gold) */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[650px] h-[650px] rounded-full bg-gradient-to-tr from-amber-500/20 via-orange-500/10 to-transparent blur-[110px] animate-flutter-beacon" />
        
        {/* Deep ambient energy orb 2 (Cyan / Indigo UMB) */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[520px] h-[520px] rounded-full bg-gradient-to-bl from-cyan-500/15 via-blue-600/10 to-transparent blur-[90px] animate-flutter-beacon" style={{ animationDelay: '-1.8s' }} />

        {/* Dynamic Dot Grid Matrix */}
        <div className="absolute inset-0 bg-dots-pattern opacity-[0.14]" />

        {/* Concentric Sonar Waves (Flutter radar ping) */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[340px] h-[340px] rounded-full border border-amber-400/25 animate-flutter-ping-1 pointer-events-none" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[460px] h-[460px] rounded-full border border-cyan-400/20 animate-flutter-ping-2 pointer-events-none" />
      </div>

      {/* ============================================================== */}
      {/* 2. KINETIC GYROSCOPE RINGS (Rotational Vector Graphics)        */}
      {/* ============================================================== */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[360px] h-[360px] sm:w-[420px] sm:h-[420px] pointer-events-none">
        {/* Outer segmented ring */}
        <div className="absolute inset-0 rounded-full border border-dashed border-white/10 animate-flutter-spin-slow" />
        
        {/* Middle counter-rotating compass ring */}
        <div className="absolute inset-6 rounded-full border border-cyan-500/15 animate-flutter-spin-reverse [border-top-color:rgba(251,191,36,0.6)]" />

        {/* Inner geometric accent markers */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-1.5 h-1.5 rounded-full bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.9)]" />
        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(34,211,238,0.9)]" />
      </div>

      {/* ============================================================== */}
      {/* 3. CORE KINETIC CARD & TYPOGRAPHY STAGE                        */}
      {/* ============================================================== */}
      <div className="relative z-10 flex flex-col items-center text-center px-6 max-w-md w-full">
        
        {/* Dual Brand Holographic Floating Pill */}
        <div className="animate-flutter-card mb-8 relative group">
          {/* Neon back-glow */}
          <div className="absolute -inset-2 rounded-3xl bg-gradient-to-r from-amber-500/30 via-cyan-500/20 to-blue-600/30 blur-xl opacity-80" />
          
          <div className="relative overflow-hidden flex items-center gap-4 px-6 py-3.5 rounded-2xl bg-slate-900/80 backdrop-blur-2xl border border-white/20 shadow-[0_20px_50px_rgba(0,0,0,0.6)] ring-1 ring-white/15">
            {/* Shimmer Light Sweep Effect */}
            <div className="absolute inset-0 w-1/2 h-full bg-gradient-to-r from-transparent via-white/15 to-transparent pointer-events-none animate-flutter-shimmer" />

            {/* Logo KARMA */}
            <div className="relative flex items-center justify-center w-11 h-11 rounded-xl bg-amber-500/10 border border-amber-400/30 shadow-inner">
              <img
                src="/logo.png"
                alt="Logo KARMA"
                className="w-8 h-8 object-contain drop-shadow-[0_4px_8px_rgba(251,191,36,0.5)] transform transition-transform hover:scale-110"
              />
            </div>

            {/* Glowing Divider */}
            <div className="h-8 w-[1.5px] bg-gradient-to-b from-transparent via-white/30 to-transparent" />

            {/* Logo Universitas Mercu Buana */}
            <div className="relative flex items-center justify-center w-11 h-11 rounded-xl bg-cyan-500/10 border border-cyan-400/30 shadow-inner">
              <img
                src="/logo_mercubuana.png"
                alt="Logo UMB"
                className="w-8 h-8 object-contain drop-shadow-[0_4px_8px_rgba(34,211,238,0.5)] transform transition-transform hover:scale-110"
              />
            </div>
          </div>
        </div>

        {/* Kinetic Staggered Brand Typography */}
        <div className="flex items-center justify-center gap-1.5 sm:gap-2 mb-2 font-heading font-black text-4xl sm:text-5xl tracking-wider text-white">
          {brandChars.map((char, idx) => (
            <span
              key={idx}
              className="inline-block transform drop-shadow-[0_0_20px_rgba(255,255,255,0.4)]"
              style={{
                animation: 'flutterCharFly 0.75s cubic-bezier(0.16, 1, 0.3, 1) forwards',
                animationDelay: `${0.15 + idx * 0.08}s`,
                opacity: 0,
              }}
            >
              {char}
            </span>
          ))}
          <span 
            className="w-2.5 h-2.5 rounded-full bg-gradient-to-br from-amber-400 to-orange-500 shadow-[0_0_12px_rgba(251,191,36,0.9)] ml-1 animate-pulse" 
            style={{ animationDelay: '0.6s' }}
          />
        </div>

        {/* Institution Badge */}
        <div className="animate-flutter-badge-glow flex items-center gap-2 mb-8">
          <span className="h-px w-6 bg-gradient-to-r from-transparent to-slate-500" />
          <p className="text-[11px] font-mono uppercase tracking-[0.32em] text-cyan-200/90 font-semibold drop-shadow">
            UNIVERSITAS MERCU BUANA
          </p>
          <span className="h-px w-6 bg-gradient-to-l from-transparent to-slate-500" />
        </div>

        {/* ============================================================== */}
        {/* 4. HUD TELEMETRY BAR & PROGRESSIVE MICRO METRICS                */}
        {/* ============================================================== */}
        <div className="w-full max-w-xs space-y-2.5">
          {/* Progress Header with Live Percentage */}
          <div className="flex items-center justify-between text-[11px] font-mono tracking-wider">
            <span className="text-slate-400 flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping inline-block" />
              SYSTEM BOOT
            </span>
            <span className="text-amber-400 font-bold tabular-nums">
              {percent}%
            </span>
          </div>

          {/* Fluid Progress Track with Glow Head */}
          <div className="relative h-2 w-full bg-slate-900/90 rounded-full overflow-hidden p-[1px] border border-white/10 shadow-[inset_0_1px_3px_rgba(0,0,0,0.8)]">
            <div
              className="h-full rounded-full bg-gradient-to-r from-cyan-500 via-amber-400 to-amber-300 transition-all duration-500 ease-out shadow-[0_0_14px_rgba(251,191,36,0.85)] relative"
              style={{ width: `${percent}%` }}
            >
              {/* Head Sparkle */}
              <div className="absolute right-0 top-1/2 -translate-y-1/2 w-2 h-2 rounded-full bg-white shadow-[0_0_8px_#fff]" />
            </div>
          </div>

          {/* Multi-Step Telemetry Status Text */}
          <div className="h-10 flex flex-col items-center justify-center">
            <p className="text-[11px] font-mono font-medium text-slate-300 tracking-wider transition-all duration-300">
              {telemetrySteps[telemetryIndex].text}
            </p>
            <p className="text-[9px] font-mono text-slate-500 tracking-widest uppercase transition-all duration-300 mt-0.5">
              {telemetrySteps[telemetryIndex].sub}
            </p>
          </div>
        </div>

      </div>
    </div>
  );
}
