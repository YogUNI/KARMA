import { CATEGORIES, PRIORITIES, STATUSES, BIROS } from '../lib/constants';

export function CategoryBadge({ code, showLabel = true, className = '' }) {
  const cat = CATEGORIES[code] || { code, label: code, color: 'gray' };

  const colorStyles = {
    blue: 'bg-blue-50 text-blue-900 border-blue-300',
    indigo: 'bg-indigo-50 text-indigo-900 border-indigo-300',
    amber: 'bg-amber-50 text-amber-950 border-amber-300',
    emerald: 'bg-emerald-50 text-emerald-950 border-emerald-300',
    cyan: 'bg-cyan-50 text-cyan-950 border-cyan-300',
    purple: 'bg-purple-50 text-purple-950 border-purple-300',
    rose: 'bg-rose-50 text-rose-950 border-rose-300',
    gray: 'bg-slate-100 text-slate-800 border-slate-300',
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-xs font-semibold border ${colorStyles[cat.color] || colorStyles.gray} ${className}`}>
      <span className="font-mono tracking-wider">{cat.code}</span>
      {showLabel && cat.label && <span className="font-normal opacity-90">• {cat.label}</span>}
      {cat.sensitive && (
        <span className="w-1.5 h-1.5 rounded-full bg-rose-600 ml-0.5" title="Sensitif"></span>
      )}
    </span>
  );
}

export function PriorityBadge({ priority, className = '' }) {
  const p = PRIORITIES[priority] || { label: priority || 'Rendah', badgeClass: 'bg-slate-100 text-slate-700 border-slate-200' };

  const dotColors = {
    Tinggi: 'bg-rose-500',
    Sedang: 'bg-amber-500',
    Rendah: 'bg-slate-400',
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold border ${p.badgeClass} ${className}`}>
      <span className={`w-2 h-2 rounded-full ${dotColors[priority] || 'bg-slate-400'}`}></span>
      <span>{p.label}</span>
    </span>
  );
}

const SLA_STYLES = {
  terlambat: { label: 'TERLAMBAT', cls: 'bg-rose-50 text-rose-700 border-rose-300' },
  mendesak: { label: 'MENDESAK', cls: 'bg-amber-50 text-amber-800 border-amber-300' },
  aman: { label: 'SLA aman', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
  tanpa_tenggat: { label: 'tanpa tenggat', cls: 'bg-slate-50 text-slate-500 border-slate-200' },
};

// E-19: penanda tenggat SLA. `slaStatus` dihitung backend (aman|mendesak|terlambat).
export function SlaBadge({ slaStatus, dueAt, className = '' }) {
  const s = SLA_STYLES[slaStatus] || SLA_STYLES.tanpa_tenggat;
  const jam = dueAt
    ? new Date(dueAt).toLocaleString('id-ID', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })
    : null;

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[11px] font-mono font-bold border ${s.cls} ${className}`}
      title={jam ? `Tenggat: ${jam} WIB` : 'Tidak ada tenggat'}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current"></span>
      {s.label}
      {jam && slaStatus === 'terlambat' ? ` · ${jam}` : ''}
    </span>
  );
}

export function StatusPill({ status, className = '' }) {
  const s = STATUSES[status] || { label: status, badgeClass: 'bg-slate-100 text-slate-700 border-slate-200' };

  return (
    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium border ${s.badgeClass} ${className}`}>
      {s.label}
    </span>
  );
}

export function SensitiveFlag({ className = '' }) {
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold bg-rose-100 text-rose-800 border border-rose-300 ${className}`}>
      <svg className="w-3.5 h-3.5 text-rose-600" viewBox="0 0 20 20" fill="currentColor">
        <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
      </svg>
      KASUS SENSITIF
    </span>
  );
}

export function BiroBadge({ biro, showLabel = true, className = '' }) {
  if (!biro) return null;
  const b = BIROS[biro] || { code: biro, name: biro, shortName: biro, badgeClass: 'bg-slate-100 text-slate-800 border-slate-300' };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold border ${b.badgeClass} ${className}`}
      title={b.name}
    >
      <span className="font-mono tracking-wider font-black">[{b.code}]</span>
      {showLabel && <span className="font-medium font-sans">{b.shortName}</span>}
      {b.sensitive && (
        <span className="w-1.5 h-1.5 rounded-full bg-rose-600 animate-pulse" title="Perhatian Khusus"></span>
      )}
    </span>
  );
}
