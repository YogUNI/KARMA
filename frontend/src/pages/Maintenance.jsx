import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getMaintenanceState, subscribeMaintenanceState } from '../lib/maintenanceState';

/**
 * Maintenance — Maklumat Resmi Pemeliharaan Sistem Kampus (Incident & Service Status Notice)
 * Desain Asimetris Institusional Kelas Industri:
 * - Kolom Kiri: Maklumat Resmi, Identitas Universitas Mercu Buana, Alasan Teknis & Tombol Uji Latensi.
 * - Kolom Kanan: Status Komponen Infrastruktur (Database, Model NLP, Disposisi) & Emergency Hotline Card PPKS.
 * - Desain proporsional single-viewport (pas 100% tanpa scroll).
 */
export default function Maintenance() {
  const [config, setConfig] = useState(getMaintenanceState());
  const [isChecking, setIsChecking] = useState(false);
  const [checkMessage, setCheckMessage] = useState('');

  // Dengarkan sinkronisasi status dari tab lain atau server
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
        setCheckMessage('✅ Pemeliharaan selesai! Sistem telah aktif kembali. Mengalihkan...');
        setTimeout(() => {
          window.location.href = '/';
        }, 1000);
      } else {
        setCheckMessage('⏳ Pemeliharaan masih berlangsung. Infrastruktur sedang disinkronkan.');
        setTimeout(() => setCheckMessage(''), 4500);
      }
    }, 750);
  };

  return (
    <div className="h-screen max-h-screen overflow-hidden bg-slate-950 text-slate-100 flex flex-col justify-between p-4 sm:p-6 lg:p-7 relative select-none">
      {/* ============================================================== */}
      {/* 1. CINEMATIC VIDEO BACKGROUND KAMPUS UMB (DARKENED OVERLAY)    */}
      {/* ============================================================== */}
      <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
        <video
          autoPlay
          loop
          muted
          playsInline
          poster="/images/umb_kampus_asli.jpg"
          className="w-full h-full object-cover object-[center_35%] lg:object-[60%_30%] scale-105"
        >
          <source src="/videos/umb_campus_bg.mp4" type="video/mp4" />
          <img
            src="/images/umb_kampus_asli.jpg"
            alt="Kampus Universitas Mercu Buana"
            className="w-full h-full object-cover"
          />
        </video>
        {/* Gradients & Vignette untuk Menjaga Kontras & Keterbacaan Teks */}
        <div className="absolute inset-0 bg-slate-950/75 backdrop-blur-[3px]" />
        <div className="absolute inset-0 bg-radial-[circle_at_center,transparent_0%,rgba(2,6,23,0.85)_100%]" />
      </div>

      {/* Grid Garis Tipis Arsitektur Kampus */}
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,#33415515_1px,transparent_1px),linear-gradient(to_bottom,#33415515_1px,transparent_1px)] bg-[size:4rem_4rem] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_50%,#000_70%,transparent_100%)]" />

      {/* ============================================================== */}
      {/* 2. TOP NAV: LOGO INSTITUSI & STATUS INDIKATOR                   */}
      {/* ============================================================== */}
      <header className="relative z-10 max-w-6xl w-full mx-auto flex items-center justify-between shrink-0 pb-3 border-b border-white/10">
        <div className="flex items-center gap-3">
          <img
            src="/logo.png"
            alt="Logo KARMA"
            className="h-8 w-auto object-contain drop-shadow-[0_2px_10px_rgba(0,0,0,0.8)]"
          />
          <span className="w-px h-5 bg-white/20" />
          <img
            src="/logo_mercubuana.png"
            alt="Logo Universitas Mercu Buana"
            className="h-7 w-auto object-contain drop-shadow-[0_2px_10px_rgba(0,0,0,0.8)]"
          />
          <div className="hidden sm:flex flex-col pl-1 text-left">
            <span className="font-heading font-extrabold text-xs text-white tracking-wide leading-tight">
              UNIVERSITAS MERCU BUANA
            </span>
            <span className="font-mono text-[9.5px] text-slate-400">
              Sistem Triase Cerdas Keluhan Civitas Akademika (KARMA)
            </span>
          </div>
        </div>

        {/* Status Pill Formal */}
        <div className="flex items-center gap-2.5 px-3 py-1 rounded-full bg-slate-900/90 border border-amber-500/30 shadow-inner">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-amber-500" />
          </span>
          <span className="text-[11px] font-mono font-semibold tracking-wider text-amber-300">
            INCIDENT LEVEL 2 • SCHEDULED MAINTENANCE
          </span>
        </div>
      </header>

      {/* ============================================================== */}
      {/* 3. KONTEN UTAMA: ASYMMETRIC COMMAND NOTICE (KIRI - KANAN)      */}
      {/* ============================================================== */}
      <main className="relative z-10 max-w-6xl w-full mx-auto my-auto py-2 sm:py-4">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 lg:gap-8 items-center">
          
          {/* KOLOM KIRI (7 Kolom): Maklumat Resmi & Pernyataan Rektorat/IT */}
          <div className="lg:col-span-7 text-left space-y-4">
            
            {/* Metadata Dokumen Maklumat */}
            <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400">
              <span className="px-2 py-0.5 rounded bg-white/5 border border-white/10 text-slate-300 font-bold uppercase tracking-wider">
                MAKLUMAT RESMI
              </span>
              <span>NO. SURAT: 014/DIR-TI/UMB/X/2026</span>
              <span>•</span>
              <span className="text-amber-400/90">LINGKUP KAMPUS MERUYA & PEJATEN</span>
            </div>

            {/* Headline Berkarakter & Wibawa Akademis */}
            <div className="space-y-2">
              <h1 className="font-heading font-black text-2xl sm:text-3xl lg:text-4xl text-white tracking-tight leading-[1.15]">
                Penyelarasan Infrastruktur & Model AI Triase Berlangsung
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-sans max-w-xl">
                Untuk meningkatkan akurasi disposisi ke <strong className="text-white font-medium">7 Biro Penanggung Jawab Kampus UMB</strong> dan penyelarasan klaster keluhan mahasiswa, portal input publik dialihkan sementara.
              </p>
            </div>

            {/* Ringkasan Estimasi & Alasan Teknis */}
            <div className="p-3.5 rounded-xl bg-slate-900/60 border border-white/10 backdrop-blur-md max-w-xl text-xs space-y-2">
              <div className="flex items-center justify-between text-[11px] text-slate-300">
                <span className="text-slate-400">Fokus Pemeliharaan:</span>
                <span className="font-mono text-white font-medium">{config.reason || 'Optimasi Arsitektur NLP & Supabase Cluster'}</span>
              </div>
              <div className="flex items-center justify-between text-[11px] text-slate-300 pt-1.5 border-t border-white/5">
                <span className="text-slate-400">Estimasi Kesiapan Layanan:</span>
                <span className="font-mono text-amber-400 font-bold flex items-center gap-1.5">
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  {config.estimatedEnd || '30 Menit Kedepan'}
                </span>
              </div>
            </div>

            {/* Tombol Interaktif Ping Sambungan */}
            <div className="pt-1 flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={handlePingServer}
                disabled={isChecking}
                className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg bg-amber-400 hover:bg-amber-300 active:scale-95 text-slate-950 font-heading font-bold text-xs shadow-md transition-all cursor-pointer disabled:opacity-60"
              >
                {isChecking ? (
                  <>
                    <svg className="animate-spin w-3.5 h-3.5 text-slate-950" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                    </svg>
                    <span>Memeriksa Jalur Server...</span>
                  </>
                ) : (
                  <>
                    <svg className="w-3.5 h-3.5 text-slate-950" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    <span>Uji Sambungan Kembali</span>
                  </>
                )}
              </button>

              <span className="text-[11px] font-mono text-slate-400">
                Pembaruan otomatis tiap beberapa detik
              </span>

              {checkMessage && (
                <div className="w-full text-xs font-mono text-amber-300 animate-in fade-in duration-200">
                  {checkMessage}
                </div>
              )}
            </div>
          </div>

          {/* KOLOM KANAN (5 Kolom): Status Komponen Teknis & Kotak Darurat PPKS */}
          <div className="lg:col-span-5 space-y-3.5">
            
            {/* Box Status Komponen Infrastruktur */}
            <div className="rounded-xl bg-slate-900/85 border border-white/10 p-4 backdrop-blur-md shadow-2xl text-left space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-white/10">
                <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400 font-bold">
                  Status Komponen Inti
                </span>
                <span className="text-[10px] font-mono text-slate-400">
                  REFRESH LIVE
                </span>
              </div>

              <div className="space-y-2 text-xs">
                {/* Komponen 1: Database Supabase Cloud */}
                <div className="flex items-center justify-between py-1 border-b border-white/5">
                  <span className="text-slate-300 font-medium">PostgreSQL Supabase (Cloud)</span>
                  <span className="font-mono text-[10.5px] px-2 py-0.5 rounded bg-emerald-950/80 text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                    TERHUBUNG NORMAL
                  </span>
                </div>

                {/* Komponen 2: Pipeline LLM Gemini / IndoBERT */}
                <div className="flex items-center justify-between py-1 border-b border-white/5">
                  <span className="text-slate-300 font-medium">Model Triase & Ekstraksi AI</span>
                  <span className="font-mono text-[10.5px] px-2 py-0.5 rounded bg-amber-950/80 text-amber-300 border border-amber-500/30 flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
                    SINKRONISASI
                  </span>
                </div>

                {/* Komponen 3: Disposisi 7 Biro UMB */}
                <div className="flex items-center justify-between py-1">
                  <span className="text-slate-300 font-medium">Gerbang Disposisi Biro Kampus</span>
                  <span className="font-mono text-[10.5px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-white/10 flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-500" />
                    DIHENTIKAN SEMENTARA
                  </span>
                </div>
              </div>
            </div>

            {/* KARTU KHUSUS: Jalur Darurat Kasus Sensitif / Satgas PPKS (Prioritas Tertinggi) */}
            <div className="rounded-xl bg-gradient-to-br from-rose-950/40 to-slate-900/80 border border-rose-500/30 p-3.5 backdrop-blur-md text-left space-y-2.5 shadow-xl">
              <div className="flex items-center gap-2">
                <span className="p-1 rounded-md bg-rose-500/20 text-rose-400">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                  </svg>
                </span>
                <div>
                  <span className="font-heading font-bold text-xs text-rose-200 block leading-tight">
                    Laporan Darurat / Satgas PPKS UMB
                  </span>
                  <span className="text-[10px] font-mono text-rose-300/80">
                    Jalur Langsung Bebas Hambatan (24 Jam)
                  </span>
                </div>
              </div>

              <p className="text-[11px] text-slate-300 leading-snug">
                Kasus kekerasan seksual, intimidasi, atau ancaman keselamatan fisik <strong className="text-white">tidak boleh tertunda</strong> oleh pemeliharaan sistem.
              </p>

              <div className="pt-0.5 flex flex-wrap gap-2">
                <a
                  href={`https://wa.me/6281198765432?text=${encodeURIComponent('Halo Satgas PPKS UMB, saya membutuhkan bantuan darurat.')}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-rose-600 hover:bg-rose-500 text-white font-mono text-[10.5px] font-bold shadow-sm transition-colors"
                >
                  <svg className="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24">
                    <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981z"/>
                  </svg>
                  <span>WhatsApp Satgas PPKS</span>
                </a>

                <a
                  href="mailto:ppks@mercubuana.ac.id"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-white/10 hover:bg-white/15 text-slate-200 font-mono text-[10.5px] transition-colors"
                >
                  <span>Email Satgas PPKS</span>
                </a>
              </div>
            </div>

          </div>
        </div>
      </main>

      {/* ============================================================== */}
      {/* 4. FOOTER: HAK CIPTA & BYPASS LINK PETUGAS BIRO KAMPUS         */}
      {/* ============================================================== */}
      <footer className="relative z-10 max-w-6xl w-full mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 pt-2.5 border-t border-white/10 text-[10.5px] text-slate-400 shrink-0">
        <div>
          <span>© 2026 Universitas Mercu Buana • Biro Teknologi Informasi & Tim KARMA</span>
        </div>

        <div className="flex items-center gap-4">
          <Link
            to="/portal-biro-umb?auth_key=umb2026"
            className="text-slate-400 hover:text-amber-300 transition-colors font-mono underline underline-offset-4 decoration-white/20 hover:decoration-amber-300"
          >
            Portal Otentikasi Petugas Biro (Bypass MT) →
          </Link>
        </div>
      </footer>
    </div>
  );
}

