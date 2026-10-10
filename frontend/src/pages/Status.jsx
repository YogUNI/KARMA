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
      <div className="max-w-2xl mx-auto py-4 space-y-8">
        {/* Header Section */}
        <div className="space-y-2">
          <Link to="/" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-brand-700 transition-colors">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Kembali ke Beranda
          </Link>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Pantau Status Keluhan</h1>
          <p className="text-sm text-slate-600 leading-relaxed">
            Masukkan 8 karakter kode tiket unik yang kamu dapatkan saat mengirim keluhan untuk melihat progres penanganan kampus.
          </p>
        </div>

        {/* Input Card Form */}
        <Card className="p-6 space-y-4">
          <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3 items-end">
            <div className="flex-1 w-full">
              <Input
                label="Masukkan Kode Tiket Keluhan"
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
              className="w-full sm:w-auto h-[42px] px-6 shrink-0"
            >
              Cek Status
            </Button>
          </form>

          {/* Quick Demo Helpers */}
          <div className="pt-2 border-t border-slate-100 flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <span>Coba kode contoh:</span>
            <button
              type="button"
              onClick={() => {
                setTicketInput('K7M3QX2P');
                setSearchParams({ ticket: 'K7M3QX2P' });
                fetchStatus('K7M3QX2P');
              }}
              className="font-mono font-bold text-brand-700 bg-brand-50 hover:bg-brand-100 px-2 py-0.5 rounded transition-colors"
            >
              K7M3QX2P (Baru)
            </button>
            <button
              type="button"
              onClick={() => {
                setTicketInput('B4N8K19L');
                setSearchParams({ ticket: 'B4N8K19L' });
                fetchStatus('B4N8K19L');
              }}
              className="font-mono font-bold text-indigo-700 bg-indigo-50 hover:bg-indigo-100 px-2 py-0.5 rounded transition-colors"
            >
              B4N8K19L (Ada Balasan)
            </button>
          </div>
        </Card>

        {/* Loading State */}
        {isLoading && <LoadingState message="Mencari data tiket keluhan..." />}

        {/* Error State (404 / Not Found) */}
        {error && !isLoading && (
          <div className="p-6 rounded-2xl bg-rose-50/70 border border-rose-200 text-center space-y-3">
            <div className="w-10 h-10 bg-rose-100 text-rose-600 rounded-xl flex items-center justify-center mx-auto font-bold text-lg">
              !
            </div>
            <h3 className="text-base font-bold text-rose-900">Tiket Tidak Ditemukan</h3>
            <p className="text-xs text-rose-700 max-w-sm mx-auto leading-relaxed">{error}</p>
          </div>
        )}

        {/* Result Card */}
        {result && !isLoading && (
          <Card className="p-6 sm:p-8 space-y-6 border-slate-300 shadow-soft-md animate-in fade-in duration-300">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-6 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-[11px] font-bold text-slate-400 uppercase tracking-widest block">Kode Tiket</span>
                <span className="font-mono text-2xl font-black text-slate-900 tracking-wider">
                  {result.ticket_code}
                </span>
              </div>
              <div className="flex flex-col sm:items-end gap-1">
                <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">Status Penanganan</span>
                <StatusPill status={result.status} className="text-sm px-3.5 py-1 font-semibold" />
              </div>
            </div>

            <div className="space-y-1 text-xs text-slate-500">
              <span className="font-semibold text-slate-700">Tanggal Pengiriman:</span>
              <p>{formatDate(result.created_at)}</p>
            </div>

            {/* Official Response Section (FR-04: hanya balasan yang sudah disetujui admin yang tampil) */}
            <div className="pt-4 border-t border-slate-100">
              <h3 className="text-sm font-bold text-slate-800 mb-3 flex items-center gap-2">
                <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                </svg>
                Tanggapan Resmi Pihak Kampus
              </h3>

              {result.reply?.final_text ? (
                <div className="p-5 rounded-2xl bg-brand-50/60 border border-brand-200/80 space-y-3">
                  <p className="text-sm text-slate-800 leading-relaxed whitespace-pre-line">
                    {result.reply.final_text}
                  </p>
                  <div className="text-[11px] text-brand-800 font-medium flex items-center gap-1.5 pt-2 border-t border-brand-200/50">
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-600"></span>
                    Disetujui admin pada: {formatDate(result.reply.approved_at)}
                  </div>
                </div>
              ) : (
                <div className="p-6 rounded-2xl bg-slate-50 border border-slate-200/80 text-center space-y-2">
                  <p className="text-sm font-semibold text-slate-700">Belum ada tanggapan resmi</p>
                  <p className="text-xs text-slate-500 max-w-sm mx-auto leading-relaxed">
                    Keluhanmu sedang dalam antrean triase atau penanganan unit kerja terkait. Silakan cek kembali secara berkala.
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
