import { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import Button from '../components/Button';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag, BiroBadge, SlaBadge } from '../components/Badges';
import { LoadingState, EmptyState } from '../components/States';
import { CATEGORIES, STATUSES, PRIORITIES } from '../lib/constants';
import { api } from '../lib/api';

export default function Inbox() {
  const [searchParams, setSearchParams] = useSearchParams();

  // Ambil state filter dari URL query params (agar bisa di-refresh/share sesuai docs/09)
  const statusParam = searchParams.get('status') || '';
  const priorityParam = searchParams.get('priority') || '';
  const categoryParam = searchParams.get('category') || '';
  const sensitiveParam = searchParams.get('sensitive') || '';
  const needsReviewParam = searchParams.get('needs_review') || '';
  const searchParam = searchParams.get('q') || '';
  const biroParam = searchParams.get('biro') || '';
  const sortParam = searchParams.get('sort') || 'priority_desc';

  const [complaints, setComplaints] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState('');
  const [searchInput, setSearchInput] = useState(searchParam);

  const updateParam = (key, value) => {
    const newParams = new URLSearchParams(searchParams);
    if (value) {
      newParams.set(key, value);
    } else {
      newParams.delete(key);
    }
    setSearchParams(newParams);
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    updateParam('q', searchInput.trim());
  };

  const resetFilters = () => {
    setSearchInput('');
    setSearchParams({});
  };

  const loadComplaints = async () => {
    setIsLoading(true);
    setErrorMessage('');
    try {
      const data = await api.getComplaints({
        status: statusParam || undefined,
        priority: priorityParam || undefined,
        category: categoryParam || undefined,
        sensitive: sensitiveParam ? sensitiveParam === 'true' : undefined,
        needs_review: needsReviewParam ? needsReviewParam === 'true' : undefined,
        q: searchParam || undefined,
        biro: biroParam || undefined,
        sort: sortParam || undefined,
      });

      let items = data.items || [];

      // Sort logic
      if (sortParam === 'priority_desc') {
        const order = { Tinggi: 1, Sedang: 2, Rendah: 3 };
        items.sort((a, b) => (order[a.priority] || 4) - (order[b.priority] || 4));
      } else if (sortParam === 'created_desc') {
        items.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
      } else if (sortParam === 'created_asc') {
        items.sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
      }

      setComplaints(items);
    } catch (err) {
      console.error(err);
      setErrorMessage(err.message || 'Gagal memuat berkas keluhan dari server.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadComplaints();
  }, [statusParam, priorityParam, categoryParam, sensitiveParam, needsReviewParam, searchParam, biroParam, sortParam]);

  const formatDate = (isoString) => {
    if (!isoString) return '-';
    try {
      return new Intl.DateTimeFormat('id-ID', {
        dateStyle: 'medium',
        timeStyle: 'short',
      }).format(new Date(isoString));
    } catch {
      return isoString;
    }
  };

  const hasActiveFilters = Boolean(
    statusParam || priorityParam || categoryParam || sensitiveParam || needsReviewParam || searchParam
  );

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* ============================================================== */}
        {/* PAGE HEADER: DOCKET META & SUMMARY COUNTER */}
        {/* ============================================================== */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold tracking-wider uppercase bg-slate-100 text-slate-700 border border-slate-200">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                ANTREAN AKTIF TRIASE
              </span>
              <span className="text-slate-300">•</span>
              <span className="text-xs font-mono text-slate-500">
                Universitas Mercu Buana
              </span>
            </div>
            <h1 className="text-2xl font-heading font-black text-slate-950 tracking-tight">
              Inbox Triase Keluhan Civitas
            </h1>
            <p className="text-xs text-slate-500 mt-1 max-w-2xl leading-relaxed">
              Manajemen tiket keluhan masuk lintas fakultas &amp; biro. Prioritas tinggi dan berkas sensitif otomatis diposisikan di urutan paling atas untuk kepatuhan SLA 24 jam.
            </p>
          </div>

          <div className="flex items-center gap-2 self-stretch sm:self-auto justify-between sm:justify-end">
            <div className="flex flex-col items-end bg-slate-50 border border-slate-200 px-4 py-2 rounded-2xl">
              <span className="text-[10px] font-heading font-extrabold uppercase text-slate-400">
                Total Ditemukan
              </span>
              <span className="text-xl font-mono font-black text-slate-900">
                {complaints.length} <span className="text-xs font-normal text-slate-500">berkas</span>
              </span>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* FILTER BAR CARD (ENTERPRISE CONTROLS & SEARCH) */}
        {/* ============================================================== */}
        <Card className="p-4 sm:p-5 space-y-4 bg-white border-slate-200/90 rounded-3xl shadow-soft-xs">
          <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-3 items-center">
            <div className="relative flex-1 w-full">
              <svg className="w-4 h-4 text-slate-400 absolute left-4 top-1/2 -translate-y-1/2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                placeholder="Cari kode tiket (contoh: BSP-D202), kata kunci, atau nama sarana..."
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                className="w-full pl-11 pr-4 py-2.5 text-xs rounded-2xl border border-slate-200 bg-slate-50/80 focus:bg-white focus:outline-none focus:border-amber-500 focus:ring-4 focus:ring-amber-500/10 transition-all font-sans"
              />
            </div>
            <Button type="submit" size="sm" className="w-full sm:w-auto px-6 py-2.5 rounded-2xl shrink-0 font-heading font-extrabold text-xs bg-slate-900 text-white hover:bg-slate-800 shadow-soft-xs">
              Cari Berkas
            </Button>
            {hasActiveFilters && (
              <Button type="button" variant="ghost" size="sm" onClick={resetFilters} className="text-xs text-rose-600 hover:text-rose-700 hover:bg-rose-50 rounded-2xl font-bold">
                Reset Filter
              </Button>
            )}
          </form>

          {/* Dropdown Filters & Toggles */}
          <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2 sm:gap-2.5 text-xs">
            {/* Filter Status */}
            <select
              value={statusParam}
              onChange={(e) => updateParam('status', e.target.value)}
              className="w-full sm:w-auto px-3 py-2 font-medium rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-amber-500 text-xs cursor-pointer hover:border-slate-300 min-h-[38px]"
            >
              <option value="">Semua Status Berkas</option>
              {Object.entries(STATUSES).map(([key, s]) => (
                <option key={key} value={key}>{s.label}</option>
              ))}
            </select>

            {/* Filter Prioritas */}
            <select
              value={priorityParam}
              onChange={(e) => updateParam('priority', e.target.value)}
              className="w-full sm:w-auto px-3 py-2 font-medium rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-amber-500 text-xs cursor-pointer hover:border-slate-300 min-h-[38px]"
            >
              <option value="">Semua Prioritas</option>
              {Object.keys(PRIORITIES).map((p) => (
                <option key={p} value={p}>{p}</option>
              ))}
            </select>

            {/* Filter Kategori Biro */}
            <select
              value={categoryParam}
              onChange={(e) => updateParam('category', e.target.value)}
              className="w-full sm:w-auto px-3 py-2 font-medium rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-amber-500 text-xs cursor-pointer hover:border-slate-300 min-h-[38px]"
            >
              <option value="">Semua Kategori Biro</option>
              {Object.entries(CATEGORIES).map(([code, cat]) => (
                <option key={code} value={code}>{code} - {cat.label}</option>
              ))}
            </select>

            {/* Quick Toggle: Hanya Sensitif */}
            <button
              type="button"
              onClick={() => updateParam('sensitive', sensitiveParam === 'true' ? '' : 'true')}
              className={`w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border text-xs font-heading font-bold transition-all cursor-pointer min-h-[38px] ${
                sensitiveParam === 'true'
                  ? 'bg-rose-600 border-rose-600 text-white shadow-soft-xs'
                  : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50 hover:border-slate-300'
              }`}
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
              <span>Hanya Sensitif (PPKS)</span>
            </button>

            {/* Quick Toggle: Butuh Review */}
            <button
              type="button"
              onClick={() => updateParam('needs_review', needsReviewParam === 'true' ? '' : 'true')}
              className={`w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border text-xs font-heading font-bold transition-all cursor-pointer min-h-[38px] ${
                needsReviewParam === 'true'
                  ? 'bg-purple-600 border-purple-600 text-white shadow-soft-xs'
                  : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50 hover:border-slate-300'
              }`}
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
              <span>Butuh Verifikasi Manual</span>
            </button>

            {/* Sort Dropdown */}
            <div className="w-full sm:w-auto sm:ml-auto flex items-center justify-between sm:justify-start gap-2 pt-1 sm:pt-0">
              <span className="text-slate-400 font-semibold text-xs shrink-0">Urutkan:</span>
              <select
                value={sortParam}
                onChange={(e) => updateParam('sort', e.target.value)}
                className="flex-1 sm:flex-initial px-3 py-2 font-medium rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none text-xs cursor-pointer min-h-[38px]"
              >
                <option value="priority_desc">Prioritas (Tinggi dahulu)</option>
                <option value="created_desc">Waktu (Paling Baru)</option>
                <option value="created_asc">Waktu (Paling Lama)</option>
              </select>
            </div>
          </div>
        </Card>

        {/* ============================================================== */}
        {/* COMPLAINTS LIST (DOCKET TABLE VIEW & CARDS) */}
        {/* ============================================================== */}
        {isLoading ? (
          <LoadingState message="Memuat berkas triase dari basis data kampus..." />
        ) : errorMessage ? (
          <Card className="p-8 text-center bg-rose-50/50 border-rose-200 rounded-3xl">
            <div className="w-12 h-12 mx-auto mb-3 rounded-2xl bg-rose-100 text-rose-600 flex items-center justify-center">
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
            <h3 className="font-heading font-black text-slate-900 text-base mb-1">Gagal Menghubungkan ke Pusat Data Triase</h3>
            <p className="text-xs text-slate-600 max-w-md mx-auto mb-4">{errorMessage}</p>
            <Button size="sm" onClick={loadComplaints} className="bg-slate-900 text-white hover:bg-slate-800">
              Coba Muat Ulang
            </Button>
          </Card>
        ) : complaints.length === 0 ? (
          <EmptyState
            title="Tidak ada berkas keluhan yang cocok"
            description="Tidak ditemukan tiket keluhan yang sesuai dengan kriteria filter atau pencarian saat ini."
            action={
              hasActiveFilters ? (
                <Button size="sm" variant="secondary" onClick={resetFilters}>
                  Hapus Semua Filter
                </Button>
              ) : null
            }
          />
        ) : (
          <div className="space-y-4">
            {/* Desktop View: Enterprise Docket Table */}
            <div className="hidden md:block bg-white rounded-3xl border border-slate-200/90 overflow-hidden shadow-soft-xs">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/90 border-b border-slate-200 text-slate-500 font-heading font-extrabold uppercase tracking-wider text-[11px]">
                    <th className="py-4 px-5">Kode Tiket</th>
                    <th className="py-4 px-5">Prioritas &amp; Status</th>
                    <th className="py-4 px-5">Lingkup Biro</th>
                    <th className="py-4 px-5">Ringkasan Aspirasi &amp; Catatan AI</th>
                    <th className="py-4 px-5 text-center">Klaster Mirip</th>
                    <th className="py-4 px-5">Waktu Masuk</th>
                    <th className="py-4 px-5 text-right">Disposisi</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {complaints.map((item) => (
                    <tr
                      key={item.id}
                      className={`hover:bg-amber-50/20 transition-colors ${
                        item.sensitive ? 'bg-rose-50/30' : ''
                      }`}
                    >
                      {/* Ticket Code */}
                      <td className="py-4 px-5 font-mono font-bold text-slate-900">
                        <Link
                          to={`/admin/keluhan/${item.id}`}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-100 text-slate-900 hover:bg-amber-100 hover:text-amber-950 transition-colors border border-slate-200 font-mono font-extrabold"
                        >
                          <span>{item.ticket_code}</span>
                          <svg className="w-3 h-3 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                          </svg>
                        </Link>
                      </td>

                      {/* Priority & Status */}
                      <td className="py-4 px-5">
                        <div className="flex flex-col gap-1.5 items-start">
                          <div className="flex items-center gap-1.5">
                            <PriorityBadge priority={item.priority} />
                    <SlaBadge slaStatus={item.sla_status} dueAt={item.sla_due_at} />
                            <SlaBadge slaStatus={item.sla_status} dueAt={item.sla_due_at} />
                            {item.sensitive && <SensitiveFlag />}
                          </div>
                          <StatusPill status={item.status} className="scale-90 origin-left" />
                        </div>
                      </td>

                      {/* Biro / Category */}
                      <td className="py-4 px-5">
                        <div className="flex flex-col gap-1.5 items-start">
                          {item.target_biro && (
                            <BiroBadge biro={item.target_biro} showLabel={true} />
                          )}
                          <div className="flex gap-1 flex-wrap">
                            {item.categories.map((cat) => (
                              <CategoryBadge key={cat} code={cat} showLabel={false} />
                            ))}
                          </div>
                        </div>
                      </td>

                      {/* Summary & Tags */}
                      <td className="py-4 px-5 max-w-sm text-slate-700 space-y-1.5">
                        {item.core_subject ? (
                          <div className="p-2 rounded-xl bg-slate-50 border border-slate-200/90 text-xs">
                            <span className="text-[10px] font-mono font-bold text-indigo-700 uppercase block tracking-wider">
                              🎯 Inti Masalah AI:
                            </span>
                            <span className="font-heading font-bold text-slate-900 leading-snug block">
                              {item.core_subject}
                            </span>
                          </div>
                        ) : null}
                        <p className="line-clamp-2 leading-relaxed font-sans text-[11px] text-slate-600">
                          {item.summary || 'Sedang dianalisis oleh AI Triase...'}
                        </p>
                        {item.needs_human_review && (
                          <span className="inline-flex items-center gap-1 mt-0.5 text-[10px] font-mono font-bold text-purple-900 bg-purple-50 px-2 py-0.5 rounded-md border border-purple-200">
                            <span className="w-1.5 h-1.5 rounded-full bg-purple-600"></span>
                            Adjudikasi Manusia Diperlukan
                          </span>
                        )}
                      </td>

                      {/* Similar Count */}
                      <td className="py-4 px-5 text-center">
                        {item.similar_count > 0 ? (
                          <span className="inline-flex items-center gap-1 text-indigo-800 bg-indigo-50 border border-indigo-200 px-2.5 py-1 rounded-full text-[10px] font-mono font-bold">
                            <svg className="w-3 h-3 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2" />
                            </svg>
                            {item.similar_count} berkas
                          </span>
                        ) : (
                          <span className="text-slate-300 font-mono text-xs">-</span>
                        )}
                      </td>

                      {/* Timestamp */}
                      <td className="py-4 px-5 text-slate-500 whitespace-nowrap text-xs font-sans">
                        {formatDate(item.created_at)}
                      </td>

                      {/* Action */}
                      <td className="py-4 px-5 text-right">
                        <Link to={`/admin/keluhan/${item.id}`}>
                          <Button size="sm" variant="secondary" className="text-xs py-1.5 px-3.5 rounded-xl font-heading font-extrabold hover:bg-slate-900 hover:text-white transition-all shadow-2xs">
                            Telaah →
                          </Button>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Mobile View: High-density Cards */}
            <div className="md:hidden space-y-3">
              {complaints.map((item) => (
                <Card
                  key={item.id}
                  className={`p-5 space-y-3 rounded-3xl ${item.sensitive ? 'border-rose-300 bg-rose-50/20' : 'bg-white'}`}
                >
                  <div className="flex justify-between items-start">
                    <span className="font-mono font-black text-slate-900 text-sm px-2 py-0.5 rounded bg-slate-100 border border-slate-200">
                      {item.ticket_code}
                    </span>
                    <StatusPill status={item.status} />
                  </div>

                  <div className="flex flex-wrap gap-1.5 items-center">
                    {item.target_biro && <BiroBadge biro={item.target_biro} showLabel={true} />}
                    <PriorityBadge priority={item.priority} />
                    {item.sensitive && <SensitiveFlag />}
                    {item.categories.map((cat) => (
                      <CategoryBadge key={cat} code={cat} showLabel={false} />
                    ))}
                  </div>

                  {item.core_subject && (
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
                      <span className="text-[10px] font-mono font-bold text-indigo-700 uppercase block tracking-wider">
                        🎯 Inti Masalah AI:
                      </span>
                      <span className="font-heading font-bold text-slate-900 leading-snug block">
                        {item.core_subject}
                      </span>
                    </div>
                  )}

                  <p className="text-xs text-slate-800 line-clamp-3 leading-relaxed font-sans">
                    {item.summary || 'Sedang dianalisis...'}
                  </p>

                  {item.needs_human_review && (
                    <span className="inline-block text-[10px] font-mono font-bold text-purple-900 bg-purple-50 px-2 py-0.5 rounded border border-purple-200">
                      Adjudikasi Manusia Diperlukan
                    </span>
                  )}

                  <div className="flex justify-between items-center pt-3 border-t border-slate-100 text-[11px] text-slate-400">
                    <span>{formatDate(item.created_at)}</span>
                    <Link to={`/admin/keluhan/${item.id}`}>
                      <Button size="sm" variant="secondary" className="text-xs py-1.5 px-3 rounded-xl font-heading font-bold">
                        Telaah Berkas →
                      </Button>
                    </Link>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
