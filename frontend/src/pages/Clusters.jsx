import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import Button from '../components/Button';
import { CategoryBadge } from '../components/Badges';
import { LoadingState, ErrorState } from '../components/States';
import { api } from '../lib/api';
import { useAuth } from '../lib/auth';

const BIRO_FILTER_OPTIONS = [
  { code: 'ALL', label: 'Semua Biro' },
  { code: 'BSP', label: 'BSP (Sarpras)' },
  { code: 'BAP', label: 'BAP (Akademik)' },
  { code: 'BPM', label: 'BPM (Mutu Dosen)' },
  { code: 'BTI', label: 'BTI (Sistem SIA)' },
  { code: 'BAK', label: 'BAK (Keuangan)' },
  { code: 'DITMAWA', label: 'DITMAWA (Kemahasiswaan)' },
  { code: 'PPKS', label: 'Satgas PPKS' },
];

export default function Clusters() {
  const { adminUser } = useAuth();
  const isBiroOfficer = adminUser?.role === 'biro_officer' || (adminUser?.biro && adminUser?.biro !== 'ALL');
  const [selectedBiro, setSelectedBiro] = useState(isBiroOfficer ? adminUser.biro : 'ALL');
  const [clusters, setClusters] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const loadClusters = async (biroTarget = selectedBiro) => {
    setIsLoading(true);
    setError('');
    try {
      const data = await api.getClusters(biroTarget);
      setClusters(data);
    } catch (err) {
      setError(err.message || 'Gagal memuat data klaster keluhan.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isBiroOfficer && adminUser?.biro) {
      setSelectedBiro(adminUser.biro);
    }
  }, [adminUser, isBiroOfficer]);

  useEffect(() => {
    loadClusters(selectedBiro);
  }, [selectedBiro]);

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Menganalisis pengelompokan semantik vektor keluhan..." />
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
        {/* ============================================================== */}
        {/* EXECUTIVE HEADER: SEMANTIC CLUSTERS & VECTOR ENGINE */}
        {/* ============================================================== */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold tracking-wider uppercase bg-indigo-50 text-indigo-900 border border-indigo-200">
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse"></span>
                DETEKSI SEMANTIK VEKTOR (FR-23)
              </span>
              <span className="text-slate-300">•</span>
              <span className="text-xs font-mono text-slate-500">
                IndoBERT &amp; Cosine Similarity &gt; 80%
              </span>
            </div>
            <h1 className="text-2xl font-heading font-black text-slate-950 tracking-tight">
              Klaster Topik &amp; Aduan Serupa
            </h1>
            <p className="text-xs text-slate-500 mt-1 max-w-2xl leading-relaxed">
              Pengelompokan otomatis aspirasi civitas dengan semantik setara untuk memetakan akar kendala sistemik kampus Universitas Mercu Buana.
            </p>
          </div>

          <Link to="/admin/inbox">
            <Button variant="outline" size="sm" className="rounded-2xl text-xs font-heading font-bold border-slate-300 hover:bg-slate-900 hover:text-white transition-all shadow-2xs">
              ← Kembali ke Inbox Triase
            </Button>
          </Link>
        </div>

        {/* Biro Filter Bar for Multi-Tenant Control */}
        {!isBiroOfficer && (
          <div className="flex flex-wrap items-center gap-2 bg-white p-3.5 rounded-2xl border border-slate-200 shadow-2xs">
            <span className="text-xs font-mono font-bold text-slate-500 uppercase px-2">Filter Biro:</span>
            {BIRO_FILTER_OPTIONS.map((opt) => (
              <button
                key={opt.code}
                type="button"
                onClick={() => setSelectedBiro(opt.code)}
                className={`px-3 py-1.5 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer ${
                  selectedBiro === opt.code
                    ? 'bg-indigo-600 text-white shadow-soft-xs font-extrabold scale-105'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        )}

        {/* ============================================================== */}
        {/* DAFTAR KLASTER TOPIK DOCKET */}
        {/* ============================================================== */}
        {clusters.length === 0 ? (
          <Card className="p-12 text-center space-y-3 bg-white rounded-3xl border-slate-200">
            <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-400 mx-auto flex items-center justify-center">
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <h3 className="text-sm font-heading font-bold text-slate-800">Belum Ada Klaster Duplikat Terdeteksi</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Aspirasi yang masuk saat ini memiliki variasi semantik mandiri atau belum mencapai ambang kemiripan kosinus 80%.
            </p>
          </Card>
        ) : (
          <div className="space-y-6">
            {clusters.map((cluster) => (
              <div
                key={cluster.id}
                className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-5 hover:border-slate-300 transition-all"
              >
                {/* Header Klaster */}
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 border-b border-slate-100 pb-4">
                  <div className="flex items-center gap-3.5">
                    <div className="w-10 h-10 rounded-2xl bg-amber-500/15 text-amber-900 border border-amber-500/30 flex items-center justify-center font-mono font-black text-sm">
                      #{cluster.id}
                    </div>
                    <div>
                      <h2 className="text-base font-heading font-extrabold text-slate-900 leading-tight">
                        {cluster.label}
                      </h2>
                      <span className="text-xs text-slate-400 font-sans">
                        {cluster.biro_name || 'Unit Operasional Kampus'} • Klaster terdiri dari <strong className="text-slate-700 font-mono font-bold">{cluster.size} laporan berkas</strong>
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <CategoryBadge code={cluster.category} />
                    <span className="text-xs font-mono font-bold text-slate-800 bg-slate-100 px-3 py-1.5 rounded-xl border border-slate-200">
                      {cluster.size} Tiket Terkait
                    </span>
                  </div>
                </div>

                {/* Anggota Keluhan dalam Klaster */}
                <div className="space-y-3">
                  <span className="text-[11px] font-heading font-extrabold text-slate-500 uppercase tracking-wider block">
                    Berkas Laporan Terkait dalam Klaster Ini:
                  </span>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                    {cluster.members.map((member) => (
                      <div
                        key={member.id}
                        className="p-4 bg-slate-50/80 border border-slate-200/90 rounded-2xl hover:border-slate-300 hover:bg-slate-50 transition-all space-y-2.5 shadow-2xs"
                      >
                        <div className="flex justify-between items-center">
                          <Link
                            to={`/admin/keluhan/${member.id}`}
                            className="font-mono text-xs font-black text-slate-900 px-2 py-0.5 rounded bg-white border border-slate-200 hover:bg-amber-100 hover:text-amber-950 transition-colors"
                          >
                            #{member.ticket_code}
                          </Link>
                          <span className="text-[11px] font-mono font-bold text-emerald-800 bg-emerald-50 px-2.5 py-0.5 rounded-md border border-emerald-200">
                            {((member.similarity || 0.88) * 100).toFixed(0)}% kemiripan
                          </span>
                        </div>
                        <p className="text-xs text-slate-700 line-clamp-2 leading-relaxed font-sans font-medium">
                          {member.summary || 'Ringkasan laporan keluhan mahasiswa.'}
                        </p>
                        <div className="flex justify-end pt-1">
                          <Link
                            to={`/admin/keluhan/${member.id}`}
                            className="text-[11px] font-heading font-extrabold text-slate-700 hover:text-slate-950 inline-flex items-center gap-1 transition-colors"
                          >
                            <span>Telaah Berkas Ini</span>
                            <span>→</span>
                          </Link>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
