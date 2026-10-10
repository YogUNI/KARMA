import { useState } from 'react';

export default function TicketBadge({ code, className = '' }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (!code) return;
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Fallback
    }
  };

  return (
    <div className={`inline-flex items-center gap-3 p-2 pl-3.5 bg-brand-950 text-white rounded-lg shadow-soft-xs border border-brand-900 ${className}`}>
      <div className="flex flex-col">
        <span className="text-[10px] text-slate-400 font-medium uppercase tracking-wider">Kode Tiket Berkas</span>
        <span className="font-mono text-base font-bold tracking-widest text-brand-200">{code}</span>
      </div>
      <button
        onClick={handleCopy}
        type="button"
        title="Salin kode tiket"
        className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 rounded-md transition-colors border border-slate-700 flex items-center gap-1.5"
      >
        {copied ? (
          <>
            <svg className="w-3.5 h-3.5 text-emerald-400" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
            </svg>
            <span className="text-emerald-300 font-semibold">Tersalin</span>
          </>
        ) : (
          <>
            <svg className="w-3.5 h-3.5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M8 3a1 1 0 011-1h2a1 1 0 110 2H9a1 1 0 01-1-1z" />
              <path d="M6 3a2 2 0 00-2 2v11a2 2 0 002 2h8a2 2 0 002-2V5a2 2 0 00-2-2 3 3 0 01-3 2H9a3 3 0 01-3-2z" />
            </svg>
            <span>Salin</span>
          </>
        )}
      </button>
    </div>
  );
}
