import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { CATEGORIES } from '../lib/constants';

// Teks tampilan per kategori (hanya copy UI, tidak mengubah kontrak taksonomi)
const NOTE_STYLE = {
  AKD: { bg: 'bg-sky-100', pin: 'bg-sky-500', rot: '-rotate-2', text: 'KRS bermasalah, jadwal bentrok, nilai belum keluar.' },
  DSN: { bg: 'bg-violet-100', pin: 'bg-violet-500', rot: 'rotate-1', text: 'Dosen sering kosong, materi tidak jelas, respon lambat.' },
  FAS: { bg: 'bg-amber-100', pin: 'bg-amber-500', rot: 'rotate-2', text: 'AC mati, proyektor rusak, toilet kotor, wifi lemot.' },
  KEU: { bg: 'bg-emerald-100', pin: 'bg-emerald-500', rot: '-rotate-1', text: 'UKT belum terverifikasi, salah tagihan, beasiswa telat.' },
  ADM: { bg: 'bg-cyan-100', pin: 'bg-cyan-500', rot: 'rotate-1', text: 'Surat lama diproses, loket tutup, berkas hilang.' },
  KMH: { bg: 'bg-orange-100', pin: 'bg-orange-500', rot: '-rotate-2', text: 'Kegiatan UKM, organisasi, dan layanan kemahasiswaan.' },
  LNN: { bg: 'bg-slate-100', pin: 'bg-slate-500', rot: 'rotate-2', text: 'Hal lain yang tidak masuk kategori di atas.' },
};

const STEPS = [
  {
    title: 'Tulis apa adanya',
    text: 'Pakai bahasa sehari-hari, singkatan, campur Inggris. Satu pesan boleh berisi beberapa masalah sekaligus.',
    dot: 'bg-amber-400',
  },
  {
    title: 'Identitas disamarkan',
    text: 'Nama, NIM, nomor HP, dan email diganti token sebelum laporan diproses. Kamu juga bisa kirim tanpa nama.',
    dot: 'bg-sky-400',
  },
  {
    title: 'Dibaca petugas kampus',
    text: 'Laporan dikelompokkan per kategori dan prioritas, lalu ditinjau petugas. Tidak ada balasan yang terkirim tanpa persetujuan manusia.',
    dot: 'bg-violet-400',
  },
  {
    title: 'Pantau pakai kode tiket',
    text: 'Simpan 8 karakter kode tiketmu. Cek progres dan balasan resmi kapan saja tanpa login.',
    dot: 'bg-emerald-400',
  },
];

const FAQS = [
  {
    q: 'Wajib cantumkan nama atau NIM?',
    a: 'Tidak. Mode anonim aktif secara bawaan. Kamu cukup menyimpan kode tiket untuk memantau laporan.',
  },
  {
    q: 'Boleh nulis pakai bahasa santai?',
    a: 'Boleh banget. Sistem dirancang untuk memahami bahasa sehari-hari mahasiswa, termasuk singkatan dan typo.',
  },
  {
    q: 'Satu laporan isinya beberapa masalah, gimana?',
    a: 'Tulis saja semuanya di satu formulir. Sistem memisahkan tiap masalah supaya diteruskan ke unit yang tepat.',
  },
  {
    q: 'Balasan yang saya terima ditulis bot?',
    a: 'Draf boleh dibantu sistem, tetapi setiap balasan wajib ditinjau dan disetujui petugas kampus sebelum muncul di halaman status.',
  },
];

function PhoneMockup() {
  return (
    <div className="relative mx-auto w-[260px] sm:w-[280px]">
      {/* Sticky note dekoratif di belakang HP */}
      <div className="absolute -left-10 top-10 hidden sm:block w-28 p-3 bg-amber-200 text-slate-900 text-[11px] font-heading font-semibold leading-snug rotate-[-8deg] shadow-soft-md">
        "AC 402 mati lagi, panas bgt"
      </div>
      <div className="absolute -right-8 bottom-16 hidden sm:block w-28 p-3 bg-sky-200 text-slate-900 text-[11px] font-heading font-semibold leading-snug rotate-[6deg] shadow-soft-md">
        "nilai UAS kapan keluar pak?"
      </div>

      {/* Bingkai HP */}
      <div className="relative rounded-[2.2rem] bg-brand-950 p-2.5 shadow-soft-lg">
        <div className="rounded-[1.7rem] bg-slate-50 overflow-hidden">
          <div className="h-6 flex justify-center items-end">
            <span className="w-16 h-1.5 rounded-full bg-slate-300"></span>
          </div>
          <div className="px-4 pb-5 pt-3 space-y-3">
            <p className="text-[10px] text-slate-500">Pantau berkas</p>
            <div className="rounded-xl bg-brand-900 text-white p-3">
              <p className="text-[9px] text-brand-200">Kode tiket</p>
              <p className="font-mono font-bold tracking-widest text-sm">B4N8K19L</p>
            </div>
            <div className="space-y-1.5">
              {[
                ['Diterima & disamarkan', 'bg-emerald-500', true],
                ['Ditinjau biro fasilitas', 'bg-amber-400', true],
                ['Selesai', 'bg-slate-300', false],
              ].map(([label, dot, done]) => (
                <div key={label} className="flex items-center gap-2 text-[11px]">
                  <span className={`w-2.5 h-2.5 rounded-full ${dot}`}></span>
                  <span className={done ? 'text-slate-800 font-medium' : 'text-slate-400'}>{label}</span>
                </div>
              ))}
            </div>
            <div className="rounded-xl bg-white border border-slate-200 p-3 space-y-1">
              <p className="text-[9px] font-semibold text-emerald-700">Balasan resmi kampus</p>
              <p className="text-[11px] text-slate-700 leading-snug">
                Terima kasih laporannya. Teknisi dijadwalkan memeriksa AC ruang 402 besok pagi.
              </p>
            </div>
          </div>
        </div>
      </div>
      <p className="mt-3 text-center text-[11px] text-slate-500">Contoh tampilan halaman status</p>
    </div>
  );
}

