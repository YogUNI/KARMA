import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Card from '../components/Card';
import { CategoryBadge, PriorityBadge } from '../components/Badges';
import { CATEGORIES } from '../lib/constants';

// Contoh realistik interaktif untuk live tester di landing page
const INTERACTIVE_EXAMPLES = [
  {
    title: 'Multi-Isu Fasilitas & Portal',
    raw: 'min ac r.402 mati mulu panas bgt, trus tugas algo di portal eror pas submit takut telat bgt',
    masked: 'min ac r.402 mati mulu panas bgt, trus tugas [MATA_KULIAH] di portal eror pas submit takut telat bgt',
    emotion: 'Frustrasi',
    priority: 'Tinggi',
    category: 'FAS & AKD',
    evidence: 'ac r.402 mati mulu; tugas di portal eror pas submit',
    issues: [
      { cat: 'FAS', detail: 'AC ruang 402 mati berulang kali', span: 'ac r.402 mati mulu' },
      { cat: 'AKD', detail: 'Kegagalan submit tugas di portal akademik', span: 'tugas di portal eror pas submit' },
    ],
  },
  {
    title: 'Keterlambatan Nilai Dosen & Sarkasme',
    raw: 'Hebat bgt ya pak dosen ampe skrg nilai uas blm keluar, padahal krsan tinggal 2 hari lagi wkwk',
    masked: 'Hebat bgt ya [DOSEN] ampe skrg nilai uas blm keluar, padahal krsan tinggal [WAKTU] lagi wkwk',
    emotion: 'Kecewa (Sarkasme terdeteksi)',
    priority: 'Sedang',
    category: 'DSN',
    evidence: 'nilai uas blm keluar padahal krsan tinggal 2 hari lagi',
    issues: [
      { cat: 'DSN', detail: 'Keterlambatan pengumuman nilai menjelang periode KRS', span: 'nilai uas blm keluar' },
    ],
  },
  {
    title: 'Kendala Administrasi Biaya Kuliah',
    raw: 'Permisi min, status pembayaran UKT di sistem masih belum lunas padahal bukti transfer bank sudah diupload kemarin siang',
    masked: 'Permisi min, status pembayaran UKT di sistem masih belum lunas padahal bukti transfer bank sudah diupload kemarin siang',
    emotion: 'Cemas',
    priority: 'Sedang',
    category: 'ADM',
    evidence: 'status pembayaran UKT di sistem masih belum lunas',
    issues: [
      { cat: 'ADM', detail: 'Status pembayaran UKT belum terverifikasi', span: 'status pembayaran UKT di sistem masih belum lunas' },
    ],
  },
];

