import { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Card from '../components/Card';
import Button from '../components/Button';
import Input from '../components/Input';
import { StatusPill } from '../components/Badges';
import { LoadingState } from '../components/States';
import { api } from '../lib/api';

export default function Status() {
  const [searchParams, setSearchParams] = useSearchParams();
  const queryTicket = searchParams.get('ticket') || '';

  const [ticketInput, setTicketInput] = useState(queryTicket);
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchStatus = async (codeToSearch) => {
    if (!codeToSearch || codeToSearch.trim().length === 0) return;

    setIsLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await api.cekStatus(codeToSearch.trim().toUpperCase());
      setResult(data);
    } catch (err) {
      setError(err.message || 'Kode tiket tidak ditemukan. Pastikan 8 karakter kode tiket sudah sesuai.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (queryTicket) {
      fetchStatus(queryTicket);
    }
  }, [queryTicket]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!ticketInput.trim()) return;
    setSearchParams({ ticket: ticketInput.trim().toUpperCase() });
    fetchStatus(ticketInput);
  };

  const formatDate = (isoString) => {
    if (!isoString) return '-';
    try {
      const date = new Date(isoString);
      return new Intl.DateTimeFormat('id-ID', {
        dateStyle: 'medium',
        timeStyle: 'short',
      }).format(date);
    } catch {
      return isoString;
    }
  };

  return (
    <Layout>
      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-4 sm:py-6 space-y-4 sm:space-y-5">
        {/* Tombol Navigasi Kembali */}
        <div>
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-heading font-semibold text-slate-500 hover:text-brand-950 transition-colors group"
          >
            <span className="w-5 h-5 rounded-md bg-white border border-slate-200 flex items-center justify-center text-slate-400 group-hover:text-brand-950 group-hover:border-slate-300 shadow-2xs text-[11px]">
              ←
            </span>
            <span>Kembali ke Beranda Kampus</span>
          </Link>
        </div>

        {/* Visual Header Banner Dokumen Resmi Kampus UMB (Ramping & Proporsional) */}
        <div className="relative rounded-2xl overflow-hidden border border-slate-900 shadow-md bg-gradient-to-b from-slate-950 via-[#0B1528] to-slate-950 text-white">
          <img
            src="/images/umb_gedung_depan_hd.jpg"
            alt="Gedung Kampus Universitas Mercu Buana"
            className="w-full h-28 sm:h-32 object-cover object-[center_40%] opacity-25 mix-blend-luminosity filter contrast-125"
          />
          {/* Subtle noise and vignette */}
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/70 to-transparent p-4 sm:p-5 flex flex-col justify-end">
            <div className="space-y-1 max-w-xl">
              <div className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
                <span className="font-mono text-[9px] font-bold uppercase tracking-widest text-amber-300 bg-amber-950/80 border border-amber-500/30 px-2 py-0.5 rounded">
                  REGISTRATUR TRIASE • UNIVERSITAS MERCU BUANA
                </span>
              </div>
              <h1 className="font-heading text-lg sm:text-xl font-black text-white tracking-tight leading-snug">
                Pusat Pelacakan Disposisi Berkas
              </h1>
              <p className="text-[11px] sm:text-xs text-slate-300 leading-relaxed font-normal line-clamp-2">
                Ketik 8 karakter kode unik untuk meninjau perkembangan lembar verifikasi triase, biro penanggung jawab, dan catatan tindak lanjut.
              </p>
            </div>
          </div>
        </div>

        {/* Search Card Form Bergaya Tiket Fisik Asli (Compact & Proporsional) */}
        <div className="relative bg-[#FAF8F5] border-2 border-[#D8CFBE] rounded-2xl shadow-sm overflow-hidden">
          {/* Aksen Garis Pita Atas Khas Tiket UMB */}
          <div className="h-1.5 w-full bg-gradient-to-r from-brand-950 via-amber-600 to-brand-950" />

          {/* Notch / Cekungan Lubang Tiket Kiri & Kanan */}
          <div className="hidden sm:block absolute left-[-11px] top-1/2 -translate-y-1/2 w-5 h-5 bg-[#F8F9FA] border-2 border-[#D8CFBE] rounded-full shadow-inner z-20 pointer-events-none" />
          <div className="hidden sm:block absolute right-[-11px] top-1/2 -translate-y-1/2 w-5 h-5 bg-[#F8F9FA] border-2 border-[#D8CFBE] rounded-full shadow-inner z-20 pointer-events-none" />

          {/* Watermark Logo UMB Halus di Dalam Tiket */}
          <div className="absolute right-4 -bottom-4 w-40 h-40 opacity-[0.035] pointer-events-none select-none">
            <img src="/logo_mercubuana.png" alt="Watermark UMB" className="w-full h-full object-contain" />
          </div>

          <div className="p-4 sm:p-6 space-y-4 relative z-10">
            {/* Header Tiket Fisik */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-dashed border-[#D5CDBD]">
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-brand-950 text-amber-400 flex items-center justify-center shrink-0 shadow-2xs">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
                  </svg>
                </div>
                <div>
                  <h3 className="font-heading font-black text-xs uppercase tracking-wider text-brand-950 leading-tight">
                    Kupon Akses Tiket Keluhan
                  </h3>
                  <span className="text-[10px] font-mono text-slate-500">
                    Sistem Pelacakan Triase Terenkripsi Civitas UMB
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 self-start sm:self-auto">
                <span className="font-mono text-[9px] font-bold text-amber-900 bg-amber-100/90 border border-amber-300 px-2 py-0.5 rounded">
                  8 KARAKTER
                </span>
              </div>
            </div>

            {/* Input Form Tiket */}
            <form onSubmit={handleSubmit} className="space-y-2.5">
              <label htmlFor="ticket-input" className="block text-[11px] font-heading font-extrabold uppercase tracking-wider text-slate-700">
                Masukkan Kode Tiket Mahasiswa:
              </label>

              <div className="flex flex-col sm:flex-row gap-2.5 items-stretch sm:items-center">
                <div className="relative flex-1 group">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <span className="text-slate-400 font-mono font-black text-base group-focus-within:text-brand-950 transition-colors">#</span>
                  </div>
                  <input
                    id="ticket-input"
                    name="ticket"
                    type="text"
                    maxLength={12}
                    placeholder="CONTOH: K7M3QX2P"
                    value={ticketInput}
                    onChange={(e) => setTicketInput(e.target.value.toUpperCase())}
                    className="w-full pl-9 pr-3 py-2.5 sm:py-3 rounded-xl bg-white border-2 border-[#D3CABB] focus:border-brand-950 focus:ring-2 focus:ring-brand-950/10 font-mono uppercase tracking-[0.2em] text-sm sm:text-base font-black text-brand-950 placeholder:text-slate-300 shadow-inner outline-none transition-all"
                    required
                  />
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="inline-flex justify-center items-center gap-2 px-6 py-2.5 sm:py-3 rounded-xl bg-brand-950 hover:bg-slate-900 active:scale-[0.98] text-white font-heading font-extrabold text-xs shadow-sm hover:shadow transition-all duration-200 shrink-0 cursor-pointer disabled:opacity-60 border border-brand-900"
                >
                  {isLoading ? (
                    <span>Mencari...</span>
                  ) : (
                    <>
                      <span>Buka Arsip Tiket</span>
                      <svg className="w-3.5 h-3.5 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                      </svg>
                    </>
                  )}
                </button>
              </div>
            </form>

            {/* Garis Perforasi / Sobekan Tiket (Perforated Line) */}
            <div className="relative py-0.5">
              <div className="border-t border-dashed border-[#D8CFBE]" />
            </div>

            {/* Preset Helper Shortcuts Bertag Biro */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs pt-0.5">
              <span className="font-heading font-bold text-[10px] text-slate-500 uppercase tracking-wider flex items-center gap-1">
                <svg className="w-3 h-3 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                <span>Sampel Cepat:</span>
              </span>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setTicketInput('K7M3QX2P');
                    setSearchParams({ ticket: 'K7M3QX2P' });
                    fetchStatus('K7M3QX2P');
                  }}
                  className="inline-flex items-center gap-1.5 font-mono text-[10px] font-bold text-slate-800 bg-white hover:bg-amber-50 hover:border-amber-400 px-2.5 py-1 rounded-lg transition-all border border-[#D5CFBE] shadow-2xs cursor-pointer"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
                  <span>K7M3QX2P (Status Baru)</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setTicketInput('B4N8K19L');
                    setSearchParams({ ticket: 'B4N8K19L' });
                    fetchStatus('B4N8K19L');
                  }}
                  className="inline-flex items-center gap-1.5 font-mono text-[10px] font-bold text-emerald-950 bg-white hover:bg-emerald-50 hover:border-emerald-400 px-2.5 py-1 rounded-lg transition-all border border-emerald-300 shadow-2xs cursor-pointer"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                  <span>B4N8K19L (Ada Balasan Resmi)</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Loading State */}
        {isLoading && <LoadingState message="Menghubungkan ke buku register triase UMB..." />}

        {/* Error State (404 / Not Found) */}
        {error && !isLoading && (
          <div className="p-6 sm:p-7 rounded-2xl bg-white border border-rose-200 text-center space-y-3 shadow-soft-xs">
            <div className="w-10 h-10 bg-rose-50 text-rose-700 rounded-xl flex items-center justify-center mx-auto font-heading font-black text-lg border border-rose-200">
              !
            </div>
            <div className="space-y-1">
              <h3 className="font-heading text-base font-bold text-slate-900">Berkas Tiket Tidak Ditemukan</h3>
              <p className="text-xs text-slate-600 max-w-md mx-auto leading-relaxed">{error}</p>
            </div>
            <p className="text-[11px] text-slate-400 italic">
              Petunjuk: Pastikan tidak ada spasi tambahan dan kode terdiri dari 8 karakter huruf &amp; angka kapital.
            </p>
          </div>
        )}

        {/* Result Detail: LEMBAR BERKAS RESMI (ACADEMIC DOCKET SHEET) */}
        {result && !isLoading && (
          <div className="relative rounded-3xl bg-[#FDFCFA] border-2 border-[#D8CFBE] p-6 sm:p-8 shadow-soft-md space-y-6">
            {/* Header Lembar Berkas Disposisi */}
            <div className="border-b-2 border-slate-900 pb-4 space-y-2">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
                <div className="flex items-center gap-2.5">
                  <img
                    src="/logo.png"
                    alt="Logo UMB"
                    className="w-8 h-8 object-contain shrink-0"
                  />
                  <div>
                    <p className="font-heading font-black text-xs sm:text-sm tracking-tight text-slate-900 uppercase leading-none">
                      UNIVERSITAS MERCU BUANA
                    </p>
                    <p className="text-[10px] font-mono font-bold text-slate-500 tracking-wider mt-0.5">
                      LEMBAR PELACAKAN DISPOSISI ASPIRASI MAHASISWA
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <span className="font-mono text-[10px] font-bold text-slate-500">STATUS:</span>
                  <StatusPill status={result.status} className="text-xs font-bold" />
                </div>
              </div>
            </div>

            {/* Baris Meta Data Tiket, Biro & Inti Masalah */}
            <div className="space-y-3 bg-[#F7F3EA] p-4 rounded-xl border border-[#E8DFCF] text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <span className="text-slate-500 font-mono block text-[9px] uppercase font-bold">KODE TIKET MAHASISWA:</span>
                  <span className="font-mono font-black text-base tracking-widest text-brand-950">
                    #{result.ticket_code}
                  </span>
                </div>
                <div className="sm:text-right">
                  <span className="text-slate-500 font-mono block text-[9px] uppercase font-bold">WAKTU REGISTER MASUK:</span>
                  <span className="font-medium text-slate-800">{formatDate(result.created_at)}</span>
                </div>
              </div>

              {(result.assigned_biro || result.core_subject) && (
                <div className="pt-2.5 border-t border-[#E5DCB8] flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  {result.assigned_biro && (
                    <div className="flex items-center gap-1.5">
                      <span className="text-slate-500 font-mono text-[9px] uppercase font-bold">UNIT PENANGGUNG JAWAB:</span>
                      <span className="font-heading font-extrabold text-[11px] px-2 py-0.5 rounded bg-brand-950 text-amber-300">
                        {result.assigned_biro}
                      </span>
                    </div>
                  )}
                  {result.core_subject && (
                    <div className="text-[11px] text-slate-700 italic sm:text-right">
                      "{result.core_subject}"
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Alur Tahapan Penanganan (Stepping Progress) */}
            <div className="space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="font-heading font-extrabold text-xs uppercase tracking-wider text-slate-700">
                  Progres Tindak Lanjut Biro UMB:
                </span>
                <span className="font-mono text-[10px] text-emerald-800 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  SLA: MAKSIMAL 3 HARI KERJA
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
                {/* Tahap 1 */}
                <div className={`p-3 rounded-xl border transition-all ${
                  result.status ? 'bg-white border-slate-300 text-slate-900 shadow-2xs' : 'bg-slate-100/60 text-slate-400'
                }`}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono font-bold text-[9px] text-slate-400">TAHAP 01</span>
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                  </div>
                  <span className="font-heading font-bold block text-xs">Pendaftaran Berkas</span>
                  <p className="text-[10px] text-slate-500 mt-0.5 leading-snug">PII disaring &amp; nomor tiket diterbitkan.</p>
                </div>

                {/* Tahap 2 */}
                <div className={`p-3 rounded-xl border transition-all ${
                  result.status === 'diproses' || result.status === 'selesai'
                    ? 'bg-amber-50/70 border-amber-300 text-amber-950 shadow-2xs'
                    : 'bg-white/80 border-slate-200 text-slate-500'
                }`}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono font-bold text-[9px] text-slate-400">TAHAP 02</span>
                    {result.status === 'diproses' && <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>}
                  </div>
                  <span className="font-heading font-bold block text-xs">Disposisi &amp; Telaah Biro</span>
                  <p className="text-[10px] text-slate-500 mt-0.5 leading-snug">Pemeriksaan teknis oleh staf unit berwenang.</p>
                </div>

                {/* Tahap 3 */}
                <div className={`p-3 rounded-xl border transition-all ${
                  result.status === 'selesai'
                    ? 'bg-emerald-50 border-emerald-300 text-emerald-950 shadow-2xs'
                    : 'bg-white/80 border-slate-200 text-slate-500'
                }`}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono font-bold text-[9px] text-slate-400">TAHAP 03</span>
                    {result.status === 'selesai' && <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>}
                  </div>
                  <span className="font-heading font-bold block text-xs">Penyelesaian &amp; Tanggapan</span>
                  <p className="text-[10px] text-slate-500 mt-0.5 leading-snug">Solusi tuntas &amp; balasan resmi disahkan.</p>
                </div>
              </div>
            </div>

            {/* Tanggapan Resmi Kampus / Berita Acara */}
            <div className="space-y-2.5 pt-1">
              <span className="font-heading font-extrabold text-xs uppercase tracking-wider text-slate-700 block">
                Berita Acara / Tanggapan Resmi Unit Kerja UMB:
              </span>

              {(() => {
                const replyText = typeof result.reply === 'string' ? result.reply : (result.reply?.final_text || result.reply?.text);
                const approvalDate = result.approved_at || result.reply?.approved_at || result.created_at;

                return replyText ? (
                  <div className="p-5 sm:p-6 rounded-2xl bg-white border border-[#D5CFBE] space-y-3.5 shadow-2xs relative">
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5">
                      <div className="flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-emerald-600"></span>
                        <span className="font-heading font-bold text-xs text-slate-900 uppercase tracking-wider">
                          Tanggapan Resmi Telah Disahkan
                        </span>
                      </div>
                      <span className="font-mono text-[10px] text-slate-500 bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                        Disetujui: {formatDate(approvalDate)}
                      </span>
                    </div>

                    <p className="text-xs sm:text-sm text-slate-800 whitespace-pre-line leading-relaxed font-sans">
                      {replyText}
                    </p>

                    <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
                      <span className="text-[10px] font-mono text-slate-400">Disposisi Terverifikasi Sistem KARMA</span>
                      <div className="px-2 py-0.5 border-2 border-emerald-800 text-emerald-800 rounded font-heading font-extrabold text-[8px] uppercase tracking-wider rotate-[-2deg] opacity-85 select-none">
                        RESMI DIVERIFIKASI
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="p-5 rounded-2xl bg-[#FAF8F5] border border-[#E5E1DE] text-xs text-slate-600 space-y-1.5 leading-relaxed">
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse"></span>
                      <span className="font-heading font-bold text-slate-900 text-xs">
                        Sedang Dalam Proses Penanganan
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600">
                      Laporan Anda telah berhasil masuk ke antrean triase dan saat ini sedang ditindaklanjuti oleh staf unit kerja terkait. Tanggapan resmi institusi akan segera diterbitkan di lembar ini.
                    </p>
                  </div>
                );
              })()}
            </div>

            {/* Cap Stempel Air Basah Lembar Berkas */}
            <div className="pt-2 flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-500 font-mono border-t border-[#E8DFCF]">
              <span>Sah Tercatat di Basis Data Universitas Mercu Buana</span>
              <div className="px-2 py-0.5 border-2 border-rose-800 text-rose-800 rounded font-heading font-extrabold text-[8px] tracking-wider uppercase rotate-[-2deg] opacity-85 select-none">
                ARSIP DIGITAL TERDAFTAR
              </div>
            </div>
          </div>
        )}

        {/* Maklumat Privasi & FAQ Singkat Pemantauan (Desain Kartu Arsip Kampus Premium) */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 text-xs">
          {/* Card 1: Lupa Kode Tiket */}
          <div className="relative rounded-2xl bg-white border-2 border-[#DCD5C5] p-5 sm:p-6 shadow-sm space-y-2 overflow-hidden group hover:border-brand-900 transition-colors">
            {/* Watermark halus gambar gedung kampus UMB */}
            <div className="absolute -right-6 -bottom-6 w-36 h-36 opacity-[0.06] pointer-events-none select-none rounded-full overflow-hidden">
              <img src="/images/umb_kampus_asli.jpg" alt="Kampus UMB" className="w-full h-full object-cover" />
            </div>

            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 flex items-center justify-center shrink-0">
                <svg className="w-5 h-5 text-amber-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              </div>
              <div>
                <h4 className="font-heading font-black text-slate-900 text-xs uppercase tracking-wider">
                  Lupa Kode Tiket Anda?
                </h4>
                <span className="text-[10px] font-mono text-slate-400">Jaminan Kerahasiaan PII</span>
              </div>
            </div>

            <p className="text-slate-600 text-[11px] leading-relaxed pt-1 font-sans">
              Karena KARMA memprioritaskan anonimitas penuh mahasiswa, sistem tidak menyimpan email atau nomor HP pribadi Anda. Mohon pastikan kode 8 karakter telah dicatat atau disimpan dengan aman.
            </p>
          </div>

          {/* Card 2: Standar SLA Penanganan */}
          <div className="relative rounded-2xl bg-white border-2 border-[#DCD5C5] p-5 sm:p-6 shadow-sm space-y-2 overflow-hidden group hover:border-brand-900 transition-colors">
            {/* Watermark halus gambar menara tower kampus UMB */}
            <div className="absolute -right-6 -bottom-6 w-36 h-36 opacity-[0.06] pointer-events-none select-none rounded-full overflow-hidden">
              <img src="/images/umb_tower_asli.jpg" alt="Tower Menara UMB" className="w-full h-full object-cover" />
            </div>

            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-blue-50 border border-blue-200 text-blue-800 flex items-center justify-center shrink-0">
                <svg className="w-5 h-5 text-blue-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <h4 className="font-heading font-black text-slate-900 text-xs uppercase tracking-wider">
                  Standar Waktu Penanganan (SLA)
                </h4>
                <span className="text-[10px] font-mono text-slate-400">Pengawasan Mutu Rektorat</span>
              </div>
            </div>

            <p className="text-slate-600 text-[11px] leading-relaxed pt-1 font-sans">
              Setiap berkas diawasi oleh admin rektorat. Jika unit kerja melampaui estimasi 3 hari kerja tanpa progres, tiket otomatis dinaikkan ke daftar eskalasi prioritas.
            </p>
          </div>
        </div>
      </div>
    </Layout>
  );
}
