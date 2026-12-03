import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import AdminLayout from '../components/AdminLayout';
import ComplaintText from '../components/ComplaintText';
import AdminCorrectionForm from '../components/AdminCorrectionForm';
import AdminReplyEditor from '../components/AdminReplyEditor';
import SOPRecommendationCard from '../components/SOPRecommendationCard';
import { CategoryBadge, PriorityBadge, StatusPill, SensitiveFlag, BiroBadge, SlaBadge } from '../components/Badges';
import { LoadingState, ErrorState } from '../components/States';
import { EMOTIONS } from '../lib/constants';
import { api } from '../lib/api';

// Label ramah-petugas untuk alasan tinjauan (E-08, `analysis.review_reasons`)
const REVIEW_REASON_LABELS = {
  confidence_rendah: 'Keyakinan rendah',
  evidence_tidak_terverifikasi: 'Bukti tidak terverifikasi',
  model_lokal_tidak_sepakat: 'Model lokal beda biro',
  kasus_sensitif_ksj: 'Kasus sensitif (KSJ)',
  prompt_injection_terdeteksi: 'Indikasi prompt injection',
  teks_terlalu_pendek: 'Teks terlalu pendek',
  mesin_heuristik_dipakai: 'Mesin heuristik dipakai',
  llm_tidak_tersedia_atau_keluaran_tidak_valid: 'LLM gagal/tidak valid',
  aturan_keamanan_otomatis: 'Aturan keamanan otomatis',
};

