import { CATEGORIES, PRIORITIES, STATUSES } from '../lib/constants';

export function CategoryBadge({ code, showLabel = true, className = '' }) {
  const cat = CATEGORIES[code] || { code, label: code, color: 'gray' };

  const colorStyles = {
    blue: 'bg-blue-50 text-blue-700 border-blue-200/80',
    indigo: 'bg-indigo-50 text-indigo-700 border-indigo-200/80',
    amber: 'bg-amber-50 text-amber-800 border-amber-200/80',
    emerald: 'bg-emerald-50 text-emerald-800 border-emerald-200/80',
    cyan: 'bg-cyan-50 text-cyan-800 border-cyan-200/80',
    purple: 'bg-purple-50 text-purple-700 border-purple-200/80',
    rose: 'bg-rose-50 text-rose-800 border-rose-200/80',
    gray: 'bg-slate-100 text-slate-700 border-slate-200',
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold border ${colorStyles[cat.color] || colorStyles.gray} ${className}`}>
      <span className="font-mono tracking-wider">{cat.code}</span>
      {showLabel && cat.label && <span className="font-normal opacity-90">• {cat.label}</span>}
      {cat.sensitive && (
        <span className="w-1.5 h-1.5 rounded-full bg-rose-500 animate-ping ml-0.5" title="Sensitif"></span>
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
