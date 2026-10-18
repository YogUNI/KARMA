import { useState, useEffect, useRef } from 'react';
import Card from './Card';
import Button from './Button';
import Textarea from './Textarea';

export default function AdminReplyEditor({
  complaint,
  onApprove,
  isSubmitting = false,
  onGenerateRAG = null,
  isGeneratingRAG = false,
}) {
  const [replyText, setReplyText] = useState(
    complaint.reply?.final_text || complaint.reply?.draft_text || ''
  );
  const [isEditing, setIsEditing] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);

  const prevDraftRef = useRef(complaint.reply?.draft_text);

  useEffect(() => {
    // Jika ada draf baru hasil generate RAG
    if (complaint.reply?.draft_text && complaint.reply.draft_text !== prevDraftRef.current) {
      setReplyText(complaint.reply.draft_text);
      prevDraftRef.current = complaint.reply.draft_text;
      return;
    }
    prevDraftRef.current = complaint.reply?.draft_text;

    if (!isEditing) {
      setReplyText(complaint.reply?.final_text || complaint.reply?.draft_text || '');
    }
  }, [complaint.reply?.final_text, complaint.reply?.draft_text, isEditing]);

  const isSensitive = Boolean(complaint.sensitive);
  const isApproved = Boolean(complaint.reply?.final_text);
  const isMatchingDraft = Boolean(
    complaint.reply?.draft_text && replyText.trim() === complaint.reply.draft_text.trim()
  );
  const isModified = Boolean(
    complaint.reply?.draft_text && !isMatchingDraft && replyText.trim().length > 0
  );
  const isValidLength = replyText.trim().length >= 10;

  const handleOpenConfirm = () => {
    if (!isValidLength) return;
    setShowConfirmModal(true);
  };

  const handleConfirmApprove = async () => {
    await onApprove(replyText);
    setShowConfirmModal(false);
    setIsEditing(false);
  };

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      handleOpenConfirm();
    }
  };

  return (
    <>
      <div className="space-y-4">
        <div className="flex justify-between items-center border-b border-slate-100 pb-3">
          <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
            <svg className="w-4 h-4 text-slate-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6" />
            </svg>
            Tanggapan Resmi Kampus (FR-21 &amp; FR-22)
          </span>

          {isApproved ? (
            <span className="inline-flex items-center gap-1.5 text-[11px] font-mono font-bold text-emerald-800 bg-emerald-50 px-3 py-1 rounded-full border border-emerald-200">
              <svg className="w-3.5 h-3.5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
              </svg>
              TELAH DISETUJUI
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 text-[11px] font-mono font-bold text-amber-800 bg-amber-50 px-3 py-1 rounded-full border border-amber-200">
              MENUNGGU DISPOSISI BIRO
            </span>
          )}
        </div>

        {/* Jika Kasus Sensitif (KSJ): Blokir Draf Otomatis, Beri Form Respon Manual */}
        {isSensitive ? (
          <div className="space-y-4">
            <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-900 text-xs space-y-2">
              <div className="flex items-center gap-2 font-heading font-extrabold text-rose-950">
                <svg className="w-4 h-4 text-rose-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
                <span>Protokol Perlindungan Khusus: Satgas PPKS UMB</span>
              </div>
              <p className="leading-relaxed font-sans text-rose-900/90">
                Sesuai <strong>Aturan Wajib #5 (AGENTS.md)</strong>, sistem kecerdasan buatan <strong>dilarang keras membuat draf balasan otomatis</strong> untuk kasus kekerasan seksual atau intimidasi (KSJ). Tanggapan wajib dirumuskan langsung oleh pejabat satgas pendamping.
              </p>
            </div>

            {isApproved ? (
              <div className="p-4 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs space-y-2">
                <span className="font-heading font-bold text-emerald-950 block">Tanggapan Resmi yang Disetujui:</span>
                <p className="text-slate-800 whitespace-pre-line leading-relaxed font-sans">{complaint.reply.final_text}</p>
                <div className="pt-2 border-t border-emerald-200/60 text-[11px] text-emerald-700 font-mono">
                  Disetujui pada: {new Date(complaint.reply.approved_at).toLocaleString('id-ID')}
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-heading font-bold text-slate-800">
                    Tulis Tanggapan Resmi Kampus (Manual)
                  </span>
                  <span id="rag-locked-badge" className="inline-flex items-center gap-1.5 text-[10.5px] font-mono font-bold text-rose-800 bg-rose-50 border border-rose-200 px-2 py-0.5 rounded-md">
                    <span className="w-1.5 h-1.5 rounded-full bg-rose-600"></span>
                    Draf RAG Otomatis Terkunci
                  </span>
                </div>
                <Textarea
                  id="admin-reply-textarea"
                  rows={4}
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ketik arahan dan tindak lanjut pendampingan resmi kampus untuk pelapor kasus ini..."
                />
                <div className="flex items-center justify-between text-[11px] text-slate-400 font-mono px-0.5">
                  <span>{replyText.length} karakter • {replyText.trim() ? replyText.trim().split(/\s+/).length : 0} kata</span>
                  {replyText.trim().length > 0 && replyText.trim().length < 10 && (
                    <span className="text-amber-700 font-sans font-semibold">Minimal 10 karakter</span>
                  )}
                  <span className="text-[10px] text-rose-800 font-sans">Protokol Satgas PPKS</span>
                </div>
                <div className="flex justify-end pt-1">
                  <Button
                    id="admin-reply-approve-btn"
                    type="button"
                    size="sm"
                    disabled={!isValidLength || isSubmitting}
                    onClick={handleOpenConfirm}
                    className="rounded-xl font-heading font-bold text-xs"
                  >
                    Setujui &amp; Publikasikan Balasan
                  </Button>
                </div>
              </div>
            )}
          </div>
        ) : isApproved ? (
          /* Kasus Reguler - Sudah Disetujui */
          <div className="space-y-4">
            <div className="p-4 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs space-y-2">
              <div className="flex justify-between items-center">
                <span className="font-heading font-bold text-emerald-950">Tanggapan Resmi yang Disetujui:</span>
                <span className="text-[11px] text-emerald-700 font-mono">
                  {complaint.reply.approved_at ? new Date(complaint.reply.approved_at).toLocaleString('id-ID') : '-'}
                </span>
              </div>
              <p className="text-slate-800 whitespace-pre-line leading-relaxed font-sans">{complaint.reply.final_text}</p>
            </div>

            {!isEditing ? (
              <div className="flex justify-end">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => setIsEditing(true)}
                  className="rounded-xl font-heading font-bold text-xs"
                >
                  Edit Ulang Tanggapan
                </Button>
              </div>
            ) : (
              <div className="space-y-3 pt-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-heading font-bold text-slate-700">Perbarui Tanggapan Resmi</span>
                  {onGenerateRAG && !isSensitive && (
                    <button
                      type="button"
                      onClick={onGenerateRAG}
                      disabled={isGeneratingRAG || isSubmitting}
                      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-heading font-bold text-indigo-900 bg-indigo-50 hover:bg-indigo-100 border border-indigo-200 transition-all disabled:opacity-50"
                      title="Generasi ulang draf balasan berbasis SOP resmi"
                    >
                      {isGeneratingRAG ? (
                        <>
                          <svg className="w-3.5 h-3.5 animate-spin text-indigo-700" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
                          </svg>
                          <span>Memproses...</span>
                        </>
                      ) : (
                        <>
                          <svg className="w-3.5 h-3.5 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                          </svg>
                          <span>Generasi Ulang via RAG</span>
                        </>
                      )}
                    </button>
                  )}
                </div>
                <Textarea
                  rows={4}
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  onKeyDown={handleKeyDown}
                />
                <div className="flex items-center justify-between text-[11px] text-slate-400 font-mono px-0.5">
                  <span>{replyText.length} karakter • {replyText.trim() ? replyText.trim().split(/\s+/).length : 0} kata</span>
                  {replyText.trim().length > 0 && replyText.trim().length < 10 && (
                    <span className="text-amber-700 font-sans font-semibold">Minimal 10 karakter</span>
                  )}
                  {complaint.reply?.final_text && replyText !== complaint.reply.final_text && (
                    <button
                      type="button"
                      onClick={() => setReplyText(complaint.reply.final_text)}
                      className="text-slate-500 hover:text-slate-700 font-sans font-medium underline underline-offset-2 transition-colors"
                    >
                      Batal ubah
                    </button>
                  )}
                </div>
                <div className="flex justify-end gap-2 pt-1">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setReplyText(complaint.reply.final_text);
                      setIsEditing(false);
                    }}
                    className="rounded-xl font-heading font-bold text-xs"
                  >
                    Batal
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    disabled={!isValidLength || isSubmitting}
                    onClick={handleOpenConfirm}
                    className="rounded-xl font-heading font-bold text-xs"
                  >
                    Simpan Perubahan
                  </Button>
                </div>
              </div>
            )}
          </div>
        ) : (
          /* Kasus Reguler - Ada Draf AI, Menunggu Persetujuan Manusia */
          <div className="space-y-4">
            <div className="space-y-2.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-heading font-bold text-slate-800">
                    Draf Rekomendasi Respons:
                  </span>
                  {isMatchingDraft ? (
                    <span className="inline-flex items-center gap-1.5 text-[10.5px] font-mono font-bold text-indigo-800 bg-indigo-50 border border-indigo-200/80 px-2 py-0.5 rounded-md">
                      <span className="w-1.5 h-1.5 rounded-full bg-indigo-500"></span>
                      Rujukan SOP Resmi
                    </span>
                  ) : isModified ? (
                    <span className="inline-flex items-center gap-1 text-[10.5px] font-mono font-bold text-slate-600 bg-slate-100 border border-slate-200 px-2 py-0.5 rounded-md">
                      Telah Disunting
                    </span>
                  ) : null}
                </div>

                {/* Tombol Aksi RAG SOP */}
                {onGenerateRAG && !isSensitive && (
                  <button
                    id="rag-reply-generate-btn"
                    type="button"
                    onClick={onGenerateRAG}
                    disabled={isGeneratingRAG || isSubmitting}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-heading font-bold text-indigo-900 bg-indigo-50/90 hover:bg-indigo-100 border border-indigo-200/90 active:scale-[0.98] transition-all disabled:opacity-50 disabled:pointer-events-none shadow-2xs"
                    title="Buat draf tanggapan otomatis berbasis pasal regulasi SOP resmi UMB"
                  >
                    {isGeneratingRAG ? (
                      <>
                        <svg className="w-3.5 h-3.5 animate-spin text-indigo-700" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
                        </svg>
                        <span>Menelusuri SOP &amp; Merumuskan...</span>
                      </>
                    ) : (
                      <>
                        <svg className="w-3.5 h-3.5 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                        <span>{replyText ? 'Generasi Ulang Draf SOP' : 'Buat Draf via RAG SOP'}</span>
                      </>
                    )}
                  </button>
                )}
              </div>

              <Textarea
                id="admin-reply-textarea"
                rows={5}
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Tulis atau sunting draf tanggapan resmi kampus di sini..."
              />

              <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400 font-mono px-0.5">
                <div className="flex items-center gap-2.5">
                  <span>{replyText.length} karakter</span>
                  <span>•</span>
                  <span>{replyText.trim() ? replyText.trim().split(/\s+/).length : 0} kata</span>
                  {replyText.trim().length > 0 && replyText.trim().length < 10 && (
                    <span className="text-amber-700 font-sans font-semibold">• Minimal 10 karakter</span>
                  )}
                  {isModified && (
                    <>
                      <span>•</span>
                      <button
                        id="admin-reply-reset-btn"
                        type="button"
                        onClick={() => setReplyText(complaint.reply.draft_text)}
                        className="text-indigo-600 hover:text-indigo-800 font-sans font-medium underline underline-offset-2 transition-colors"
                        title="Kembalikan teks ke draf hasil RAG semula"
                      >
                        Reset ke draf SOP semula
                      </button>
                    </>
                  )}
                </div>

                <span className="text-[10px] text-slate-400 font-sans">
                  Wajib ditinjau pejabat biro
                </span>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100">
              <span className="text-[11px] text-slate-400 font-sans max-w-sm">
                Tanggapan ini akan dapat dilihat mahasiswa pelapor pada halaman lacak tiket setelah disetujui.
              </span>
              <Button
                id="admin-reply-approve-btn"
                type="button"
                size="sm"
                disabled={!isValidLength || isSubmitting || isGeneratingRAG}
                onClick={handleOpenConfirm}
                className="rounded-xl font-heading font-bold text-xs shadow-soft-xs"
              >
                Setujui &amp; Publikasikan Balasan
              </Button>
            </div>
          </div>
        )}
      </div>

      {/* Modal Konfirmasi Persetujuan */}
      {showConfirmModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <Card className="max-w-md w-full p-6 space-y-4 bg-white rounded-3xl shadow-2xl border-slate-200">
            <div className="space-y-2">
              <h3 className="text-base font-heading font-black text-slate-900">
                Konfirmasi Persetujuan Tanggapan Resmi
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed font-sans">
                Apakah Anda yakin ingin menyetujui dan mempublikasikan tanggapan resmi ini kepada mahasiswa?
              </p>
            </div>

            <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200 text-xs text-slate-800 italic max-h-36 overflow-y-auto font-sans leading-relaxed">
              "{replyText}"
            </div>

            <div className="flex justify-end gap-2.5 pt-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={isSubmitting}
                onClick={() => setShowConfirmModal(false)}
                className="rounded-xl font-heading font-bold text-xs"
              >
                Batal
              </Button>
              <Button
                type="button"
                size="sm"
                isLoading={isSubmitting}
                onClick={handleConfirmApprove}
                className="rounded-xl font-heading font-bold text-xs"
              >
                Ya, Setujui &amp; Kirim
              </Button>
            </div>
          </Card>
        </div>
      )}
    </>
  );
}
