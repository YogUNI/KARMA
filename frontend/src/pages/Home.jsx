import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { CATEGORIES } from '../lib/constants';

// Teks tampilan per kategori (hanya copy UI, tidak mengubah kontrak taksonomi)
// Teks tampilan per kategori diselaraskan dengan biro resmi Universitas Mercu Buana (UMB)
const NOTE_STYLE = {
  AKD: { bg: 'bg-sky-100', pin: 'bg-sky-500', rot: '-rotate-2', text: 'KRS di SIA/SSO error, jadwal bentrok, input nilai dosen via BAP (Biro Administrasi Pembelajaran).' },
  DSN: { bg: 'bg-violet-100', pin: 'bg-violet-500', rot: 'rotate-1', text: 'Dosen pengampu berhalangan hadir, kendala materi e-learning via BOP (Biro Operasional Perkuliahan).' },
  FAS: { bg: 'bg-amber-100', pin: 'bg-amber-500', rot: 'rotate-2', text: 'AC ruang kelas mati, proyektor Gedung Tower, fasilitas parkir via BSP (Biro Sarana dan Prasarana).' },
  KEU: { bg: 'bg-emerald-100', pin: 'bg-emerald-500', rot: '-rotate-1', text: 'Validasi virtual account UKT, cicilan, dan tagihan kuliah via BAK (Biro Administrasi Keuangan).' },
  ADM: { bg: 'bg-cyan-100', pin: 'bg-cyan-500', rot: 'rotate-1', text: 'Legalitas berkas ijazah, surat riset, layanan perpustakaan, akun email & WiFi kampus via BTI.' },
  KMH: { bg: 'bg-orange-100', pin: 'bg-orange-500', rot: '-rotate-2', text: 'Pengajuan proposal Ormawa/UKM via BIRMAWA, inkubator bisnis mahasiswa via BIROKWH.' },
  LNN: { bg: 'bg-slate-100', pin: 'bg-slate-500', rot: 'rotate-2', text: 'Aspirasi umum civitas akademika UMB Meruya, Menteng, & Pejaten yang membutuhkan tindak lanjut.' },
};

const STEPS = [
  {
    title: 'Tulis apa adanya',
    text: 'Gunakan bahasa sehari-hari mahasiswa UMB, singkatan, atau campur istilah teknis. Satu pesan bisa memuat kendala di beberapa gedung/biro sekaligus.',
    dot: 'bg-amber-400',
  },
  {
    title: 'Identitas disamarkan otomatis',
    text: 'Nama, NIM UMB, nomor HP, dan email diganti token lokal sebelum diproses. Privasimu terlindungi 100% dan kamu bisa lapor tanpa nama.',
    dot: 'bg-sky-400',
  },
  {
    title: 'Disalurkan ke biro terkait',
    text: 'Laporan dikelompokkan secara cerdas lalu ditelaah petugas biro UMB (BAP, BOP, BSP, BAK, BIRMAWA, BTI). Tidak ada balasan terkirim tanpa persetujuan manusia.',
    dot: 'bg-violet-400',
  },
  {
    title: 'Pantau via kode tiket',
    text: 'Simpan 8 digit kode tiketmu. Cek progres tindak lanjut dari biro kampus UMB kapan saja tanpa perlu login akun SIA/SSO.',
    dot: 'bg-emerald-400',
  },
];

const FAQS = [
  {
    q: 'Apakah wajib mencantumkan NIM atau nama mahasiswa UMB?',
    a: 'Sama sekali tidak wajib. Mode anonim aktif secara default. Cukup simpan 8 digit kode tiket untuk mengecek tindak lanjut biro kampus.',
  },
  {
    q: 'Boleh menggunakan bahasa santai atau slang mahasiswa UMB?',
    a: 'Boleh banget! Model NLP KARMA memahami singkatan anak kampus ("dospem", "krs", "smt", "bap", "bop", "tu", "bsp"), typo, maupun gaya bahasa curhat informal.',
  },
  {
    q: 'Bagaimana jika laporan saya mencakup AC rusak dan nilai SIA UMB sekaligus?',
    a: 'Tulis saja semuanya langsung! Model NLP kami mengekstrak multi-kategori sehingga aduan fasilitas dialirkan ke BSP (Sarpras) dan aduan nilai dialirkan ke BAP (Pembelajaran).',
  },
  {
    q: 'Apakah balasan yang saya terima berasal dari bot AI?',
    a: 'Draf respons disiapkan berbasis konteks aturan kampus UMB, namun SELURUH tanggapan wajib diperiksa dan disetujui staf atau petugas biro UMB sebelum dikirim.',
  },
];

