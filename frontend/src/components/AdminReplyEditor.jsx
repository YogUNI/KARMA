import { useState } from 'react';
import Card from './Card';
import Button from './Button';
import Textarea from './Textarea';

export default function AdminReplyEditor({ complaint, onApprove, isSubmitting }) {
  const [replyText, setReplyText] = useState(
    complaint.reply?.final_text || complaint.reply?.draft_text || ''
  );
  const [isEditing, setIsEditing] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);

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
      <Card className="p-6 space-y-4">
        <div className="flex justify-between items-center border-b border-slate-100 pb-3">
          <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
            <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6" />
            </svg>
            Tanggapan Resmi Kampus (FR-21 & FR-22)
          </span>

          {isApproved ? (
            <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-800 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200">
              ✓ Telah Disetujui
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 text-[11px] font-bold text-amber-800 bg-amber-50 px-2.5 py-0.5 rounded-full border border-amber-200">
              Menunggu Persetujuan
            </span>
          )}
        </div>

        {/* Jika Kasus Sensitif (KSJ): Blokir Draf Otomatis, Beri Form Respon Manual */}
        {isSensitive ? (
          <div className="space-y-4">
            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-900 text-xs space-y-1.5">
              <span className="font-bold block flex items-center gap-1.5">
                <span>🚨</span> Jalur Khusus Penanganan Kasus Sensitif (KSJ)
              </span>
              <p className="leading-relaxed opacity-95">
                Sesuai <strong>Aturan Wajib #5 (AGENTS.md)</strong>, sistem <strong>tidak pernah membuat draf otomatis</strong> untuk kasus sensitif atau KSJ. Balasan resmi harus dirumuskan secara bijaksana dan bertanggung jawab oleh admin berwenang.
              </p>
            </div>

            {isApproved ? (
              <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs space-y-2">
                <span className="font-bold text-emerald-950 block">Tanggapan Resmi yang Disetujui:</span>
                <p className="text-slate-800 whitespace-pre-line leading-relaxed">{complaint.reply.final_text}</p>
                <div className="pt-2 border-t border-emerald-200/60 text-[11px] text-emerald-700">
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
                  placeholder="Ketik tanggapan resmi kampus untuk mahasiswa pelapor kasus sensitif ini..."
                />
                <div className="flex justify-end">
                  <Button
                    type="button"
                    size="sm"
                    disabled={!replyText.trim() || isSubmitting}
                    onClick={handleOpenConfirm}
                  >
                    Setujui & Publikasikan Balasan
                  </Button>
                </div>
              </div>
            )}
          </div>
        ) : isApproved ? (
          /* Kasus Reguler - Sudah Disetujui */
          <div className="space-y-4">
            <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs space-y-2">
              <div className="flex justify-between items-center">
                <span className="font-bold text-emerald-950">Tanggapan Resmi yang Disetujui:</span>
                <span className="text-[11px] text-emerald-700 font-mono">
                  {complaint.reply.approved_at ? new Date(complaint.reply.approved_at).toLocaleString('id-ID') : '-'}
                </span>
              </div>
              <p className="text-slate-800 whitespace-pre-line leading-relaxed">{complaint.reply.final_text}</p>
            </div>

            {!isEditing ? (
              <div className="flex justify-end">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => setIsEditing(true)}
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
                  >
                    Batal
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    disabled={!replyText.trim() || isSubmitting}
                    onClick={handleOpenConfirm}
                  >
                    Simpan & Publikasikan Ulang
                  </Button>
                </div>
              </div>
            )}
          </div>
        ) : (
          /* Kasus Reguler - Ada Draf Otomatis AI yang Perlu Direview/Diedit */
          <div className="space-y-4">
            <div className="p-3 bg-amber-50/60 border border-amber-200/80 rounded-xl text-xs text-amber-900 flex items-start gap-2">
              <span className="font-bold text-amber-600 shrink-0 mt-0.5">ℹ️</span>
              <p className="leading-relaxed">
                Draf tanggapan dibuat secara otomatis oleh model AI berdasarkan ringkasan masalah. Anda dapat mengedit teks balasan sebelum menyetujuinya. Mahasiswa hanya dapat melihat balasan setelah disetujui.
              </p>
            </div>

            <Textarea
              label="Editor Tanggapan Resmi Kampus"
              rows={4}
              value={replyText}
              onChange={(e) => setReplyText(e.target.value)}
              placeholder="Tulis atau edit tanggapan kampus..."
            />

            <div className="flex justify-end items-center gap-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => setReplyText(complaint.reply?.draft_text || '')}
              >
                Reset ke Draf AI
              </Button>
              <Button
                type="button"
                size="sm"
                disabled={!replyText.trim() || isSubmitting}
                onClick={handleOpenConfirm}
              >
                Setujui & Terbitkan Balasan
              </Button>
            </div>
          </div>
        )}
      </Card>

      {/* Modal Dialog Konfirmasi Persetujuan Balasan (FR-22) */}
      {showConfirmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-4 shadow-xl border border-slate-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-bold text-lg">
                ✍️
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Konfirmasi Publikasi Tanggapan</h3>
                <p className="text-xs text-slate-500">Tanggapan ini akan langsung dapat dilihat oleh mahasiswa pada halaman status.</p>
              </div>
            </div>

            <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200/80 text-xs space-y-1">
              <span className="font-bold text-slate-500 uppercase tracking-wider text-[10px]">Pratinjau Teks:</span>
              <p className="text-slate-800 whitespace-pre-line font-medium leading-relaxed max-h-36 overflow-y-auto">
                {replyText}
              </p>
            </div>

            <div className="flex justify-end items-center gap-2 pt-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => setShowConfirmModal(false)}
                disabled={isSubmitting}
              >
                Batal
              </Button>
              <Button
                type="button"
                size="sm"
                isLoading={isSubmitting}
                onClick={handleConfirmApprove}
              >
                Ya, Setujui & Kirim
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
