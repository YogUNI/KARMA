export default function ComplaintText({ text, evidenceSpans = [], className = '' }) {
  if (!text) return null;
  if (!evidenceSpans || evidenceSpans.length === 0) {
    return <p className={`leading-relaxed text-slate-800 ${className}`}>{text}</p>;
  }

  // Cari dan tandai semua substring evidence_span
  const validSpans = evidenceSpans.filter((span) => span && typeof span === 'string' && span.trim().length > 0);

  if (validSpans.length === 0) {
    return <p className={`leading-relaxed text-slate-800 ${className}`}>{text}</p>;
  }

  // Buat regex pattern untuk mencocokkan span tanpa merusak karakter khusus regex
  const escapedSpans = validSpans.map((s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const regex = new RegExp(`(${escapedSpans.join('|')})`, 'gi');

  const parts = text.split(regex);

  return (
    <p className={`leading-relaxed text-slate-800 ${className}`}>
      {parts.map((part, index) => {
        const isEvidence = validSpans.some(
          (span) => span.toLowerCase() === part.toLowerCase()
        );

        if (isEvidence) {
          return (
            <mark
              key={index}
              className="bg-amber-100 text-amber-950 font-medium px-1.5 py-0.5 rounded border border-amber-300/80 cursor-help transition-all shadow-sm"
              title="Kutipan bukti (Evidence Span) yang dideteksi AI"
            >
              {part}
            </mark>
          );
        }

        return <span key={index}>{part}</span>;
      })}
    </p>
  );
}