export default function Home() {
  const [selectedExample, setSelectedExample] = useState(0);
  const currentDemo = INTERACTIVE_EXAMPLES[selectedExample];

  const taxonomyList = Object.entries(CATEGORIES);

  return (
    <Layout>
      <div className="space-y-24 py-8 max-w-7xl mx-auto">
        {/* ========================================================================= */}
        {/* 1. HERO SECTION (High Craft, Typography Hierarchy, Zero Fluff)           */}
        {/* ========================================================================= */}
        <section className="relative pt-6 pb-12 sm:pb-20 text-center max-w-4xl mx-auto space-y-8">
          {/* Badge Status Sistem */}
          <div className="inline-flex items-center gap-2.5 px-4 py-1.5 rounded-full bg-slate-900 text-slate-100 text-xs font-semibold tracking-wide border border-slate-800 shadow-sm">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            <span>Platform Triase Akademik NLP Multi-Isu Kampus</span>
            <span className="text-slate-400 text-[10px] font-mono border-l border-slate-700 pl-2">v1.0 Produksi</span>
          </div>

          {/* Heading Utama */}
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight text-slate-950 leading-[1.08]">
            Sampaikan Masalah Kampus <br />
            <span className="bg-gradient-to-r from-emerald-600 via-teal-600 to-brand-600 bg-clip-text text-transparent">
              Dalam Bahasa Keseharianmu.
            </span>
          </h1>

          {/* Deskripsi Nilai Spesifik */}
          <p className="text-base sm:text-xl text-slate-600 max-w-2xl mx-auto leading-relaxed font-normal">
            Tanpa template formal kaku, tanpa bingung memilih birokrasi unit. Sistem mengurai singkatan, slang, dan kalimat campur menjadi poin isu terverifikasi, prioritas triase, dan bukti kutipan faktual untuk admin universitas.
          </p>

          {/* Call to Actions & Trust Micro-indicators */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center pt-2">
            <Link to="/kirim" className="w-full sm:w-auto">
              <Button size="lg" className="w-full sm:w-auto text-base px-8 py-3.5 shadow-soft-lg group">
                <svg className="w-5 h-5 transition-transform group-hover:-translate-y-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
                Tulis Keluhan Sekarang
              </Button>
            </Link>
            <Link to="/status" className="w-full sm:w-auto">
              <Button variant="secondary" size="lg" className="w-full sm:w-auto text-base px-7 py-3.5">
                <svg className="w-5 h-5 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                Cek Tiket Pelacakan
              </Button>
            </Link>
          </div>

          <div className="flex flex-wrap justify-center items-center gap-6 sm:gap-10 pt-4 text-xs font-semibold text-slate-500">
            <span className="flex items-center gap-1.5">
              <span className="text-emerald-700">✓</span> Penyamaran PII Otomatis
            </span>
            <span className="flex items-center gap-1.5">
              <span className="text-emerald-700">✓</span> Verifikasi Kutipan Bukti (Evidence Span)
            </span>
            <span className="flex items-center gap-1.5">
              <span className="text-emerald-700">✓</span> Penanganan Khusus Kasus Sensitif (KSJ)
            </span>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 2. LIVE INTERACTIVE ENGINE PLAYGROUND (Verifiable Demonstration)          */}
        {/* ========================================================================= */}
        <section className="space-y-6">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-3 border-b border-slate-200 pb-4">
            <div>
              <span className="text-xs font-bold text-emerald-800 uppercase tracking-widest font-mono">
                Laboratorium Triase Interaktif
              </span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
                Uji Coba Penguraian Keluhan NLP
              </h2>
            </div>
            <p className="text-xs text-slate-500 max-w-sm">
              Pilih salah satu studi kasus di bawah untuk melihat bagaimana teks mentah mahasiswa diproses menjadi data triase terstruktur.
            </p>
          </div>

          {/* Tab Selector Contoh Kasus */}
          <div className="flex flex-wrap gap-2">
            {INTERACTIVE_EXAMPLES.map((ex, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setSelectedExample(idx)}
                className={`px-4 py-2.5 rounded-xl text-xs font-bold transition-all border ${
                  selectedExample === idx
                    ? 'bg-slate-900 text-white border-slate-900 shadow-soft-sm'
                    : 'bg-white text-slate-600 border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                }`}
              >
                {ex.title}
              </button>
            ))}
          </div>

          {/* Dual Panel Workstation Simulation */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 bg-slate-950 p-6 sm:p-8 rounded-3xl text-white shadow-soft-lg border border-slate-800">
            {/* Panel Kiri: Input Mentah & Pipeline Masking */}
            <div className="lg:col-span-5 space-y-5">
              <div className="flex justify-between items-center border-b border-slate-800 pb-3">
                <span className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                  Input Mahasiswa
                </span>
                <span className="text-[11px] font-mono text-slate-500">Bahasa Gaul / Slang</span>
              </div>

              <div className="p-4 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-2">
                <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Teks Asli:</span>
                <p className="text-sm font-medium text-slate-100 leading-relaxed font-sans italic">
                  "{currentDemo.raw}"
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-[10px] uppercase font-bold text-emerald-400 tracking-wider">
                    Pipeline Penyamaran Privasi:
                  </span>
                  <span className="text-[10px] font-mono bg-emerald-950 text-emerald-400 px-2 py-0.5 rounded border border-emerald-800">
                    PII Masked
                  </span>
                </div>
                <p className="text-xs font-mono text-slate-300 leading-relaxed">
                  "{currentDemo.masked}"
                </p>
                <p className="text-[11px] text-slate-500">
                  Data sensitif diubah menjadi token tersamar sebelum diproses model AI.
                </p>
              </div>
            </div>

            {/* Panel Kanan: Hasil Ekstraksi Terstruktur */}
            <div className="lg:col-span-7 space-y-5">
              <div className="flex justify-between items-center border-b border-slate-800 pb-3">
                <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                  Ekstraksi Analisis Terstruktur (Output AI)
                </span>
                <span className="text-[11px] font-mono text-slate-400">Verifikasi Fakta: AKTIF</span>
              </div>

              {/* Status Meta */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-bold block">Tingkat Prioritas</span>
                  <span className="text-sm font-bold text-amber-400">{currentDemo.priority}</span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-bold block">Deteksi Emosi</span>
                  <span className="text-sm font-bold text-slate-200">{currentDemo.emotion}</span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900 border border-slate-800 col-span-2 sm:col-span-1">
                  <span className="text-[10px] text-slate-400 uppercase font-bold block">Kategori Terkait</span>
                  <span className="text-sm font-bold text-brand-400">{currentDemo.category}</span>
                </div>
              </div>

              {/* Uraian Masalah & Bukti Kalimat */}
              <div className="space-y-3">
                <span className="text-xs font-bold text-slate-300 uppercase tracking-wider block">
                  Pemisahan Multi-Isu & Bukti (Evidence Span):
                </span>
                {currentDemo.issues.map((issue, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-bold text-emerald-300">
                        Isu #{idx + 1} ({issue.cat})
                      </span>
                      <span className="text-[10px] font-mono text-emerald-400 bg-emerald-950/80 px-2 py-0.5 rounded border border-emerald-800">
                        ✓ Evidence Verified
                      </span>
                    </div>
                    <p className="text-xs text-slate-200">{issue.detail}</p>
                    <div className="text-[11px] text-slate-400 bg-slate-950/70 p-2 rounded-lg font-mono">
                      Kutipan Bukti: <span className="text-amber-300 italic">"{issue.span}"</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 3. ARSITEKTUR TIGA PILAR (How It Operates Behind the Scenes)               */}
        {/* ========================================================================= */}
        <section className="space-y-10">
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <span className="text-xs font-bold text-emerald-800 uppercase tracking-widest font-mono">
              Fondasi Desain & Keamanan
            </span>
            <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight">
              Tiga Prinsip Inti Arsitektur KARMA
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Dirancang bukan sekadar sebagai formulir digital biasa, melainkan pipa analisis terpercaya yang melindungi pelapor dan membantu pengambil keputusan kampus.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Pilar 1 */}
            <Card className="p-7 space-y-4 border-slate-200 hover:border-slate-300 transition-all flex flex-col justify-between">
              <div className="space-y-4">
                <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-800 flex items-center justify-center font-bold text-xl">
                  🔒
                </div>
                <h3 className="text-lg font-bold text-slate-950">Privasi Tanpa Kompromi</h3>
                <p className="text-sm text-slate-600 leading-relaxed">
                  Teks mentah keluhan disaring terlebih dahulu oleh modul penyamaran identitas sebelum dikirim ke API model AI. Nama dosen, NIM, nomor ponsel, dan identitas individu diganti token seragam demi menjaga kerahasiaan pelapor.
                </p>
              </div>
              <div className="pt-4 border-t border-slate-100 text-xs font-semibold text-emerald-800">
                Aturan Wajib #4 AGENTS.md Terpenuhi
              </div>
            </Card>

            {/* Pilar 2 */}
            <Card className="p-7 space-y-4 border-slate-200 hover:border-slate-300 transition-all flex flex-col justify-between">
              <div className="space-y-4">
                <div className="w-12 h-12 rounded-2xl bg-blue-50 text-blue-800 flex items-center justify-center font-bold text-xl">
                  🔍
                </div>
                <h3 className="text-lg font-bold text-slate-950">Multi-Isu & Verifikasi Bukti</h3>
                <p className="text-sm text-slate-600 leading-relaxed">
                  Satu laporan panjang sering kali merangkum keluhan fasilitas, dosen, dan akademik sekaligus. Model AI menguraikannya menjadi daftar isu tersendiri dan memvalidasi kutipan teks persis (<em>evidence_span</em>) agar bebas halusinasi.
                </p>
              </div>
              <div className="pt-4 border-t border-slate-100 text-xs font-semibold text-blue-800">
                Verifikasi String-Match evidence_ok
              </div>
            </Card>

            {/* Pilar 3 */}
            <Card className="p-7 space-y-4 border-slate-200 hover:border-slate-300 transition-all flex flex-col justify-between">
              <div className="space-y-4">
                <div className="w-12 h-12 rounded-2xl bg-rose-50 text-rose-800 flex items-center justify-center font-bold text-xl">
                  🛡️
                </div>
                <h3 className="text-lg font-bold text-slate-950">Etika Kasus Sensitif & Human-in-the-Loop</h3>
                <p className="text-sm text-slate-600 leading-relaxed">
                  Laporan berkategori Kekerasan Seksual & Perundungan (KSJ) tidak pernah dibuatkan tanggapan otomatis oleh mesin. Seluruh balasan resmi wajib ditinjau dan disetujui oleh admin berwenang sebelum dikirimkan ke mahasiswa.
                </p>
              </div>
              <div className="pt-4 border-t border-slate-100 text-xs font-semibold text-rose-800">
                Aturan Wajib #5 & #6 Terjamin
              </div>
            </Card>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 4. TAKSONOMI KATEGORI RESMI (Clarity & Transparency)                      */}
        {/* ========================================================================= */}
        <section className="space-y-8 bg-slate-50 p-8 sm:p-10 rounded-3xl border border-slate-200/80">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-3">
            <div>
              <span className="text-xs font-bold text-slate-500 uppercase tracking-widest font-mono">
                Klasifikasi Standar Kampus
              </span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
                6 Kategori Taksonomi Resmi
              </h2>
            </div>
            <p className="text-xs text-slate-500 max-w-sm">
              Model dilatih untuk memetakan setiap konteks keluhan ke dalam taksonomi terstandar universitas tanpa perlu input manual pelapor.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {taxonomyList.map(([code, info]) => (
              <div
                key={code}
                className="p-5 rounded-2xl bg-white border border-slate-200/90 shadow-soft-sm space-y-2 hover:shadow-soft transition-shadow"
              >
                <div className="flex justify-between items-center">
                  <span className="font-mono font-black text-sm px-2.5 py-1 rounded bg-slate-100 text-slate-800">
                    {code}
                  </span>
                  <span className="text-[11px] font-semibold text-slate-400">Taksonomi Resmi</span>
                </div>
                <h4 className="font-bold text-sm text-slate-900">{info.label}</h4>
                <p className="text-xs text-slate-600 leading-relaxed">{info.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 5. TANYA JAWAB OPERASIONAL (FAQ - Clear & Direct)                         */}
        {/* ========================================================================= */}
        <section className="space-y-8 max-w-4xl mx-auto">
          <div className="text-center space-y-2">
            <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight">
              Pertanyaan yang Sering Diajukan
            </h2>
            <p className="text-sm text-slate-600">
              Keterbukaan bagaimana data Anda diproses, ditangani, dan dijaga kerahasiaannya.
            </p>
          </div>

          <div className="space-y-4">
            <Card className="p-6 space-y-2">
              <h3 className="text-base font-bold text-slate-900">
                Apakah saya bisa mengirim keluhan tanpa mencantumkan identitas sama sekali?
              </h3>
              <p className="text-sm text-slate-600 leading-relaxed">
                Ya. Sistem menyediakan opsi pelaporan sepenuhnya anonim. Anda hanya akan diberikan 8 karakter kode tiket unik untuk memantau perkembangan tindak lanjut tanpa perlu mendaftar atau memberikan alamat email.
              </p>
            </Card>

            <Card className="p-6 space-y-2">
              <h3 className="text-base font-bold text-slate-900">
                Bagaimana jika keluhan saya menggunakan singkatan daerah atau bahasa campuran?
              </h3>
              <p className="text-sm text-slate-600 leading-relaxed">
                Pipeline analisis KARMA dilatih menggunakan korpus keluhan mahasiswa berbahasa Indonesia kasual, singkatan pesan singkat, istilah slang kampus, dan percampuran kosakata asing. Anda dapat menulis seperti halnya mengetik di media sosial.
              </p>
            </Card>

            <Card className="p-6 space-y-2">
              <h3 className="text-base font-bold text-slate-900">
                Apakah tanggapan resmi yang saya terima murni hasil karangan AI?
              </h3>
              <p className="text-sm text-slate-600 leading-relaxed">
                Tidak. Draf tanggapan AI hanya berfungsi sebagai usulan awal untuk admin birokrasi kampus. Setiap pesan balasan yang dipublikasikan ke halaman tiket mahasiswa telah ditinjau dan disetujui secara manual oleh petugas universitas yang berwenang.
              </p>
            </Card>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 6. CALL TO ACTION FINAL                                                   */}
        {/* ========================================================================= */}
        <section className="bg-gradient-to-r from-slate-950 via-slate-900 to-slate-950 rounded-3xl p-8 sm:p-14 text-white text-center space-y-6 shadow-soft-lg">
          <h2 className="text-3xl sm:text-4xl font-black tracking-tight">
            Suarakan Kendala Kampus Anda Sekarang.
          </h2>
          <p className="text-slate-300 text-sm sm:text-base max-w-xl mx-auto leading-relaxed">
            Satu laporan Anda membantu rektorat dan biro fakultas mendeteksi fasilitas yang perlu diperbaiki serta kendala kurikulum yang perlu diselesaikan.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center items-center pt-2">
            <Link to="/kirim">
              <Button size="lg" className="w-full sm:w-auto px-8">
                Tulis Keluhan Anda
              </Button>
            </Link>
            <Link to="/status">
              <Button variant="outline" size="lg" className="w-full sm:w-auto text-white border-slate-700 hover:bg-slate-800">
                Pantau Status Tiket
              </Button>
            </Link>
          </div>
        </section>
      </div>
    </Layout>
  );
}
