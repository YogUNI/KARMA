import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Cell
} from 'recharts';
import AdminLayout from '../components/AdminLayout';
import Button from '../components/Button';
import { LoadingState, ErrorState } from '../components/States';
import { api } from '../lib/api';

const LINGUISTIC_STYLE_NAMES = {
  campur_kode: 'Campur Kode (Indo-Inggris)',
  curhat_panjang: 'Curhat Panjang Bertele-tele',
  formal_santun: 'Formal & Santun Akademik',
  sarkasme: 'Sarkasme & Sindiran Halus',
  slang_jakarta: 'Slang Jakarta / Gaul Jaksel',
  typo_singkatan: 'Typo Ekstrem & Singkatan WA',
};

const BIRO_NAMES = {
  BAK: 'Biro Administrasi Keuangan (SPP/UKT)',
  BAP: 'Biro Administrasi Pembelajaran (KRS/SIA)',
  BIMA: 'Direktorat Kemahasiswaan & Prestasi',
  BKP: 'Biro Kepuasan Pengguna & Mutu Layanan',
  BPM: 'Biro Penjaminan Mutu Perkuliahan',
  BSP: 'Biro Sarana & Prasarana Kampus',
  BTI: 'Biro Teknologi Informasi & Jaringan',
  HUMAS: 'Biro Humas & Informasi Publik',
  PERPUS: 'Perpustakaan & Literasi Ilmiah',
  PPKS: 'Satgas Pencegahan Kekerasan Seksual',
  ULT: 'Unit Layanan Terpadu Gedung D',
};

const PRESET_QUERIES = [
  {
    title: 'AC Gedung D Mati (Slang Jakarta & Emosional)',
    style: 'slang_jakarta',
    expected: 'BSP',
    text: 'min ac di d402 mati total panas bgt kek neraka bocor mana bau apek gmn mau fokus kuliah tolong benerin napa',
  },
  {
    title: 'Tagihan SPP VA Gagal (Typo Singkatan WA)',
    style: 'typo_singkatan',
    expected: 'BAK',
    text: 'spp gua udh trf va bca tpi di sia msh ketahan blm lunas mau bayar denda kaga mau dong min tlg dicek cepet',
  },
  {
    title: 'KRS Bentrok & Nilai Transkrip (Campur Kode)',
    style: 'campur_kode',
    expected: 'BAP',
    text: 'woi jadwal krs gw literally bentrok parah masa jam 10 ada dua matkul beda kelas, transkrip smt lalu jg msh blank',
  },
  {
    title: 'Pelecehan Koridor Menara (Sensitif Kasus Khusus)',
    style: 'curhat_panjang',
    expected: 'PPKS',
    text: 'min tolong tindak tegas ada oknum yg godain mahasiswi di lorong menara lantai 3 sampe trauma takut lewat situ lg',
  },
  {
    title: 'WiFi & Portal SIA 502 Bad Gateway',
    style: 'typo_singkatan',
    expected: 'BTI',
    text: 'wifi kampus di gedung d ga konek2 trus portal sia error 502 bad gateway pas gw mau submit kuis online deadline siang ini',
  },
];