function HeroVisual() {
  return (
    <div className="relative mx-auto w-full max-w-[340px] sm:max-w-[380px] pt-6 pb-2">
      {/* Sticky Note 1: Keluhan Nyata Mahasiswa UMB Meruya (Mading Memo Kuning dengan Interaksi Pegas) */}
      <div className="group absolute -left-6 sm:-left-12 -top-2 z-20 w-38 sm:w-44 p-3 sm:p-3.5 bg-amber-200 text-slate-900 rounded-sm shadow-[0_8px_20px_rgba(0,0,0,0.08)] -rotate-6 border-t-4 border-amber-300 transition-all duration-300 ease-out hover:rotate-0 hover:scale-105 hover:shadow-xl cursor-default">
        <div className="w-2.5 h-2.5 rounded-full bg-rose-500 mx-auto -mt-4 mb-2 shadow-xs ring-1 ring-white"></div>
        <div className="flex items-center justify-between">
          <p className="font-mono text-[9px] font-bold text-amber-900 uppercase tracking-wider">#BSP_SARPRAS</p>
          <span className="text-[8px] font-semibold text-amber-800 bg-amber-300/60 px-1 rounded">Meruya</span>
        </div>
        <p className="font-heading font-extrabold text-xs text-slate-900 leading-snug mt-1">
          "AC ruang D-202 Kampus Meruya mati total pas kuliah siang..."
        </p>
      </div>

      {/* Sticky Note 2: Keluhan Akademik SIA UMB (Mading Memo Biru dengan Interaksi Pegas) */}
      <div className="group absolute -right-4 sm:-right-8 top-28 z-20 w-38 sm:w-44 p-3 sm:p-3.5 bg-sky-200 text-slate-900 rounded-sm shadow-[0_8px_20px_rgba(0,0,0,0.08)] rotate-6 border-t-4 border-sky-300 transition-all duration-300 ease-out hover:rotate-0 hover:scale-105 hover:shadow-xl cursor-default">
        <div className="w-2.5 h-2.5 rounded-full bg-brand-900 mx-auto -mt-4 mb-2 shadow-xs ring-1 ring-white"></div>
        <div className="flex items-center justify-between">
          <p className="font-mono text-[9px] font-bold text-sky-900 uppercase tracking-wider">#BAP_PEMBELAJARAN</p>
          <span className="text-[8px] font-semibold text-sky-800 bg-sky-300/60 px-1 rounded">SIA/SSO</span>
        </div>
        <p className="font-heading font-extrabold text-xs text-slate-900 leading-snug mt-1">
          "KRS error terus pas war matkul, jadwal bentrok di portal"
        </p>
      </div>

      {/* Floating Badge: Perlindungan Identitas PII */}
      <div className="absolute -left-4 sm:-left-8 bottom-8 z-20 bg-white/95 backdrop-blur-md rounded-2xl p-3 border border-slate-200/90 shadow-[0_10px_25px_rgba(15,23,42,0.1)] flex items-center gap-3 transition-transform duration-300 hover:scale-105">
        <div className="w-8 h-8 rounded-xl bg-emerald-100 border border-emerald-200 flex items-center justify-center text-emerald-800 shrink-0 shadow-2xs">
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
          </svg>
        </div>
        <div>
          <p className="text-[11px] font-heading font-extrabold text-slate-900 leading-tight">Privasi Mahasiswa Aman</p>
          <p className="text-[9px] text-slate-500 font-medium">NIM UMB & Nama Disaring Otomatis</p>
        </div>
      </div>

      {/* Mockup Smartphone Interaktif */}
      <div className="relative rounded-[2.5rem] bg-gradient-to-b from-brand-950 via-slate-900 to-brand-950 p-3 shadow-[0_20px_50px_rgba(15,23,42,0.25)] border border-slate-800">
        {/* Notch / Speaker */}
        <div className="rounded-[2rem] bg-white overflow-hidden border border-slate-200/60 shadow-inner">
          <div className="h-6 bg-slate-100 flex justify-center items-center gap-1.5 border-b border-slate-200/80">
            <span className="w-2 h-2 rounded-full bg-slate-300"></span>
            <span className="w-10 h-1.5 rounded-full bg-slate-300"></span>
          </div>

          {/* Konten Layar HP */}
          <div className="p-4 sm:p-4.5 space-y-3.5 bg-slate-50/60">
            {/* Header Mini */}
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono font-bold tracking-wider text-slate-400 uppercase">
                Status Berkas UMB
              </span>
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-100 border border-emerald-200 text-emerald-800 text-[9px] font-semibold">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                Diverifikasi Biro
              </span>
            </div>

            {/* Kartu Tiket Mini */}
            <div className="rounded-xl bg-gradient-to-br from-brand-950 to-brand-900 text-white p-3.5 shadow-sm space-y-1">
              <div className="flex justify-between items-center text-[10px] text-brand-200 font-medium">
                <span>KODE TIKET ASPIRASI</span>
                <span className="text-amber-300 font-mono text-[9px]">UMB-SECURE</span>
              </div>
              <p className="font-mono font-extrabold text-base tracking-widest text-amber-300">
                B4N8K19L
              </p>
            </div>

            {/* Stepper Progres Mini */}
            <div className="space-y-2 py-1 px-1">
              {[
                { label: 'Aspirasi Masuk & Disaring PII', state: 'done' },
                { label: 'Disposisi BSP (Sarpras Meruya)', state: 'current' },
                { label: 'Tindak Lanjut Teknisi Lapangan', state: 'pending' },
              ].map((step, idx) => (
                <div key={idx} className="flex items-center gap-2.5 text-[11px]">
                  {step.state === 'done' ? (
                    <span className="w-4 h-4 rounded-full bg-emerald-500 text-white flex items-center justify-center text-[9px] font-bold">
                      ✓
                    </span>
                  ) : step.state === 'current' ? (
                    <span className="w-4 h-4 rounded-full bg-amber-400 ring-4 ring-amber-100 flex items-center justify-center text-[9px] font-bold text-brand-950">
                      •
                    </span>
                  ) : (
                    <span className="w-4 h-4 rounded-full bg-slate-200 border border-slate-300"></span>
                  )}
                  <span className={step.state === 'pending' ? 'text-slate-400 text-[10px]' : 'text-slate-800 font-medium text-[10px]'}>
                    {step.label}
                  </span>
                </div>
              ))}
            </div>

            {/* Balasan Resmi Box */}
            <div className="rounded-xl bg-white border border-slate-200/80 p-3 shadow-2xs space-y-1">
              <div className="flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-brand-900"></span>
                <p className="text-[10px] font-heading font-bold text-brand-950">
                  Respons BSP (Sarana &amp; Prasarana)
                </p>
              </div>
              <p className="text-[10px] text-slate-600 leading-relaxed">
                "Teknisi maintenance AC sudah dijadwalkan inspeksi unit ruang D-202 pada jeda kuliah pukul 12.30 WIB."
              </p>
            </div>
          </div>
        </div>
      </div>
      <p className="mt-3 text-center text-[11px] font-medium text-slate-500">
        Pelacakan transparan biro kampus tanpa login SIA/SSO
      </p>
    </div>
  );
}

