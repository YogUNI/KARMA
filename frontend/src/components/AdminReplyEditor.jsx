import { useState, useEffect } from 'react';
import Card from './Card';
import Button from './Button';
import Textarea from './Textarea';

export default function AdminReplyEditor({ complaint, onApprove, isSubmitting }) {
  const [replyText, setReplyText] = useState(
    complaint.reply?.final_text || complaint.reply?.draft_text || ''
  );
  const [isEditing, setIsEditing] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);

  useEffect(() => {
    if (!isEditing) {
      setReplyText(complaint.reply?.final_text || complaint.reply?.draft_text || '');
    }
  }, [complaint.reply?.final_text, complaint.reply?.draft_text, isEditing]);

  const isSensitive = Boolean(complaint.sensitive);
  const isApproved = Boolean(complaint.reply?.final_text);

  const handleOpenConfirm = () => {
    if (!replyText.trim()) return;
    setShowConfirmModal(true);
  };

  const handleConfirmApprove = async () => {
    await onApprove(replyText);
    setShowConfirmModal(false);
    setIsEditing(false);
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
                <Textarea
                  label="Tulis Tanggapan Resmi Kampus (Manual)"
                  rows={4}
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  placeholder="Ketik arahan dan tindak lanjut pendampingan resmi kampus untuk pelapor kasus ini..."
                />
                <div className="flex justify-end">
                  <Button
                    type="button"
                    size="sm"
                    disabled={!replyText.trim() || isSubmitting}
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
                <Textarea
                  label="Perbarui Tanggapan Resmi"
                  rows={4}
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                />
                <div className="flex justify-end gap-2">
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
                    disabled={!replyText.trim() || isSubmitting}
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
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <span className="font-heading font-bold text-slate-700">Draf Rekomendasi Respons:</span>
                <span className="text-[11px] text-slate-400 font-mono">
                  Bisa disunting pejabat biro sebelum disetujui
                </span>
              </div>
              <Textarea
                rows={4}
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                placeholder="Tulis atau sunting draf tanggapan resmi kampus di sini..."
              />
            </div>

            <div className="flex justify-between items-center pt-2 border-t border-slate-100">
              <span className="text-[11px] text-slate-400 font-sans">
                Tanggapan ini akan dapat dilihat mahasiswa pelapor pada halaman lacak tiket.
              </span>
              <Button
                type="button"
                size="sm"
                disabled={!replyText.trim() || isSubmitting}
                onClick={handleOpenConfirm}
                className="rounded-xl font-heading font-bold text-xs"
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
