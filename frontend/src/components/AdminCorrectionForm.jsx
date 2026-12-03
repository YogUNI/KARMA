import { useState } from 'react';
import Card from './Card';
import Button from './Button';
import { CATEGORIES } from '../lib/constants';

const STATUS_OPTIONS = [
  { value: 'baru', label: 'Baru (Menunggu Telaah)' },
  { value: 'sedang_diproses', label: 'Sedang Ditindaklanjuti' },
  { value: 'selesai', label: 'Selesai (Sudah Diberi Tanggapan)' },
  { value: 'ditolak', label: 'Ditolak / Di luar Kewenangan' },
];

const PRIORITY_OPTIONS = [
  { value: 'Tinggi', label: 'Tinggi (SLA < 24 Jam)' },
  { value: 'Sedang', label: 'Sedang (SLA < 48 Jam)' },
  { value: 'Rendah', label: 'Rendah (SLA Standar)' },
];

export default function AdminCorrectionForm({ complaint, onSave, isSaving }) {
  const [isOpen, setIsOpen] = useState(false);
  const [status, setStatus] = useState(complaint.status || 'baru');
  const [priority, setPriority] = useState(complaint.priority || 'Sedang');
  const [sensitive, setSensitive] = useState(Boolean(complaint.sensitive));
  const [reason, setReason] = useState('');

  // E-21: backend menolak (422) bila status/prioritas/sensitivitas berubah tanpa alasan.
  const adaPerubahan =
    status !== (complaint.status || 'baru') ||
    priority !== (complaint.priority || 'Sedang') ||
    sensitive !== Boolean(complaint.sensitive);
  const alasanKurang = adaPerubahan && reason.trim().length < 5;
  const [categories, setCategories] = useState(complaint.categories || []);

  const handleToggleCategory = (catCode) => {
    if (categories.includes(catCode)) {
      if (categories.length === 1) return; // Minimal 1 kategori
      setCategories(categories.filter((c) => c !== catCode));
    } else {
      setCategories([...categories, catCode]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    await onSave({
      status,
      priority,
      sensitive,
      categories,
      reason: reason.trim(),
    });
    setIsOpen(false);
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center border-b border-slate-100 pb-3">
        <span className="text-xs font-heading font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-2">
          <svg className="w-4 h-4 text-slate-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
          </svg>
          Koreksi &amp; Override Pejabat Biro (FR-20)
        </span>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => setIsOpen(!isOpen)}
          className="rounded-xl text-xs font-heading font-bold"
        >
          {isOpen ? 'Tutup Panel Koreksi' : 'Ubah Data Disposisi'}
        </Button>
      </div>

      {!isOpen ? (
        <div className="text-xs text-slate-500 flex flex-col sm:flex-row sm:items-center justify-between gap-2 font-sans">
          <p>
            Hasil klasifikasi model AI dapat dikoreksi secara manual oleh verifikator kampus. Seluruh disposisi tercatat di audit log.
          </p>
          <span className="text-slate-400 font-mono text-[11px] shrink-0 bg-slate-50 px-2.5 py-1 rounded-lg border border-slate-200">
            {complaint.overrides?.length || 0} riwayat koreksi
          </span>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-4 pt-2">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {/* Status Keluhan */}
            <div>
              <label className="block text-xs font-heading font-bold text-slate-700 mb-1.5">Status Penanganan</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="w-full text-xs font-medium px-3.5 py-2.5 bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-amber-500/20 focus:border-amber-500 font-sans"
              >
                {STATUS_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Prioritas Keluhan */}
            <div>
              <label className="block text-xs font-heading font-bold text-slate-700 mb-1.5">Tingkat Prioritas</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
                className="w-full text-xs font-medium px-3.5 py-2.5 bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-amber-500/20 focus:border-amber-500 font-sans"
              >
                {PRIORITY_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Kategori Multi-label */}
          <div>
            <label className="block text-xs font-heading font-bold text-slate-700 mb-2">
              Lingkup Biro Terkait (Bisa Lebih dari Satu)
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
              {Object.entries(CATEGORIES).map(([code, info]) => {
                const isSelected = categories.includes(code);
                return (
                  <button
                    type="button"
                    key={code}
                    onClick={() => handleToggleCategory(code)}
                    className={`flex items-center gap-2 p-2.5 rounded-xl text-left text-xs transition-all border cursor-pointer ${
                      isSelected
                        ? 'border-amber-500 bg-amber-50/70 text-amber-950 font-bold shadow-2xs'
                        : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    <span
                      className={`w-4 h-4 rounded-md flex items-center justify-center text-[10px] text-white font-bold ${
                        isSelected ? 'bg-amber-600' : 'border border-slate-300'
                      }`}
                    >
                      {isSelected ? '✓' : ''}
                    </span>
                    <span className="truncate">{code} - {info.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Kasus Sensitif Toggle */}
          <div className="pt-2 border-t border-slate-100">
            <label className="flex items-center gap-2.5 cursor-pointer text-xs font-heading font-bold text-slate-800">
              <input
                type="checkbox"
                checked={sensitive}
                onChange={(e) => setSensitive(e.target.checked)}
                className="w-4 h-4 text-amber-500 rounded border-slate-300 focus:ring-amber-400"
              />
              <span>Tandai sebagai Kasus Sensitif / Kerahasiaan Satgas PPKS</span>
            </label>
            <p className="mt-1.5 text-[11px] text-slate-500">
              Menurunkan tanda sensitif hanya boleh dilakukan super admin dan tetap tercatat di audit log.
            </p>
          </div>

          {/* E-21: alasan perubahan wajib untuk jejak audit */}
          <div className="pt-3 border-t border-slate-100 space-y-1.5">
            <label className="block text-[11px] font-heading font-extrabold uppercase tracking-wider text-slate-500">
              Alasan Perubahan {adaPerubahan ? '(wajib, min. 5 karakter)' : '(opsional)'}
            </label>
            <textarea
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              rows={2}
              maxLength={500}
              placeholder="Contoh: hasil verifikasi ulang dengan petugas loket; tiket memang bukan kasus sensitif."
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs text-slate-800 focus:border-amber-400 focus:ring-amber-300"
            />
            {alasanKurang && (
              <p className="text-[11px] font-semibold text-rose-600">
                Isi alasan minimal 5 karakter sebelum menyimpan.
              </p>
            )}
          </div>

          <div className="flex justify-end gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setIsOpen(false)}
              className="rounded-xl text-xs font-heading font-bold"
            >
              Batal
            </Button>
            <Button
              type="submit"
              size="sm"
              isLoading={isSaving}
              disabled={alasanKurang}
              className="rounded-xl text-xs font-heading font-bold"
            >
              Simpan Koreksi Berkas
            </Button>
          </div>
        </form>
      )}
    </div>
  );
}