export default function Home() {
  const [openFaq, setOpenFaq] = useState(0);
  const notes = Object.values(CATEGORIES).filter((c) => !c.sensitive);

  return (
    <Layout>
      {/* ================= HERO & TOP NAVBAR BACKDROP ================= */}
      <section id="hero" className="relative overflow-hidden bg-slate-900 scroll-mt-24 -mt-20 sm:-mt-24 pt-24 sm:pt-28">
        {/* Foto Gedung Asli UMB sebagai Latar Belakang Penuh: Menutupi Seluruh Hero tanpa Garis Kotak Kaku */}
        <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
          <img
            src="/images/umb_kampus_asli.jpg"
            alt="Latar Belakang Kampus Universitas Mercu Buana"
            className="w-full h-full object-cover object-[center_35%] lg:object-[60%_30%] opacity-85 select-none"
            style={{
              // Seamless gradient mask: lembut memudar ke kiri agar menyatu dengan teks tanpa garis pinggir kaku
              maskImage: 'linear-gradient(to right, transparent 0%, rgba(0,0,0,0.15) 20%, rgba(0,0,0,0.7) 45%, black 65%)',
              WebkitMaskImage: 'linear-gradient(to right, transparent 0%, rgba(0,0,0,0.15) 20%, rgba(0,0,0,0.7) 45%, black 65%)',
            }}
          />
          {/* Overlay gradasi terpadu: Menyatu mulus dari putih cerah di area teks kiri ke transparan di area gedung kanan */}
          <div className="absolute inset-0 bg-gradient-to-r from-white via-white/80 via-40% to-transparent"></div>
          <div className="absolute inset-0 bg-gradient-to-b from-white/70 via-transparent via-20% to-white"></div>
        </div>

        {/* Dekorasi Grid Blueprint Kampus */}
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(#94a3b8_1px,transparent_1px)] [background-size:24px_24px] opacity-20"></div>
        <div className="pointer-events-none absolute -top-12 -right-12 w-96 h-96 rounded-full bg-amber-300/15 blur-3xl"></div>
        <div className="pointer-events-none absolute top-32 -left-20 w-80 h-80 rounded-full bg-sky-300/15 blur-3xl"></div>

        <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-3 pb-16 sm:pt-5 sm:pb-20 grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-8 items-center">
          {/* Kolom Kiri: Pesan & CTA */}
          <div className="lg:col-span-7 space-y-5">
            {/* Pill Eyebrow Resmi UMB */}
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/90 border border-slate-200/90 shadow-2xs backdrop-blur-sm">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
              </span>
              <span className="font-heading font-bold text-xs text-brand-950 tracking-tight">
                Portal Aspirasi Mahasiswa • Universitas Mercu Buana
              </span>
            </div>

            {/* Headline Utama */}
            <h1 className="font-heading text-4xl sm:text-5xl lg:text-[3.5rem] font-extrabold tracking-tight text-brand-950 leading-[1.18] flex flex-col items-start gap-1 sm:gap-1.5">
              <span>Mercu Buana bisa lebih baik,</span>
              <span className="relative inline-block whitespace-nowrap -ml-2 sm:-ml-3">
                <span className="relative z-10 px-2 sm:px-3 py-0.5 text-brand-950 inline-block">
                  kalau kamu bersuara.
                </span>
                <span className="absolute inset-0 bg-amber-300 rounded-xl sm:rounded-2xl -z-0 shadow-xs"></span>
              </span>
            </h1>

            {/* Paragraf Pengantar Kontekstual UMB */}
            <p className="text-base sm:text-lg text-slate-700 leading-relaxed max-w-xl font-normal">
              AC kelas Meruya mati, kendala KRS di portal SIA BAP, jadwal bentrok di BOP, atau validasi UKT BAK belum beres? Sampaikan langsung dengan bahasa santaimu. KARMA merapikan keluhan, menyamarkan identitasmu, dan mendisposisikannya ke biro UMB terkait.
            </p>

            {/* Tombol CTA Berpasangan */}
            <div className="flex flex-col sm:flex-row gap-3.5 pt-1">
              <Link
                to="/kirim"
                className="inline-flex justify-center items-center gap-2.5 px-6 py-3.5 rounded-xl bg-brand-900 hover:bg-brand-950 text-white font-heading font-bold text-sm transition-all duration-200 shadow-soft-md hover:shadow-soft-lg hover:-translate-y-0.5 group"
              >
                <span>Tulis Aspirasi Mahasiswa</span>
                <svg
                  className="w-4 h-4 text-amber-300 transition-transform duration-200 group-hover:translate-x-1"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth="2.5"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </Link>
              <Link
                to="/status"
                className="inline-flex justify-center items-center px-6 py-3.5 rounded-xl bg-white hover:bg-slate-50 text-slate-800 font-heading font-bold text-sm transition-all duration-200 border border-slate-300/90 shadow-2xs hover:shadow-xs"
              >
                Cek Kode Tiket UMB
              </Link>
            </div>

            {/* Baris Chip Contoh Cepat (Opsi B: Human-Crafted Horizontal Pills Berbasis Masalah Nyata UMB) */}
            <div className="pt-2">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-[11px] font-heading font-extrabold uppercase tracking-wider text-slate-400 shrink-0">
                  Aspirasi Umum:
                </span>
                {[
                  { text: 'AC ruang D-202 Meruya mati pas perkuliahan', tag: 'BSP (Sarpras)', bg: 'bg-amber-50 hover:bg-amber-100 text-amber-900 border-amber-200/90' },
                  { text: 'KRS error di portal SIA UMB jadwal bentrok', tag: 'BAP (Akademik)', bg: 'bg-sky-50 hover:bg-sky-100 text-sky-900 border-sky-200/90' },
                  { text: 'Validasi bayar UKT virtual account BAK belum update', tag: 'BAK (Keuangan)', bg: 'bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border-emerald-200/90' },
                ].map((item, idx) => (
                  <Link
                    key={idx}
                    to="/kirim"
                    state={{ prefillText: item.text }}
                    className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full border text-xs font-medium transition-all duration-200 shadow-2xs hover:shadow-xs hover:-translate-y-0.5 group ${item.bg}`}
                    title="Klik untuk langsung coba menulis aspirasi ini di formulir"
                  >
                    <span className="w-1.5 h-1.5 rounded-full bg-current opacity-70 group-hover:scale-125 transition-transform" />
                    <span className="font-semibold text-slate-800">"{item.text}"</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.2 rounded-md bg-white/80 border border-black/5 opacity-80">
                      {item.tag}
                    </span>
                  </Link>
                ))}
              </div>
            </div>

            {/* Unified Trust Bar (Menyatu Rapi, Bukan Kotak Terpisah yang Kaku) */}
            <div className="pt-1">
              <div className="p-3 sm:p-3.5 rounded-2xl bg-white/85 border border-slate-200/80 shadow-soft-xs backdrop-blur-sm grid grid-cols-2 sm:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-slate-100 gap-y-2 sm:gap-y-0">
                {[
                  { title: 'Bisa Anonim', desc: 'Identitas terlindungi', icon: 'M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z' },
                  { title: 'Tanpa Akun', desc: 'Cukup 8 kode tiket', icon: 'M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z' },
                  { title: 'Bahasa Bebas', desc: 'Slang & typo dipahami', icon: 'M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z' },
                  { title: 'Pasti Ditinjau', desc: 'Diverifikasi biro kampus', icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z' },
                ].map((item, i) => (
                  <div key={item.title} className={`flex items-center gap-2.5 ${i > 0 ? 'sm:pl-3.5' : ''} ${i % 2 === 1 ? 'pl-3 sm:pl-3.5' : ''}`}>
                    <div className="w-7 h-7 rounded-lg bg-amber-50 border border-amber-200/70 flex items-center justify-center text-brand-950 shrink-0">
                      <svg className="w-3.5 h-3.5 text-brand-900" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.2">
                        <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
                      </svg>
                    </div>
                    <div>
                      <p className="font-heading font-bold text-xs text-brand-950 leading-none">{item.title}</p>
                      <p className="text-[10px] text-slate-500 mt-1 leading-none font-medium">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Kolom Kanan: Visual Mockup Dinamis */}
          <div className="lg:col-span-5">
            <HeroVisual />
          </div>
        </div>
      </section>

      {/* ================= MADING KATEGORI ================= */}
      <section id="klaster" className="bg-[#f3ede2] border-y border-[#e6dccb] scroll-mt-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-20 space-y-10">
          <div className="max-w-2xl">
            <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#e6dccb] text-[#5c4a32] text-[11px] font-mono font-bold uppercase tracking-wider mb-2">
              Disposisi Unit & Biro Kampus UMB
            </div>
            <h2 className="font-heading text-3xl sm:text-4xl font-extrabold text-brand-950 tracking-tight">
              Mading aspirasi & disposisi biro UMB
            </h2>
            <p className="mt-2 text-sm sm:text-base text-slate-700">
              Mahasiswa cukup bercerita bebas. Triase NLP KARMA yang mengelompokkan dan meneruskannya ke biro penanggung jawab resmi (BAP, BOP, BSP, BIRMAWA, BAK, BTI UMB).
            </p>
          </div>

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
            {notes.map((cat) => {
              const s = NOTE_STYLE[cat.code] || NOTE_STYLE.LNN;
              return (
                <div
                  key={cat.code}
                  className={`relative p-4 sm:p-5 ${s.bg} ${s.rot} shadow-soft-md motion-safe:transition-transform motion-safe:hover:rotate-0 motion-safe:hover:-translate-y-1`}
                >
                  <span className={`absolute -top-2 left-1/2 -translate-x-1/2 w-4 h-4 rounded-full ${s.pin} ring-2 ring-white shadow`}></span>
                  <p className="font-mono text-[11px] font-bold text-slate-600">{cat.code}</p>
                  <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900 mt-1">{cat.label}</h3>
                  <p className="text-xs text-slate-700 mt-2 leading-relaxed">{s.text}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ================= GALERI FOTO FASILITAS & BIRO KAMPUS UMB ================= */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
          <div>
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-brand-50 border border-brand-200/80 text-brand-900 text-xs font-semibold mb-2">
              <span className="w-1.5 h-1.5 rounded-full bg-brand-900"></span>
              Fasilitas & Layanan Civitas Akademika
            </div>
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold text-brand-950 tracking-tight">
              Koneksi Nyata ke Lingkungan Universitas Mercu Buana
            </h2>
            <p className="mt-2 text-sm text-slate-600 max-w-2xl leading-relaxed">
              Setiap laporan yang kamu kirimkan melalui KARMA terhubung langsung ke unit operasional di Kampus Meruya &amp; Menteng, mulai dari loket BAP/BOP, posko teknis BSP, loket BAK, hingga layanan BIRMAWA.
            </p>
          </div>
          <div className="shrink-0">
            <span className="text-xs font-mono font-bold text-slate-500 bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200 inline-block">
              UMB MERUYA • MENTENG • PEJATEN
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Card 1: Kampus Utama Meruya */}
          <div className="group rounded-2xl bg-white border border-slate-200/90 overflow-hidden shadow-soft-sm hover:shadow-soft-md transition-all duration-300">
            <div className="relative aspect-video overflow-hidden bg-slate-100">
              <img
                src="/images/umb_kampus_asli.jpg"
                alt="Gedung Kampus Utama Universitas Mercu Buana Jakarta Meruya"
                className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                loading="lazy"
              />
              <span className="absolute top-3 left-3 bg-brand-950/80 backdrop-blur-md text-amber-300 font-mono text-[10px] font-bold px-2 py-0.5 rounded border border-white/10 uppercase tracking-wider">
                Kampus Meruya
              </span>
            </div>
            <div className="p-4 sm:p-5 space-y-1.5">
              <h3 className="font-heading font-bold text-base text-slate-900 group-hover:text-brand-900 transition-colors">
                Gedung Utama &amp; Kawasan Kampus
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Pusat kegiatan civitas akademika Universitas Mercu Buana di Meruya Selatan, Jakarta Barat. Sentra koordinasi fasilitas umum, koridor perkuliahan, dan keamanan kampus.
              </p>
            </div>
          </div>

          {/* Card 2: Loket Pelayanan & Sirkulasi Kampus */}
          <div className="group rounded-2xl bg-white border border-slate-200/90 overflow-hidden shadow-soft-sm hover:shadow-soft-md transition-all duration-300">
            <div className="relative aspect-video overflow-hidden bg-slate-100">
              <img
                src="/images/umb_loket_asli.jpg"
                alt="Lobby dan Loket Pelayanan Sirkulasi Terpadu UMB"
                className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                loading="lazy"
              />
              <span className="absolute top-3 left-3 bg-brand-950/80 backdrop-blur-md text-sky-300 font-mono text-[10px] font-bold px-2 py-0.5 rounded border border-white/10 uppercase tracking-wider">
                Loket Pelayanan Terpadu
              </span>
            </div>
            <div className="p-4 sm:p-5 space-y-1.5">
              <h3 className="font-heading font-bold text-base text-slate-900 group-hover:text-brand-900 transition-colors">
                Layanan Administrasi &amp; Sirkulasi
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Area loket pelayanan mahasiswa, perpustakaan pusat Gedung Menara Tower, loket BAP, dan BAK. Tempat verifikasi berkas fisik dan penyelesaian kendala mahasiswa.
              </p>
            </div>
          </div>

          {/* Card 3: Ruang Kelas & Sarana Perkuliahan */}
          <div className="group rounded-2xl bg-white border border-slate-200/90 overflow-hidden shadow-soft-sm hover:shadow-soft-md transition-all duration-300">
            <div className="relative aspect-video overflow-hidden bg-slate-100">
              <img
                src="/images/umb_kelas_asli.png"
                alt="Ruang Perkuliahan Interaktif dan Sarana Belajar Mahasiswa UMB"
                className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                loading="lazy"
              />
              <span className="absolute top-3 left-3 bg-brand-950/80 backdrop-blur-md text-emerald-300 font-mono text-[10px] font-bold px-2 py-0.5 rounded border border-white/10 uppercase tracking-wider">
                Fasilitas Belajar
              </span>
            </div>
            <div className="p-4 sm:p-5 space-y-1.5">
              <h3 className="font-heading font-bold text-base text-slate-900 group-hover:text-brand-900 transition-colors">
                Ruang Perkuliahan &amp; Sarana Kelas
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Fasilitas ruang kuliah interaktif ber-AC, proyektor multimedia, dan sarana belajar. Area utama pemantauan aduan sarpras perkuliahan dan kenyamanan belajar mahasiswa.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* ================= ALUR (TIMELINE) ================= */}
      <section id="cara-kerja" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24 scroll-mt-20">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
          <div className="lg:col-span-4">
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-amber-700 bg-amber-100 px-2.5 py-1 rounded">
              Transparansi Pelaporan
            </span>
            <h2 className="font-heading text-3xl sm:text-4xl font-extrabold text-brand-950 tracking-tight mt-3">
              Dari aspirasi mahasiswa jadi aksi nyata kampus
            </h2>
            <p className="mt-3 text-sm sm:text-base text-slate-700">
              Alur perlindungan data dan penanganan berkas sejak tombol kirim ditekan hingga petugas biro UMB memberikan penyelesaian.
            </p>
          </div>

          <ol className="lg:col-span-8 relative border-l-2 border-dashed border-slate-300 ml-3 space-y-8">
            {STEPS.map((step, i) => (
              <li key={step.title} className="relative pl-8">
                <span
                  className={`absolute -left-[17px] top-0 w-8 h-8 rounded-full ${step.dot} text-brand-950 font-heading font-extrabold text-sm flex items-center justify-center ring-4 ring-white`}
                >
                  {i + 1}
                </span>
                <h3 className="font-heading font-bold text-lg text-slate-900">{step.title}</h3>
                <p className="text-sm text-slate-700 mt-1 leading-relaxed max-w-xl">{step.text}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* ================= KSJ (TENANG & SATGAS PPKS UMB) ================= */}
      <section id="keamanan" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 scroll-mt-24">
        <div className="rounded-3xl bg-brand-950 text-white p-7 sm:p-10 grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
          <div className="md:col-span-8 space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-rose-900/60 border border-rose-700/60 text-rose-300 text-xs font-medium">
              <span className="w-2 h-2 rounded-full bg-rose-400"></span>
              Kanal Tertutup Satgas PPKS Universitas Mercu Buana
            </div>
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold tracking-tight">
              Mengalami pelecehan, kekerasan, atau perundungan di kampus?
            </h2>
            <p className="text-sm sm:text-base text-slate-200 leading-relaxed">
              Kamu tidak sendirian. Seluruh laporan kategori Keamanan &amp; Kesejahteraan (KSJ) TIDAK PERNAH dibalas otomatis oleh bot. Laporanmu langsung diisolasi dan dirujuk langsung ke tim Satgas PPKS UMB secara tertutup dan rahasia.
            </p>
          </div>
          <div className="md:col-span-4 md:text-right">
            <Link
              to="/kirim"
              className="inline-flex justify-center items-center w-full md:w-auto px-6 py-3.5 rounded-xl bg-white text-brand-950 font-heading font-bold text-sm hover:bg-slate-100 transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-brand-950 focus:ring-white"
            >
              Laporkan Tertutup Satgas UMB
            </Link>
          </div>
        </div>
      </section>

      {/* ================= FAQ (ACCORDION) ================= */}
      <section id="faq" className="max-w-3xl mx-auto px-4 sm:px-6 py-16 sm:py-24 scroll-mt-24">
        <h2 className="font-heading text-3xl font-extrabold text-brand-950 tracking-tight text-center">
          Masih ragu?
        </h2>
        <div className="mt-8 divide-y divide-slate-200 border-y border-slate-200">
          {FAQS.map((item, i) => {
            const open = openFaq === i;
            return (
              <div key={item.q}>
                <button
                  type="button"
                  id={`faq-btn-${i}`}
                  aria-expanded={open}
                  aria-controls={`faq-panel-${i}`}
                  onClick={() => setOpenFaq(open ? -1 : i)}
                  className="w-full flex items-center justify-between gap-4 py-4 text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-900 rounded"
                >
                  <span className="font-heading font-bold text-base text-slate-900">{item.q}</span>
                  <span
                    className={`shrink-0 w-7 h-7 rounded-full flex items-center justify-center text-brand-950 font-bold transition-colors ${
                      open ? 'bg-amber-300' : 'bg-slate-100'
                    }`}
                    aria-hidden="true"
                  >
                    {open ? '−' : '+'}
                  </span>
                </button>
                {open && (
                  <p id={`faq-panel-${i}`} role="region" aria-labelledby={`faq-btn-${i}`} className="pb-5 text-sm text-slate-700 leading-relaxed">
                    {item.a}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      </section>

      {/* ================= CTA PENUTUP ================= */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pb-16 sm:pb-24">
        <div className="relative overflow-hidden rounded-3xl bg-amber-300 p-8 sm:p-12 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
          <div className="pointer-events-none absolute -right-10 -bottom-16 w-48 h-48 rounded-full bg-amber-200"></div>
          <div className="relative">
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold text-brand-950 tracking-tight">
              Ada yang mengganjal hari ini?
            </h2>
            <p className="mt-1 text-sm text-brand-950/80">Dua menit menulis, bisa bantu satu angkatan.</p>
          </div>
          <Link
            to="/kirim"
            className="relative inline-flex justify-center items-center w-full sm:w-auto px-6 py-3.5 rounded-xl bg-brand-950 hover:bg-brand-900 text-white font-heading font-bold text-sm transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-amber-300 focus:ring-brand-950"
          >
            Mulai tulis
          </Link>
        </div>
      </section>
    </Layout>
  );
}
