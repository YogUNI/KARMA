import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import Card from '../components/Card';
import ComplaintText from '../components/ComplaintText';
import AdminCorrectionForm from '../components/AdminCorrectionForm';
import AdminReplyEditor from '../components/AdminReplyEditor';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag } from '../components/Badges';
import { LoadingState, ErrorState } from '../components/States';
import { EMOTIONS } from '../lib/constants';
import { api } from '../lib/api';

export default function Detail() {
  const { id } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isUpdating, setIsUpdating] = useState(false);
  const [isSubmittingReply, setIsSubmittingReply] = useState(false);
  const [error, setError] = useState('');
  const [notification, setNotification] = useState('');

  const loadDetail = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await api.getComplaintDetail(id);
      setComplaint(data);
    } catch (err) {
      setError(err.message || 'Gagal memuat detail keluhan.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDetail();
  }, [id]);

  const showToast = (msg) => {
    setNotification(msg);
    setTimeout(() => {
      setNotification('');
    }, 3500);
  };

  // Handler koreksi admin (T-47.2)
  const handleCorrectionSave = async (updates) => {
    setIsUpdating(true);
    try {
      const updated = await api.updateComplaint(id, updates);
      setComplaint(updated);
      showToast('Koreksi keluhan berhasil disimpan.');
    } catch (err) {
      alert(err.message || 'Gagal menyimpan koreksi.');
    } finally {
      setIsUpdating(false);
    }
  };

  // Handler setujui balasan kampus (T-47.3)
  const handleApproveReply = async (finalText) => {
    setIsSubmittingReply(true);
    try {
      const updated = await api.approveReply(id, { final_text: finalText });
      setComplaint(updated);
      showToast('Tanggapan resmi berhasil disetujui & dipublikasikan.');
    } catch (err) {
      alert(err.message || 'Gagal menyetujui tanggapan.');
    } finally {
      setIsSubmittingReply(false);
    }
  };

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

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Memuat detail analisis keluhan..." />
      </AdminLayout>
    );
  }

  if (error || !complaint) {
    return (
      <AdminLayout>
        <ErrorState
          title="Keluhan Tidak Ditemukan"
          message={error || 'Data keluhan tidak tersedia.'}
          onRetry={loadDetail}
        />
      </AdminLayout>
    );
  }

  // Kumpulkan semua kutipan bukti (evidence_span) dari daftar issues
  const evidenceSpans = (complaint.analysis?.issues || []).map((i) => i.evidence_span).filter(Boolean);

  return (
    <AdminLayout>
      <div className="space-y-6 sm:space-y-8 animate-in fade-in duration-300">
        {/* Toast Notifikasi Feedback Sukses */}
        {notification && (
          <div className="fixed top-20 right-6 z-50 bg-emerald-900 text-white text-xs font-semibold px-4 py-3 rounded-2xl shadow-xl flex items-center gap-2.5 border border-emerald-700 animate-in slide-in-from-top-2">
            <span className="w-5 h-5 rounded-full bg-emerald-500 text-white flex items-center justify-center text-xs font-black">✓</span>
            <span>{notification}</span>
          </div>
        )}

        {/* Top Back Navigation & Header Berkas */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white border border-slate-200/90 rounded-2xl p-5 sm:p-6 shadow-soft-xs">
          <div className="space-y-2">
            <Link
              to="/admin/inbox"
              className="inline-flex items-center gap-2 text-xs font-heading font-semibold text-slate-500 hover:text-brand-950 transition-colors group"
            >
              <span className="w-6 h-6 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-center text-slate-400 group-hover:text-brand-950 group-hover:border-slate-300 shadow-2xs">
                ←
              </span>
              <span>Kembali ke Antrean Inbox Triase</span>
            </Link>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <span className="font-mono text-2xl sm:text-3xl font-black text-slate-900 tracking-wider">
                #{complaint.ticket_code}
              </span>
              <StatusPill status={complaint.status} />
              {complaint.sensitive && <SensitiveFlag />}
              <PriorityBadge priority={complaint.priority} />
            </div>

            <p className="text-xs text-slate-500 font-sans">
              Diajukan pada: <strong className="font-mono text-slate-700">{formatDate(complaint.created_at)}</strong> •{' '}
              {complaint.is_anonymous ? (
                <span className="text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  ● Anonim Terlindungi (PII Sanitized)
                </span>
              ) : (
                <span className="text-slate-700 font-mono">
                  Kontak: {complaint.contact || 'Tidak dicantumkan'}
                </span>
              )}
            </p>
          </div>

          <div className="flex flex-col sm:items-end gap-2 shrink-0">
            {complaint.needs_human_review && (
              <span className="inline-flex items-center gap-1.5 text-xs font-heading font-bold text-amber-900 bg-amber-50 px-3 py-1.5 rounded-xl border border-amber-300 shadow-2xs">
                <span className="w-2 h-2 rounded-full bg-amber-500 animate-ping"></span>
                PERLU VERIFIKASI PEJABAT BIRO
              </span>
            )}
            <span className="text-[11px] font-mono text-slate-400">
              ID Database: #{complaint.id}
            </span>
          </div>
        </div>

        {/* 2-Column Responsive Layout (docs/09 §3) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 sm:gap-8">
          {/* Kolom Kiri: Teks Keluhan Tersamar + Sorotan Bukti + Deteksi Duplikat (5 Kolom) */}
          <div className="lg:col-span-5 space-y-6">
            <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  Naskah Aspirasi Mahasiswa (Tersamar)
                </span>
                <span className="text-[10px] text-emerald-800 font-mono bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 font-bold">
                  PII CLEANSED
                </span>
              </div>

              <div className="p-4 bg-[#FAF9F6] border border-[#E5DFD3] rounded-xl text-xs sm:text-sm leading-relaxed text-slate-900 font-serif">
                <ComplaintText text={complaint.text_masked} evidenceSpans={evidenceSpans} />
              </div>

              <div className="p-3.5 bg-amber-50/70 border border-amber-200/90 rounded-xl text-xs text-amber-950 flex items-start gap-2.5">
                <span className="font-bold text-amber-600 shrink-0 text-sm">💡</span>
                <p className="leading-relaxed text-[11px]">
                  Bagian bertanda <mark className="bg-amber-200 text-amber-950 px-1 py-0.2 rounded font-semibold">kuning stabilo</mark> adalah kutipan persis bukti kalimat (<em>evidence span</em>) yang diekstraksi model AI sebagai rujukan disposisi biro.
                </p>
              </div>

              {/* Deteksi Keluhan Serupa / Duplikat (FR-23) */}
              <div className="pt-4 border-t border-slate-100 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                    <svg className="w-4 h-4 text-brand-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    Deteksi Keluhan Serupa (Embedding Vektor)
                  </span>
                  <span className="text-[10px] font-mono text-slate-400">AMBANG &gt; 80%</span>
                </div>

                {complaint.similar && complaint.similar.length > 0 ? (
                  <div className="space-y-2">
                    {complaint.similar.map((sim) => (
                      <div
                        key={sim.id}
                        className="p-3 bg-brand-50/40 border border-brand-200/60 rounded-xl flex justify-between items-center text-xs"
                      >
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-bold text-brand-950">#{sim.ticket_code}</span>
                          <span className="text-[10px] uppercase font-bold px-1.5 py-0.2 bg-brand-100 text-brand-800 rounded">
                            {sim.label}
                          </span>
                        </div>
                        <span className="font-mono font-bold text-brand-800 text-xs">
                          {(sim.score * 100).toFixed(0)}% kemiripan
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-400 italic bg-slate-50 p-3 rounded-xl border border-slate-200/60">
                    Tidak terdeteksi keluhan duplikat pada semester berjalan.
                  </p>
                )}
              </div>
            </div>

            {/* Koreksi & Override Klasifikasi Manual oleh Admin (FR-20) */}
            <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs">
              <AdminCorrectionForm
                complaint={complaint}
                onSave={handleCorrectionSave}
                isSaving={isUpdating}
              />
            </div>
          </div>

          {/* Kolom Kanan: Analisis Terstruktur NLP + Editor Tanggapan (7 Kolom) */}
          <div className="lg:col-span-7 space-y-6">
            {/* Kartu Ringkasan & Parameter Model */}
            <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <svg className="w-4 h-4 text-brand-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  Diagnosis Triase NLP &amp; LLM
                </span>
                <span className="text-xs font-mono font-bold text-brand-800 bg-brand-50 border border-brand-200 px-2.5 py-1 rounded-lg self-start sm:self-auto">
                  Tingkat Keyakinan: {(complaint.analysis?.confidence * 100).toFixed(0)}%
                </span>
              </div>

              {/* Ringkasan Eksekutif */}
              <div className="space-y-1.5">
                <span className="text-[11px] font-heading font-bold text-slate-500 uppercase tracking-wider">
                  Ringkasan Pokok Masalah Civitas:
                </span>
                <p className="text-xs sm:text-sm font-sans text-slate-900 leading-relaxed bg-slate-50 p-4 rounded-xl border border-slate-200/80 font-medium">
                  {complaint.analysis?.summary || '-'}
                </p>
              </div>

              {/* Indikator Emosi & Sarkasme */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Sentimen / Emosi
                  </span>
                  <span className="font-heading font-extrabold text-slate-800 capitalize text-sm block">
                    {EMOTIONS[complaint.analysis?.emotion] || complaint.analysis?.emotion || 'Netral'}
                  </span>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Sarkasme Civitas
                  </span>
                  <span className={`font-heading font-extrabold text-sm block ${complaint.analysis?.sarcasm ? 'text-amber-800' : 'text-slate-800'}`}>
                    {complaint.analysis?.sarcasm ? 'Terdeteksi' : 'Normal / Lugas'}
                  </span>
                </div>

                <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 col-span-2 sm:col-span-1 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Mesin Pemroses
                  </span>
                  <span className="font-mono text-slate-800 font-semibold block truncate text-xs" title={complaint.analysis?.model_name}>
                    {complaint.analysis?.model_name || 'Gemini 1.5 Flash'}
                  </span>
                </div>
              </div>

              {/* Alasan Penentuan Prioritas */}
              <div className="space-y-1.5 p-3.5 bg-slate-50 rounded-xl border border-slate-200/70">
                <span className="text-[10px] font-heading font-extrabold text-slate-500 uppercase tracking-wider block">
                  Rasionalisasi Prioritas ({complaint.priority}):
                </span>
                <p className="text-xs text-slate-700 leading-relaxed font-sans">
                  "{complaint.analysis?.priority_reason || '-'}"
                </p>
              </div>
            </div>

            {/* Pemecahan Multi-Isu Terstruktur (FR-12 & FR-13) */}
            <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <svg className="w-4 h-4 text-brand-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                  Daftar Disposisi Multi-Isu ({complaint.analysis?.issues?.length || 0})
                </span>
                <span className="text-[10px] text-slate-400 font-mono">KONTRAK TAXONOMY UMB</span>
              </div>

              <div className="space-y-3">
                {(complaint.analysis?.issues || []).map((issue, idx) => (
                  <div
                    key={idx}
                    className="p-4 rounded-xl border border-slate-200/90 bg-[#FDFCFA] hover:border-slate-300 transition-all space-y-2.5 shadow-soft-xs"
                  >
                    <div className="flex justify-between items-start gap-2">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-slate-200 text-slate-800 font-mono text-xs font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <CategoryBadge code={issue.category} />
                      </div>
                      {issue.evidence_ok ? (
                        <span className="inline-flex items-center gap-1 text-[10px] font-mono font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                          ✓ BUKTI TERVERIFIKASI
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[10px] font-mono font-bold text-rose-800 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
                          ⚠ KUTIPAN TIDAK COCOK
                        </span>
                      )}
                    </div>

                    <p className="text-xs font-heading font-bold text-slate-900">{issue.detail}</p>

                    {issue.evidence_span && (
                      <div className="text-xs bg-white p-2.5 rounded-lg border border-slate-200 text-slate-600">
                        <span className="text-[10px] font-heading font-bold text-slate-400 block uppercase">Kutipan Sumber Kalimat:</span>
                        <span className="italic font-medium text-slate-900">"{issue.evidence_span}"</span>
                      </div>
                    )}

                    {/* Entitas Terdeteksi */}
                    {issue.entities && Object.keys(issue.entities).length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {Object.entries(issue.entities).map(([key, val]) =>
                          val ? (
                            <span key={key} className="text-[10px] px-2 py-0.5 bg-slate-100 rounded text-slate-700 font-mono border border-slate-200/60">
                              {key}: <strong className="text-slate-900">{val}</strong>
                            </span>
                          ) : null
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Tanggapan Resmi Kampus: Editor & Persetujuan (FR-21 & FR-22) */}
            <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-soft-xs">
              <AdminReplyEditor
                complaint={complaint}
                onApprove={handleApproveReply}
                isSubmitting={isSubmittingReply}
              />
            </div>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
}
