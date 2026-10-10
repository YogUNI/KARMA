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
      <div className="space-y-6">
        {/* Toast Notifikasi Feedback Sukses */}
        {notification && (
          <div className="fixed top-20 right-6 z-50 bg-emerald-800 text-white text-xs font-semibold px-4 py-3 rounded-xl shadow-lg flex items-center gap-2 animate-fade-in">
            <span>✓</span>
            <span>{notification}</span>
          </div>
        )}

        {/* Top Back Navigation & Header */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div className="space-y-1">
            <Link
              to="/admin/inbox"
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-brand-700 transition-colors"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
              Kembali ke Inbox Triase
            </Link>
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-black text-slate-900 tracking-tight font-mono">
                {complaint.ticket_code}
              </h1>
              <StatusPill status={complaint.status} />
              {complaint.sensitive && <SensitiveFlag />}
            </div>
            <p className="text-xs text-slate-400">
              Dikirim pada: {formatDate(complaint.created_at)} •{' '}
              {complaint.is_anonymous ? 'Pengirim Anonim' : `Kontak: ${complaint.contact || 'Tidak dicantumkan'}`}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <PriorityBadge priority={complaint.priority} />
            {complaint.needs_human_review && (
              <span className="text-xs font-bold text-amber-800 bg-amber-50 px-2.5 py-1 rounded-lg border border-amber-200">
                Perlu Review Manual
              </span>
            )}
          </div>
        </div>

        {/* 2-Column Responsive Layout (docs/09 §3) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Kolom Kiri: Teks Keluhan Tersamar + Sorotan Bukti + Deteksi Duplikat (5 Kolom) */}
          <div className="lg:col-span-5 space-y-6">
            <Card className="p-6 space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                  <svg className="w-4 h-4 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Teks Keluhan (Tersamar)
                </span>
                <span className="text-[10px] text-slate-400 font-mono">Penyaringan PII Aktif</span>
              </div>

              <div className="p-4 bg-slate-50/70 border border-slate-200/80 rounded-xl text-sm">
                <ComplaintText text={complaint.text_masked} evidenceSpans={evidenceSpans} />
              </div>

              <div className="p-3 bg-amber-50/60 border border-amber-200/80 rounded-xl text-xs text-amber-900 flex items-start gap-2">
                <span className="font-bold text-amber-600 shrink-0 mt-0.5">💡</span>
                <p className="leading-relaxed">
                  Bagian yang berwarna <mark className="bg-amber-200 text-amber-950 px-1 rounded font-medium">kuning</mark> adalah kutipan persis bukti kalimat (<em>evidence span</em>) yang diekstraksi model AI.
                </p>
              </div>

              {/* Deteksi Keluhan Serupa / Duplikat (FR-23) */}
              <div className="pt-4 border-t border-slate-100 space-y-3">
                <span className="text-xs font-bold text-slate-700 uppercase tracking-wider flex items-center gap-1.5">
                  <svg className="w-4 h-4 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                  Deteksi Keluhan Serupa
                </span>

                {complaint.similar && complaint.similar.length > 0 ? (
                  <div className="space-y-2">
                    {complaint.similar.map((sim) => (
                      <div
                        key={sim.id}
                        className="p-3 bg-indigo-50/50 border border-indigo-200/70 rounded-xl flex justify-between items-center text-xs"
                      >
                        <div>
                          <span className="font-mono font-bold text-indigo-900">{sim.ticket_code}</span>
                          <span className="ml-2 text-[10px] uppercase font-bold px-1.5 py-0.5 bg-indigo-100 text-indigo-800 rounded">
                            {sim.label}
                          </span>
                        </div>
                        <span className="font-mono font-bold text-indigo-700 text-xs">
                          {(sim.score * 100).toFixed(0)}% kemiripan
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-400 italic">Tidak ada keluhan yang terdeteksi mirip saat ini.</p>
                )}
              </div>
            </Card>

            {/* Koreksi & Override Klasifikasi Manual oleh Admin (FR-20) */}
            <AdminCorrectionForm
              complaint={complaint}
              onSave={handleCorrectionSave}
              isSaving={isUpdating}
            />
          </div>

          {/* Kolom Kanan: Analisis Terstruktur NLP + Editor Tanggapan (7 Kolom) */}
          <div className="lg:col-span-7 space-y-6">
            {/* Kartu Ringkasan & Parameter Model */}
            <Card className="p-6 space-y-5">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                  <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  Hasil Analisis NLP & LLM
                </span>
                <span className="text-xs font-mono font-bold text-brand-700 bg-brand-50 px-2 py-0.5 rounded">
                  Skor Keyakinan: {(complaint.analysis?.confidence * 100).toFixed(0)}%
                </span>
              </div>

              {/* Ringkasan Eksekutif */}
              <div className="space-y-1">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Ringkasan Masalah:</span>
                <p className="text-sm font-medium text-slate-900 leading-relaxed bg-slate-50 p-3.5 rounded-xl border border-slate-200/80">
                  {complaint.analysis?.summary || '-'}
                </p>
              </div>

              {/* Indikator Emosi & Sarkasme */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <span className="text-slate-400 block text-[10px] font-bold uppercase">Emosi Dominan</span>
                  <span className="font-bold text-slate-800 capitalize text-sm">
                    {EMOTIONS[complaint.analysis?.emotion] || complaint.analysis?.emotion || 'Netral'}
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <span className="text-slate-400 block text-[10px] font-bold uppercase">Sarkasme / Sindiran</span>
                  <span className={`font-bold text-sm ${complaint.analysis?.sarcasm ? 'text-amber-700' : 'text-slate-800'}`}>
                    {complaint.analysis?.sarcasm ? 'Terdeteksi' : 'Tidak Terdeteksi'}
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 col-span-2 sm:col-span-1">
                  <span className="text-slate-400 block text-[10px] font-bold uppercase">Model & Prompt</span>
                  <span className="font-mono text-slate-800 font-semibold block truncate text-[11px]" title={complaint.analysis?.model_name}>
                    {complaint.analysis?.model_name || 'Gemini'} ({complaint.analysis?.prompt_version || 'v1'})
                  </span>
                </div>
              </div>

              {/* Alasan Penentuan Prioritas */}
              <div className="space-y-1">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Alasan Prioritas ({complaint.priority}):</span>
                <p className="text-xs text-slate-700 leading-relaxed italic">
                  "{complaint.analysis?.priority_reason || '-'}"
                </p>
              </div>
            </Card>

            {/* Pemecahan Multi-Isu Terstruktur (FR-12 & FR-13) */}
            <Card className="p-6 space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                  <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                  Ekstraksi Multi-Isu Terpisah ({complaint.analysis?.issues?.length || 0})
                </span>
                <span className="text-[10px] text-slate-400 font-mono">Verifikasi Bukti: evidence_ok</span>
              </div>

              <div className="space-y-3">
                {(complaint.analysis?.issues || []).map((issue, idx) => (
                  <div
                    key={idx}
                    className="p-4 rounded-xl border border-slate-200/90 bg-white hover:border-slate-300 transition-all space-y-2.5 shadow-soft-sm"
                  >
                    <div className="flex justify-between items-start gap-2">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-slate-100 text-slate-700 font-mono text-xs font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <CategoryBadge code={issue.category} />
                      </div>
                      {issue.evidence_ok ? (
                        <span className="inline-flex items-center gap-1 text-[10px] font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                          ✓ Bukti Terverifikasi
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[10px] font-bold text-rose-800 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
                          ⚠ Kutipan Tidak Cocok
                        </span>
                      )}
                    </div>

                    <p className="text-xs font-bold text-slate-900">{issue.detail}</p>

                    {issue.evidence_span && (
                      <div className="text-xs bg-slate-50 p-2.5 rounded-lg border border-slate-200/70 text-slate-600">
                        <span className="text-[10px] font-bold text-slate-400 block uppercase">Kutipan Kalimat:</span>
                        <span className="italic font-medium text-slate-800">"{issue.evidence_span}"</span>
                      </div>
                    )}

                    {/* Entitas Terdeteksi */}
                    {issue.entities && Object.keys(issue.entities).length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {Object.entries(issue.entities).map(([key, val]) =>
                          val ? (
                            <span key={key} className="text-[10px] px-2 py-0.5 bg-slate-100 rounded text-slate-600 font-mono">
                              {key}: <strong className="text-slate-800">{val}</strong>
                            </span>
                          ) : null
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </Card>

            {/* Tanggapan Resmi Kampus: Editor & Persetujuan (FR-21 & FR-22) */}
            <AdminReplyEditor
              complaint={complaint}
              onApprove={handleApproveReply}
              isSubmitting={isSubmittingReply}
            />
          </div>
        </div>
      </div>
    </AdminLayout>
  );
}
