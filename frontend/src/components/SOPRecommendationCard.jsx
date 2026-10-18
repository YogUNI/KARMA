import { useState } from 'react';
import { BiroBadge } from './Badges';
import { BIROS } from '../lib/constants';

function getOperationalTags(text = '') {
  const tags = [];
  if (/SLA|Service Level Agreement|\d+\s*(?:jam|hari kerja|menit)/i.test(text)) {
    tags.push({ label: 'Ketentuan SLA', color: 'indigo' });
  }
  if (/Gedung\s+[A-Za-z0-9]|Lantai\s+\d+|Loket|Kampus\s+Meruya|Ruang\s+[A-Za-z0-9-]+|Tower/i.test(text)) {
    tags.push({ label: 'Lokasi & Loket', color: 'blue' });
  }
  if (/Batasan Kewenangan|Disambiguation|wewenang penuh|bukan wewenang/i.test(text)) {
    tags.push({ label: 'Batas Kewenangan', color: 'amber' });
  }
  return tags;
}

export default function SOPRecommendationCard({
  retrievedSop = [],
  targetBiro = 'BSP',
  isLoading = false,
  isSensitive = false,
  onGenerateRAG = null,
  isGenerating = false,
  className = '',
}) {
  const [expandedIndex, setExpandedIndex] = useState(null);
  const [copiedIndex, setCopiedIndex] = useState(null);

  const handleCopy = (text, idx) => {
    if (navigator?.clipboard?.writeText) {
      navigator.clipboard.writeText(text);
      setCopiedIndex(idx);
      setTimeout(() => setCopiedIndex(null), 2500);
    }
  };

  const toggleExpand = (idx) => {
    setExpandedIndex(expandedIndex === idx ? null : idx);
  };

  const getSimilarityBadge = (score) => {
    const pct = Math.round((score || 0) * 100);
    if (pct >= 70) {
      return (
        <span className="inline-flex items-center gap-1 text-[10.5px] font-mono font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
          {pct}% Relevan
        </span>
      );
    }
    if (pct >= 50) {
      return (
        <span className="inline-flex items-center gap-1 text-[10.5px] font-mono font-bold text-amber-800 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
          {pct}% Relevan
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 text-[10.5px] font-mono font-bold text-slate-700 bg-slate-100 border border-slate-200 px-2 py-0.5 rounded-full">
        {pct}% Relevan
      </span>
    );
  };

  return (
    <div
      id="sop-recommendation-card"
      className={`bg-white border border-slate-200/90 rounded-3xl p-6 shadow-soft-xs space-y-4 transition-all ${className}`}
    >
      {/* Header Utama RAG */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3.5">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-xl bg-indigo-50 border border-indigo-200 flex items-center justify-center text-indigo-700 shadow-sm">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
              />
            </svg>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-heading font-black text-slate-900 uppercase tracking-wider">
                Rujukan Regulasi &amp; SOP Resmi UMB
              </span>
              <span className="text-[10px] font-mono font-bold bg-indigo-100/70 text-indigo-800 px-1.5 py-0.5 rounded border border-indigo-200/80">
                ENGINE RAG
              </span>
            </div>
            <p className="text-[11px] text-slate-500 font-sans">
              Dasar aturan operasional kampus {BIROS[targetBiro]?.name ? `(${BIROS[targetBiro].name})` : ''} yang dirujuk oleh AI triase
            </p>
          </div>
        </div>

        {targetBiro && <BiroBadge biro={targetBiro} />}
      </div>

      {/* KONDISI 1: Kasus Sensitif KSJ */}
      {isSensitive ? (
        <div className="p-4 rounded-2xl bg-rose-50/80 border border-rose-200 text-rose-950 text-xs space-y-2">
          <div className="flex items-center gap-2 font-heading font-extrabold text-rose-900">
            <svg className="w-4 h-4 text-rose-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2.5"
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
            <span>Protokol Satgas PPKS: Otomatisasi Regulasi Dibatasi</span>
          </div>
          <p className="font-sans leading-relaxed text-rose-900/90 text-[11.5px]">
            Sesuai <strong>Aturan Wajib #5 (AGENTS.md)</strong>, keluhan berkategori sensitif tidak
            diproses melalui draf balasan otomatis RAG. Harap berkoordinasi secara langsung dengan Satgas
            PPKS UMB melalui saluran tertutup.
          </p>
          <div className="pt-1 flex items-center gap-2 text-[11px] font-mono font-bold text-rose-800">
            <span>Hotline Darurat 24 Jam:</span>
            <span className="bg-rose-100 px-2 py-0.5 rounded border border-rose-300">
              0897-6982-663
            </span>
          </div>
        </div>
      ) : isLoading || isGenerating ? (
        /* KONDISI 2: Sedang Loading Retrieval RAG */
        <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 text-center space-y-3">
          <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-indigo-100 text-indigo-700 animate-spin">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8v8H4z"
              ></path>
            </svg>
          </div>
          <p className="text-xs font-heading font-bold text-slate-800">
            Menelusuri Bank Pengetahuan 10 SOP Resmi UMB...
          </p>
          <p className="text-[11px] text-slate-500 font-sans">
            Mencocokkan substansi keluhan dengan pasal, lokasi loket, dan batas SLA penanganan biro {targetBiro}.
          </p>
        </div>
      ) : retrievedSop && retrievedSop.length > 0 ? (
        /* KONDISI 3: SOP Ditemukan & Ditampilkan */
        <div className="space-y-3">
          <div className="flex items-center justify-between text-[11px] text-slate-500 font-sans">
            <span>Ditemukan {retrievedSop.length} ketentuan/pasal terkait:</span>
            <span className="font-mono text-[10px] text-slate-400">VEKTOR COSINE SIMILARITY</span>
          </div>

          <div className="space-y-3">
            {retrievedSop.map((chunk, idx) => {
              const isExpanded = expandedIndex === idx;
              const isCopied = copiedIndex === idx;
              const textContent = chunk.content || '';
              const shouldTruncate = textContent.length > 180;
              const displayText =
                shouldTruncate && !isExpanded
                  ? textContent.slice(0, 180) + '...'
                  : textContent;
              const opTags = getOperationalTags(textContent);

              return (
                <div
                  key={chunk.chunk_id || idx}
                  className="p-4 rounded-2xl border border-indigo-100 bg-gradient-to-br from-indigo-50/40 via-white to-slate-50/60 shadow-soft-xs space-y-2.5 transition-all hover:border-indigo-200"
                >
                  {/* Baris Judul & Skor Relevansi */}
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <div className="flex items-center gap-2">
                      <span className="w-5 h-5 rounded-md bg-indigo-600 text-white font-mono text-[10px] font-bold flex items-center justify-center shadow-xs">
                        #{idx + 1}
                      </span>
                      <span className="text-xs font-heading font-extrabold text-slate-900">
                        {chunk.section_title || 'Ketentuan Layanan Kampus'}
                      </span>
                    </div>
                    {getSimilarityBadge(chunk.similarity)}
                  </div>

                  {/* Isi Kutipan Regulasi */}
                  <div className="pl-3 border-l-2 border-indigo-400 py-0.5">
                    <p className="text-xs text-slate-700 leading-relaxed font-sans whitespace-pre-line">
                      "{displayText}"
                    </p>
                  </div>

                  {/* Highlight Operasional (SLA / Lokasi / Batas Wewenang) */}
                  {opTags.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-0.5">
                      {opTags.map((tag, tIdx) => (
                        <span
                          key={tIdx}
                          className="inline-flex items-center gap-1 text-[10px] font-mono font-bold px-2 py-0.5 rounded-md bg-white border border-indigo-100 text-indigo-800 shadow-2xs"
                        >
                          <span className="w-1.5 h-1.5 rounded-full bg-indigo-500"></span>
                          {tag.label}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Tombol Baca Selengkapnya jika panjang */}
                  {shouldTruncate && (
                    <button
                      type="button"
                      onClick={() => toggleExpand(idx)}
                      className="text-[11px] font-heading font-bold text-indigo-700 hover:text-indigo-900 inline-flex items-center gap-1 transition-colors"
                    >
                      {isExpanded ? 'Tampilkan Lebih Sedikit ↑' : 'Baca Selengkapnya ↓'}
                    </button>
                  )}

                  {/* Footer Metadata SOP & Tombol Salin */}
                  <div className="pt-2 border-t border-slate-100 flex items-center justify-between gap-2 text-[10.5px]">
                    <div className="flex items-center gap-2 text-slate-500 font-mono">
                      <span>📄 {chunk.source_file || 'sop_resmi.md'}</span>
                      {chunk.doc_title && (
                        <span className="hidden sm:inline text-slate-400 font-sans truncate max-w-[200px]" title={chunk.doc_title}>
                          • {chunk.doc_title}
                        </span>
                      )}
                    </div>

                    <button
                      id={`sop-copy-btn-${idx}`}
                      type="button"
                      onClick={() => handleCopy(chunk.content, idx)}
                      className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg font-heading font-bold text-[10.5px] transition-all border ${
                        isCopied
                          ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                          : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50 hover:border-slate-300'
                      }`}
                      title="Salin isi pasal ini ke clipboard"
                    >
                      {isCopied ? (
                        <>
                          <svg className="w-3 h-3 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                          </svg>
                          <span>Tersalin!</span>
                        </>
                      ) : (
                        <>
                          <svg className="w-3 h-3 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                          </svg>
                          <span>Salin Pasal</span>
                        </>
                      )}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : (
        /* KONDISI 4: Belum Ada SOP yang Dimuat / Empty State */
        <div className="p-5 rounded-2xl bg-slate-50/80 border border-slate-200/80 text-center space-y-3">
          <div className="w-10 h-10 rounded-2xl bg-white border border-slate-200 flex items-center justify-center mx-auto text-slate-400 shadow-soft-xs">
            <svg className="w-5 h-5 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="1.5"
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
          </div>
          <div className="space-y-1">
            <p className="text-xs font-heading font-extrabold text-slate-800">
              Belum Ada Rujukan SOP yang Dimuat
            </p>
            <p className="text-[11px] text-slate-500 font-sans max-w-sm mx-auto leading-relaxed">
              Klik tombol pembuatan draf balasan resmi untuk mencocokkan keluhan ini dengan bank SOP
              10 unit UMB secara otomatis.
            </p>
          </div>

          {onGenerateRAG && (
            <button
              id="sop-generate-rag-btn"
              type="button"
              onClick={onGenerateRAG}
              disabled={isGenerating}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-heading font-bold text-xs shadow-soft-xs transition-all disabled:opacity-50"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              <span>Telusuri SOP &amp; Buat Draf RAG</span>
            </button>
          )}
        </div>
      )}
    </div>
  );
}
