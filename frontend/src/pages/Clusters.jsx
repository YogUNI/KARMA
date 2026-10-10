import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import Button from '../components/Button';
import { CategoryBadge } from '../components/Badges';
import { LoadingState, ErrorState } from '../components/States';
import { api } from '../lib/api';

export default function Clusters() {
  const [clusters, setClusters] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const loadClusters = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await api.getClusters();
      setClusters(data);
    } catch (err) {
      setError(err.message || 'Gagal memuat data klaster keluhan.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadClusters();
  }, []);

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Menganalisis pengelompokan keluhan serupa..." />
      </AdminLayout>
    );
  }

  if (error) {
    return (
      <AdminLayout>
        <ErrorState
          title="Gagal Memuat Klaster"
          message={error}
          onRetry={loadClusters}
        />
      </AdminLayout>
    );
  }

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* Header Klaster */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <div className="flex items-center gap-2">
              <Link
                to="/admin"
                className="text-xs font-semibold text-slate-500 hover:text-brand-700 transition-colors inline-flex items-center gap-1"
              >
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
                Dashboard
              </Link>
              <span className="text-slate-300">/</span>
              <span className="text-xs font-semibold text-slate-700">Klaster Topik</span>
            </div>
            <h1 className="text-2xl font-black text-slate-900 tracking-tight mt-1">
              Klaster Keluhan Serupa (FR-23)
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Keluhan dengan semantik yang mirip secara otomatis dikelompokkan menggunakan embeddings untuk mendeteksi akar masalah umum.
            </p>
          </div>

          <Link to="/admin/inbox">
            <Button variant="outline" size="sm">
              Kembali ke Inbox Triase
            </Button>
          </Link>
        </div>

        {/* Daftar Klaster */}
        <div className="space-y-6">
          {clusters.map((cluster) => (
            <Card key={cluster.id} className="p-6 space-y-4">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 border-b border-slate-100 pb-3">
                <div className="flex items-center gap-3">
                  <span className="w-8 h-8 rounded-xl bg-brand-50 text-brand-700 font-bold text-sm flex items-center justify-center">
                    #{cluster.id}
                  </span>
                  <div>
                    <h2 className="text-base font-bold text-slate-900">{cluster.label}</h2>
                    <span className="text-xs text-slate-400">
                      Klaster terdiri dari <strong>{cluster.size} keluhan mahasiswa</strong>
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <CategoryBadge code={cluster.category} />
                  <span className="text-xs font-mono font-bold text-brand-700 bg-brand-50 px-2.5 py-1 rounded-lg border border-brand-200">
                    {cluster.size} Laporan
                  </span>
                </div>
              </div>

              {/* Anggota Keluhan dalam Klaster */}
              <div className="space-y-2.5">
                <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block">
                  Laporan Terkait dalam Klaster Ini:
                </span>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {cluster.members.map((member) => (
                    <div
                      key={member.id}
                      className="p-3.5 bg-slate-50/70 border border-slate-200/80 rounded-xl hover:border-slate-300 transition-colors space-y-2"
                    >
                      <div className="flex justify-between items-center">
                        <Link
                          to={`/admin/keluhan/${member.id}`}
                          className="font-mono text-xs font-bold text-brand-700 hover:underline"
                        >
                          {member.ticket_code}
                        </Link>
                        <span className="text-[11px] font-mono font-bold text-slate-600 bg-white px-2 py-0.5 rounded border border-slate-200">
                          {(member.similarity * 100).toFixed(0)}% kemiripan
                        </span>
                      </div>
                      <p className="text-xs text-slate-700 line-clamp-2 leading-relaxed">
                        {member.summary || 'Ringkasan laporan keluhan.'}
                      </p>
                      <div className="flex justify-end pt-1">
                        <Link
                          to={`/admin/keluhan/${member.id}`}
                          className="text-[11px] font-bold text-brand-700 hover:text-brand-800"
                        >
                          Lihat Detail Keluhan →
                        </Link>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </AdminLayout>
  );
}