export default function Detail() {
  const { id } = useParams();
  const [complaint, setComplaint] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isUpdating, setIsUpdating] = useState(false);
  const [isSubmittingReply, setIsSubmittingReply] = useState(false);
  const [retrievedSop, setRetrievedSop] = useState([]);
  const [isGeneratingRAG, setIsGeneratingRAG] = useState(false);
  const [error, setError] = useState('');
  const [notification, setNotification] = useState('');

  const loadDetail = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await api.getComplaintDetail(id);
      setComplaint(data);
      if (data?.reply?.retrieved_sop) {
        setRetrievedSop(data.reply.retrieved_sop);
      }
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

  // Handler penelusuran regulasi & pembuatan draf RAG SOP UMB (Step 36)
  const handleGenerateRAG = async () => {
    if (complaint?.sensitive) {
      showToast('Kasus sensitif (KSJ) tidak boleh dibuatkan balasan otomatis.');
      return;
    }
    setIsGeneratingRAG(true);
    try {
      const res = await api.generateRAGReply(id);
      if (res?.retrieved_sop) {
        setRetrievedSop(res.retrieved_sop);
      }
      if (res?.draft_text) {
        setComplaint((prev) => ({
          ...prev,
          reply: {
            ...prev.reply,
            draft_text: res.draft_text,
          },
        }));
        showToast('Draf balasan RAG berbasis regulasi SOP UMB berhasil dirumuskan.');
      }
    } catch (err) {
      showToast(err.message || 'Gagal menghasilkan draf balasan RAG.');
    } finally {
      setIsGeneratingRAG(false);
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
        {/* 1. TOP DOCKET NAVIGATION & EXECUTIVE FILE HEADER              */}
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
                  Identitas Mahasiswa Terlindungi (Anonim)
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
                MEMERLUKAN PERSETUJUAN PEJABAT BIRO
              </span>
            )}
            {complaint.analysis?.review_reasons?.length > 0 && (
              <div className="flex flex-wrap gap-1.5 sm:justify-end max-w-xs">
                {complaint.analysis.review_reasons.map((reason) => (
                  <span
                    key={reason}
                    className="text-[10px] font-mono font-bold text-amber-800 bg-amber-50/80 border border-amber-200 px-2 py-1 rounded-lg"
                  >
                    {REVIEW_REASON_LABELS[reason] || reason}
                  </span>
                ))}
              </div>
            )}
            <span className="text-[11px] font-mono text-slate-400 bg-slate-50 px-3 py-1 rounded-xl border border-slate-200">
              Ref ID: #{complaint.id}
            </span>
          </div>
        </div>

        {/* ============================================================== */}
        {/* 2. EXECUTIVE DISPOSITION SUMMARY (CLEAN & TERANG)            */}
        {/* ============================================================== */}
        <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs relative overflow-hidden space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-mono font-bold uppercase tracking-wider bg-amber-50 text-amber-900 border border-amber-200">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                Rekomendasi Disposisi Biro
              </span>
              {complaint.analysis?.target_biro && (
                <BiroBadge biro={complaint.analysis.target_biro} showLabel={true} />
              )}
              <SlaBadge slaStatus={complaint.sla_status} dueAt={complaint.sla_due_at} />
              {complaint.analysis?.target_biros?.filter((b) => b !== complaint.analysis.target_biro).length > 0 && (
                <span className="inline-flex items-center gap-1.5 text-[11px] font-mono font-bold text-slate-600 bg-slate-50 border border-slate-200 px-2.5 py-1 rounded-lg">
                  juga diteruskan ke:{' '}
                  {complaint.analysis.target_biros
                    .filter((b) => b !== complaint.analysis.target_biro)
                    .join(' + ')}
                </span>
              )}
            </div>

            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-slate-500">Tingkat Keyakinan AI:</span>
              <span className="font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-lg">
                {complaint.analysis?.confidence ? `${(complaint.analysis.confidence * 100).toFixed(0)}% Sesuai` : 'Tinggi'}
              </span>
            </div>
          </div>

          <div className="space-y-1.5">
            <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400 font-bold block">
              Pokok Masalah Mahasiswa:
            </span>
            <h2 className="text-lg sm:text-xl font-heading font-black text-slate-900 leading-snug tracking-tight">
              "{complaint.analysis?.core_subject || complaint.analysis?.summary || 'Sedang dianalisis oleh sistem KARMA'}"
            </h2>
          </div>

          {/* Rasionalisasi & Emosi Mahasiswa dalam 1 Baris Ringkas */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2 text-xs">
            <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200/80">
              <span className="text-[10px] font-mono uppercase text-slate-400 font-bold block">Sikap / Emosi Mahasiswa:</span>
              <span className="font-heading font-bold text-slate-800 text-sm">
                {EMOTIONS[complaint.analysis?.emotion] || complaint.analysis?.emotion || 'Wajar'}
                {complaint.analysis?.sarcasm ? ' (Sarkasme)' : ''}
              </span>
            </div>

            <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200/80 sm:col-span-2">
              <span className="text-[10px] font-mono uppercase text-slate-400 font-bold block">Alasan Penentuan Prioritas:</span>
              <span className="font-sans text-slate-700 leading-relaxed block truncate" title={complaint.analysis?.priority_reason}>
                {complaint.analysis?.priority_reason || 'Keluhan ditangani sesuai standar operasional biro.'}
              </span>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* 3. ALUR KERJA 2 KOLOM: DOKUMEN ADUAN (KIRI) & AKSI BIRO (KANAN)*/}
        {/* ============================================================== */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 sm:gap-8 items-start">
          
          {/* KOLOM KIRI (6 Kolom): DOKUMEN & BUKTI ADUAN MAHASISWA */}
          <div className="lg:col-span-6 space-y-6">
            
            {/* Kartu Naskah Asli Mahasiswa */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  Isi Pengaduan Mahasiswa
                </span>
                <span className="text-[10px] text-slate-500 font-mono bg-slate-50 px-2.5 py-0.5 rounded-lg border border-slate-200">
                  Tersamar Otomatis
                </span>
              </div>

              {/* Teks Naskah */}
              <div className="p-5 bg-slate-50/80 border border-slate-200/90 rounded-2xl text-xs sm:text-sm leading-relaxed text-slate-900 font-sans">
                <ComplaintText text={complaint.text_masked} evidenceSpans={evidenceSpans} />
              </div>

              <p className="text-[11px] text-slate-500 font-sans leading-relaxed">
                Teks berstabilo <mark className="bg-amber-200 text-amber-950 px-1 py-0.5 rounded font-mono font-bold">kuning</mark> adalah kalimat kunci yang dijadikan dasar penentuan unit biro oleh sistem.
              </p>
            </div>

            {/* Rincian Masalah & Lokasi / Fasilitas Kampus */}
            {complaint.analysis?.issues && complaint.analysis.issues.length > 0 && (
              <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-4">
                <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                  <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                    <svg className="w-4 h-4 text-slate-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                    </svg>
                    Rincian Masalah ({complaint.analysis.issues.length} Hal)
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">DETAIL OPERASIONAL</span>
                </div>

                <div className="space-y-3">
                  {complaint.analysis.issues.map((issue, idx) => (
                    <div key={idx} className="p-4 rounded-2xl border border-slate-200/90 bg-slate-50 space-y-2.5">
                      <div className="flex items-center gap-2 flex-wrap justify-between">
                        <div className="flex items-center gap-2">
                          <span className="w-5 h-5 rounded-lg bg-slate-200 text-slate-800 font-mono text-[11px] font-bold flex items-center justify-center">
                            {idx + 1}
                          </span>
                          <CategoryBadge code={issue.category} />
                        </div>
                        {issue.evidence_ok && (
                          <span className="text-[10px] font-mono font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                            Terverifikasi
                          </span>
                        )}
                      </div>

                      <p className="text-xs font-heading font-bold text-slate-900">{issue.detail}</p>

                      {/* Entitas Lokasi / Ruangan Kampus */}
                      {issue.entities && Object.keys(issue.entities).length > 0 && (
                        <div className="flex flex-wrap gap-1.5 pt-1">
                          {Object.entries(issue.entities).map(([key, val]) =>
                            val ? (
                              <span key={key} className="text-[10.5px] px-2.5 py-0.5 bg-white rounded-md text-slate-700 font-mono border border-slate-200">
                                {key}: <strong className="text-slate-950">{val}</strong>
                              </span>
                            ) : null
                          )}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Riwayat Laporan Serupa Terkait */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
                  <svg className="w-4 h-4 text-slate-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                  Laporan Serupa Terkait
                </span>
                <span className="text-[10px] font-mono text-slate-400">RIWAYAT KAMPUS</span>
              </div>

              {(complaint.similar || complaint.similar_complaints) && (complaint.similar || complaint.similar_complaints).length > 0 ? (
                <div className="space-y-2">
                  {(complaint.similar || complaint.similar_complaints).map((sim) => (
                    <div
                      key={sim.complaint_id || sim.id}
                      className="p-3 bg-slate-50 border border-slate-200 rounded-xl flex justify-between items-center text-xs"
                    >
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-bold text-slate-900">#{sim.ticket_code}</span>
                        <span className="text-[10px] uppercase font-mono font-bold px-1.5 py-0.5 bg-slate-200 text-slate-800 rounded">
                          {sim.label || 'KLASTER'}
                        </span>
                      </div>
                      <span className="font-mono font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded text-[11px]">
                        {((sim.similarity || sim.score || 0.85) * 100).toFixed(0)}% serupa
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500 bg-slate-50 p-3.5 rounded-xl border border-slate-200/70 font-sans">
                  Tidak ada laporan serupa sebelumnya. Ini keluhan baru pada periode ini.
                </p>
              )}
            </div>

          </div>

          {/* KOLOM KANAN (6 Kolom): TINDAKAN PEJABAT BIRO & TANGGAPAN RESMI */}
          <div className="lg:col-span-6 space-y-6">
            
            {/* Kartu Rujukan Regulasi & SOP Resmi UMB (Engine RAG - Step 36) */}
            <SOPRecommendationCard
              retrievedSop={retrievedSop}
              targetBiro={complaint.assigned_biro || complaint.analysis?.target_biro || complaint.categories?.[0] || 'BSP'}
              isLoading={isLoading}
              isSensitive={Boolean(complaint.sensitive)}
              onGenerateRAG={handleGenerateRAG}
              isGenerating={isGeneratingRAG}
            />

            {/* Editor Tanggapan Resmi Mahasiswa (FR-21 & FR-22) */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs">
              <AdminReplyEditor
                complaint={complaint}
                onApprove={handleApproveReply}
                isSubmitting={isSubmittingReply}
                onGenerateRAG={handleGenerateRAG}
                isGeneratingRAG={isGeneratingRAG}
              />
            </div>

            {/* Konfirmasi Disposisi / Pengalihan Biro (FR-20) */}
            <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-7 shadow-soft-xs">
              <AdminCorrectionForm
                complaint={complaint}
                onSave={handleCorrectionSave}
                isSaving={isUpdating}
              />
            </div>

          </div>

        </div>
      </div>
    </AdminLayout>
  );
}
