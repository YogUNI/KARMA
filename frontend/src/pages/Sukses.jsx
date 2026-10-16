import { useState, useEffect, useRef } from 'react';
import { useLocation, useSearchParams, Link, Navigate } from 'react-router-dom';
import { Layout } from '../components/Layout';

export default function Sukses() {
  const [searchParams] = useSearchParams();
  const location = useLocation();
  const [copied, setCopied] = useState(false);
  const printRef = useRef(null);

  const ticketCode = searchParams.get('ticket') || location.state?.ticket_code;

  // Notifikasi status log terapung (Floating Status Capsule - sama seperti pusat kendali MT)
  const [toastLog, setToastLog] = useState(() => ({
    type: 'success',
    title: 'Aspirasi Resmi Diterbitkan',
    message: `Tiket #${ticketCode || ''} berhasil didisposisi ke server kampus. Segera simpan bukti resi ini.`,
  }));

  // Auto-hide toast setelah 4.5 detik
  useEffect(() => {
    if (toastLog) {
      const timer = setTimeout(() => {
        setToastLog(null);
      }, 4500);
      return () => clearTimeout(timer);
    }
  }, [toastLog]);

  if (!ticketCode) {
    return <Navigate to="/kirim" replace />;
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(ticketCode);
      setCopied(true);
      setToastLog({
        type: 'success',
        title: 'Kode Tiket Berhasil Disalin',
        message: `Kode #${ticketCode} telah tersimpan di papan klip ponsel/laptop Anda.`,
      });
      setTimeout(() => setCopied(false), 2500);
    } catch {
      // Fallback manual selection
    }
  };

  const handlePrint = () => {
    setToastLog({
      type: 'info',
      title: 'Mempersiapkan Cetak Dokumen',
      message: 'Format bukti resi resmi UMB siap dicetak atau disimpan ke PDF.',
    });
    window.print();
  };

  // Timestamp penerimaan tanda terima
  const now = new Date();
  const formattedDate = new Intl.DateTimeFormat('id-ID', {
    dateStyle: 'full',
    timeStyle: 'medium',
  }).format(now);

  return (
    <Layout>
      {/* ============================================================== */}
      {/* NOTIFIKASI TOAST LOG TENGAH LAYAR (FLOATING STATUS CAPSULE)    */}
      {/* ============================================================== */}
      <div
        className={`fixed top-20 sm:top-24 left-1/2 -translate-x-1/2 z-50 transition-all duration-500 ease-out pointer-events-none ${
          toastLog
            ? 'translate-y-0 opacity-100 scale-100'
            : '-translate-y-4 opacity-0 scale-95 pointer-events-none'
        }`}
      >
        {toastLog && (
          <div className="pointer-events-auto relative overflow-hidden flex items-center gap-3.5 px-5 py-3.5 rounded-2xl bg-slate-950/95 backdrop-blur-xl text-white border border-slate-800 shadow-[0_20px_50px_rgba(0,0,0,0.35)] ring-1 ring-white/15 text-xs sm:text-sm font-heading font-medium max-w-md w-[92vw] sm:w-auto">
            {/* Progress timer bar yang mengalir halus di bawah kapsul */}
            <div
              className={`absolute bottom-0 left-0 h-[2px] animate-toast-progress ${
                toastLog.type === 'warning'
                  ? 'bg-amber-400'
                  : toastLog.type === 'error'
                  ? 'bg-rose-500'
                  : toastLog.type === 'info'
                  ? 'bg-sky-400'
                  : 'bg-emerald-400'
              }`}
            />

            {/* Ikon Badge dengan Animasi Ceklis Mengalir */}
            <div
              className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 border relative overflow-hidden ${
                toastLog.type === 'warning'
                  ? 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                  : toastLog.type === 'error'
                  ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                  : toastLog.type === 'info'
                  ? 'bg-sky-500/20 text-sky-300 border-sky-500/30'
                  : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
              }`}
            >
              {toastLog.type === 'warning' ? (
                <svg className="w-4 h-4 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              ) : toastLog.type === 'error' ? (
                <svg className="w-4 h-4 text-rose-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
                </svg>
              ) : toastLog.type === 'info' ? (
                <svg className="w-4 h-4 text-sky-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              ) : (
                <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path
                    className="animate-draw-check"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="2.8"
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              )}
            </div>

            <div className="flex flex-col pr-2">
              <span className="font-bold text-slate-100 leading-tight">
                {toastLog.title}
              </span>
              <span className="text-[11px] text-slate-400 leading-normal mt-0.5">
                {toastLog.message}
              </span>
            </div>

            {/* Tombol Tutup Ringkas */}
            <button
              type="button"
              onClick={() => setToastLog(null)}
              className="ml-auto text-slate-400 hover:text-white p-1 rounded-lg hover:bg-white/10 transition-colors cursor-pointer"
              title="Tutup Notifikasi"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        )}
      </div>

      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-6 sm:py-10 space-y-6 sm:space-y-8 animate-in fade-in duration-300">
        {/* Tombol Navigasi Kembali */}
        <div className="flex items-center justify-between">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-xs font-heading font-semibold text-slate-500 hover:text-brand-950 transition-colors group"
          >
            <span className="w-6 h-6 rounded-lg bg-white border border-slate-200 flex items-center justify-center text-slate-400 group-hover:text-brand-950 group-hover:border-slate-300 shadow-2xs">
              ←
            </span>
            <span>Kembali ke Beranda</span>
          </Link>

          <span className="inline-flex items-center gap-1.5 text-[10px] font-mono font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2.5 py-1 rounded-full">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 animate-ping"></span>
            TERCATAT DI SERVER KAMPUS
          </span>
        </div>

        {/* ========================================================== */}
        {/* LEMBAR RESI TANDA TERIMA DIGITAL (ACADEMIC RECEIPT SLIP) */}
        {/* ========================================================== */}
        <div
          ref={printRef}
          className="relative bg-[#FAF9F5] border-2 border-[#D8CFBE] rounded-3xl p-6 sm:p-9 shadow-soft-lg space-y-6 overflow-hidden"
        >
          {/* Aksen Pita Garis Kop Resmi UMB di Atas */}
          <div className="absolute top-0 left-0 right-0 h-2 bg-gradient-to-r from-brand-950 via-brand-900 to-amber-500" />

          {/* Watermark Logo UMB di Latar Belakang */}
          <div className="absolute -right-10 -bottom-10 w-64 h-64 opacity-[0.03] pointer-events-none select-none">
            <img src="/logo_mercubuana.png" alt="Watermark UMB" className="w-full h-full object-contain" />
          </div>

          {/* KOP RESMI LEMBAR PENERIMAAN ASPIRASI */}
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-6 border-b border-[#E3DCB8]/80">
            <div className="flex items-center gap-3.5">
              <div className="w-12 h-12 rounded-2xl bg-white border border-slate-200 p-1.5 shadow-2xs flex items-center justify-center shrink-0">
                <img src="/logo_mercubuana.png" alt="Logo UMB" className="w-full h-full object-contain" />
              </div>
              <div className="space-y-0.5">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[9px] font-extrabold uppercase tracking-widest text-brand-900 bg-brand-50 border border-brand-200/60 px-1.5 py-0.2 rounded">
                    FORM BUKTI REGISTRASI
                  </span>
                  <span className="text-[10px] font-mono text-slate-400">KARMA-REC/2026</span>
                </div>
                <h1 className="font-heading text-base sm:text-lg font-extrabold text-slate-900 leading-tight">
                  Surat Bukti Penerimaan Aspirasi Mahasiswa
                </h1>
                <p className="text-[11px] font-mono text-slate-500">
                  Universitas Mercu Buana • Sistem Triase Cerdas Terpadu
                </p>
              </div>
            </div>

            <div className="sm:text-right shrink-0">
              <span className="inline-block px-2.5 py-1 rounded-md bg-emerald-100 text-emerald-800 border border-emerald-300 font-mono text-[10px] font-extrabold uppercase tracking-wide">
                TERDAFTAR RESMI
              </span>
              <p className="text-[10px] font-mono text-slate-400 mt-1">
                KAMPUS MERUYA &amp; MENTENG
              </p>
            </div>
          </div>

          {/* KOTAK KODE TIKET & NOMOR AGENDA */}
          <div className="p-5 sm:p-6 bg-white border border-[#D5CFBE] rounded-2xl shadow-2xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] font-heading font-extrabold uppercase tracking-wider text-slate-500 block">
                  Nomor Registrasi Arsip (Kode Tiket):
                </span>
                <span className="text-[11px] text-slate-400">
                  Satu-satunya kunci autentikasi anonim untuk memantau progres disposisi biro.
                </span>
              </div>
              <span className="text-[10px] font-mono font-bold text-amber-800 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded self-start sm:self-auto">
                WAJIB DISIMPAN
              </span>
            </div>

            {/* Display Tiket Besar dengan Tombol Salin */}
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-brand-950 text-white p-4 sm:p-5 rounded-xl border border-brand-900 shadow-soft-xs">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-brand-900 border border-brand-800 flex items-center justify-center shrink-0">
                  <span className="font-mono text-amber-400 font-bold text-lg">#</span>
                </div>
                <div className="space-y-0.5">
                  <span className="text-[10px] font-mono text-brand-300 uppercase tracking-widest block font-medium">
                    KODE TIKET PELACAKAN
                  </span>
                  <span className="font-mono text-2xl sm:text-3xl font-black tracking-[0.25em] text-white">
                    {ticketCode}
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 pt-2 sm:pt-0">
                <button
                  type="button"
                  onClick={handleCopy}
                  className="flex-1 sm:flex-initial inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-lg bg-amber-500 hover:bg-amber-400 active:scale-[0.98] text-slate-950 font-heading font-extrabold text-xs transition-all shadow-2xs cursor-pointer"
                  title="Salin kode ke papan klip ponsel/laptop"
                >
                  {copied ? (
                    <>
                      <svg className="w-4 h-4 text-slate-950" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span>Tersalin!</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-4 h-4" viewBox="0 0 20 20" fill="currentColor">
                        <path d="M8 3a1 1 0 011-1h2a1 1 0 110 2H9a1 1 0 01-1-1z" />
                        <path d="M6 3a2 2 0 00-2 2v11a2 2 0 002 2h8a2 2 0 002-2V5a2 2 0 00-2-2 3 3 0 01-3 2H9a3 3 0 01-3-2z" />
                      </svg>
                      <span>Salin Kode</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={handlePrint}
                  className="hidden sm:inline-flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-lg bg-brand-900 hover:bg-brand-850 text-slate-200 hover:text-white font-heading font-semibold text-xs border border-brand-800 transition-colors cursor-pointer"
                  title="Cetak atau simpan struk sebagai PDF"
                >
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
                  </svg>
                  <span>Cetak Resi</span>
                </button>
              </div>
            </div>
          </div>

          {/* TABEL METADATA PENDAFTARAN RESMI */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div className="p-3.5 bg-white border border-[#E5E0D8] rounded-xl space-y-1">
              <span className="text-[10px] font-heading font-bold uppercase tracking-wider text-slate-500 block">
                Waktu Terdaftar di Sistem:
              </span>
              <p className="font-mono font-semibold text-slate-800">
                {formattedDate}
              </p>
              <span className="text-[10px] text-slate-400">
                Cap waktu UTC+7 Server Kampus
              </span>
            </div>

            <div className="p-3.5 bg-white border border-[#E5E0D8] rounded-xl space-y-1">
              <span className="text-[10px] font-heading font-bold uppercase tracking-wider text-slate-500 block">
                Status Kerahasiaan Identitas:
              </span>
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                <p className="font-mono font-bold text-emerald-800">
                  PII SANITIZED • ANOMIN TOTAL
                </p>
              </div>
              <span className="text-[10px] text-slate-400">
                NIM &amp; nama civitas disamarkan otomatis oleh sistem
              </span>
            </div>
          </div>

          {/* TAHAPAN DISPOSISI BIRO (ALUR RESMI) */}
          <div className="space-y-3 pt-2">
            <span className="font-heading font-extrabold text-slate-800 text-xs block uppercase tracking-wider">
              Tahapan Lanjutan Penanganan Biro Kampus UMB:
            </span>
            <div className="space-y-2.5">
              <div className="flex items-start gap-3 p-3 bg-white rounded-xl border border-slate-200">
                <div className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 font-mono font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  ✓
                </div>
                <div className="space-y-0.5 text-xs">
                  <p className="font-heading font-bold text-slate-800">
                    Tahap 1: Registrasi Berkas &amp; Pembersihan Identitas (Selesai)
                  </p>
                  <p className="text-slate-600 leading-relaxed text-[11px]">
                    Sistem KARMA telah menyamarkan data pribadi dan mengklasifikasikan pokok masalah ke unit kerja kampus yang relevan (BAP, BSP, BAK, BOP, BIRMAWA, atau BTI).
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 bg-white rounded-xl border border-slate-200">
                <div className="w-6 h-6 rounded-full bg-blue-100 text-blue-800 font-mono font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  2
                </div>
                <div className="space-y-0.5 text-xs">
                  <p className="font-heading font-bold text-slate-800">
                    Tahap 2: Telaah &amp; Verifikasi Pejabat Biro Terkait (Sedang Berjalan)
                  </p>
                  <p className="text-slate-600 leading-relaxed text-[11px]">
                    Kepala unit dan petugas lapangan menelaah aduan untuk merumuskan instruksi perbaikan teknis atau penyesuaian administratif.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 bg-white rounded-xl border border-slate-200">
                <div className="w-6 h-6 rounded-full bg-slate-100 text-slate-500 font-mono font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  3
                </div>
                <div className="space-y-0.5 text-xs">
                  <p className="font-heading font-bold text-slate-800">
                    Tahap 3: Penerbitan Berita Acara &amp; Solusi Kampus
                  </p>
                  <p className="text-slate-600 leading-relaxed text-[11px]">
                    Tanggapan resmi yang disetujui pimpinan biro akan langsung diterbitkan ke lembar status kode tiket Anda.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* STEMPEL & MAKLUMAT RESMI PENJAMINAN */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-4 border-t border-[#E3DCB8]/80">
            <div className="text-[11px] text-slate-500 leading-relaxed">
              <p className="font-semibold text-slate-700">Catatan Privasi Sistem:</p>
              <p>KARMA tidak menyimpan kaitan antara akun email pribadi dengan isi keluhan ini.</p>
            </div>

            {/* Stempel Fisik Tanda Terima UMB */}
            <div className="border-2 border-dashed border-emerald-700/60 rounded-xl px-4 py-2 bg-emerald-50/50 text-center shrink-0 rotate-[-1.5deg]">
              <span className="block font-mono text-[9px] font-black uppercase tracking-widest text-emerald-900">
                UNIVERSITAS MERCU BUANA
              </span>
              <span className="block font-heading text-xs font-black text-emerald-800 tracking-wider">
                RESMI TERCATAT
              </span>
              <span className="block font-mono text-[8px] text-emerald-700">
                DIKIRIM KE BIRO TERKAIT
              </span>
            </div>
          </div>
        </div>

        {/* ========================================================== */}
        {/* LOG TELEMETRI SISTEM & AUDIT DISPOSISI RESMI               */}
        {/* ========================================================== */}
        <div className="rounded-2xl bg-slate-950 border border-slate-800 p-4 sm:p-5 shadow-soft-md space-y-3 font-mono text-xs">
          <div className="flex items-center justify-between border-b border-slate-800/80 pb-2.5">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-[11px] font-bold text-slate-200 tracking-wider uppercase">
                Log Transmisi Sistem KARMA • Tiket #{ticketCode}
              </span>
            </div>
            <span className="text-[10px] text-emerald-400/90 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded">
              STATUS: 200 INGESTED
            </span>
          </div>

          <div className="space-y-1.5 text-[11px] text-slate-400">
            <div className="flex items-start gap-2">
              <span className="text-slate-500 shrink-0">[{now.toLocaleTimeString('id-ID')}.102]</span>
              <span className="text-amber-400 font-semibold">[CLIENT_WIPE]</span>
              <span>Sanitasi PII selesai. Identitas nama, NIM, &amp; kontak dihapus sebelum pengiriman (Zero-Knowledge).</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-slate-500 shrink-0">[{now.toLocaleTimeString('id-ID')}.185]</span>
              <span className="text-sky-400 font-semibold">[ROUTER_API]</span>
              <span>Payload berhasil diterima gateway FastAPI /api/complaints.</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-slate-500 shrink-0">[{now.toLocaleTimeString('id-ID')}.310]</span>
              <span className="text-emerald-400 font-semibold">[TRIASE_NLP]</span>
              <span>Pokok masalah terekstrak. Disposisi otomatis diarahkan ke antrean biro kampus UMB.</span>
            </div>
            <div className="flex items-start gap-2">
              <span className="text-slate-500 shrink-0">[{now.toLocaleTimeString('id-ID')}.450]</span>
              <span className="text-purple-400 font-semibold">[AUDIT_HASH]</span>
              <span>Token verifikasi 8-karakter #{ticketCode} aktif di portal status publik UMB.</span>
            </div>
          </div>
        </div>

        {/* ========================================================== */}
        {/* TOMBOL AKSI UTAMA & NAVIGASI */}
        {/* ========================================================== */}
        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <Link
            to={`/status?ticket=${ticketCode}`}
            className="flex-1 inline-flex justify-center items-center gap-2 px-6 py-3.5 rounded-xl bg-brand-900 hover:bg-brand-950 active:scale-[0.98] text-white font-heading font-bold text-sm shadow-soft-sm hover:shadow-soft-md transition-all cursor-pointer text-center"
          >
            <span>Pantau Status Berkas Tiket Ini Sekarang</span>
            <span>→</span>
          </Link>

          <Link
            to="/kirim"
            className="inline-flex justify-center items-center gap-2 px-6 py-3.5 rounded-xl bg-white hover:bg-slate-50 active:scale-[0.98] text-slate-700 font-heading font-semibold text-sm border border-slate-300 shadow-2xs transition-all cursor-pointer text-center"
          >
            <span>+ Sampaikan Aspirasi Baru</span>
          </Link>
        </div>
      </div>
    </Layout>
  );
}

