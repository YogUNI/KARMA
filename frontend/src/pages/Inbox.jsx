import { useState, useEffect } from 'react';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag } from '../components/Badges';
import { LoadingState, EmptyState } from '../components/States';
import { api } from '../lib/api';

export default function Inbox() {
  const [complaints, setComplaints] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filterPriority, setFilterPriority] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [searchQuery, setSearchQuery] = useState('');

  const loadComplaints = async () => {
    setIsLoading(true);
    try {
      const data = await api.getComplaints({
        priority: filterPriority || undefined,
        category: filterCategory || undefined,
      });
      setComplaints(data.items || []);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadComplaints();
  }, [filterPriority, filterCategory]);

  const filteredItems = complaints.filter((c) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      c.ticket_code.toLowerCase().includes(q) ||
      (c.summary && c.summary.toLowerCase().includes(q))
    );
  });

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

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* Top Title & Stats Banner */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <h1 className="text-2xl font-black text-slate-900 tracking-tight">Inbox Triase Keluhan</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Daftar keluhan masuk terurut otomatis berdasarkan tingkat prioritas dan tanggal.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold bg-slate-200/80 text-slate-700 px-3 py-1.5 rounded-xl">
              Total: {filteredItems.length} Keluhan
            </span>
          </div>
        </div>

        {/* Filter Bar Component (T-46 Preview) */}
        <Card className="p-4 flex flex-col sm:flex-row gap-3 items-center justify-between bg-white">
          <div className="w-full sm:w-72">
            <input
              type="text"
              placeholder="Cari kode tiket atau kata kunci..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full px-3.5 py-2 text-xs rounded-xl border border-slate-200 bg-slate-50 focus:bg-white focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/10"
            />
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto">
            <select
              value={filterPriority}
              onChange={(e) => setFilterPriority(e.target.value)}
              className="px-3 py-2 text-xs font-semibold rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none"
            >
              <option value="">Semua Prioritas</option>
              <option value="Tinggi">Tinggi</option>
              <option value="Sedang">Sedang</option>
              <option value="Rendah">Rendah</option>
            </select>

            <select
              value={filterCategory}
              onChange={(e) => setFilterCategory(e.target.value)}
              className="px-3 py-2 text-xs font-semibold rounded-xl border border-slate-200 bg-white text-slate-700 focus:outline-none"
            >
              <option value="">Semua Kategori</option>
              <option value="AKD">AKD - Akademik</option>
              <option value="DSN">DSN - Dosen</option>
              <option value="FAS">FAS - Fasilitas</option>
              <option value="KSJ">KSJ - Sensitif</option>
            </select>
          </div>
        </Card>

        {/* Table / List */}
        {isLoading ? (
          <LoadingState message="Memuat daftar keluhan..." />
        ) : filteredItems.length === 0 ? (
          <EmptyState
            title="Tidak ada keluhan yang cocok"
            description="Coba atur ulang kata kunci pencarian atau filter kategori."
          />
        ) : (
          <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-soft-sm">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/80 border-b border-slate-200 text-slate-600 font-bold uppercase tracking-wider text-[11px]">
                    <th className="py-3.5 px-4">Tiket</th>
                    <th className="py-3.5 px-4">Prioritas</th>
                    <th className="py-3.5 px-4">Kategori</th>
                    <th className="py-3.5 px-4">Ringkasan Masalah</th>
                    <th className="py-3.5 px-4">Status</th>
                    <th className="py-3.5 px-4">Waktu</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredItems.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="py-3.5 px-4 font-mono font-bold text-slate-900">
                        {item.ticket_code}
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-1.5">
                          <PriorityBadge priority={item.priority} />
                          {item.sensitive && <SensitiveFlag />}
                        </div>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex gap-1 flex-wrap">
                          {item.categories.map((cat) => (
                            <CategoryBadge key={cat} code={cat} showLabel={false} />
                          ))}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 max-w-xs text-slate-700">
                        <span className="line-clamp-2">{item.summary || 'Sedang diproses...'}</span>
                        {item.needs_human_review && (
                          <span className="inline-block mt-1 text-[10px] font-bold text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200/80">
                            Perlu Review Manual
                          </span>
                        )}
                      </td>
                      <td className="py-3.5 px-4">
                        <StatusPill status={item.status} />
                      </td>
                      <td className="py-3.5 px-4 text-slate-400 whitespace-nowrap">
                        {formatDate(item.created_at)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
