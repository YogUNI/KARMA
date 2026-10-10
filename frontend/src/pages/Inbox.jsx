import { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import Button from '../components/Button';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag } from '../components/Badges';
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
  const sortParam = searchParams.get('sort') || 'priority_desc';

  const [complaints, setComplaints] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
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
    try {
      const data = await api.getComplaints({
        status: statusParam || undefined,
        priority: priorityParam || undefined,
        category: categoryParam || undefined,
        sensitive: sensitiveParam ? sensitiveParam === 'true' : undefined,
        needs_review: needsReviewParam ? needsReviewParam === 'true' : undefined,
        q: searchParam || undefined,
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
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadComplaints();
  }, [statusParam, priorityParam, categoryParam, sensitiveParam, needsReviewParam, searchParam, sortParam]);

  const formatDate = (isoString) => {
    if (!isoString) return '-';
    try {
      return new Intl.DateTimeFormat('id-ID', {
        dateStyle: 'short',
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
        {/* Page Title & Stats */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <h1 className="text-2xl font-black text-slate-900 tracking-tight">Inbox Triase Keluhan</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Kelola dan pantau seluruh keluhan masuk. Terurut otomatis: <strong>Prioritas Tinggi</strong> & kasus sensitif di urutan teratas.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold bg-slate-200/80 text-slate-700 px-3 py-1.5 rounded-xl">
              {complaints.length} Keluhan Ditemukan
            </span>
          </div>
        </div>

        {/* Filter Bar Card (FR-31) */}
        <Card className="p-4 space-y-3 bg-white">
          <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-3 items-center">
            <div className="relative flex-1 w-full">
              <svg className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                placeholder="Cari kode tiket atau kata kunci keluhan..."
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                className="w-full pl-10 pr-4 py-2 text-xs rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/10 transition-all"
              />
            </div>
            <Button type="submit" size="sm" className="w-full sm:w-auto px-5 shrink-0">
              Cari
            </Button>
            {hasActiveFilters && (
              <Button type="button" variant="ghost" size="sm" onClick={resetFilters} className="text-xs text-rose-600 hover:text-rose-700">
                Reset Filter
              </Button>
            )}
          </form>

          {/* Dropdown Filters */}
          <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2.5 text-xs">
            {/* Filter Status */}
            <select
              value={statusParam}
              onChange={(e) => updateParam('status', e.target.value)}
              className="px-3 py-1.5 font-medium rounded-lg border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-brand-500"
            >
              <option value="">Semua Status</option>
              {Object.entries(STATUSES).map(([key, s]) => (
                <option key={key} value={key}>{s.label}</option>
              ))}
            </select>

            {/* Filter Prioritas */}
            <select
              value={priorityParam}
              onChange={(e) => updateParam('priority', e.target.value)}
              className="px-3 py-1.5 font-medium rounded-lg border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-brand-500"
            >
              <option value="">Semua Prioritas</option>
              {Object.keys(PRIORITIES).map((p) => (
                <option key={p} value={p}>{p}</option>
              ))}
            </select>

            {/* Filter Kategori */}
            <select
              value={categoryParam}
              onChange={(e) => updateParam('category', e.target.value)}
              className="px-3 py-1.5 font-medium rounded-lg border border-slate-200 bg-white text-slate-700 focus:outline-none focus:border-brand-500"
            >
              <option value="">Semua Kategori</option>
              {Object.entries(CATEGORIES).map(([code, cat]) => (
                <option key={code} value={code}>{code} - {cat.label}</option>
              ))}
            </select>

            {/* Quick Toggles */}
            <button
              type="button"
              onClick={() => updateParam('sensitive', sensitiveParam === 'true' ? '' : 'true')}
              className={`px-3 py-1.5 rounded-lg border font-semibold transition-all ${
                sensitiveParam === 'true'
                  ? 'bg-rose-100 border-rose-300 text-rose-800'
                  : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
            >
              🚨 Hanya Sensitif
            </button>

            <button
              type="button"
              onClick={() => updateParam('needs_review', needsReviewParam === 'true' ? '' : 'true')}
              className={`px-3 py-1.5 rounded-lg border font-semibold transition-all ${
                needsReviewParam === 'true'
                  ? 'bg-amber-100 border-amber-300 text-amber-800'
                  : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
            >
              ⚠️ Butuh Review
            </button>

            {/* Sort Dropdown */}
            <div className="ml-auto flex items-center gap-1.5">
              <span className="text-slate-400 font-semibold">Urutkan:</span>
              <select
                value={sortParam}
                onChange={(e) => updateParam('sort', e.target.value)}
                className="px-3 py-1.5 font-medium rounded-lg border border-slate-200 bg-white text-slate-700 focus:outline-none"
              >
                <option value="priority_desc">Prioritas (Tinggi dulu)</option>
                <option value="created_desc">Waktu (Terbaru)</option>
                <option value="created_asc">Waktu (Terlama)</option>
              </select>
            </div>
          </div>
        </Card>

        {/* Complaints Table & Mobile Cards */}
        {isLoading ? (
          <LoadingState message="Memuat keluhan triase..." />
        ) : complaints.length === 0 ? (
          <EmptyState
            title="Tidak ada keluhan yang sesuai"
            description="Tidak ditemukan keluhan yang cocok dengan kriteria filter atau pencarian saat ini."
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
            {/* Desktop View: Table */}
            <div className="hidden md:block bg-white rounded-2xl border border-slate-200/90 overflow-hidden shadow-soft-sm">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/80 border-b border-slate-200 text-slate-600 font-bold uppercase tracking-wider text-[11px]">
                    <th className="py-3.5 px-4">Kode Tiket</th>
                    <th className="py-3.5 px-4">Prioritas & Status</th>
                    <th className="py-3.5 px-4">Kategori</th>
                    <th className="py-3.5 px-4">Ringkasan Masalah</th>
                    <th className="py-3.5 px-4">Mirip</th>
                    <th className="py-3.5 px-4">Waktu</th>
                    <th className="py-3.5 px-4 text-right">Aksi</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {complaints.map((item) => (
                    <tr
                      key={item.id}
                      className={`hover:bg-slate-50/70 transition-colors ${
                        item.sensitive ? 'bg-rose-50/30' : ''
                      }`}
                    >
                      <td className="py-3.5 px-4 font-mono font-bold text-slate-900">
                        <Link to={`/admin/keluhan/${item.id}`} className="hover:text-brand-700 hover:underline">
                          {item.ticket_code}
                        </Link>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex flex-col gap-1 items-start">
                          <div className="flex items-center gap-1.5">
                            <PriorityBadge priority={item.priority} />
                            {item.sensitive && <SensitiveFlag />}
                          </div>
                          <StatusPill status={item.status} className="scale-90 origin-left" />
                        </div>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex gap-1 flex-wrap">
                          {item.categories.map((cat) => (
                            <CategoryBadge key={cat} code={cat} showLabel={false} />
                          ))}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 max-w-sm text-slate-700">
                        <p className="line-clamp-2 leading-relaxed">
                          {item.summary || 'Sedang dianalisis...'}
                        </p>
                        {item.needs_human_review && (
                          <span className="inline-block mt-1 text-[10px] font-bold text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                            Perlu Review Manual
                          </span>
                        )}
                      </td>
                      <td className="py-3.5 px-4 text-slate-500 font-semibold">
                        {item.similar_count > 0 ? (
                          <span className="inline-flex items-center gap-1 text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-full text-[10px] font-bold">
                            {item.similar_count} mirip
                          </span>
                        ) : (
                          <span className="text-slate-300">-</span>
                        )}
                      </td>
                      <td className="py-3.5 px-4 text-slate-400 whitespace-nowrap">
                        {formatDate(item.created_at)}
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <Link to={`/admin/keluhan/${item.id}`}>
                          <Button size="sm" variant="secondary" className="text-xs py-1 px-3">
                            Detail
                          </Button>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Mobile View: Cards */}
            <div className="md:hidden space-y-3">
              {complaints.map((item) => (
                <Card
                  key={item.id}
                  className={`p-4 space-y-3 ${item.sensitive ? 'border-rose-300 bg-rose-50/20' : ''}`}
                >
                  <div className="flex justify-between items-start">
                    <span className="font-mono font-bold text-slate-900 text-sm">
                      {item.ticket_code}
                    </span>
                    <StatusPill status={item.status} />
                  </div>

                  <div className="flex flex-wrap gap-1.5 items-center">
                    <PriorityBadge priority={item.priority} />
                    {item.sensitive && <SensitiveFlag />}
                    {item.categories.map((cat) => (
                      <CategoryBadge key={cat} code={cat} showLabel={false} />
                    ))}
                  </div>

                  <p className="text-xs text-slate-700 line-clamp-3 leading-relaxed">
                    {item.summary || 'Sedang dianalisis...'}
                  </p>

                  <div className="flex justify-between items-center pt-2 border-t border-slate-100 text-[11px] text-slate-400">
                    <span>{formatDate(item.created_at)}</span>
                    <Link to={`/admin/keluhan/${item.id}`}>
                      <Button size="sm" variant="secondary" className="text-xs py-1 px-3">
                        Lihat Detail →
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
