export default function ComplaintText({ text, evidenceSpans = [], className = '' }) {
  if (!text) return null;
  if (!evidenceSpans || evidenceSpans.length === 0) {
    return <p className={`leading-relaxed text-slate-800 ${className}`}>{text}</p>;
  }

  // Bersihkan dan siapkan span bukti valid
  const rawSpans = evidenceSpans.filter((span) => span && typeof span === 'string' && span.trim().length > 0);

  if (rawSpans.length === 0) {
    return <p className={`leading-relaxed text-slate-800 ${className}`}>{text}</p>;
  }

  // Buat variasi span jika ada penyesuaian teks tersamar (misal D202 vs [KAMPUS_LOC])
  const validSpans = [];
  rawSpans.forEach((span) => {
    validSpans.push(span);
    // Jika teks keluhan menggunakan token tersamar [KAMPUS_LOC], sesuaikan versi span
    if (text.includes('[KAMPUS_LOC]')) {
      const maskedVariant = span.replace(/\bD\d{3}\b/gi, '[KAMPUS_LOC]');
      if (maskedVariant !== span && text.includes(maskedVariant)) {
        validSpans.push(maskedVariant);
      }
    }
  });

  // Cari span yang benar-benar ada di dalam teks
  const matchingSpans = validSpans.filter((span) => text.toLowerCase().includes(span.toLowerCase()));

  // Jika tidak ada matching penuh (misal perbedaan koma/kata sambung), ambil klausa inti terpanjang
  if (matchingSpans.length === 0) {
    // Coba klausa potongan kata
    for (const span of rawSpans) {
      const parts = span.split(/\s+(?:sudah|dan|pas|tolong)\s+/i);
      for (const p of parts) {
        if (p.trim().length > 10 && text.toLowerCase().includes(p.trim().toLowerCase())) {
          matchingSpans.push(p.trim());
        }
      }
    }
  }

  if (matchingSpans.length === 0) {
    return <p className={`leading-relaxed text-slate-800 ${className}`}>{text}</p>;
  }

  // Urutkan span dari yang terpanjang ke terpendek untuk prioritas regex
  matchingSpans.sort((a, b) => b.length - a.length);

  // Buat regex pattern untuk mencocokkan span tanpa merusak karakter khusus regex
  const escapedSpans = matchingSpans.map((s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const regex = new RegExp(`(${escapedSpans.join('|')})`, 'gi');

  const parts = text.split(regex);

  return (
    <p className={`leading-relaxed text-slate-800 ${className}`}>
      {parts.map((part, index) => {
        const isEvidence = matchingSpans.some(
          (span) => span.toLowerCase() === part.toLowerCase()
        );

        if (isEvidence) {
          return (
            <mark
              key={index}
              className="bg-amber-200/90 text-amber-950 font-semibold px-1.5 py-0.5 rounded border border-amber-300 shadow-2xs transition-all"
              title="Kalimat kunci bukti (Evidence Span) yang dideteksi sistem AI"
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