export default function Home() {
  const [openFaq, setOpenFaq] = useState(0);
  const notes = Object.values(CATEGORIES).filter((c) => !c.sensitive);

  return (
    <Layout>
      {/* ================= HERO ================= */}
      <section id="hero" className="relative overflow-hidden bg-gradient-to-b from-brand-50 via-white to-white scroll-mt-24">
        {/* Bentuk gelembung chat dari logo sebagai motif */}
        <div className="pointer-events-none absolute -top-16 -right-16 w-72 h-72 rounded-full bg-amber-200/50"></div>
        <div className="pointer-events-none absolute top-40 -left-20 w-56 h-56 rounded-full bg-sky-200/40"></div>

        <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-10 pb-16 sm:pt-16 sm:pb-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 space-y-6">
            <h1 className="font-heading text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-brand-950 leading-[1.1]">
              Kampusmu bisa lebih baik,{' '}
              <span className="relative inline-block">
                <span className="relative z-10">kalau kamu bersuara.</span>
                <span className="absolute left-0 right-0 bottom-1 h-3 sm:h-4 bg-amber-300 -z-0 rounded-sm"></span>
              </span>
            </h1>

            <p className="text-base sm:text-lg text-slate-700 leading-relaxed max-w-xl">
              AC kelas mati, nilai belum keluar, UKT belum terverifikasi? Tulis keluhanmu seperti chat biasa. KARMA merapikannya,
              menyamarkan identitasmu, lalu meneruskannya ke unit kampus yang tepat.
            </p>

            <div className="flex flex-col sm:flex-row gap-3">
              <Link
                to="/kirim"
                className="inline-flex justify-center items-center px-6 py-3.5 rounded-xl bg-brand-900 hover:bg-brand-950 text-white font-heading font-bold text-sm transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-brand-900"
              >
                Tulis keluhan sekarang
              </Link>
              <Link
                to="/status"
                className="inline-flex justify-center items-center px-6 py-3.5 rounded-xl bg-amber-300 hover:bg-amber-400 text-brand-950 font-heading font-bold text-sm transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-amber-500"
              >
                Cek kode tiket
              </Link>
            </div>

            <ul className="flex flex-wrap gap-2 pt-1">
              {['Bisa anonim', 'Tanpa login', 'Bahasa santai oke', 'Dibalas petugas, bukan bot'].map((t, i) => (
                <li
                  key={t}
                  className={`px-3 py-1.5 rounded-full text-xs font-semibold text-slate-800 border border-slate-200 ${
                    ['bg-white', 'bg-sky-50', 'bg-violet-50', 'bg-emerald-50'][i]
                  }`}
                >
                  {t}
                </li>
              ))}
            </ul>
          </div>

          <div className="lg:col-span-5">
            <PhoneMockup />
          </div>
        </div>
      </section>

      {/* ================= MADING KATEGORI ================= */}
      <section id="klaster" className="bg-[#f3ede2] border-y border-[#e6dccb] scroll-mt-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-20 space-y-10">
          <div className="max-w-2xl">
            <h2 className="font-heading text-3xl sm:text-4xl font-extrabold text-brand-950 tracking-tight">
              Mading keluhan kampus
            </h2>
            <p className="mt-2 text-sm sm:text-base text-slate-700">
              Nggak perlu bingung pilih kategori. Tulis saja, sistem yang menempelkannya ke papan yang tepat.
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

      {/* ================= ALUR (TIMELINE) ================= */}
      <section id="cara-kerja" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24 scroll-mt-20">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
          <div className="lg:col-span-4">
            <h2 className="font-heading text-3xl sm:text-4xl font-extrabold text-brand-950 tracking-tight">
              Dari curhat jadi tindakan
            </h2>
            <p className="mt-3 text-sm sm:text-base text-slate-700">
              Ini yang terjadi setelah kamu menekan tombol kirim.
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

      {/* ================= KSJ (TENANG) ================= */}
      <section id="keamanan" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 scroll-mt-24">
        <div className="rounded-3xl bg-brand-950 text-white p-7 sm:p-10 grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
          <div className="md:col-span-8 space-y-3">
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold tracking-tight">
              Mengalami pelecehan, kekerasan, atau perundungan?
            </h2>
            <p className="text-sm sm:text-base text-slate-200 leading-relaxed">
              Kamu tidak sendirian. Laporan kategori Keamanan &amp; Kesejahteraan tidak pernah dibalas otomatis. Laporanmu
              langsung ditandai untuk ditangani petugas secara tertutup.
            </p>
          </div>
          <div className="md:col-span-4 md:text-right">
            <Link
              to="/kirim"
              className="inline-flex justify-center items-center w-full md:w-auto px-6 py-3.5 rounded-xl bg-white text-brand-950 font-heading font-bold text-sm hover:bg-slate-100 transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-brand-950 focus:ring-white"
            >
              Laporkan secara anonim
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
