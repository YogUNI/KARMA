import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import ComplaintText from '../components/ComplaintText';
import AdminCorrectionForm from '../components/AdminCorrectionForm';
import AdminReplyEditor from '../components/AdminReplyEditor';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag, BiroBadge } from '../components/Badges';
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
      showToast('Koreksi berkas keluhan berhasil disimpan & tercatat di audit log.');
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
        <LoadingState message="Memuat berkas telaah intelijen triase..." />
      </AdminLayout>
    );
  }

  if (error || !complaint) {
    return (
      <AdminLayout>
        <ErrorState
          title="Berkas Tidak Ditemukan"
          message={error || 'Data keluhan tidak tersedia pada basis data kampus.'}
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
          <div className="fixed top-20 right-6 z-50 bg-slate-950 text-white text-xs font-semibold px-4 py-3 rounded-2xl shadow-2xl flex items-center gap-3 border border-slate-800 animate-in slide-in-from-top-2">
            <span className="w-5 h-5 rounded-full bg-emerald-500 text-slate-950 flex items-center justify-center text-xs font-black">
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
              </svg>
            </span>
            <span>{notification}</span>
          </div>
        )}

        {/* ============================================================== */}
        {/* TOP DOCKET NAVIGATION & EXECUTIVE FILE HEADER */}
        {/* ============================================================== */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs">
          <div className="space-y-3">
            <Link
              to="/admin/inbox"
              className="inline-flex items-center gap-2 text-xs font-heading font-extrabold text-slate-500 hover:text-slate-950 transition-colors group"
            >
              <span className="w-7 h-7 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-500 group-hover:bg-slate-900 group-hover:text-white transition-all shadow-2xs">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
              </span>
              <span>Kembali ke Antrean Inbox Triase</span>
            </Link>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <span className="font-mono text-2xl sm:text-3xl font-black text-slate-950 tracking-wider">
                #{complaint.ticket_code}
              </span>
              <StatusPill status={complaint.status} />
              {complaint.sensitive && <SensitiveFlag />}
              <PriorityBadge priority={complaint.priority} />
            </div>

            <p className="text-xs text-slate-500 font-sans">
              Diajukan pada: <strong className="font-mono text-slate-800">{formatDate(complaint.created_at)}</strong> •{' '}
              {complaint.is_anonymous ? (
                <span className="inline-flex items-center gap-1.5 text-emerald-800 font-mono font-bold bg-emerald-50 px-2.5 py-0.5 rounded-lg border border-emerald-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
                  Anonim Civitas (PII Cleaned)
                </span>
              ) : (
                <span className="text-slate-700 font-mono">
                  Kontak: {complaint.contact || 'Tidak dicantumkan'}
                </span>
              )}
            </p>
          </div>

          <div className="flex flex-col sm:items-end gap-2.5 shrink-0">
            {complaint.needs_human_review && (
              <span className="inline-flex items-center gap-1.5 text-xs font-heading font-extrabold text-amber-900 bg-amber-50 px-3.5 py-2 rounded-2xl border border-amber-300 shadow-soft-xs">
                <span className="w-2 h-2 rounded-full bg-amber-500 animate-ping"></span>
                PERLU ADJUDIKASI PEJABAT BIRO
              </span>
            )}
            <span className="text-[11px] font-mono text-slate-400 bg-slate-50 px-3 py-1 rounded-xl border border-slate-200">
              Ref ID: #{complaint.id}
            </span>
          </div>
        </div>

        {/* ============================================================== */}
        {/* EXECUTIVE DISPOSITION & CORE SUBJECT AI BANNER (STEP 18) */}
        {/* ============================================================== */}
        <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white rounded-3xl p-6 sm:p-7 shadow-lg border border-indigo-900/40 relative overflow-hidden">
          <div className="absolute top-0 right-0 -mr-16 -mt-16 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none"></div>
          
          <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-5">
            <div className="space-y-2.5 max-w-3xl">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[10px] font-mono font-bold tracking-wider uppercase bg-indigo-500/20 text-indigo-200 border border-indigo-400/30">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-pulse"></span>
                  DISPOSISI OTOMATIS AI BIRO UMB
                </span>
                {complaint.analysis?.target_biro && (
                  <BiroBadge biro={complaint.analysis.target_biro} showLabel={true} className="bg-white/10 text-white border-white/20" />
                )}
              </div>

              <div>
                <span className="text-[11px] font-mono font-bold text-slate-400 uppercase tracking-wider block mb-1">
                  Inti Masalah Pokok (Core Subject):
                </span>
                <h2 className="text-lg sm:text-xl font-heading font-black text-white leading-snug tracking-tight">
                  "{complaint.analysis?.core_subject || complaint.analysis?.summary || 'Sedang dianalisis oleh sistem NLP KARMA'}"
                </h2>
              </div>
            </div>

            <div className="shrink-0 flex md:flex-col items-center md:items-end justify-between border-t md:border-t-0 border-white/10 pt-3 md:pt-0 gap-2">
              <span className="text-xs font-mono text-indigo-300">Akurasi Keyakinan Model</span>
              <span className="text-2xl font-mono font-black text-emerald-400 bg-emerald-950/60 border border-emerald-500/30 px-3.5 py-1 rounded-2xl">
                {complaint.analysis?.confidence ? `${(complaint.analysis.confidence * 100).toFixed(0)}%` : '100%'}
              </span>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* 2-COLUMN DOCKET WORKSPACE */}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 sm:gap-8">
          {/* Kolom Kiri: Teks Keluhan Tersamar + Bukti + Deteksi Duplikat (5 Kolom) */}
          <div className="lg:col-span-5 space-y-6">
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  Naskah Aspirasi Mahasiswa (Tersamar)
                </span>
                <span className="text-[10px] text-emerald-800 font-mono bg-emerald-50 px-2 py-0.5 rounded-lg border border-emerald-200 font-bold">
                  100% PII CLEANSED
                </span>
              </div>

              {/* Teks Naskah dengan Highlighter Bukti */}
              <div className="p-5 bg-slate-50/70 border border-slate-200/90 rounded-2xl text-xs sm:text-sm leading-relaxed text-slate-900 font-serif">
                <ComplaintText text={complaint.text_masked} evidenceSpans={evidenceSpans} />
              </div>

              <div className="p-4 bg-amber-50/60 border border-amber-200 rounded-2xl text-xs text-amber-950 flex items-start gap-3">
                <div className="w-6 h-6 rounded-lg bg-amber-100 text-amber-800 flex items-center justify-center shrink-0 font-bold">
                  <svg className="w-3.5 h-3.5 text-amber-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <p className="leading-relaxed text-[11px] text-amber-900 font-sans">
                  Teks berstabilo <mark className="bg-amber-200 text-amber-950 px-1 py-0.5 rounded font-semibold font-mono">kuning</mark> merupakan kutipan persis bukti kalimat (<em>evidence span</em>) yang diekstraksi mesin NLP sebagai rujukan disposisi biro terkait.
                </p>
              </div>

              {/* Deteksi Keluhan Serupa / Duplikat (FR-23) */}
              <div className="pt-4 border-t border-slate-100 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                    <svg className="w-4 h-4 text-slate-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    Pencocokan Semantik (Vector Similarity)
                  </span>
                  <span className="text-[10px] font-mono text-slate-400 bg-slate-100 px-2 py-0.5 rounded">AMBANG &gt; 80%</span>
                </div>

                {complaint.similar && complaint.similar.length > 0 ? (
                  <div className="space-y-2">
                    {complaint.similar.map((sim) => (
                      <div
                        key={sim.id}
                        className="p-3.5 bg-slate-50 border border-slate-200 rounded-2xl flex justify-between items-center text-xs hover:border-slate-300 transition-colors"
                      >
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-bold text-slate-900">#{sim.ticket_code}</span>
                          <span className="text-[10px] uppercase font-mono font-bold px-2 py-0.5 bg-slate-200/80 text-slate-800 rounded">
                            {sim.label || 'KLASTER'}
                          </span>
                        </div>
                        <span className="font-mono font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded text-xs">
                          {((sim.similarity || sim.score || 0.85) * 100).toFixed(0)}% kemiripan
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-xs text-slate-500 bg-slate-50 p-4 rounded-2xl border border-slate-200/70 font-sans flex items-center gap-2">
                    <svg className="w-4 h-4 text-slate-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                    </svg>
                    <span>Tidak terdeteksi keluhan duplikat semantik pada semester berjalan.</span>
                  </div>
                )}
              </div>
            </div>

            {/* Koreksi & Override Klasifikasi Manual oleh Admin (FR-20) */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs">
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
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <svg className="w-4 h-4 text-slate-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  Diagnosis Triase NLP &amp; LLM
                </span>
                <span className="text-xs font-mono font-bold text-slate-800 bg-slate-100 border border-slate-200 px-3 py-1 rounded-xl self-start sm:self-auto">
                  Keyakinan Model: {(complaint.analysis?.confidence * 100).toFixed(0)}%
                </span>
              </div>

              {/* Ringkasan Eksekutif */}
              <div className="space-y-2">
                <span className="text-[11px] font-heading font-extrabold text-slate-500 uppercase tracking-wider">
                  Ringkasan Pokok Masalah Civitas:
                </span>
                <p className="text-xs sm:text-sm font-sans text-slate-900 leading-relaxed bg-slate-50 p-4 rounded-2xl border border-slate-200/80 font-medium">
                  {complaint.analysis?.summary || '-'}
                </p>
              </div>

              {/* Indikator Emosi & Sarkasme */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Sentimen / Emosi
                  </span>
                  <span className="font-heading font-extrabold text-slate-900 capitalize text-sm block">
                    {EMOTIONS[complaint.analysis?.emotion] || complaint.analysis?.emotion || 'Netral'}
                  </span>
                </div>

                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Sarkasme Civitas
                  </span>
                  <span className={`font-heading font-extrabold text-sm block ${complaint.analysis?.sarcasm ? 'text-amber-800' : 'text-slate-900'}`}>
                    {complaint.analysis?.sarcasm ? 'Terdeteksi' : 'Normal / Lugas'}
                  </span>
                </div>

                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 col-span-2 sm:col-span-1 space-y-1">
                  <span className="text-slate-400 block text-[10px] font-mono font-bold uppercase tracking-wider">
                    Mesin Pemroses
                  </span>
                  <span className="font-mono text-slate-800 font-semibold block truncate text-xs" title={complaint.analysis?.model_name}>
                    {complaint.analysis?.model_name || 'Gemini 1.5 Flash'}
                  </span>
                </div>
              </div>

              {/* Alasan Penentuan Prioritas */}
              <div className="space-y-1.5 p-4 bg-slate-50 rounded-2xl border border-slate-200/70">
                <span className="text-[10px] font-heading font-extrabold text-slate-500 uppercase tracking-wider block">
                  Rasionalisasi Prioritas ({complaint.priority}):
                </span>
                <p className="text-xs text-slate-700 leading-relaxed font-sans">
                  "{complaint.analysis?.priority_reason || '-'}"
                </p>
              </div>
            </div>

            {/* Pemecahan Multi-Isu Terstruktur (FR-12 & FR-13) */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <svg className="w-4 h-4 text-slate-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                  Daftar Disposisi Multi-Isu ({complaint.analysis?.issues?.length || 0})
                </span>
                <span className="text-[10px] text-slate-400 font-mono">TAKSONOMI BIRO UMB</span>
              </div>

              <div className="space-y-3">
                {(complaint.analysis?.issues || []).map((issue, idx) => (
                  <div
                    key={idx}
                    className="p-4 sm:p-5 rounded-2xl border border-slate-200 bg-slate-50/60 hover:border-slate-300 transition-all space-y-3 shadow-2xs"
                  >
                    <div className="flex justify-between items-start gap-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="w-6 h-6 rounded-xl bg-slate-200 text-slate-800 font-mono text-xs font-bold flex items-center justify-center">
                          {idx + 1}
                        </span>
                        {issue.target_biro && (
                          <BiroBadge biro={issue.target_biro} showLabel={true} />
                        )}
                        <CategoryBadge code={issue.category} />
                      </div>
                      {issue.evidence_ok ? (
                        <span className="inline-flex items-center gap-1.5 text-[10px] font-mono font-bold text-emerald-800 bg-emerald-50 px-2.5 py-1 rounded-lg border border-emerald-200">
                          <svg className="w-3 h-3 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                          </svg>
                          BUKTI TERVERIFIKASI
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[10px] font-mono font-bold text-rose-800 bg-rose-50 px-2 py-0.5 rounded-lg border border-rose-200">
                          KUTIPAN TIDAK COCOK
                        </span>
                      )}
                    </div>

                    {issue.core_subject && (
                      <div className="p-2.5 rounded-xl bg-white border border-slate-200/90 text-xs">
                        <span className="text-[10px] font-mono font-bold text-indigo-700 uppercase block tracking-wider">
                          🎯 Inti Masalah Isu:
                        </span>
                        <span className="font-heading font-bold text-slate-900 block">
                          {issue.core_subject}
                        </span>
                      </div>
                    )}

                    <p className="text-xs font-heading font-extrabold text-slate-900">{issue.detail}</p>

                    {issue.evidence_span && (
                      <div className="text-xs bg-white p-3 rounded-xl border border-slate-200 text-slate-600">
                        <span className="text-[10px] font-heading font-bold text-slate-400 block uppercase">Kutipan Sumber Kalimat:</span>
                        <span className="italic font-medium text-slate-900">"{issue.evidence_span}"</span>
                      </div>
                    )}

                    {/* Entitas Terdeteksi */}
                    {issue.entities && Object.keys(issue.entities).length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {Object.entries(issue.entities).map(([key, val]) =>
                          val ? (
                            <span key={key} className="text-[10px] px-2.5 py-1 bg-white rounded-lg text-slate-700 font-mono border border-slate-200">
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
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs">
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
