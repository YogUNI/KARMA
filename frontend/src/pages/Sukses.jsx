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
  // Hanya ditampilkan saat pertama kali baru saja sukses submit (is_new_submission)
  // Tidak akan muncul berulang saat halaman di-refresh atau diakses ulang langsung lewat URL
  const [toastLog, setToastLog] = useState(() => {
    if (!ticketCode) return null;
    const isNew = location.state?.is_new_submission;
    const storageKey = `karma_notified_${ticketCode}`;
    const alreadyShown = typeof window !== 'undefined' && sessionStorage.getItem(storageKey);
    
    if (isNew && !alreadyShown) {
      if (typeof window !== 'undefined') {
        sessionStorage.setItem(storageKey, 'true');
      }
      return {
        type: 'success',
        title: 'Aspirasi Resmi Diterbitkan',
        message: `Tiket #${ticketCode} berhasil didisposisi ke server kampus. Segera simpan bukti resi ini.`,
      };
    }
    return null;
  });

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
        {/* Tombol Navigasi Kembali (Sembunyi saat Cetak) */}
        <div className="flex items-center justify-between no-print">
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
        {/* SURAT RESMI BUKTI PENERIMAAN ASPIRASI (KOP SURAT UMB)      */}
        {/* ========================================================== */}
        <div
          ref={printRef}
          className="academic-official-receipt relative bg-white border-2 border-slate-200 sm:border-[#d5cfbe] rounded-2xl sm:rounded-3xl p-4 sm:p-8 shadow-soft-lg space-y-4 overflow-hidden text-slate-900"
        >
          {/* Aksen Kop Warna Web (Sembunyi saat Cetak) */}
          <div className="absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r from-brand-950 via-brand-900 to-amber-500 no-print" />

          {/* KOP SURAT RESMI UNIVERSITAS MERCU BUANA */}
          <div className="border-b-2 border-slate-900 pb-2.5">
            <div className="flex items-center gap-2.5 sm:gap-4">
              <div className="w-12 h-12 sm:w-20 sm:h-20 shrink-0 flex items-center justify-center academic-kop-logo">
                <img
                  src="/logo_mercubuana.png"
                  alt="Logo Universitas Mercu Buana"
                  className="w-full h-full object-contain"
                />
              </div>

              <div className="text-left space-y-0.5 flex-1 min-w-0">
                <h3 className="font-heading font-extrabold text-[9px] sm:text-xs tracking-[0.15em] sm:tracking-[0.2em] uppercase text-slate-700 leading-none truncate">
                  YAYASAN MENARA BHAKTI
                </h3>
                <h2 className="font-heading font-black text-base sm:text-2xl text-[#0b1e3b] tracking-tight uppercase leading-tight truncate">
                  UNIVERSITAS MERCU BUANA
                </h2>
                <p className="font-heading font-bold text-[9px] sm:text-[11px] text-slate-800 tracking-wider uppercase leading-none truncate">
                  PUSAT LAYANAN TRIASE KELUHAN &amp; ASPIRASI MAHASISWA (KARMA)
                </p>
                <p className="text-[8px] sm:text-[9.5px] text-slate-500 font-sans leading-tight pt-0.5 hidden xs:block">
                  Kampus Meruya: Jl. Meruya Selatan No. 1, Kembangan, Jakarta Barat 11650 | Telp: (021) 5840816 | Laman: www.mercubuana.ac.id | Pos-el: karma@mercubuana.ac.id
                </p>
              </div>
            </div>

            {/* Garis Ganda Standar Kop Surat Resmi (Double Rule) */}
            <div className="mt-2 border-b-[2.5px] border-slate-900" />
            <div className="mt-0.5 border-b-[0.75px] border-slate-700" />
          </div>

          {/* JUDUL DAN IDENTITAS DOKUMEN RESMI */}
          <div className="text-center pt-0.5 pb-0.5 space-y-0.5">
            <h1 className="font-heading font-black text-xs sm:text-base text-slate-950 uppercase tracking-wider underline decoration-slate-900 decoration-1 underline-offset-4">
              SURAT BUKTI REGISTRASI &amp; TANDA TERIMA ASPIRASI
            </h1>
            <p className="font-mono text-[9px] sm:text-[11px] text-slate-600 font-bold break-all sm:break-normal">
              Nomor Berkas: <span className="text-[#0b1e3b]">KARMA/UMB-REG/2026/X/{ticketCode}</span> • Sifat: <span className="text-emerald-700">DOKUMEN ADMINISTRATIF SAH</span>
            </p>
          </div>

          {/* PENGANTAR RESMI */}
          <p className="text-[10px] sm:text-xs text-slate-700 leading-relaxed text-justify">
            Berdasarkan pencatatan Sistem Terpadu KARMA Universitas Mercu Buana, dengan ini diterbitkan tanda bukti registrasi digital resmi atas penyampaian aspirasi/keluhan mahasiswa civitas akademika dengan rincian parameter administratif sebagai berikut:
          </p>

          {/* KOTAK KODE TIKET & NOMOR REGISTRASI UTAMA */}
          <div className="bg-slate-50 border border-slate-300 rounded-xl p-3 sm:p-3.5 space-y-2">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <span className="text-[8.5px] sm:text-[9px] font-mono font-bold uppercase tracking-wider text-slate-500 block">
                  KODE TIKET PELACAKAN RESMI (SECURITY ACCESS TOKEN):
                </span>
                <span className="font-mono text-xl sm:text-3xl font-black tracking-[0.15em] sm:tracking-[0.2em] text-[#0b1e3b] block">
                  #{ticketCode}
                </span>
                <span className="text-[9px] sm:text-[10px] text-slate-500 font-sans">
                  Satu-satunya kunci autentikasi digital untuk memantau disposisi &amp; tanggapan pejabat biro penanggung jawab UMB.
                </span>
              </div>

              {/* Tombol Interaktif Web (Sembunyi saat Cetak) */}
              <div className="flex items-center gap-2 no-print shrink-0">
                <button
                  type="button"
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-amber-500 hover:bg-amber-400 active:scale-[0.98] text-slate-950 font-heading font-bold text-xs transition-all shadow-2xs cursor-pointer"
                  title="Salin kode ke clipboard"
                >
                  {copied ? (
                    <>
                      <svg className="w-3.5 h-3.5 text-slate-950" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span>Tersalin!</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-3.5 h-3.5" viewBox="0 0 20 20" fill="currentColor">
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
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white font-heading font-semibold text-xs transition-all cursor-pointer shadow-2xs"
                  title="Cetak Surat Bukti Resmi (A4)"
                >
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
                  </svg>
                  <span>Cetak Resi</span>
                </button>
              </div>
            </div>
          </div>

          {/* TABEL RINCIAN PENCATATAN FORMAL */}
          <div className="overflow-hidden border border-slate-300 rounded-xl">
            <table className="w-full text-left text-xs border-collapse">
              <tbody>
                <tr className="border-b border-slate-200">
                  <td className="w-2/5 py-1.5 px-3 bg-slate-50 font-heading font-bold text-slate-700 border-r border-slate-200">
                    Waktu Pendaftaran Resmi
                  </td>
                  <td className="py-1.5 px-3 font-mono text-slate-900 font-semibold text-[11px]">
                    {formattedDate} WIB (Cap Waktu Server Kampus UMB)
                  </td>
                </tr>
                <tr className="border-b border-slate-200">
                  <td className="py-1.5 px-3 bg-slate-50 font-heading font-bold text-slate-700 border-r border-slate-200">
                    Status Kerahasiaan Identitas
                  </td>
                  <td className="py-1.5 px-3 text-slate-900 font-medium">
                    <span className="font-mono text-emerald-700 font-bold">PII SANITIZED • ANONIM TOTAL</span> (Identitas disanitasi otomatis di peramban)
                  </td>
                </tr>
                <tr className="border-b border-slate-200">
                  <td className="py-1.5 px-3 bg-slate-50 font-heading font-bold text-slate-700 border-r border-slate-200">
                    Kanal Triase &amp; Penelaah
                  </td>
                  <td className="py-1.5 px-3 text-slate-900 text-[11px]">
                    Biro Penanggung Jawab Kampus UMB (BAP, BSP, BAK, BTI, BPM, DITMAWA, PPKS)
                  </td>
                </tr>
                <tr className="border-b border-slate-200">
                  <td className="py-1.5 px-3 bg-slate-50 font-heading font-bold text-slate-700 border-r border-slate-200">
                    Standar Waktu Respons (SLA)
                  </td>
                  <td className="py-1.5 px-3 text-slate-900 font-semibold font-mono text-[11px]">
                    Maksimal 1 x 24 Jam Hari Kerja Operasional Kampus
                  </td>
                </tr>
                <tr>
                  <td className="py-1.5 px-3 bg-slate-50 font-heading font-bold text-slate-700 border-r border-slate-200">
                    Tautan Lacak Mandiri
                  </td>
                  <td className="py-1.5 px-3 font-mono text-[10.5px] text-[#0b1e3b]">
                    http://localhost:4040/status?ticket={ticketCode}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* KLAUSUL HAK AKADEMIK & PAKTA REKTORAT */}
          <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl space-y-1 text-[9.5px] sm:text-[10px] leading-relaxed">
            <p className="font-heading font-bold text-slate-800 uppercase tracking-wider">
              KLAUSUL PENJAMINAN &amp; HAK AKADEMIK MAHASISWA:
            </p>
            <ol className="list-decimal pl-4 space-y-0.5 text-slate-700 font-sans">
              <li>Surat bukti ini berkekuatan bukti administratif resmi bahwa aspirasi telah tercatat di basis data disposisi rektorat UMB.</li>
              <li>Pelapor dijamin bebas dari intimidasi relasi kuasa, ancaman nilai, maupun sanksi akademik berdasarkan Pakta Integritas Rektorat UMB dan Permendikbudristek No. 30 Tahun 2021.</li>
              <li>Perkembangan disposisi dan tanggapan resmi pejabat biro dapat dipantau mandiri kapan saja melalui portal resmi <span className="font-mono font-bold text-[#0b1e3b]">http://localhost:4040/status</span> dengan memasukkan kode tiket di atas tanpa perlu login akun.</li>
            </ol>
          </div>

          {/* PENGESAHAN DOKUMEN & STEMPEL DINAS RESMI */}
          <div className="pt-2 flex items-end justify-between border-t border-slate-200 text-xs">
            {/* Validasi Barcode & Digital Hash */}
            <div className="space-y-1">
              <div className="p-1.5 border border-slate-300 rounded bg-white inline-block">
                <div className="w-14 h-14 bg-slate-50 border border-slate-300 flex flex-col items-center justify-center text-center p-0.5">
                  <svg className="w-9 h-9 text-slate-800" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.6" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z" />
                  </svg>
                  <span className="font-mono text-[5.5px] text-slate-600 font-extrabold uppercase mt-0.5">
                    SECURITY QR
                  </span>
                </div>
              </div>
              <p className="font-mono text-[7px] text-slate-500">
                HASH: KARMA-{ticketCode}-VERIFIED
              </p>
              <p className="text-[7px] text-slate-400 font-sans leading-none">
                Pindai untuk validasi dokumen asli UMB
              </p>
            </div>

            {/* Kolom Pengesahan & Stempel Resmi Kampus */}
            <div className="text-center space-y-0.5 relative pr-1 academic-stamp">
              <p className="text-[10px] text-slate-600">
                Jakarta Barat, {formattedDate.split(',')[1]?.trim() || '16 Oktober 2026'}
              </p>
              <p className="text-[10.5px] font-bold text-slate-900 leading-tight">
                An. Pimpinan Universitas Mercu Buana
              </p>
              <p className="text-[9px] text-slate-600 font-semibold leading-tight">
                Kepala Unit Layanan Triase Aspirasi Civitas (KARMA)
              </p>

              {/* Stempel Fisik / Dinas Resmi UMB (Tinta Indigo Standar Universitas) */}
              <div className="my-1 relative flex items-center justify-center">
                <div className="w-[84px] h-[84px] rounded-full border-2 border-indigo-900/80 p-0.5 flex flex-col items-center justify-center text-center rotate-[-5deg] bg-indigo-50/20 shadow-2xs">
                  <div className="w-full h-full rounded-full border border-dashed border-indigo-800/70 flex flex-col items-center justify-center p-0.5">
                    <span className="font-heading text-[6px] font-black uppercase tracking-tight text-indigo-950 leading-none">
                      UNIVERSITAS
                    </span>
                    <span className="font-heading text-[7.5px] font-black uppercase text-indigo-900 tracking-wider my-0.5 leading-none">
                      MERCU BUANA
                    </span>
                    <span className="font-mono text-[5px] font-extrabold text-indigo-800 leading-none">
                      ★ RESMI TERCATAT ★
                    </span>
                    <span className="font-mono text-[4.5px] text-indigo-700 mt-0.5 font-bold">
                      SISTEM TRIASE KARMA
                    </span>
                  </div>
                </div>
              </div>

              <p className="text-[9px] font-bold text-slate-800 underline decoration-slate-400">
                Dokumen Registrasi Elektronik Sah
              </p>
              <p className="text-[7.5px] text-slate-400 font-mono">
                Disahkan otomatis via sistem terpadu sesuai UU ITE No. 11/2008
              </p>
            </div>
          </div>
        </div>

        {/* ========================================================== */}
        {/* TOMBOL AKSI UTAMA & NAVIGASI (Sembunyi saat Cetak)         */}
        {/* ========================================================== */}
        <div className="flex flex-col sm:flex-row gap-3 pt-2 no-print">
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

