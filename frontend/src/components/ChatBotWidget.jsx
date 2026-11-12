import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api';
import { ChatMarkdown } from '../lib/chatMarkdown';
import karmaBotAvatar from '../assets/karma-bot.png';
import karmaBotThinkingAvatar from '../assets/karma-bot-thinking.png';

/**
 * Widget chat melayang (FAB + chat window) untuk landing page KARMA.
 *
 * Arsitektur:
 *  - FAB fixed di pojok kanan bawah, idle tooltip auto-dismiss.
 *  - Chat window: glassmorphism dark navy, header elegan, scrollable area,
 *    starter chips, typing indicator, quick-action pills, feedback thumbs.
 *  - Mobile < 768px: bottom-sheet full-width drawer.
 *  - Tidak ada dangerouslySetInnerHTML — semua teks LLM lewat ChatMarkdown.
 */

const STORAGE_KEY = 'karma_chat_session';

function generateSessionId() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    return (c === 'x' ? r : (r & 0x3) | 0x8).toString(16);
  });
}

function clearSession() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // abaikan
  }
}

const BIRO_ACCENT = {
  BSP: { bg: 'bg-amber-50', text: 'text-amber-800', border: 'border-amber-300', label: 'BSP — Sarana Prasarana' },
  BAP: { bg: 'bg-sky-50', text: 'text-sky-800', border: 'border-sky-300', label: 'BAP — Pembelajaran' },
  BPM: { bg: 'bg-teal-50', text: 'text-teal-800', border: 'border-teal-300', label: 'BPM — Penjaminan Mutu' },
  BTI: { bg: 'bg-cyan-50', text: 'text-cyan-800', border: 'border-cyan-300', label: 'BTI — Teknologi Informasi' },
  BIMA: { bg: 'bg-orange-50', text: 'text-orange-800', border: 'border-orange-300', label: 'DITMAWA — Kemahasiswaan' },
  DITMAWA: { bg: 'bg-orange-50', text: 'text-orange-800', border: 'border-orange-300', label: 'DITMAWA — Kemahasiswaan' },
  PPKS: { bg: 'bg-rose-50', text: 'text-rose-800', border: 'border-rose-300', label: 'PPKS — Satgas Pencegahan KS' },
};