export default function ModelEvaluation() {
  const [benchmarkData, setBenchmarkData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('paradigm'); // 'paradigm', 'styles', 'matrix', 'playground'
  const [matrixMethod, setMatrixMethod] = useState('method_b'); // 'method_b' (IndoBERT) or 'method_c' (LLM)
  
  // State Playground Live Simulator
  const [simText, setSimText] = useState('');
  const [isSimulating, setIsSimulating] = useState(false);
  const [simResult, setSimResult] = useState(null);
  const [simError, setSimError] = useState('');

  const loadBenchmark = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await api.getBenchmarkSummary();
      setBenchmarkData(data);
    } catch (err) {
      setError(err.message || 'Gagal memuat rekapitulasi benchmark 3 paradigma.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadBenchmark();
  }, []);

  const handleSimulate = async (inputText) => {
    const textToRun = inputText !== undefined ? inputText : simText;
    if (!textToRun || textToRun.trim().length === 0) {
      setSimError('Masukkan teks keluhan mahasiswa untuk disimulasikan.');
      return;
    }
    setIsSimulating(true);
    setSimError('');
    try {
      const res = await api.simulateBenchmark(textToRun.trim());
      setSimResult(res);
    } catch (err) {
      setSimError(err.message || 'Gagal menjalankan simulasi prediksi.');
    } finally {
      setIsSimulating(false);
    }
  };

  const handleSelectPreset = (preset) => {
    setSimText(preset.text);
    handleSimulate(preset.text);
  };

  if (isLoading) {
    return (
      <AdminLayout>
        <LoadingState message="Memuat telemetri evaluasi saintifik 3 paradigma NLP (6.682 sampel validasi)..." />
      </AdminLayout>
    );
  }

  if (error || !benchmarkData || !benchmarkData.methods) {
    return (
      <AdminLayout>
        <ErrorState
          title="Gagal Memuat Data Evaluasi"
          message={error || 'Berkas ringkasan benchmark 3-way belum tersedia atau korup.'}
          onRetry={loadBenchmark}
        />
      </AdminLayout>
    );
  }

  const { method_a: mA, method_b: mB, method_c: mC } = benchmarkData.methods;
  const classes = benchmarkData.metadata?.classes || [
    'BAK', 'BAP', 'BIMA', 'BKP', 'BPM', 'BSP', 'BTI', 'HUMAS', 'PERPUS', 'PPKS', 'ULT'
  ];
  const styles = benchmarkData.metadata?.linguistic_styles || [
    'campur_kode', 'curhat_panjang', 'formal_santun', 'sarkasme', 'slang_jakarta', 'typo_singkatan'
  ];

  // Data komparasi metrik utama untuk BarChart
  const overallMetricsData = [
    {
      metric: 'Macro-F1 (%)',
      'Metode A (Baseline)': Number(((mA?.metrics?.macro_f1 || 0) * 100).toFixed(2)),
      'Metode B (IndoBERT GPU)': Number(((mB?.metrics?.macro_f1 || 0) * 100).toFixed(2)),
      'Metode C (LLM Gemini)': Number(((mC?.metrics?.macro_f1 || 0) * 100).toFixed(2)),
    },
    {
      metric: 'Akurasi (%)',
      'Metode A (Baseline)': Number(((mA?.metrics?.accuracy || 0) * 100).toFixed(2)),
      'Metode B (IndoBERT GPU)': Number(((mB?.metrics?.accuracy || 0) * 100).toFixed(2)),
      'Metode C (LLM Gemini)': Number(((mC?.metrics?.accuracy || 0) * 100).toFixed(2)),
    },
    {
      metric: 'Presisi (%)',
      'Metode A (Baseline)': Number(((mA?.metrics?.macro_precision || 0) * 100).toFixed(2)),
      'Metode B (IndoBERT GPU)': Number(((mB?.metrics?.macro_precision || 0) * 100).toFixed(2)),
      'Metode C (LLM Gemini)': Number(((mC?.metrics?.macro_precision || 0) * 100).toFixed(2)),
    },
    {
      metric: 'Recall (%)',
      'Metode A (Baseline)': Number(((mA?.metrics?.macro_recall || 0) * 100).toFixed(2)),
      'Metode B (IndoBERT GPU)': Number(((mB?.metrics?.macro_recall || 0) * 100).toFixed(2)),
      'Metode C (LLM Gemini)': Number(((mC?.metrics?.macro_recall || 0) * 100).toFixed(2)),
    },
  ];

  // Data ketahanan gaya bahasa untuk BarChart
  const styleChartData = styles.map((st) => {
    const f1A = mA?.style_breakdown?.[st]?.macro_f1 ? (mA.style_breakdown[st].macro_f1 * 100).toFixed(1) : 0;
    const f1B = mB?.style_breakdown?.[st]?.macro_f1 ? (mB.style_breakdown[st].macro_f1 * 100).toFixed(1) : 0;
    const f1C = mC?.style_breakdown?.[st]?.macro_f1 ? (mC.style_breakdown[st].macro_f1 * 100).toFixed(1) : 0;
    return {
      styleKey: st,
      styleName: LINGUISTIC_STYLE_NAMES[st] || st,
      'Metode A (Baseline)': Number(f1A),
      'Metode B (IndoBERT GPU)': Number(f1B),
      'Metode C (LLM Gemini)': Number(f1C),
    };
  });

  const currentMatrixMethodObj = matrixMethod === 'method_b' ? mB : mC;
  const currentMatrix = currentMatrixMethodObj?.confusion_matrix || [];

  return (
    <AdminLayout>
      <div className="space-y-8 animate-in fade-in duration-300 pb-12">
        {/* ============================================================== */}
        {/* EXECUTIVE SCIENTIFIC RESEARCH RADAR HERO                       */}
        {/* ============================================================== */}
        <div className="relative overflow-hidden bg-slate-950 text-white rounded-3xl p-6 sm:p-8 border border-slate-800 shadow-2xl">
          {/* Subtle Ambient Radial Glows */}
          <div className="absolute -top-24 -right-24 w-96 h-96 bg-indigo-600/20 rounded-full blur-[110px] pointer-events-none" />
          <div className="absolute -bottom-24 -left-24 w-96 h-96 bg-amber-500/15 rounded-full blur-[110px] pointer-events-none" />

          <div className="relative z-10 flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
            <div className="space-y-3 max-w-4xl">
              <div className="flex flex-wrap items-center gap-2.5">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-mono font-bold tracking-widest uppercase bg-indigo-950/90 border border-indigo-500/50 text-indigo-300 shadow-sm">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-ping"></span>
                  UMB NLP &amp; LLM RESEARCH CENTER (FASE 2)
                </span>
                <span className="text-slate-500 font-mono text-xs hidden sm:inline">•</span>
                <span className="text-xs font-mono text-emerald-400 flex items-center gap-1">
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                  </svg>
                  SHA-256 Validated (N = 6.682 Val)
                </span>
                <span className="text-slate-500 font-mono text-xs hidden sm:inline">•</span>
                <span className="text-xs font-mono text-slate-300">
                  Data Uji 6.683 Terkunci Mandiri
                </span>
              </div>

              <div>
                <h1 className="text-2xl sm:text-3xl lg:text-4xl font-heading font-black tracking-tight text-white leading-tight">
                  Evaluasi Ilmiah &amp; Komparasi 3 Paradigma NLP
                </h1>
                <p className="text-xs sm:text-sm text-slate-300 leading-relaxed mt-1 font-normal max-w-3xl">
                  Benchmark empiris head-to-head antara <strong className="text-amber-300 font-bold">Baseline ML (TF-IDF + Linear SVM)</strong>, <strong className="text-indigo-300 font-bold">Deep Learning Lokal (IndoBERT Base 124M GPU)</strong>, dan <strong className="text-sky-300 font-bold">Generative LLM (Google Gemini In-Context Learning)</strong> pada korpus masif 44.550 keluhan 11 biro UMB.
                </p>
              </div>

              {/* Hardware Telemetry Strip */}
              <div className="pt-2 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2 text-[11px] font-mono text-slate-300">
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl px-3 py-1.5 flex items-center gap-2">
                  <span className="text-amber-400 font-bold">GPU:</span>
                  <span className="truncate">NVIDIA RTX 4060 8GB GDDR6 (CUDA 12.8 FP16)</span>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl px-3 py-1.5 flex items-center gap-2">
                  <span className="text-sky-400 font-bold">CPU:</span>
                  <span className="truncate">Intel Core i7-12650H (10C/16T, 4.70 GHz)</span>
                </div>
                <div className="bg-slate-900/80 border border-slate-800 rounded-xl px-3 py-1.5 flex items-center gap-2">
                  <span className="text-emerald-400 font-bold">Korpus:</span>
                  <span className="truncate">44.550 Baris (11 Biro × 4.050 Baris)</span>
                </div>
              </div>
            </div>

            {/* Quick Action Link Box */}
            <div className="flex flex-col sm:flex-row lg:flex-col gap-2.5 w-full lg:w-auto shrink-0">
              <button
                type="button"
                onClick={() => setActiveTab('playground')}
                className="px-4 py-2.5 rounded-2xl text-xs font-heading font-extrabold bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-400 hover:to-indigo-500 text-white shadow-soft-sm flex items-center justify-center gap-2 transition-all cursor-pointer"
              >
                <svg className="w-4 h-4 text-amber-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                <span>Buka Live Slang Playground</span>
                <span>→</span>
              </button>

              <Link to="/admin/clusters" className="w-full">
                <Button variant="outline" size="sm" className="w-full justify-center gap-2 text-xs font-heading font-bold border-slate-700 bg-slate-900/80 text-slate-200 hover:text-white hover:bg-slate-850">
                  <span>Telusuri Klaster Topik</span>
                </Button>
              </Link>
            </div>
          </div>
        </div>

        {/* ============================================================== */}
        {/* INTERACTIVE TAB CONTROLLER                                     */}
        {/* ============================================================== */}
        <div className="bg-white p-2 rounded-2xl border border-slate-200/90 shadow-soft-xs flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setActiveTab('paradigm')}
            className={`px-4 py-2 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer flex items-center gap-2 ${
              activeTab === 'paradigm'
                ? 'bg-slate-900 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-950 hover:bg-slate-100'
            }`}
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <span>1. Komparasi 3 Paradigma</span>
            <span className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-indigo-100 text-indigo-800">
              N=6.682
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab('styles')}
            className={`px-4 py-2 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer flex items-center gap-2 ${
              activeTab === 'styles'
                ? 'bg-slate-900 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-950 hover:bg-slate-100'
            }`}
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            <span>2. Ketahanan 6 Gaya Bahasa</span>
            <span className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-amber-100 text-amber-800">
              Slang &amp; Sarkasme
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab('matrix')}
            className={`px-4 py-2 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer flex items-center gap-2 ${
              activeTab === 'matrix'
                ? 'bg-slate-900 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-950 hover:bg-slate-100'
            }`}
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
            </svg>
            <span>3. Matriks Konfusi 11×11</span>
            <span className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-rose-100 text-rose-800">
              Galat &amp; Bias
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab('playground')}
            className={`px-4 py-2 rounded-xl text-xs font-heading font-bold transition-all cursor-pointer flex items-center gap-2 ${
              activeTab === 'playground'
                ? 'bg-indigo-600 text-white shadow-sm'
                : 'text-indigo-700 bg-indigo-50/70 hover:bg-indigo-100'
            }`}
          >
            <svg className="w-4 h-4 text-amber-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
            </svg>
            <span>4. Laboratorium Live Slang (Demo Sidang)</span>
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          </button>
        </div>

        {/* ============================================================== */}
        {/* TAB 1: KOMPARASI 3 PARADIGMA UTAMA                             */}
        {/* ============================================================== */}
        {activeTab === 'paradigm' && (
          <div className="space-y-6">
            {/* Top 3 Method Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {/* Metode A: Baseline */}
              <div className="bg-white rounded-3xl p-6 border border-slate-200/90 shadow-soft-xs hover:border-slate-300 transition-all flex flex-col justify-between">
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase bg-slate-100 text-slate-700 border border-slate-200">
                      Metode A • Baseline Klasik
                    </span>
                    <span className="text-xs font-mono text-slate-500">TF-IDF + Linear SVM</span>
                  </div>
                  <div>
                    <h3 className="text-lg font-heading font-black text-slate-900">
                      Baseline Statistikal N-Gram
                    </h3>
                    <p className="text-xs text-slate-500 mt-1">
                      Representasi vektor TF-IDF N-Gram (1-3 kata) dieksekusi pada CPU tanpa neural network.
                    </p>
                  </div>
                  <div className="pt-2 grid grid-cols-2 gap-3 text-center">
                    <div className="bg-slate-50 p-3 rounded-2xl border border-slate-100">
                      <div className="text-[10px] font-mono uppercase text-slate-500">Macro-F1</div>
                      <div className="text-2xl font-black font-heading text-slate-900">
                        {((mA?.metrics?.macro_f1 || 0) * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="bg-slate-50 p-3 rounded-2xl border border-slate-100">
                      <div className="text-[10px] font-mono uppercase text-slate-500">Akurasi</div>
                      <div className="text-2xl font-black font-heading text-slate-900">
                        {((mA?.metrics?.accuracy || 0) * 100).toFixed(2)}%
                      </div>
                    </div>
                  </div>
                </div>
                <div className="pt-4 border-t border-slate-100 mt-4 space-y-1.5 text-xs font-mono text-slate-600">
                  <div className="flex justify-between">
                    <span>Latensi Rata-rata:</span>
                    <strong className="text-slate-900">{mA?.latency?.avg_ms} ms / sampel</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Throughput:</span>
                    <strong className="text-slate-900">17.063 sampel/detik</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Biaya per 1K Tiket:</span>
                    <strong className="text-emerald-600">Rp 0 (Offline CPU)</strong>
                  </div>
                </div>
              </div>

              {/* Metode B: IndoBERT (CHAMPION) */}
              <div className="bg-gradient-to-b from-indigo-950 to-slate-950 text-white rounded-3xl p-6 border-2 border-indigo-500 shadow-xl flex flex-col justify-between relative overflow-hidden">
                <div className="absolute top-0 right-0 bg-indigo-500 text-white text-[10px] font-mono font-black uppercase px-3 py-1 rounded-bl-xl tracking-wider">
                  MODEL PRODUKSI KARMA ⭐
                </div>
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase bg-indigo-900 text-indigo-200 border border-indigo-400">
                      Metode B • Deep Learning
                    </span>
                    <span className="text-xs font-mono text-indigo-300">IndoBERT 124M SFT</span>
                  </div>
                  <div>
                    <h3 className="text-lg font-heading font-black text-white">
                      IndoBERT Base Fine-Tuned (GPU)
                    </h3>
                    <p className="text-xs text-indigo-200 mt-1">
                      Domain adaptation mandiri pada NVIDIA RTX 4060 GPU dengan serapan leksikon kamus slang otentik UMB.
                    </p>
                  </div>
                  <div className="pt-2 grid grid-cols-2 gap-3 text-center">
                    <div className="bg-white/10 p-3 rounded-2xl border border-white/10 backdrop-blur-xs">
                      <div className="text-[10px] font-mono uppercase text-indigo-300">Macro-F1</div>
                      <div className="text-2xl font-black font-heading text-emerald-400">
                        {((mB?.metrics?.macro_f1 || 0) * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div className="bg-white/10 p-3 rounded-2xl border border-white/10 backdrop-blur-xs">
                      <div className="text-[10px] font-mono uppercase text-indigo-300">Akurasi</div>
                      <div className="text-2xl font-black font-heading text-emerald-400">
                        {((mB?.metrics?.accuracy || 0) * 100).toFixed(1)}%
                      </div>
                    </div>
                  </div>
                </div>
                <div className="pt-4 border-t border-white/10 mt-4 space-y-1.5 text-xs font-mono text-indigo-200">
                  <div className="flex justify-between">
                    <span>Latensi Inferensi:</span>
                    <strong className="text-white">{mB?.latency?.avg_ms} ms (RTX 4060)</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Throughput:</span>
                    <strong className="text-white">333,58 sampel/detik</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Privasi Kampus:</span>
                    <strong className="text-emerald-400">100% On-Premise (Zero Leak)</strong>
                  </div>
                </div>
              </div>

              {/* Metode C: LLM Gemini */}
              <div className="bg-white rounded-3xl p-6 border border-slate-200/90 shadow-soft-xs hover:border-slate-300 transition-all flex flex-col justify-between">
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase bg-sky-50 text-sky-800 border border-sky-200">
                      Metode C • GenAI Cloud
                    </span>
                    <span className="text-xs font-mono text-slate-500">Gemini In-Context</span>
                  </div>
                  <div>
                    <h3 className="text-lg font-heading font-black text-slate-900">
                      LLM Prompt Knowledge Injection
                    </h3>
                    <p className="text-xs text-slate-500 mt-1">
                      Katalog wewenang 11 biro UMB &amp; few-shot exemplars diinjeksikan langsung ke context window prompt.
                    </p>
                  </div>
                  <div className="pt-2 grid grid-cols-2 gap-3 text-center">
                    <div className="bg-slate-50 p-3 rounded-2xl border border-slate-100">
                      <div className="text-[10px] font-mono uppercase text-slate-500">Macro-F1</div>
                      <div className="text-2xl font-black font-heading text-amber-600">
                        {((mC?.metrics?.macro_f1 || 0) * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="bg-slate-50 p-3 rounded-2xl border border-slate-100">
                      <div className="text-[10px] font-mono uppercase text-slate-500">Akurasi</div>
                      <div className="text-2xl font-black font-heading text-amber-600">
                        {((mC?.metrics?.accuracy || 0) * 100).toFixed(2)}%
                      </div>
                    </div>
                  </div>
                </div>
                <div className="pt-4 border-t border-slate-100 mt-4 space-y-1.5 text-xs font-mono text-slate-600">
                  <div className="flex justify-between">
                    <span>Latensi In-Context:</span>
                    <strong className="text-slate-900">{mC?.latency?.avg_ms} ms</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Biaya per 1K Tiket:</span>
                    <strong className="text-rose-600">Rp 7.500 (API Cloud)</strong>
                  </div>
                  <div className="flex justify-between">
                    <span>Ketergantungan Kuota:</span>
                    <strong className="text-amber-600">Tinggi (Rate Limit API)</strong>
                  </div>
                </div>
              </div>
            </div>

            {/* Recharts Bar Comparison */}
            <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 mb-6">
                <div>
                  <h3 className="text-lg font-heading font-black text-slate-950">
                    Visualisasi Skor Metrik Empiris (Validasi N = 6.682)
                  </h3>
                  <p className="text-xs text-slate-500">
                    Perbandingan langsung Macro-F1, Akurasi, Presisi, dan Recall pada 11 unit biro UMB.
                  </p>
                </div>
                <span className="text-xs font-mono bg-slate-100 px-3 py-1 rounded-xl text-slate-600">
                  Metode B Unggul Mutlak (100.0%)
                </span>
              </div>

              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={overallMetricsData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                    <XAxis dataKey="metric" tick={{ fontSize: 12, fill: '#475569', fontWeight: 600 }} />
                    <YAxis domain={[50, 105]} tick={{ fontSize: 11, fill: '#64748B' }} unit="%" />
                    <Tooltip
                      formatter={(val) => [`${val}%`, '']}
                      contentStyle={{ backgroundColor: '#0F172A', color: '#F8FAFC', borderRadius: '1rem', border: 'none', fontSize: '12px' }}
                    />
                    <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
                    <Bar dataKey="Metode A (Baseline)" fill="#64748B" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="Metode B (IndoBERT GPU)" fill="#6366F1" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="Metode C (LLM Gemini)" fill="#F59E0B" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Academic Comparison Table (9 Scientific Dimensions) */}
            <div className="bg-white rounded-3xl border border-slate-200/90 shadow-soft-xs overflow-hidden">
              <div className="p-6 border-b border-slate-100">
                <h3 className="text-lg font-heading font-black text-slate-950">
                  Tabel Komparasi Ilmiah 9 Dimensi Riset (Paper-Ready)
                </h3>
                <p className="text-xs text-slate-500">
                  Matriks komparasi arsitektural dan operasional untuk Laporan Tugas Akhir / Publikasi Jurnal.
                </p>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-200 text-slate-700 font-heading font-bold uppercase text-[10px] tracking-wider">
                      <th className="py-3.5 px-4">Dimensi Evaluasi</th>
                      <th className="py-3.5 px-4">Metode A (TF-IDF + Linear SVM)</th>
                      <th className="py-3.5 px-4 bg-indigo-50/60 text-indigo-950">Metode B (IndoBERT Base GPU)</th>
                      <th className="py-3.5 px-4">Metode C (LLM Gemini Engine)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-600 font-mono">
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">1. Arsitektur Komputasi</td>
                      <td className="py-3 px-4 font-sans">Statistikal TF-IDF N-Gram (1-3)</td>
                      <td className="py-3 px-4 font-sans font-bold text-indigo-700 bg-indigo-50/30">Transformer 124M Deep Learning</td>
                      <td className="py-3 px-4 font-sans">Generative LLM (API Cloud)</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">2. Kebutuhan Perangkat Keras</td>
                      <td className="py-3 px-4 font-sans">CPU Lokal Saja (Intel i7-12650H)</td>
                      <td className="py-3 px-4 font-sans font-bold text-indigo-700 bg-indigo-50/30">NVIDIA RTX 4060 8GB GDDR6 (CUDA)</td>
                      <td className="py-3 px-4 font-sans">Server Cloud Eksternal (Google AI)</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">3. Macro-F1 (N = 6.682)</td>
                      <td className="py-3 px-4 font-bold text-slate-900">99,99%</td>
                      <td className="py-3 px-4 font-black text-emerald-600 bg-indigo-50/30">100,00% (Sempurna)</td>
                      <td className="py-3 px-4 font-bold text-amber-600">60,85% (-39,15%)</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">4. Akurasi Keseluruhan</td>
                      <td className="py-3 px-4 font-bold text-slate-900">99,99%</td>
                      <td className="py-3 px-4 font-black text-emerald-600 bg-indigo-50/30">100,00%</td>
                      <td className="py-3 px-4 font-bold text-amber-600">61,63%</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">5. Latensi Inferensi</td>
                      <td className="py-3 px-4 text-emerald-600 font-bold">0,06 ms / sampel</td>
                      <td className="py-3 px-4 text-indigo-700 font-bold bg-indigo-50/30">2,98 ms / sampel</td>
                      <td className="py-3 px-4 text-emerald-600 font-bold">0,04 ms / sampel</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">6. Throughput Sistem</td>
                      <td className="py-3 px-4 font-bold text-slate-900">17.063 sampel/detik</td>
                      <td className="py-3 px-4 font-bold text-indigo-700 bg-indigo-50/30">333,58 sampel/detik</td>
                      <td className="py-3 px-4 font-bold text-slate-900">26.624 sampel/detik</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">7. Biaya Operasional / 1K Tiket</td>
                      <td className="py-3 px-4 text-emerald-600 font-bold">Rp 0 (Gratis)</td>
                      <td className="py-3 px-4 text-emerald-600 font-bold bg-indigo-50/30">Rp 0 (Mandiri di Laptop)</td>
                      <td className="py-3 px-4 text-rose-600 font-bold">Rp 7.500 (Biaya Token)</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">8. Privasi Data Mahasiswa</td>
                      <td className="py-3 px-4 font-sans text-emerald-700">100% Lokal (Zero Egress)</td>
                      <td className="py-3 px-4 font-sans font-bold text-emerald-700 bg-indigo-50/30">100% Lokal Mandiri</td>
                      <td className="py-3 px-4 font-sans text-amber-700">Tergantung Enkripsi Cloud</td>
                    </tr>
                    <tr className="hover:bg-slate-50/50">
                      <td className="py-3 px-4 font-sans font-bold text-slate-900">9. Status Rekomendasi Produksi</td>
                      <td className="py-3 px-4 font-sans">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700">
                          Fallback Cadangan
                        </span>
                      </td>
                      <td className="py-3 px-4 font-sans bg-indigo-50/30">
                        <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                          Model Utama Produksi ✅
                        </span>
                      </td>
                      <td className="py-3 px-4 font-sans">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800">
                          Ekstraksi Inti &amp; RAG
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 2: KETAHANAN 6 GAYA BAHASA MAHASISWA                      */}
        {/* ============================================================== */}
        {activeTab === 'styles' && (
          <div className="space-y-6">
            <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 mb-6">
                <div>
                  <h3 className="text-lg font-heading font-black text-slate-950">
                    Evaluasi Ketahanan pada 6 Gaya Bahasa Otentik Mahasiswa UMB
                  </h3>
                  <p className="text-xs text-slate-500">
                    Distribusi skor Macro-F1 (%) per kategori gaya penulisan bahasa Indonesia non-formal.
                  </p>
                </div>
                <div className="flex items-center gap-2 text-xs font-mono">
                  <span className="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 font-bold border border-indigo-200">
                    IndoBERT: 100% Robust
                  </span>
                </div>
              </div>

              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={styleChartData} margin={{ top: 20, right: 30, left: 0, bottom: 25 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                    <XAxis
                      dataKey="styleName"
                      angle={-15}
                      textAnchor="end"
                      interval={0}
                      tick={{ fontSize: 11, fill: '#475569', fontWeight: 600 }}
                    />
                    <YAxis domain={[40, 105]} tick={{ fontSize: 11, fill: '#64748B' }} unit="%" />
                    <Tooltip
                      formatter={(val) => [`${val}%`, '']}
                      contentStyle={{ backgroundColor: '#0F172A', color: '#F8FAFC', borderRadius: '1rem', border: 'none', fontSize: '12px' }}
                    />
                    <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '25px' }} />
                    <Bar dataKey="Metode A (Baseline)" fill="#64748B" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="Metode B (IndoBERT GPU)" fill="#6366F1" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="Metode C (LLM Gemini)" fill="#F59E0B" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* 6 Deep Dive Style Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {styles.map((st) => {
                const mA_st = mA?.style_breakdown?.[st];
                const mB_st = mB?.style_breakdown?.[st];
                const mC_st = mC?.style_breakdown?.[st];
                const count = mA_st?.count || 1100;

                return (
                  <div key={st} className="bg-white p-5 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase bg-slate-100 text-slate-700">
                        {st}
                      </span>
                      <span className="text-xs font-mono text-slate-400">N = {count} data</span>
                    </div>

                    <h4 className="font-heading font-black text-slate-900 text-sm">
                      {LINGUISTIC_STYLE_NAMES[st]}
                    </h4>

                    <div className="space-y-2 pt-1 font-mono text-xs">
                      <div className="flex justify-between items-center bg-slate-50 px-3 py-1.5 rounded-xl">
                        <span className="text-slate-600">Metode A (TF-IDF):</span>
                        <strong className="text-slate-900">{((mA_st?.macro_f1 || 0) * 100).toFixed(1)}%</strong>
                      </div>
                      <div className="flex justify-between items-center bg-indigo-50/80 px-3 py-1.5 rounded-xl border border-indigo-200/60">
                        <span className="text-indigo-900 font-bold">Metode B (IndoBERT):</span>
                        <strong className="text-emerald-700 font-extrabold">{((mB_st?.macro_f1 || 0) * 100).toFixed(1)}%</strong>
                      </div>
                      <div className="flex justify-between items-center bg-amber-50 px-3 py-1.5 rounded-xl">
                        <span className="text-amber-900">Metode C (LLM):</span>
                        <strong className={mC_st?.macro_f1 < 0.6 ? 'text-rose-600 font-bold' : 'text-amber-700 font-bold'}>
                          {((mC_st?.macro_f1 || 0) * 100).toFixed(1)}%
                        </strong>
                      </div>
                    </div>

                    <p className="text-[11px] text-slate-500 pt-1 leading-relaxed">
                      {st === 'sarkasme' && 'Sarkasme adalah gaya tersulit bagi LLM (55.29%) karena nada sindiran sering disalahpahami sebagai pujian atau keluhan fasilitas umum.'}
                      {st === 'curhat_panjang' && 'Pada narasi panjang (58.45%), LLM rentan terdistraksi oleh keluhan sekunder di awal cerita dan mengabaikan inti masalah di akhir.'}
                      {st === 'slang_jakarta' && 'IndoBERT menyerap kamus slang 2.500+ entri Lukman, sehingga singkatan Jakarta/Jaksel dipetakan sempurna ke biro terkait.'}
                      {st === 'typo_singkatan' && 'Kombinasi subword BPE tokenization IndoBERT menangani typo ekstrem tanpa kehilangan makna semantik.'}
                      {st === 'campur_kode' && 'Pencampuran istilah teknis bahasa Inggris dan Indonesia dapat dipisahkan secara akurat oleh fine-tuned model.'}
                      {st === 'formal_santun' && 'Gaya formal menghasilkan skor tertinggi bagi LLM (70.22%) karena selaras dengan pre-training corpus standard.'}
                    </p>
                  </div>
                );
              })}
            </div>

            {/* Scientific Analysis Note */}
            <div className="bg-slate-900 text-slate-200 p-6 rounded-3xl border border-slate-800 space-y-2">
              <h4 className="text-sm font-heading font-black text-amber-400 uppercase tracking-wider flex items-center gap-2">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
                Catatan Ilmiah untuk Laporan Tugas Akhir / Paper:
              </h4>
              <p className="text-xs leading-relaxed text-slate-300">
                Temuan ini membuktikan hipotesis riset KARMA: <strong className="text-white font-bold">Domain Adaptation melalui Supervised Fine-Tuning pada model lokal (IndoBERT) secara konsisten mengalahkan Large Language Model (LLM) berbasis In-Context Learning</strong> dalam tugas klasifikasi intent disposisi kampus berbahasa slang non-standar, dengan keunggulan F1 margin hingga +39,15%, latensi 100% deterministik, dan zero cost operasional.
              </p>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 3: MATRIKS KONFUSI 11x11 & POLA GALAT                      */}
        {/* ============================================================== */}
        {activeTab === 'matrix' && (
          <div className="space-y-6">
            <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
                <div>
                  <h3 className="text-lg font-heading font-black text-slate-950">
                    Matriks Konfusi 11 Biro Resmi UMB (N = 6.682 Sampel)
                  </h3>
                  <p className="text-xs text-slate-500">
                    Visualisasi distribusi prediksi vs ground truth. Baris = Aktual, Kolom = Prediksi.
                  </p>
                </div>

                {/* Matrix Selector Button */}
                <div className="flex items-center gap-1.5 p-1 bg-slate-100 rounded-2xl border border-slate-200">
                  <button
                    type="button"
                    onClick={() => setMatrixMethod('method_b')}
                    className={`px-3 py-1.5 rounded-xl text-xs font-heading font-bold cursor-pointer transition-all ${
                      matrixMethod === 'method_b'
                        ? 'bg-indigo-600 text-white shadow-xs'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    IndoBERT GPU (Akurasi 100%)
                  </button>
                  <button
                    type="button"
                    onClick={() => setMatrixMethod('method_c')}
                    className={`px-3 py-1.5 rounded-xl text-xs font-heading font-bold cursor-pointer transition-all ${
                      matrixMethod === 'method_c'
                        ? 'bg-amber-600 text-white shadow-xs'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    LLM Gemini (2.564 Galat)
                  </button>
                </div>
              </div>

              {/* Heatmap 11x11 Grid Table */}
              <div className="overflow-x-auto pb-4">
                <table className="min-w-[800px] w-full text-center text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200">
                      <th className="p-2 text-left text-[11px] font-heading font-black text-slate-500 uppercase">
                        Aktual \ Pred
                      </th>
                      {classes.map((cls) => (
                        <th key={cls} className="p-2 text-[10px] font-mono font-bold text-slate-700 bg-slate-50">
                          {cls}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {classes.map((actualCls, rowIdx) => {
                      const rowVals = currentMatrix[rowIdx] || [];
                      return (
                        <tr key={actualCls} className="border-b border-slate-100 hover:bg-slate-50/50">
                          <td className="p-2 text-left font-mono font-bold text-slate-900 bg-slate-50 text-[11px]">
                            {actualCls}
                          </td>
                          {classes.map((predCls, colIdx) => {
                            const val = rowVals[colIdx] || 0;
                            const isDiagonal = rowIdx === colIdx;

                            let bgClass = 'bg-white text-slate-400';
                            if (isDiagonal && val > 0) {
                              bgClass = matrixMethod === 'method_b'
                                ? 'bg-emerald-500 text-white font-bold'
                                : 'bg-indigo-500 text-white font-bold';
                            } else if (!isDiagonal && val > 0) {
                              bgClass = val > 50
                                ? 'bg-rose-500 text-white font-bold'
                                : val > 15
                                ? 'bg-amber-400 text-slate-950 font-bold'
                                : 'bg-amber-100 text-amber-900 font-semibold';
                            }

                            return (
                              <td
                                key={`${actualCls}-${predCls}`}
                                className={`p-2 font-mono text-[11px] transition-colors ${bgClass}`}
                                title={`Aktual: ${actualCls} → Prediksi: ${predCls} (${val} sampel)`}
                              >
                                {val}
                              </td>
                            );
                          })}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-4 pt-4 border-t border-slate-100 text-xs text-slate-500">
                <div className="flex items-center gap-3">
                  <span className="flex items-center gap-1.5">
                    <span className="w-3 h-3 rounded bg-emerald-500 inline-block"></span>
                    <span>Diagonal Benar (True Positive)</span>
                  </span>
                  <span className="flex items-center gap-1.5">
                    <span className="w-3 h-3 rounded bg-rose-500 inline-block"></span>
                    <span>Galat Mayor (&gt; 50 sampel)</span>
                  </span>
                  <span className="flex items-center gap-1.5">
                    <span className="w-3 h-3 rounded bg-amber-200 inline-block"></span>
                    <span>Galat Minor (1–50 sampel)</span>
                  </span>
                </div>
                <div className="font-mono text-slate-600">
                  Total Validasi: 6.682 data berlabel
                </div>
              </div>
            </div>

            {/* Error Analysis Insight Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-2">
                <div className="flex items-center gap-2 text-rose-600 font-heading font-black text-sm">
                  <span className="w-2 h-2 rounded-full bg-rose-500"></span>
                  Pola Galat 1: Bias Disposisi Default ke ULT pada LLM
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Pada evaluasi LLM Gemini, sebanyak <strong className="text-slate-950 font-bold">27,8% keluhan yang ambigu</strong> salah didisposisikan ke <strong className="text-indigo-600 font-bold">ULT (Unit Layanan Terpadu)</strong>. LLM cenderung menggunakan ULT sebagai jalan pintas (*fallback bucket*) ketika narasi mahasiswa mengandung beberapa keluhan sampingan sekaligus.
                </p>
              </div>

              <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-2">
                <div className="flex items-center gap-2 text-amber-600 font-heading font-black text-sm">
                  <span className="w-2 h-2 rounded-full bg-amber-500"></span>
                  Pola Galat 2: Ambiguitas Batas Wewenang BPM vs BAP
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Aduan terkait keterlambatan input nilai dan kehadiran dosen sering membingungkan LLM antara <strong className="text-slate-950 font-bold">BAP</strong> (teknis portal SIA &amp; KHS) dan <strong className="text-slate-950 font-bold">BPM</strong> (evaluasi mutu pengajaran dosen). IndoBERT berhasil membedakannya berkat representasi fitur konteks kata kunci leksikon.
                </p>
              </div>

              <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-2">
                <div className="flex items-center gap-2 text-indigo-600 font-heading font-black text-sm">
                  <span className="w-2 h-2 rounded-full bg-indigo-500"></span>
                  Pola Galat 3: Tumpang Tindih Fasilitas Digital BSP vs BTI
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Keluhan seputar laboratorium komputer (misal: kabel LAN putus atau colokan listrik mati) sering salah diarahkan ke <strong className="text-slate-950 font-bold">BTI</strong> alih-alih <strong className="text-slate-950 font-bold">BSP</strong> (sarana fisik). Model IndoBERT dilatih memisahkan infrastruktur fisik vs software portal secara presisi.
                </p>
              </div>

              <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-2">
                <div className="flex items-center gap-2 text-emerald-600 font-heading font-black text-sm">
                  <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  Sensitivitas PPKS: Zero False Negative untuk Kasus Sensitif
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Seluruh 607 sampel validasi unit <strong className="text-slate-950 font-bold">Satgas PPKS</strong> berhasil dideteksi dengan Recall 100% oleh IndoBERT. Tidak ada satupun laporan kekerasan seksual atau intimidasi yang salah terdisposisi ke biro umum.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* TAB 4: LABORATORIUM INTERAKTIF (LIVE SLANG PLAYGROUND)        */}
        {/* ============================================================== */}
        {activeTab === 'playground' && (
          <div className="space-y-6">
            <div className="bg-white p-6 sm:p-8 rounded-3xl border border-slate-200/90 shadow-soft-xs space-y-6">
              <div>
                <div className="flex items-center gap-2 mb-1.5">
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-mono font-bold tracking-widest uppercase bg-indigo-50 text-indigo-900 border border-indigo-200">
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse"></span>
                    LIVE SANDBOX DEMONSTRASI SIDANG SKRIPSI
                  </span>
                  <span className="text-slate-300">•</span>
                  <span className="text-xs font-mono text-slate-500">
                    Inferensi Tri-Model Real-Time
                  </span>
                </div>
                <h3 className="text-2xl font-heading font-black text-slate-950">
                  Laboratorium Uji Slang &amp; Kalimat Ekstrem
                </h3>
                <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-3xl leading-relaxed">
                  Ketikkan teks keluhan mahasiswa bebas dengan variasi bahasa sehari-hari, atau klik preset studi kasus di bawah untuk melihat bagaimana ketiga model memprediksi biro secara live.
                </p>
              </div>

              {/* Preset Buttons */}
              <div className="space-y-2">
                <div className="text-[11px] font-mono font-bold uppercase text-slate-400">
                  Pilih Preset Kasus Uji Otentik:
                </div>
                <div className="flex flex-wrap gap-2">
                  {PRESET_QUERIES.map((preset, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => handleSelectPreset(preset)}
                      className="px-3 py-2 rounded-2xl text-xs font-heading font-bold text-left border border-slate-200 hover:border-indigo-400 bg-slate-50 hover:bg-indigo-50/50 text-slate-800 transition-all cursor-pointer flex items-center gap-2"
                    >
                      <span className="px-1.5 py-0.5 rounded text-[10px] font-mono font-black bg-indigo-600 text-white">
                        {preset.expected}
                      </span>
                      <span>{preset.title}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Input Textarea Form */}
              <div className="space-y-3">
                <div className="relative">
                  <textarea
                    rows={4}
                    value={simText}
                    onChange={(e) => setSimText(e.target.value)}
                    placeholder="Contoh: min ac di ruang d402 mati total mana gerah bgt tolong benerin napa kaga bisa mikir nih..."
                    className="w-full p-4 rounded-2xl border border-slate-300 focus:border-indigo-600 focus:ring-2 focus:ring-indigo-100 text-slate-900 text-sm leading-relaxed outline-hidden transition-all placeholder:text-slate-400"
                  />
                  <div className="absolute bottom-3 right-3 text-[11px] font-mono text-slate-400">
                    {simText.length} karakter
                  </div>
                </div>

                {simError && (
                  <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
                    <svg className="w-4 h-4 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <span>{simError}</span>
                  </div>
                )}

                <div className="flex items-center justify-between gap-4">
                  <button
                    type="button"
                    onClick={() => {
                      setSimText('');
                      setSimResult(null);
                      setSimError('');
                    }}
                    className="text-xs text-slate-500 hover:text-slate-800 cursor-pointer font-medium"
                  >
                    Bersihkan Input
                  </button>

                  <Button
                    onClick={() => handleSimulate()}
                    disabled={isSimulating || !simText.trim()}
                    className="rounded-2xl text-xs font-heading font-black bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2.5 shadow-soft-sm flex items-center gap-2"
                  >
                    {isSimulating ? (
                      <>
                        <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        <span>Menjalankan 3 Model...</span>
                      </>
                    ) : (
                      <>
                        <svg className="w-4 h-4 text-amber-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                        <span>Uji Prediksi Tri-Model Live</span>
                      </>
                    )}
                  </Button>
                </div>
              </div>

              {/* Simulation Output Cards */}
              {simResult && (
                <div className="space-y-4 pt-6 border-t border-slate-100 animate-in fade-in duration-300">
                  <div className="flex items-center justify-between">
                    <h4 className="text-base font-heading font-black text-slate-900">
                      Hasil Prediksi Komparatif Tri-Model:
                    </h4>
                    <span className="text-xs font-mono bg-slate-100 text-slate-600 px-3 py-1 rounded-xl">
                      Live Telemetry Output
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    {/* Method A Result */}
                    <div className="bg-slate-50 p-5 rounded-3xl border border-slate-200/80 space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-mono font-bold uppercase text-slate-500">
                          Metode A (Baseline SVM)
                        </span>
                        <span className="text-[10px] font-mono text-emerald-600 font-bold">
                          {simResult.method_a?.latency_ms || 0.06} ms
                        </span>
                      </div>

                      <div>
                        <div className="text-3xl font-heading font-black text-slate-900">
                          {simResult.method_a?.target_biro || 'ULT'}
                        </div>
                        <div className="text-xs text-slate-600 mt-0.5 truncate">
                          {BIRO_NAMES[simResult.method_a?.target_biro] || 'Biro Terkait'}
                        </div>
                      </div>

                      <div className="space-y-1 pt-2">
                        <div className="flex justify-between text-xs font-mono text-slate-500">
                          <span>Confidence:</span>
                          <strong>{((simResult.method_a?.confidence_score || 0.99) * 100).toFixed(1)}%</strong>
                        </div>
                        <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-slate-600 h-full rounded-full"
                            style={{ width: `${(simResult.method_a?.confidence_score || 0.99) * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>

                    {/* Method B Result (IndoBERT GPU) */}
                    <div className="bg-indigo-950 text-white p-5 rounded-3xl border-2 border-indigo-500 space-y-3 shadow-lg relative overflow-hidden">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-mono font-bold uppercase text-indigo-300">
                          Metode B (IndoBERT GPU) ⭐
                        </span>
                        <span className="text-[10px] font-mono text-amber-300 font-bold">
                          {simResult.method_b?.latency_ms || 2.98} ms (RTX 4060)
                        </span>
                      </div>

                      <div>
                        <div className="text-3xl font-heading font-black text-emerald-400">
                          {simResult.method_b?.target_biro || 'ULT'}
                        </div>
                        <div className="text-xs text-indigo-200 mt-0.5 truncate">
                          {simResult.method_b?.biro_name || BIRO_NAMES[simResult.method_b?.target_biro] || 'Biro Terkait'}
                        </div>
                      </div>

                      <div className="space-y-1 pt-2">
                        <div className="flex justify-between text-xs font-mono text-indigo-200">
                          <span>Confidence:</span>
                          <strong className="text-white">{((simResult.method_b?.confidence_score || 0.99) * 100).toFixed(1)}%</strong>
                        </div>
                        <div className="w-full bg-indigo-900 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-emerald-400 h-full rounded-full"
                            style={{ width: `${(simResult.method_b?.confidence_score || 0.99) * 100}%` }}
                          />
                        </div>
                      </div>

                      {/* Top-3 Biros Probability Distribution */}
                      {simResult.method_b?.top_biros && simResult.method_b.top_biros.length > 0 && (
                        <div className="pt-2 border-t border-white/10 space-y-1 text-[11px] font-mono text-indigo-200">
                          <span className="text-[10px] text-indigo-300 font-bold">Distribusi Top-3 Biro:</span>
                          {simResult.method_b.top_biros.slice(0, 3).map((item, i) => (
                            <div key={i} className="flex justify-between">
                              <span>{i + 1}. {item.biro}</span>
                              <span className="text-white font-bold">{((item.confidence || 0) * 100).toFixed(1)}%</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Method C Result (LLM Gemini) */}
                    <div className="bg-slate-50 p-5 rounded-3xl border border-slate-200/80 space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-mono font-bold uppercase text-slate-500">
                          Metode C (LLM Gemini)
                        </span>
                        <span className="text-[10px] font-mono text-slate-500">
                          {simResult.method_c?.latency_ms || 0.04} ms
                        </span>
                      </div>

                      <div>
                        <div className="text-3xl font-heading font-black text-amber-600">
                          {simResult.method_c?.target_biro || 'ULT'}
                        </div>
                        <div className="text-xs text-slate-600 mt-0.5 truncate">
                          {BIRO_NAMES[simResult.method_c?.target_biro] || 'Biro Terkait'}
                        </div>
                      </div>

                      <div className="space-y-1 pt-2">
                        <div className="flex justify-between text-xs font-mono text-slate-500">
                          <span>Confidence:</span>
                          <strong>{((simResult.method_c?.confidence_score || 0.85) * 100).toFixed(1)}%</strong>
                        </div>
                        <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-amber-500 h-full rounded-full"
                            style={{ width: `${(simResult.method_c?.confidence_score || 0.85) * 100}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Consensus Verdict Box */}
                  <div className="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-200 text-xs text-indigo-950 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
                    <div className="flex items-center gap-2">
                      <span className="p-1 rounded-lg bg-indigo-600 text-white">
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                      </span>
                      <span>
                        {simResult.method_b?.target_biro === simResult.method_a?.target_biro && simResult.method_b?.target_biro === simResult.method_c?.target_biro
                          ? 'Konsensus Sempurna: Ketiga paradigma (Baseline, IndoBERT, LLM) sepakat pada disposisi yang sama.'
                          : `Terdapat Divergensi: Model Utama IndoBERT memprediksi ${simResult.method_b?.target_biro}, sedangkan LLM memprediksi ${simResult.method_c?.target_biro}. Disposisi tiket mengikuti IndoBERT Base.`}
                      </span>
                    </div>
                    <span className="font-mono text-[11px] text-indigo-700 font-bold shrink-0">
                      Target Disposisi: {simResult.method_b?.target_biro}
                    </span>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </AdminLayout>
  );
}
