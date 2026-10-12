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
      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 sm:py-10 space-y-6 sm:space-y-8">
        {/* Tombol Navigasi Kembali */}
        <div>
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-xs font-heading font-semibold text-slate-500 hover:text-brand-950 transition-colors group"
          >
            <span className="w-6 h-6 rounded-lg bg-white border border-slate-200 flex items-center justify-center text-slate-400 group-hover:text-brand-950 group-hover:border-slate-300 shadow-2xs">
              ←
            </span>
            <span>Kembali ke Beranda Kampus</span>
          </Link>
        </div>

        {/* Visual Header Banner Dokumen Resmi Kampus UMB */}
        <div className="relative rounded-3xl overflow-hidden border border-slate-900 shadow-xl bg-gradient-to-b from-slate-950 via-[#0B1528] to-slate-950 text-white">
          <img
            src="/images/umb_gedung_depan_hd.jpg"
            alt="Gedung Kampus Universitas Mercu Buana"
            className="w-full h-44 sm:h-52 object-cover object-[center_40%] opacity-25 mix-blend-luminosity filter contrast-125"
          />
          {/* Subtle noise and vignette */}
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/70 to-transparent p-6 sm:p-8 flex flex-col justify-end">
            <div className="space-y-2 max-w-xl">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                <span className="font-mono text-[10px] font-bold uppercase tracking-widest text-amber-300 bg-amber-950/80 border border-amber-500/30 px-2.5 py-0.5 rounded-md">
                  REGISTRATUR TRIASE • UNIVERSITAS MERCU BUANA
                </span>
              </div>
              <h1 className="font-heading text-2xl sm:text-3xl font-black text-white tracking-tight leading-tight">
                Pusat Pelacakan Disposisi Berkas
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-normal">
                Ketik 8 karakter kode registrasi unik tiket Anda untuk memeriksa lembar verifikasi triase, status biro penanggung jawab, dan catatan tindak lanjut petugas di lapangan.
              </p>
            </div>
          </div>
        </div>

        {/* Search Card Form Bergaya Lembar Pencarian Arsip Prestisius */}
        <div className="bg-[#FCFBF8] border-2 border-[#DCD5C5] rounded-3xl p-6 sm:p-8 shadow-sm space-y-5 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-brand-900 via-amber-600 to-brand-900 opacity-80" />
          
          <form onSubmit={handleSubmit} className="space-y-3.5">
            <div className="flex justify-between items-center">
              <label htmlFor="ticket-input" className="block text-xs font-heading font-extrabold uppercase tracking-wider text-slate-800">
                Masukkan Kode Tiket Mahasiswa:
              </label>
              <span className="text-[10px] font-mono font-bold text-slate-400 uppercase tracking-wider">
                8 Karakter Alfanumerik
              </span>
            </div>

            <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center">
              <div className="relative flex-1 group">
                <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                  <span className="text-slate-400 font-mono font-black text-base group-focus-within:text-brand-900 transition-colors">#</span>
                </div>
                <input
                  id="ticket-input"
                  name="ticket"
                  type="text"
                  maxLength={12}
                  placeholder="K7M3QX2P"
                  value={ticketInput}
                  onChange={(e) => setTicketInput(e.target.value.toUpperCase())}
                  className="w-full pl-9 pr-4 py-3.5 rounded-2xl bg-white border-2 border-[#D3CABB] focus:border-brand-950 focus:ring-4 focus:ring-brand-950/5 font-mono uppercase tracking-[0.25em] text-base sm:text-lg font-black text-brand-950 placeholder:text-slate-300 shadow-inner outline-none transition-all"
                  required
                />
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="inline-flex justify-center items-center gap-2 px-7 py-3.5 rounded-2xl bg-brand-950 hover:bg-slate-900 active:scale-[0.98] text-white font-heading font-extrabold text-xs sm:text-sm shadow-md hover:shadow-lg transition-all duration-200 shrink-0 cursor-pointer disabled:opacity-60 border border-brand-900"
              >
                {isLoading ? (
                  <span>Mencari Berkas...</span>
                ) : (
                  <>
                    <span>Buka Arsip Tiket</span>
                    <span className="text-amber-400">→</span>
                  </>
                )}
              </button>
            </div>
          </form>

          {/* Preset Helper Shortcuts Bertag Biro */}
          <div className="pt-4 border-t border-[#ECE5D8] flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
            <span className="font-heading font-bold text-[11px] text-slate-500 uppercase tracking-wider">
              Sampel Tiket Cepat:
            </span>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => {
                  setTicketInput('K7M3QX2P');
                  setSearchParams({ ticket: 'K7M3QX2P' });
                  fetchStatus('K7M3QX2P');
                }}
                className="inline-flex items-center gap-1.5 font-mono text-[11px] font-bold text-slate-800 bg-white hover:bg-amber-50 hover:border-amber-300 px-3 py-1.5 rounded-xl transition-all border border-[#D5CFBE] shadow-2xs"
              >
                <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                <span>K7M3QX2P (Status Baru)</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  setTicketInput('B4N8K19L');
                  setSearchParams({ ticket: 'B4N8K19L' });
                  fetchStatus('B4N8K19L');
                }}
                className="inline-flex items-center gap-1.5 font-mono text-[11px] font-bold text-emerald-950 bg-white hover:bg-emerald-50 hover:border-emerald-300 px-3 py-1.5 rounded-xl transition-all border border-emerald-300 shadow-2xs"
              >
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                <span>B4N8K19L (Ada Balasan Resmi)</span>
              </button>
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

            {/* Baris Meta Data Tiket & Tanggal */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs bg-[#F7F3EA] p-3.5 rounded-xl border border-[#E8DFCF]">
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

              {result.reply?.final_text ? (
                <div className="p-5 sm:p-6 rounded-2xl bg-white border border-[#D5CFBE] space-y-3.5 shadow-2xs relative">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5">
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-emerald-600"></span>
                      <span className="font-heading font-bold text-xs text-slate-900 uppercase tracking-wider">
                        Tanggapan Resmi Telah Disahkan
                      </span>
                    </div>
                    <span className="font-mono text-[10px] text-slate-500 bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                      Disetujui: {formatDate(result.reply.approved_at)}
                    </span>
                  </div>

                  <p className="text-xs sm:text-sm text-slate-800 whitespace-pre-line leading-relaxed font-sans">
                    {result.reply.final_text}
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
              )}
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

        {/* Maklumat Privasi & FAQ Singkat Pemantauan */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-2xs space-y-1.5">
            <h4 className="font-heading font-bold text-slate-900 text-xs flex items-center gap-1.5">
              <span>🔒</span>
              <span>Lupa Kode Tiket Anda?</span>
            </h4>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Karena KARMA memprioritaskan anonimitas penuh mahasiswa, sistem tidak menyimpan email atau nomor HP pribadi Anda. Mohon pastikan kode 8 karakter telah dicatat atau disimpan dengan aman.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-2xs space-y-1.5">
            <h4 className="font-heading font-bold text-slate-900 text-xs flex items-center gap-1.5">
              <span>⏱️</span>
              <span>Standar Waktu Penanganan (SLA)</span>
            </h4>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Setiap berkas diawasi oleh admin rektorat. Jika unit kerja melampaui estimasi 3 hari kerja tanpa progres, tiket otomatis dinaikkan ke daftar eskalasi prioritas.
            </p>
          </div>
        </div>
      </div>
    </Layout>
  );
}