function BiroTag({ biro }) {
  const accent = BIRO_ACCENT[biro];
  if (!accent) return null;
  return (
    <span
      className={`inline-flex items-center gap-1.5 mt-2 px-2.5 py-1 rounded-lg text-[10px] font-mono font-bold tracking-wide border ${accent.bg} ${accent.text} ${accent.border}`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current opacity-70" />
      {accent.label}
    </span>
  );
}

// Lokasi asset icon custom KARMA AI Assistant.
// Letakkan file icon di `frontend/public/karma-bot.png` (bisa .png, .svg, atau .webp).
function BotAvatar({ size = 'sm', className = '', imgClassName = '', transparent = true }) {
  const [hasError, setHasError] = useState(false);
  const sizeClass = size === '2xl' ? 'w-16 h-16' : size === 'xl' ? 'w-12 h-12' : size === 'lg' ? 'w-10 h-10' : size === 'md' ? 'w-8 h-8' : 'w-7 h-7';
  const iconSize = size === '2xl' ? 'w-8 h-8' : size === 'xl' ? 'w-6 h-6' : size === 'lg' ? 'w-5 h-5' : size === 'md' ? 'w-4 h-4' : 'w-3.5 h-3.5';

  if (transparent && !hasError) {
    return (
      <div className={`relative ${sizeClass} flex items-center justify-center shrink-0 ${className}`}>
        <img
          src={karmaBotAvatar}
          alt="KARMA AI"
          className={`w-full h-full object-contain filter drop-shadow-[0_2px_8px_rgba(0,0,0,0.3)] ${imgClassName}`}
          onError={() => setHasError(true)}
        />
      </div>
    );
  }

  return (
    <div
      className={`relative ${sizeClass} rounded-full bg-gradient-to-br from-slate-700 via-slate-800 to-[#070e1e] border border-amber-500/25 flex items-center justify-center shrink-0 shadow-[0_0_12px_rgba(245,158,11,0.12)] overflow-hidden ${className}`}
    >
      {!hasError ? (
        <img
          src={karmaBotAvatar}
          alt="KARMA AI"
          className={`w-full h-full object-contain p-0.5 ${imgClassName}`}
          onError={() => setHasError(true)}
        />
      ) : (
        <svg className={`${iconSize} text-amber-400`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
          <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
        </svg>
      )}
    </div>
  );
}

// Asset icon bot saat mode thinking / chat terbuka
function ThinkingBotAvatar({ size = 'lg', className = '', imgClassName = '' }) {
  const [hasError, setHasError] = useState(false);
  const sizeClass = size === '2xl' ? 'w-20 h-20 sm:w-24 sm:h-24' : size === 'xl' ? 'w-16 h-16 sm:w-20 sm:h-20' : size === 'lg' ? 'w-10 h-10' : 'w-7 h-7';

  if (!hasError) {
    return (
      <div className={`relative ${sizeClass} flex items-center justify-center shrink-0 ${className}`}>
        <img
          src={karmaBotThinkingAvatar}
          alt="KARMA AI Berpikir"
          className={`w-full h-full object-contain filter drop-shadow-[0_4px_12px_rgba(0,0,0,0.18)] ${imgClassName}`}
          onError={() => setHasError(true)}
        />
      </div>
    );
  }

  return (
    <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-full flex items-center justify-center bg-white border-2 border-slate-200 hover:border-amber-400 shadow-md">
      <svg className="w-5 h-5 text-slate-600 group-hover:text-amber-500 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
      </svg>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex items-end gap-2.5 px-4 py-3 animate-fade-in-up">
      <ThinkingBotAvatar size="sm" className="mb-0.5" />
      <div className="px-4 py-2.5 rounded-2xl rounded-bl-md bg-white border border-slate-200/90 shadow-xs flex items-center gap-2.5">
        <span className="text-[12px] text-slate-600 font-medium">Sobat KARMA sedang merangkai jawaban</span>
        <div className="flex items-center gap-1">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500 typing-dot" style={{ animationDelay: '0ms' }} />
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500 typing-dot" style={{ animationDelay: '160ms' }} />
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500 typing-dot" style={{ animationDelay: '320ms' }} />
        </div>
      </div>
    </div>
  );
}

function FeedbackButtons({ messageIndex, sessionId, onFeedback, feedbackGiven }) {
  if (feedbackGiven !== null) {
    return (
      <div className="flex items-center gap-1.5 mt-1.5 ml-10">
        <span className="text-[10px] text-slate-500 font-medium">
          {feedbackGiven === 1 ? 'Terima kasih atas penilaiannya!' : 'Kami akan memperbaikinya.'}
        </span>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-1 mt-1.5 ml-10">
      <button
        type="button"
        onClick={() => onFeedback(messageIndex, 1)}
        className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-600 hover:bg-emerald-50 transition-colors cursor-pointer"
        title="Respon membantu"
      >
        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
          <path strokeLinecap="round" strokeLinejoin="round" d="M6.633 10.5c.806 0 1.533-.446 2.031-1.08a9.041 9.041 0 012.861-2.4c.723-.384 1.35-.956 1.653-1.715a4.498 4.498 0 00.322-1.672V3a.75.75 0 01.75-.75A2.25 2.25 0 0116.5 4.5c0 1.152-.26 2.243-.723 3.218-.266.558.107 1.282.725 1.282h3.126c1.026 0 1.945.694 2.054 1.715.045.422.068.85.068 1.285a11.95 11.95 0 01-2.649 7.521c-.388.482-.987.729-1.605.729H14.23c-.483 0-.964-.078-1.423-.23l-3.114-1.04a4.501 4.501 0 00-1.423-.23H5.904M14.25 9h2.25M5.904 18.75c.083.205.173.405.27.602.197.4-.078.898-.523.898h-.908c-.889 0-1.713-.518-1.972-1.368a12 12 0 01-.521-3.507c0-1.553.295-3.036.831-4.398C3.387 9.953 4.167 9.5 5 9.5h.904" />
        </svg>
      </button>
      <button
        type="button"
        onClick={() => onFeedback(messageIndex, -1)}
        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors cursor-pointer"
        title="Respon kurang membantu"
      >
        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
          <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 15h2.25m8.024-9.75c.011.05.028.1.052.148.591 1.2.924 2.55.924 3.977a8.96 8.96 0 01-.999 4.125m.023-8.25c-.076-.365.183-.75.575-.75h.908c.889 0 1.713.518 1.972 1.368.339 1.11.521 2.287.521 3.507 0 1.553-.295 3.036-.831 4.398-.306.774-1.086 1.227-1.918 1.227h-.908c-.445 0-.72-.498-.523-.898.591-1.2.924-2.55.924-3.977a8.96 8.96 0 00-.999-4.125m.023-8.25L17.5 4.5m-4.615 12.451c.198.072.4.134.604.188.756.2 1.546.306 2.361.306 3.314 0 6.15-2.098 7.235-5.037C23.663 10.797 24 9 24 9m-9.75 6h-2.25M6.75 15H5.625c-.621 0-1.218.252-1.645.729A11.95 11.95 0 011.5 9.375C1.5 8.925 1.523 8.497 1.568 8.075 1.677 7.056 2.596 6.362 3.622 6.362h3.126c.618 0 .991.724.725 1.282A7.471 7.471 0 006.75 10.89" />
        </svg>
      </button>
    </div>
  );
}

function QuickActionPill({ action, onClick }) {
  const iconMap = {
    create_complaint: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M16.862 4.487l1.687-1.688a1.875 1.875 0 112.652 2.652L10.582 16.07a4.5 4.5 0 01-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 011.13-1.897l8.932-8.931z" />
      </svg>
    ),
    track_ticket: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
      </svg>
    ),
    contact_ppks: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126z" />
      </svg>
    ),
  };

  return (
    <button
      type="button"
      onClick={onClick}
      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-amber-50 hover:bg-amber-100/90 border border-amber-300/80 hover:border-amber-400 text-amber-900 text-xs font-semibold shadow-xs transition-all duration-200 cursor-pointer group"
    >
      <span className="text-amber-600 group-hover:text-amber-700 transition-colors">{iconMap[action.type] || iconMap.create_complaint}</span>
      {action.label}
    </button>
  );
}

