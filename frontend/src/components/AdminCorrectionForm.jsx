import { useState } from 'react';
import Card from './Card';
import Button from './Button';
import { CATEGORIES } from '../lib/constants';

const STATUS_OPTIONS = [
  { value: 'baru', label: 'Baru' },
  { value: 'diproses', label: 'Diproses' },
  { value: 'selesai', label: 'Selesai' },
  { value: 'ditolak', label: 'Ditolak' },
];

const PRIORITY_OPTIONS = [
  { value: 'Tinggi', label: 'Tinggi' },
  { value: 'Sedang', label: 'Sedang' },
  { value: 'Rendah', label: 'Rendah' },
];

export default function AdminCorrectionForm({ complaint, onSave, isSaving }) {
  const [isOpen, setIsOpen] = useState(false);
  const [status, setStatus] = useState(complaint.status || 'baru');
  const [priority, setPriority] = useState(complaint.priority || 'Sedang');
  const [sensitive, setSensitive] = useState(Boolean(complaint.sensitive));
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
    });
    setIsOpen(false);
  };

  const resetToComplaint = () => {
    setStatus(complaint.status || 'baru');
    setPriority(complaint.priority || 'Sedang');
    setSensitive(Boolean(complaint.sensitive));
    setCategories(complaint.categories || []);
    setIsOpen(false);
  };

  return (
    <Card className="p-6 space-y-4">
      <div className="flex justify-between items-center border-b border-slate-100 pb-3">
        <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
          <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
          </svg>
          Koreksi & Override Admin (FR-20)
        </span>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? 'Tutup Panel Koreksi' : 'Ubah Data Keluhan'}
        </Button>
      </div>

      {!isOpen ? (
        <div className="text-xs text-slate-500 flex items-center justify-between">
          <p>
            Hasil klasifikasi model AI dapat dikoreksi secara manual oleh admin. Setiap perubahan tercatat dalam rekam jejak audit.
          </p>
          <span className="text-slate-400 font-mono text-[11px] shrink-0 ml-2">
            {complaint.overrides?.length || 0} riwayat koreksi
          </span>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-4 pt-2">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {/* Status Keluhan */}
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Status Penanganan</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="w-full text-xs font-medium px-3 py-2 bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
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
              <label className="block text-xs font-bold text-slate-700 mb-1">Tingkat Prioritas</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
                className="w-full text-xs font-medium px-3 py-2 bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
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
            <label className="block text-xs font-bold text-slate-700 mb-1.5">
              Kategori Terkait (Multi-pilihan)
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {Object.entries(CATEGORIES).map(([code, info]) => {
                const isSelected = categories.includes(code);
                return (
                  <button
                    type="button"
                    key={code}
                    onClick={() => handleToggleCategory(code)}
                    className={`flex items-center gap-2 p-2 rounded-lg text-left text-xs transition-colors border ${
                      isSelected
                        ? 'border-brand-500 bg-brand-50/50 text-brand-900 font-bold'
                        : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    <span
                      className={`w-3.5 h-3.5 rounded flex items-center justify-center text-[10px] text-white ${
                        isSelected ? 'bg-brand-600' : 'border border-slate-300'
                      }`}
                    >
                      {isSelected && '✓'}
                    </span>
                    <span className="truncate">
                      <strong>{code}</strong> - {info.label}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Flag Sensitif */}
          <div className="p-3 bg-rose-50/60 border border-rose-200/80 rounded-xl flex items-center justify-between">
            <div>
              <span className="text-xs font-bold text-rose-950 block">Tandai Sebagai Kasus Sensitif (KSJ)</span>
              <p className="text-[11px] text-rose-800">
                Akan memblokir draf balasan otomatis dan mengaktifkan penanganan khusus.
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={sensitive}
                onChange={(e) => setSensitive(e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-slate-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-rose-600"></div>
            </label>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-end items-center gap-2 pt-2 border-t border-slate-100">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={resetToComplaint}
              disabled={isSaving}
            >
              Batal
            </Button>
            <Button type="submit" size="sm" isLoading={isSaving}>
              Simpan Perubahan
            </Button>
          </div>
        </form>
      )}

      {/* Riwayat Audit Log Koreksi */}
      {complaint.overrides && complaint.overrides.length > 0 && (
        <div className="pt-3 border-t border-slate-100 space-y-2">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block">
            Riwayat Koreksi Manual (Audit Log):
          </span>
          <div className="space-y-1.5 max-h-44 overflow-y-auto pr-1">
            {complaint.overrides.map((log, idx) => (
              <div
                key={idx}
                className="p-2.5 bg-slate-50 border border-slate-200/70 rounded-lg text-xs flex justify-between items-center"
              >
                <div>
                  <span className="font-semibold text-slate-700 capitalize">{log.field}: </span>
                  <span className="line-through text-slate-400 mr-1.5">
                    {Array.isArray(log.old_value) ? log.old_value.join(', ') : String(log.old_value)}
                  </span>
                  <span className="font-bold text-brand-700">
                    {Array.isArray(log.new_value) ? log.new_value.join(', ') : String(log.new_value)}
                  </span>
                </div>
                <span className="text-[10px] text-slate-400 font-mono">
                  {new Date(log.updated_at).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
}
