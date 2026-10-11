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
      <div className="max-w-2xl mx-auto px-4 sm:px-0 py-4 sm:py-8 space-y-6 sm:space-y-8">
        {/* Header Section */}
        <div className="space-y-2">
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-slate-900 transition-colors"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Kembali ke Beranda
          </Link>
          <h1 className="font-heading text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Pantau Progres Penanganan Berkas UMB
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
            Masukkan 8 karakter kode tiket unik yang Anda terima untuk meninjau status penanganan dan tanggapan resmi dari unit/biro Universitas Mercu Buana.
          </p>
        </div>

        {/* Visual Header Banner UMB */}
        <div className="relative rounded-2xl overflow-hidden border border-slate-200/90 shadow-soft-xs">
          <img
            src="/images/umb_kampus_asli.jpg"
            alt="Gedung Kampus Universitas Mercu Buana"
            className="w-full h-28 sm:h-32 object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950/90 via-slate-950/40 to-transparent flex items-end p-4">
            <div className="text-white">
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-amber-300 block">
                INTEGRASI SISTEM TRIASE KAMPUS
              </span>
              <p className="font-heading font-bold text-sm text-white">
                Pelacakan Terpadu Biro Administrasi &amp; Fasilitas UMB
              </p>
            </div>
          </div>
        </div>

        {/* Search Card Form */}
        <Card className="p-5 sm:p-7 space-y-4">
          <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3 items-end">
            <div className="flex-1 w-full">
              <Input
                label="Kode Tiket Aspirasi Mahasiswa (8 Karakter)"
                id="ticket-input"
                name="ticket"
                placeholder="Contoh: K7M3QX2P atau B4N8K19L"
                value={ticketInput}
                onChange={(e) => setTicketInput(e.target.value.toUpperCase())}
                className="font-mono uppercase tracking-widest text-base font-semibold"
                required
              />
            </div>
            <Button
              type="submit"
              size="md"
              isLoading={isLoading}
              className="w-full sm:w-auto h-[42px] px-6 shrink-0 font-heading font-bold"
            >
              Cari Berkas
            </Button>
          </form>

          {/* Preset Helper Shortcuts */}
          <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <span>Contoh kode demo:</span>
            <button
              type="button"
              onClick={() => {
                setTicketInput('K7M3QX2P');
                setSearchParams({ ticket: 'K7M3QX2P' });
                fetchStatus('K7M3QX2P');
              }}
              className="font-mono font-medium text-brand-900 bg-brand-50 hover:bg-brand-100 px-2.5 py-1 rounded transition-colors border border-brand-200"
            >
              K7M3QX2P (Status Baru)
            </button>
            <button
              type="button"
              onClick={() => {
                setTicketInput('B4N8K19L');
                setSearchParams({ ticket: 'B4N8K19L' });
                fetchStatus('B4N8K19L');
              }}
              className="font-mono font-medium text-slate-800 bg-slate-100 hover:bg-slate-200 px-2.5 py-1 rounded transition-colors border border-slate-300"
            >
              B4N8K19L (Ada Balasan)
            </button>
          </div>
        </Card>

        {/* Loading State */}
        {isLoading && <LoadingState message="Memuat perkembangan berkas laporan..." />}

        {/* Error State (404 / Not Found) */}
        {error && !isLoading && (
          <div className="p-6 rounded-xl bg-white border border-rose-200 text-center space-y-2.5 shadow-soft-xs">
            <div className="w-9 h-9 bg-rose-50 text-rose-700 rounded-lg flex items-center justify-center mx-auto font-bold text-base border border-rose-200">
              !
            </div>
            <h3 className="font-heading text-base font-bold text-slate-900">Berkas Tidak Ditemukan</h3>
            <p className="text-xs text-slate-600 max-w-sm mx-auto leading-relaxed">{error}</p>
          </div>
        )}

        {/* Result Detail Card */}
        {result && !isLoading && (
          <Card className="p-6 sm:p-8 space-y-6 animate-in fade-in duration-200">
            {/* Header Result */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 pb-5 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-[10px] font-mono font-semibold text-slate-400 uppercase tracking-widest block">
                  KODE TIKET RESMI
                </span>
                <span className="font-mono text-2xl font-black text-slate-900 tracking-wider">
                  {result.ticket_code}
                </span>
              </div>
              <div className="flex flex-col sm:items-end gap-1">
                <span className="text-[10px] font-mono font-semibold text-slate-400 uppercase tracking-widest block">
                  STATUS PENANGANAN
                </span>
                <StatusPill status={result.status} className="text-xs font-semibold" />
              </div>
            </div>

            {/* Timestamps Meta */}
            <div className="text-xs text-slate-500 flex items-center gap-1.5">
              <svg className="w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <span>Waktu Laporan Diterima: <strong className="text-slate-800">{formatDate(result.created_at)}</strong></span>
            </div>

            {/* Status Progress Flow */}
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3">
              <span className="font-heading font-bold text-xs uppercase tracking-wider text-slate-700 block">
                Perkembangan Tindak Lanjut Biro UMB:
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                <div className={`p-3 rounded-lg border ${result.status ? 'bg-white border-slate-300 text-slate-900' : 'bg-slate-100/60 text-slate-400'}`}>
                  <span className="font-mono font-bold block text-[10px]">TAHAP 1</span>
                  <span className="font-semibold block mt-0.5">Diterima & Disaring</span>
                </div>
                <div className={`p-3 rounded-lg border ${result.status === 'diproses' || result.status === 'selesai' ? 'bg-white border-brand-300 text-brand-950 font-bold' : 'bg-slate-100/60 text-slate-400'}`}>
                  <span className="font-mono block text-[10px]">TAHAP 2</span>
                  <span className="block mt-0.5">Disposisi & Telaah Biro UMB</span>
                </div>
                <div className={`p-3 rounded-lg border ${result.status === 'selesai' ? 'bg-white border-emerald-300 text-emerald-950 font-bold' : 'bg-slate-100/60 text-slate-400'}`}>
                  <span className="font-mono block text-[10px]">TAHAP 3</span>
                  <span className="block mt-0.5">Solusi Tuntas</span>
                </div>
              </div>
            </div>

            {/* Official Reply Box */}
            <div className="space-y-3 pt-2">
              <span className="font-heading font-bold text-xs uppercase tracking-wider text-slate-800 block">
                Tanggapan Resmi Kampus:
              </span>

              {result.reply?.final_text ? (
                <div className="p-5 rounded-xl bg-emerald-50/50 border border-emerald-200 space-y-3">
                  <div className="flex items-center justify-between text-xs text-emerald-950">
                    <span className="font-heading font-bold flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-emerald-600"></span>
                      Tanggapan Resmi Telah Diterbitkan
                    </span>
                    <span className="font-mono text-[11px] text-slate-500">
                      {formatDate(result.reply.approved_at)}
                    </span>
                  </div>
                  <p className="text-xs sm:text-sm text-slate-800 whitespace-pre-line leading-relaxed">
                    {result.reply.final_text}
                  </p>
                </div>
              ) : (
                <div className="p-5 rounded-xl bg-white border border-slate-200 text-xs text-slate-600 space-y-1.5 leading-relaxed">
                  <span className="font-heading font-bold text-slate-800 block">
                    Belum Ada Tanggapan Resmi
                  </span>
                  <p>
                    Laporan Anda saat ini sedang dalam proses verifikasi dan tindak lanjut oleh petugas unit terkait. Tanggapan resmi institusi akan segera dimuat di sini setelah disetujui.
                  </p>
                </div>
              )}
            </div>
          </Card>
        )}
      </div>
    </Layout>
  );
}