export default function ChatBotWidget() {
  const navigate = useNavigate();
  const [isOpen, setIsOpen] = useState(false);
  const [showTooltip, setShowTooltip] = useState(true);

  // Sesi percakapan bersifat ephemeral (selalu kosong dari 0 setiap user me-refresh website)
  const [sessionId] = useState(() => {
    clearSession();
    return generateSessionId();
  });
  const [messages, setMessages] = useState([]);

  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [starters, setStarters] = useState([]);
  const [feedbackMap, setFeedbackMap] = useState({});
  const [error, setError] = useState(null);
  const [rateLimitRetry, setRateLimitRetry] = useState(null);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const chatContainerRef = useRef(null);
  const typingTimerRef = useRef(null);

  // Cleanup typewriter interval saat unmount
  useEffect(() => {
    return () => {
      if (typingTimerRef.current) clearInterval(typingTimerRef.current);
    };
  }, []);

  // Tooltip auto-dismiss setelah 8 detik
  useEffect(() => {
    if (!showTooltip) return;
    const timer = setTimeout(() => setShowTooltip(false), 8000);
    return () => clearTimeout(timer);
  }, [showTooltip]);

  // Muat starter questions saat pertama kali dibuka
  useEffect(() => {
    if (!isOpen || starters.length > 0) return;
    api.chatStarters().then((data) => {
      if (data?.starters) setStarters(data.starters);
    });
  }, [isOpen, starters.length]);

  // Auto-scroll ke pesan terbaru
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Focus input saat window dibuka
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 300);
    }
  }, [isOpen]);

  const handleSend = useCallback(
    async (text) => {
      const msg = (text || input).trim();
      if (!msg || isLoading) return;

      setInput('');
      setError(null);
      setRateLimitRetry(null);

      // Jika ada ketikan yang sedang berjalan, langsung selesaikan teksnya
      if (typingTimerRef.current) {
        clearInterval(typingTimerRef.current);
        typingTimerRef.current = null;
        setMessages((prev) =>
          prev.map((m) => (m.isTyping ? { ...m, content: m.fullContent || m.content, isTyping: false } : m))
        );
      }

      const userMsg = { role: 'user', content: msg, ts: Date.now() };
      setMessages((prev) => [...prev, userMsg]);
      setIsLoading(true);

      try {
        const history = messages.slice(-6).map((m) => ({
          role: m.role,
          content: m.content,
        }));

        const res = await api.chatSend({
          session_id: sessionId,
          message: msg,
          history,
        });

        const assistantMsgId = 'asst_' + Date.now();
        const fullReply = res.reply || '';

        // Hentikan loading umum dan pasang pesan asisten baru dengan isTyping: true
        setIsLoading(false);
        setMessages((prev) => [
          ...prev,
          {
            id: assistantMsgId,
            role: 'assistant',
            content: '',
            fullContent: fullReply,
            detected_biro: res.detected_biro,
            suggested_followups: res.suggested_followups || [],
            quick_action: res.quick_action || null,
            latency_ms: res.latency_ms,
            ts: Date.now(),
            isTyping: true,
          },
        ]);

        // Typewriter streaming loop (persis ChatGPT & Claude)
        let currentIndex = 0;
        const totalLength = fullReply.length;
        const chunkSize = totalLength > 350 ? 5 : totalLength > 160 ? 3 : 2;
        const tickSpeedMs = 16;

        typingTimerRef.current = setInterval(() => {
          currentIndex += chunkSize;
          if (currentIndex >= totalLength) {
            clearInterval(typingTimerRef.current);
            typingTimerRef.current = null;
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsgId
                  ? { ...m, content: fullReply, isTyping: false }
                  : m
              )
            );
          } else {
            const partialText = fullReply.slice(0, currentIndex);
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsgId ? { ...m, content: partialText } : m
              )
            );
          }
        }, tickSpeedMs);
      } catch (err) {
        setIsLoading(false);
        if (err.status === 429) {
          setRateLimitRetry(err.retryAfter || 60);
          setError('Terlalu banyak permintaan. Coba lagi sebentar ya.');
        } else {
          setError(err.message || 'Gagal menghubungi asisten. Coba kirim ulang.');
        }
      }
    },
    [input, isLoading, messages, sessionId]
  );

  const handleFeedback = useCallback(
    async (messageIndex, rating) => {
      setFeedbackMap((prev) => ({ ...prev, [messageIndex]: rating }));
      await api.chatFeedback({
        session_id: sessionId,
        message_index: messageIndex,
        rating,
      });
    },
    [sessionId]
  );

  const handleQuickAction = useCallback(
    (action, detectedBiro) => {
      if (action.type === 'create_complaint') {
        const biroParam = detectedBiro ? `?biro=${detectedBiro}` : '';
        navigate(`/kirim${biroParam}`);
      } else if (action.type === 'track_ticket') {
        navigate('/status');
      } else if (action.type === 'contact_ppks') {
        window.open('https://ppks.mercubuana.ac.id', '_blank', 'noopener');
      }
    },
    [navigate]
  );

  const handleReset = useCallback(() => {
    if (typingTimerRef.current) {
      clearInterval(typingTimerRef.current);
      typingTimerRef.current = null;
    }
    setMessages([]);
    setError(null);
    setRateLimitRetry(null);
    setFeedbackMap({});
    setStarters([]);
    clearSession();
  }, []);

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const toggleOpen = () => {
    setIsOpen((prev) => !prev);
    setShowTooltip(false);
  };

  // ESC untuk menutup chat window
  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e) => { if (e.key === 'Escape') setIsOpen(false); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [isOpen]);

  const hasMessages = messages.length > 0;

  return (
    <>
      {/* ═══ TOOLTIP BADGE (DESKTOP ONLY) ═══ */}
      {!isOpen && showTooltip && (
        <div className="hidden sm:block fixed bottom-24 right-5 sm:right-6 z-[51] animate-fade-in-up">
          <div className="relative bg-white/95 text-slate-800 text-xs font-medium pl-3.5 pr-8 py-2.5 rounded-xl border border-slate-200/90 shadow-xl max-w-[240px] backdrop-blur-md">
            <span>Ada pertanyaan tentang kampus UMB? Tanya asisten KARMA 💬</span>
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); setShowTooltip(false); }}
              className="absolute top-1.5 right-1.5 p-1 rounded-full text-slate-400 hover:text-slate-600 transition-colors cursor-pointer"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
            {/* Arrow pointer ke FAB */}
            <div className="absolute -bottom-1.5 right-8 w-3 h-3 bg-white border-r border-b border-slate-200/90 rotate-45" />
          </div>
        </div>
      )}

      {/* ═══ FLOATING ACTION BUTTON ═══ */}
      <button
        type="button"
        onClick={toggleOpen}
        className="fixed bottom-20 right-3 sm:bottom-4 sm:right-4 z-50 p-0 bg-transparent border-0 outline-none hover:scale-105 active:scale-95 transition-all duration-300 cursor-pointer group focus:outline-none select-none"
        aria-label={isOpen ? 'Tutup percakapan' : 'Buka asisten KARMA'}
        title={isOpen ? 'Tutup percakapan' : 'Tanya asisten KARMA'}
      >
        <div className="relative w-14 h-14 sm:w-18 sm:h-18 lg:w-20 lg:h-20 flex items-center justify-center">
          <img
            src={isOpen ? karmaBotThinkingAvatar : karmaBotAvatar}
            alt={isOpen ? 'KARMA AI Thinking' : 'KARMA AI Assistant'}
            className="w-full h-full object-contain filter drop-shadow-[0_8px_16px_rgba(0,0,0,0.25)] group-hover:drop-shadow-[0_14px_24px_rgba(30,58,138,0.4)] transition-all duration-300 group-hover:-translate-y-1"
          />
          {/* Pulsing green dot: online indicator (hanya saat idle / chat tertutup) */}
          {!isOpen && (
            <span className="absolute top-1 right-1.5 sm:top-2 sm:right-2.5 flex h-3.5 w-3.5 sm:h-4 sm:w-4 pointer-events-none">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-3.5 w-3.5 sm:h-4 sm:w-4 bg-emerald-500 border-2 border-white shadow-md" />
            </span>
          )}
        </div>
      </button>

      {/* ═══ CHAT WINDOW ═══ */}
      {isOpen && (
        <div
          className={`fixed z-50 flex flex-col
            max-md:inset-0 max-md:bg-white
            md:bottom-[116px] md:right-5 lg:right-6 md:w-[420px] md:max-h-[calc(100vh-136px)] md:h-[590px] md:rounded-2xl md:bg-white/95 md:backdrop-blur-2xl md:border md:border-slate-200/90 md:shadow-[0_24px_64px_rgba(15,23,42,0.18),0_4px_16px_rgba(15,23,42,0.06)]
            chat-window-enter`}
          role="dialog"
          aria-label="Asisten KARMA AI"
        >
          {/* ── HEADER ── */}
          <div className="flex items-center justify-between gap-3 px-4 py-3.5 border-b border-slate-200/80 bg-gradient-to-r from-slate-50/90 via-white to-amber-50/30 rounded-t-2xl shrink-0">
            <div className="flex items-center gap-3 min-w-0">
              {/* Avatar bot */}
              <div className="relative shrink-0">
                <BotAvatar size="lg" />
                <span className="absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full bg-emerald-500 border-2 border-white shadow-xs" />
              </div>
              <div className="min-w-0">
                <h2 className="text-sm font-heading font-bold text-slate-900 truncate">KARMA AI Assistant</h2>
                <p className="text-[10px] text-slate-500 font-medium truncate">Universitas Mercu Buana • Online</p>
              </div>
            </div>

            <div className="flex items-center gap-1 shrink-0">
              {hasMessages && (
                <button
                  type="button"
                  onClick={handleReset}
                  className="p-2 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors cursor-pointer"
                  title="Mulai percakapan baru"
                >
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182" />
                  </svg>
                </button>
              )}
              {/* Tombol tutup (desktop & mobile) */}
              <button
                type="button"
                onClick={toggleOpen}
                className="p-2 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors cursor-pointer"
                title="Tutup"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 5.25l-7.5 7.5-7.5-7.5m15 6l-7.5 7.5-7.5-7.5" />
                </svg>
              </button>
            </div>
          </div>

          {/* ── MESSAGES AREA ── */}
          <div
            ref={chatContainerRef}
            className="flex-1 overflow-y-auto overflow-x-hidden px-1 chat-scroll bg-gradient-to-b from-white via-slate-50/40 to-slate-50/70"
          >
            {/* State Awal: Starter Chips */}
            {!hasMessages && !isLoading && (
              <div className="px-4 pt-6 pb-3 space-y-5">
                {/* Salam pembuka */}
                <div className="flex items-start gap-3 p-3.5 rounded-2xl bg-amber-50/60 border border-amber-200/70 shadow-2xs">
                  <div className="w-8 h-8 rounded-full bg-amber-100 border border-amber-300/80 flex items-center justify-center shrink-0 mt-0.5">
                    <svg className="w-4 h-4 text-amber-600" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
                    </svg>
                  </div>
                  <div className="space-y-1">
                    <p className="text-[13px] text-slate-800 leading-relaxed">
                      Halo! Aku <strong className="text-slate-900 font-semibold">asisten KARMA</strong> 👋
                    </p>
                    <p className="text-[12.5px] text-slate-600 leading-relaxed">
                      Tanya apa saja seputar layanan kampus Universitas Mercu Buana — mulai dari akademik, fasilitas, keuangan, hingga kemahasiswaan.
                    </p>
                  </div>
                </div>

                {/* Starter chips */}
                {starters.length > 0 && (
                  <div className="space-y-2">
                    <p className="text-[10px] text-slate-400 font-mono font-bold uppercase tracking-wider pl-1">
                      Coba tanyakan:
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {starters.map((starter) => (
                        <button
                          key={starter.id || starter.label}
                          type="button"
                          onClick={() => handleSend(starter.query || starter.label)}
                          className="text-left px-3 py-2 rounded-xl bg-white hover:bg-amber-50/70 border border-slate-200/90 hover:border-amber-300 text-[12px] text-slate-700 hover:text-amber-900 font-medium shadow-2xs transition-all duration-200 cursor-pointer group"
                        >
                          <span className="inline-block mr-1.5 text-amber-500 font-bold group-hover:translate-x-0.5 transition-transform">→</span>
                          {starter.label || starter}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Rendered Messages */}
            {messages.map((msg, i) => {
              const isUser = msg.role === 'user';
              return (
                <div key={i} className={`px-4 py-2 ${i === 0 ? 'pt-4' : ''}`}>
                  {isUser ? (
                    /* ── Bubble Mahasiswa (kanan) ── */
                    <div className="flex justify-end">
                      <div className="max-w-[82%] px-4 py-2.5 rounded-2xl rounded-br-md bg-gradient-to-br from-[#1e3a8a] to-[#1e40af] text-[13px] text-white leading-relaxed shadow-sm">
                        {msg.content}
                      </div>
                    </div>
                  ) : (
                    /* ── Bubble Asisten (kiri) ── */
                    <div className="flex items-start gap-2.5">
                      <BotAvatar size="sm" className="mt-0.5" />

                      <div className="max-w-[85%] space-y-1">
                        <div className="px-4 py-3 rounded-2xl rounded-bl-md bg-white border border-slate-200/90 text-[13px] text-slate-800 leading-relaxed shadow-2xs chat-assistant-bubble">
                          <ChatMarkdown text={msg.content} />
                          {msg.isTyping && <span className="typing-cursor" />}
                        </div>

                        {!msg.isTyping && (
                          <div className="animate-fade-in-simple space-y-2 pt-1">
                            {/* Biro detection tag */}
                            {msg.detected_biro && <BiroTag biro={msg.detected_biro} />}

                            {/* Quick action */}
                            {msg.quick_action && (
                              <div className="mt-1.5">
                                <QuickActionPill action={msg.quick_action} onClick={() => handleQuickAction(msg.quick_action, msg.detected_biro)} />
                              </div>
                            )}

                            {/* Suggested follow-ups */}
                            {msg.suggested_followups?.length > 0 && (
                              <div className="flex flex-wrap gap-1.5 mt-2">
                                {msg.suggested_followups.map((text, fi) => (
                                  <button
                                    key={fi}
                                    type="button"
                                    onClick={() => handleSend(text)}
                                    disabled={isLoading}
                                    className="text-left px-2.5 py-1.5 rounded-lg bg-slate-100/90 hover:bg-amber-50 border border-slate-200 hover:border-amber-300 text-[11px] text-slate-700 hover:text-amber-900 font-medium transition-all duration-200 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed shadow-2xs"
                                  >
                                    {text}
                                  </button>
                                ))}
                              </div>
                            )}

                            {/* Feedback */}
                            <FeedbackButtons
                              messageIndex={i}
                              sessionId={sessionId}
                              onFeedback={handleFeedback}
                              feedbackGiven={feedbackMap[i] ?? null}
                            />

                            {/* Latency indicator */}
                            {msg.latency_ms && (
                              <div className="ml-0 mt-0.5">
                                <span className="text-[9px] text-slate-400 font-mono">
                                  {(msg.latency_ms / 1000).toFixed(1)}s
                                </span>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}

            {/* Typing indicator */}
            {isLoading && <TypingIndicator />}

            {/* Error state */}
            {error && !isLoading && (
              <div className="px-4 py-2">
                <div className="flex items-start gap-2.5 ml-9">
                  <div className="px-3.5 py-2.5 rounded-xl bg-rose-50 border border-rose-200 text-[12px] text-rose-700 font-medium">
                    <p>{error}</p>
                    {rateLimitRetry && (
                      <p className="mt-1 text-[10px] text-rose-500">
                        Coba lagi dalam {rateLimitRetry} detik.
                      </p>
                    )}
                    <button
                      type="button"
                      onClick={() => {
                        setError(null);
                        const lastUser = [...messages].reverse().find((m) => m.role === 'user');
                        if (lastUser) handleSend(lastUser.content);
                      }}
                      className="mt-2 text-[11px] text-amber-600 hover:text-amber-700 font-semibold cursor-pointer transition-colors"
                    >
                      ↻ Kirim ulang
                    </button>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} className="h-3" />
          </div>

          {/* ── INPUT BAR ── */}
          <div className="shrink-0 px-3 pb-3 pt-2 border-t border-slate-200/80 bg-white/95 rounded-b-2xl">
            <div className="flex items-end gap-2 p-1.5 pl-3.5 rounded-2xl bg-slate-50 border border-slate-200/90 focus-within:border-amber-500 focus-within:bg-white focus-within:ring-2 focus-within:ring-amber-500/20 transition-all duration-200 shadow-2xs">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Tulis pertanyaan seputar kampus UMB..."
                rows={1}
                className="w-full resize-none bg-transparent border-0 outline-none text-[13px] text-slate-800 placeholder:text-slate-400 py-1.5 pr-1 leading-relaxed max-h-28 chat-input-scroll"
                style={{ fieldSizing: 'content' }}
                disabled={isLoading}
              />
              <button
                type="button"
                onClick={() => handleSend()}
                disabled={!input.trim() || isLoading}
                className="w-9 h-9 rounded-xl flex items-center justify-center shrink-0 transition-all duration-200 cursor-pointer
                  disabled:opacity-30 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400
                  bg-gradient-to-br from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-white font-bold shadow-[0_2px_8px_rgba(245,158,11,0.25)] hover:shadow-[0_4px_12px_rgba(245,158,11,0.4)] hover:scale-105 active:scale-95"
                title="Kirim (Enter)"
              >
                <svg className="w-4 h-4 translate-x-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" />
                </svg>
              </button>
            </div>

            {/* Privacy micro-disclaimer */}
            <div className="flex items-center justify-center gap-1.5 mt-2">
              <svg className="w-3 h-3 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
              </svg>
              <span className="text-[9px] text-slate-500 font-medium">
                Identitas otomatis tersamar. Data tidak disimpan permanen.
              </span>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
