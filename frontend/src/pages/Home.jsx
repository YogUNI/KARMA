import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import SplashScreen from '../components/SplashScreen';
import ChatBotWidget from '../components/ChatBotWidget';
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
    stepNo: '01',
    title: 'Tulis apa adanya',
    text: 'Gunakan bahasa sehari-hari mahasiswa UMB, singkatan, atau campur istilah teknis. Satu pesan bisa memuat kendala di beberapa fasilitas sekaligus.',
    sla: 'Instan (Tanpa Syarat)',
    pic: 'Mahasiswa / Civitas UMB',
    badge: 'bg-amber-100 text-amber-900 border-amber-200',
    dot: 'bg-amber-400',
    detail: 'Bebas sebut gedung tower, loket BAP, atau lab tanpa takut format kaku.',
  },
  {
    stepNo: '02',
    title: 'Identitas disamarkan otomatis',
    text: 'Nama lengkap, NIM UMB, nomor telepon, dan surel langsung diganti token lokal sebelum teks dianalisis. Privasi terlindungi 100% dan pelapor tetap anonim.',
    sla: '< 1 Detik di Peramban',
    pic: 'Penyaring Sanitasi PII Lokal',
    badge: 'bg-sky-100 text-sky-900 border-sky-200',
    dot: 'bg-sky-400',
    detail: 'Data mentah tidak disimpan, hanya teks tersanitasi yang diteruskan.',
  },
  {
    stepNo: '03',
    title: 'Triase cerdas & disposisi biro',
    text: 'Sistem menganalisis urgensi dan mengelompokkan aduan langsung ke biro terkait (BAP, BOP, BSP, BAK, BIRMAWA, BTI). Tidak ada tanggapan terkirim tanpa persetujuan manusia.',
    sla: '< 1 Jam Masuk Antrean',
    pic: 'Sistem Triase NLP & Admin Kampus',
    badge: 'bg-violet-100 text-violet-900 border-violet-200',
    dot: 'bg-violet-400',
    detail: 'Kasus sensitif (KSJ) langsung dialihkan ke konselor manusia tanpa automasi.',
  },
  {
    stepNo: '04',
    title: 'Tindak lanjut & pantau kode tiket',
    text: 'Simpan 8 karakter kode tiket unik Anda. Pantau verifikasi resmi dan progres perbaikan di lapangan kapan saja tanpa perlu login akun portal SIA/SSO.',
    sla: 'Estimasi 1–3 Hari Kerja',
    pic: 'Staf Unit/Biro Penanggung Jawab',
    badge: 'bg-emerald-100 text-emerald-900 border-emerald-200',
    dot: 'bg-emerald-400',
    detail: 'Tindakan lapangan langsung dilaporkan transparan pada lembar tiket.',
  },
];

const FAQS = [
  {
    tag: 'PRIVASI & IDENTITAS',
    tagColor: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    iconBg: 'bg-emerald-50 border-emerald-200 text-emerald-700',
    iconSvg: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
      </svg>
    ),
    q: 'Apakah wajib mencantumkan NIM atau nama mahasiswa UMB?',
    a: 'Sama sekali tidak wajib. Mode anonim aktif secara bawaan (default). Modul sanitasi PII KARMA secara otomatis menyaring nama, NIM, dan kontak sebelum dianalisis. Cukup simpan 8 digit kode tiket unik Anda untuk mengecek disposisi dan tindak lanjut petugas biro.',
  },
  {
    tag: 'GAYA BAHASA & KATA KUNCI',
    tagColor: 'bg-sky-50 text-sky-800 border-sky-200',
    iconBg: 'bg-sky-50 border-sky-200 text-sky-700',
    iconSvg: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
      </svg>
    ),
    q: 'Boleh menggunakan bahasa santai atau slang mahasiswa UMB?',
    a: 'Sangat diperbolehkan! Model NLP KARMA telah dilatih memahami kosakata slang kampus ("dospem", "krs", "smt", "bap", "bop", "tu", "bsp", "tower", "gedung e", "gedung d"), salah ketik (typo), hingga gaya percakapan informal tanpa mengurangi akurasi triase.',
  },
  {
    tag: 'MULTI-DISPOSISI BIRO',
    tagColor: 'bg-amber-50 text-amber-800 border-amber-200',
    iconBg: 'bg-amber-50 border-amber-200 text-amber-800',
    iconSvg: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2" />
      </svg>
    ),
    q: 'Bagaimana jika laporan saya mencakup AC rusak dan nilai SIA UMB sekaligus?',
    a: 'Tulis saja seluruh kendala dalam satu pesan. Sistem kami mengekstrak multi-kategori secara simultan: bagian aduan fasilitas otomatis diteruskan ke loket BSP (Sarana Prasarana), sementara aduan nilai diteruskan ke loket BAP (Administrasi Pembelajaran).',
  },
  {
    tag: 'VERIFIKASI MANUSIA',
    tagColor: 'bg-violet-50 text-violet-800 border-violet-200',
    iconBg: 'bg-violet-50 border-violet-200 text-violet-800',
    iconSvg: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
    ),
    q: 'Apakah balasan yang saya terima berasal dari bot AI?',
    a: 'Tidak ada tanggapan otomatis yang dikirim ke mahasiswa tanpa verifikasi manusia. Draf respons dirumuskan berdasarkan peraturan akademik resmi Universitas Mercu Buana, namun SELURUH tanggapan wajib diperiksa dan disetujui staf atau petugas biro berwenang sebelum diterbitkan.',
  },
  {
    tag: 'ESKALASI & SLA',
    tagColor: 'bg-rose-50 text-rose-800 border-rose-200',
    iconBg: 'bg-rose-50 border-rose-200 text-rose-800',
    iconSvg: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
    q: 'Berapa lama estimasi tindak lanjut penanganan di lapangan?',
    a: 'Standar Layanan (SLA) penelaahan awal adalah maksimal 1 jam kerja. Tindak lanjut perbaikan lapangan oleh biro terkait (misal perbaikan AC oleh BSP atau reset KRS oleh BAP) rata-rata membutuhkan 1 hingga 3 hari kerja dengan status transparan di lembar tiket.',
  },
];

const DOKUMEN_DISPOSISI = [
  {
    id: 'docket-1',
    tabLabel: '01. Sarpras D-202',
    biroTag: 'BSP • SARPRAS MERUYA',
    biroColor: 'border-amber-500 text-amber-900 bg-amber-50',
    noReg: 'UMB/DISP/2026/FAS-041',
    tiket: 'B4N8K19L',
    tanggal: '11 Okt 2026 • 10:15 WIB',
    aduan: 'AC di ruang D-202 Kampus Meruya mati total dari kemarin siang pas kuliah Basis Data, ruangan pengap dan panas mengganggu perkuliahan.',
    kategoriLabel: 'FASILITAS (BSP)',
    urgensi: 'TINGGI (Ruang Kuliah Aktif)',
    disposisiKe: 'Kepala Bagian Pemeliharaan Fasilitas BSP',
    instruksi: 'Teruskan ke teknisi shift siang untuk inspeksi kompresor dan penggantian kapasitor AC ruang D-202. Lapor kembali sebelum pukul 13.00 WIB.',
    parafBiro: 'Ttd. Ir. H. Sudirman, M.T. (Kabag BSP)',
    statusLabel: 'Diteruskan ke Teknisi Lapangan',
    statusBadge: 'bg-amber-100 text-amber-900 border-amber-300',
  },
  {
    id: 'docket-2',
    tabLabel: '02. KRS Portal SIA',
    biroTag: 'BAP • PEMBELAJARAN',
    biroColor: 'border-sky-500 text-sky-900 bg-sky-50',
    noReg: 'UMB/DISP/2026/AKD-118',
    tiket: 'M3RC889P',
    tanggal: '11 Okt 2026 • 09:20 WIB',
    aduan: 'Saat isi KRS di portal SIA terjadi gateway timeout, lalu matkul Pemrograman Mobile bentrok dengan jam praktikum padahal di panduan tidak bentrok.',
    kategoriLabel: 'AKADEMIK (BAP / BTI)',
    urgensi: 'SEDANG (Masa KRS Berjalan)',
    disposisiKe: 'Sub-Bagian Registrasi Akademik & Kurikulum BAP',
    instruksi: 'Buka kuota paralel baru untuk kelas Mobile B dan sinkronisasi server SIA dengan tim BTI kampus agar jadwal tidak terkunci ganda.',
    parafBiro: 'Ttd. Dra. Nurul Hidayah, M.Kom. (BAP UMB)',
    statusLabel: 'Jadwal Kelas Diselaraskan',
    statusBadge: 'bg-sky-100 text-sky-900 border-sky-300',
  },
  {
    id: 'docket-3',
    tabLabel: '03. UKT Virtual Account',
    biroTag: 'BAK • KEUANGAN UMB',
    biroColor: 'border-emerald-500 text-emerald-900 bg-emerald-50',
    noReg: 'UMB/DISP/2026/KEU-062',
    tiket: 'K97T52W1',
    tanggal: '10 Okt 2026 • 15:40 WIB',
    aduan: 'Sudah bayar UKT via Virtual Account Bank BCA dari 2 hari lalu namun status pembayaran di SIA UMB masih tercatat belum lunas / pending.',
    kategoriLabel: 'KEUANGAN (BAK)',
    urgensi: 'TINGGI (Batas Akhir Validasi)',
    disposisiKe: 'Loket Verifikasi Pembayaran & Perbankan BAK',
    instruksi: 'Cek log mutasi host-to-host bank mitra. Jika dana terverifikasi, langsung set status LUNAS pada akun mahasiswa di sistem keuangan.',
    parafBiro: 'Ttd. Ahmad Fauzi, S.E., M.Ak. (BAK UMB)',
    statusLabel: 'Verifikasi Mutasi Bank Selesai',
    statusBadge: 'bg-emerald-100 text-emerald-900 border-emerald-300',
  },
];

function HeroVisual() {
  const [activeTab, setActiveTab] = useState(0);
  const doc = DOKUMEN_DISPOSISI[activeTab];

  return (
    <div className="relative mx-auto w-full max-w-[430px] sm:max-w-[460px] pt-4 pb-2">
      {/* Tab Folder Fisik di Atas Dokumen */}
      <div className="flex items-end gap-1.5 px-3 z-10 relative -mb-px">
        {DOKUMEN_DISPOSISI.map((item, idx) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setActiveTab(idx)}
            className={`px-3 py-1.5 rounded-t-xl text-[11px] font-heading font-bold transition-all border-t border-x cursor-pointer ${
              activeTab === idx
                ? 'bg-[#fdfcf9] text-brand-950 border-[#d8cfbe] shadow-xs translate-y-0 pb-2'
                : 'bg-[#ece5d8] text-slate-600 hover:text-slate-900 border-[#ded6c7] hover:bg-[#e4dcce] translate-y-0.5'
            }`}
          >
            {item.tabLabel}
          </button>
        ))}
      </div>

      {/* Lembar Berkas Disposisi Utama (The Academic Docket Sheet) */}
      <div className="relative rounded-2xl rounded-tl-none bg-[#fdfcf9] border border-[#d8cfbe] p-5 sm:p-6 shadow-[0_20px_45px_rgba(30,24,16,0.12)] space-y-4">
        {/* Klip Kertas Logam (Aksen Fisik Nyata) */}
        <div className="absolute -top-3 left-6 w-4 h-9 rounded-full border-2 border-slate-400 bg-slate-200/40 shadow-xs pointer-events-none z-20"></div>

        {/* Header Lembar Disposisi Resmi */}
        <div className="border-b-2 border-slate-900 pb-3 space-y-1">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-2">
              <img
                src="/logo.png"
                alt="Logo UMB"
                className="w-7 h-7 object-contain shrink-0"
              />
              <div>
                <p className="font-heading font-extrabold text-[11px] tracking-tight text-slate-900 uppercase leading-none">
                  UNIVERSITAS MERCU BUANA
                </p>
                <p className="text-[9px] font-mono font-semibold text-slate-500 tracking-wider">
                  LEMBAR DISPOSISI TRIASE ASPIRASI KAMPUS
                </p>
              </div>
            </div>

            {/* Nomor Agenda Berkas */}
            <div className="text-right shrink-0">
              <span className="font-mono text-[9px] font-bold text-slate-500 block">NO. AGENDA:</span>
              <span className="font-mono text-[10px] font-extrabold text-brand-950 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                {doc.noReg}
              </span>
            </div>
          </div>
        </div>

        {/* Baris Meta Data Tiket & Tanggal */}
        <div className="grid grid-cols-2 gap-2 text-[10px] bg-[#f7f3ea] p-2.5 rounded-lg border border-[#e8dfcf]">
          <div>
            <span className="text-slate-500 font-mono block text-[9px]">KODE TIKET MAHASISWA:</span>
            <span className="font-mono font-extrabold text-xs tracking-wider text-brand-950">
              #{doc.tiket}
            </span>
          </div>
          <div className="text-right">
            <span className="text-slate-500 font-mono block text-[9px]">WAKTU TERCATAT:</span>
            <span className="font-medium text-slate-700">{doc.tanggal}</span>
          </div>
        </div>

        {/* Isi Pokok Keluhan Mahasiswa (Teks Disamarkan PII) */}
        <div className="space-y-1">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-heading font-bold uppercase tracking-wider text-slate-500">
              Ringkasan Pokok Aduan Civitas:
            </span>
            <span className="text-[9px] font-mono font-extrabold text-emerald-800 bg-emerald-100 px-1.5 py-0.2 rounded border border-emerald-300">
              ● PII SANITIZED
            </span>
          </div>
          <div className="p-3 bg-white rounded-lg border border-slate-200 text-[13px] text-slate-900 leading-relaxed font-editorial-italic shadow-2xs">
            "{doc.aduan}"
          </div>
        </div>

        {/* Tabel Disposisi Resmi Biro Kampus */}
        <div className="space-y-1.5 pt-1">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-heading font-bold uppercase tracking-wider text-slate-500">
              Instruksi Penanganan Biro UMB:
            </span>
            <span className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded border ${doc.biroColor}`}>
              {doc.biroTag}
            </span>
          </div>

          <div className="p-3 bg-[#faf7f0] rounded-xl border border-[#e4dcce] space-y-2">
            <div>
              <span className="text-[9px] font-mono text-slate-500 uppercase block">Diteruskan Kepada:</span>
              <p className="font-heading font-bold text-xs text-slate-900">{doc.disposisiKe}</p>
            </div>
            <div>
              <span className="text-[9px] font-mono text-slate-500 uppercase block">Catatan / Tindak Lanjut:</span>
              <p className="text-[11px] text-slate-700 leading-relaxed font-normal">{doc.instruksi}</p>
            </div>
            <div className="pt-2 border-t border-[#e8dfcf] flex items-center justify-between">
              <span className="text-[10px] font-serif italic text-slate-600 font-medium">{doc.parafBiro}</span>
              <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded-full border ${doc.statusBadge}`}>
                {doc.statusLabel}
              </span>
            </div>
          </div>
        </div>

        {/* Cap Stempel Air Basah Resmi UMB (Official Red/Blue Seal Stamp) */}
        <div className="pt-1 flex items-center justify-between">
          <div className="flex items-center gap-1.5 text-[10px] text-slate-500 font-mono">
            <svg className="w-3.5 h-3.5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
            </svg>
            <span>Sah Terverifikasi Sistem KARMA UMB</span>
          </div>

          {/* Stempel Fisik Lingkaran */}
          <div className="px-2 py-0.5 border-2 border-rose-800 text-rose-800 rounded font-heading font-extrabold text-[9px] tracking-wider uppercase rotate-[-3deg] opacity-85 select-none shadow-2xs">
            DIAGENDAKAN RESMI
          </div>
        </div>
      </div>

      {/* Catatan Kaki Interaktif */}
      <div className="mt-3 flex items-center justify-center gap-2 text-[11px] text-slate-600 font-medium">
        <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
        <span>Klik tab 01, 02, atau 03 di atas untuk simulasi disposisi biro lain</span>
      </div>
    </div>
  );
}

const ROTATING_HERO_PHRASES = [
  'kalau kamu bersuara.',
  'kalau kita peduli.',
  'mulai dari ceritamu.',
  'tanpa takut dihakimi.',
  'lewat aksi nyata kita.',
];

export default function Home() {
  const [openFaq, setOpenFaq] = useState(0);
  const [activeTabKsj, setActiveTabKsj] = useState('privasi');
  const [showSplash, setShowSplash] = useState(() => {
    if (typeof window === 'undefined') return false;
    
    // Cek apakah navigasi berasal dari link internal router aplikasi
    const fromInternalNav = sessionStorage.getItem('karma_internal_nav') === '1';
    if (fromInternalNav) {
      // Hapus flag agar jika user me-reload browser di kemudian hari, splash tetap bisa dinikmati
      sessionStorage.removeItem('karma_internal_nav');
      return false;
    }
    
    return true;
  });

  const handleSplashFinish = () => {
    setShowSplash(false);
  };

  const notes = Object.values(CATEGORIES).filter((c) => !c.sensitive);

  // Typewriter Dynamic Headline State
  const [phraseIndex, setPhraseIndex] = useState(0);
  const [displayedText, setDisplayedText] = useState(ROTATING_HERO_PHRASES[0]);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const currentPhrase = ROTATING_HERO_PHRASES[phraseIndex];
    let timer;

    if (!isDeleting) {
      // Sedang mengetik maju
      if (displayedText.length < currentPhrase.length) {
        timer = setTimeout(() => {
          setDisplayedText(currentPhrase.slice(0, displayedText.length + 1));
        }, 75);
      } else {
        // Teks penuh, berhenti membaca sejenak (2.2 detik)
        timer = setTimeout(() => {
          setIsDeleting(true);
        }, 2200);
      }
    } else {
      // Sedang menghapus mundur
      if (displayedText.length > 0) {
        timer = setTimeout(() => {
          setDisplayedText(currentPhrase.slice(0, displayedText.length - 1));
        }, 35);
      } else {
        // Selesai menghapus, pindah ke frasa berikutnya
        setIsDeleting(false);
        setPhraseIndex((prev) => (prev + 1) % ROTATING_HERO_PHRASES.length);
      }
    }

    return () => clearTimeout(timer);
  }, [displayedText, isDeleting, phraseIndex]);

  useEffect(() => {
    if (typeof window === 'undefined' || !('IntersectionObserver' in window)) {
      document.querySelectorAll('.reveal-on-scroll').forEach((el) => {
        el.classList.add('is-revealed');
      });
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-revealed');
          }
        });
      },
      {
        threshold: 0.12,
        rootMargin: '0px 0px -40px 0px',
      }
    );

    const elements = document.querySelectorAll('.reveal-on-scroll');
    elements.forEach((el) => observer.observe(el));

    return () => {
      elements.forEach((el) => observer.unobserve(el));
      observer.disconnect();
    };
  }, []);

  return (
    <>
      {showSplash && <SplashScreen onFinish={handleSplashFinish} />}

      <div>
        <Layout>
          {/* ================= HERO & TOP NAVBAR BACKDROP ================= */}
      <section id="hero" className="relative overflow-hidden bg-slate-900 scroll-mt-24 -mt-20 sm:-mt-24 pt-24 sm:pt-28">
        {/* Video Latar Belakang Penuh Kampus UMB (Sumber Asli: portal.mercubuana.ac.id) */}
        <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
          <video
            autoPlay
            loop
            muted
            playsInline
            poster="/images/umb_kampus_asli.jpg"
            className="w-full h-full object-cover object-[center_35%] lg:object-[60%_30%] select-none scale-105"
          >
            <source src="/videos/umb_campus_bg.mp4" type="video/mp4" />
            <img
              src="/images/umb_kampus_asli.jpg"
              alt="Latar Belakang Kampus Universitas Mercu Buana"
              className="w-full h-full object-cover"
            />
          </video>
          {/* Overlay Tipis Seragam: Menjaga kontras teks & kartu tanpa efek awan/kabut putih */}
          <div className="absolute inset-0 bg-white/75 backdrop-blur-[1px]"></div>
          <div className="absolute inset-0 bg-gradient-to-t from-white/90 via-transparent to-white/40"></div>
        </div>

        {/* Grid Blueprint Halus (Tanpa Lingkaran Awan/Blur) */}
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(#94a3b8_1px,transparent_1px)] [background-size:24px_24px] opacity-15"></div>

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

            {/* Headline Utama dengan Typewriter Animasi Dinamis (Zero Layout Shift) */}
            <h1 className="font-heading text-4xl sm:text-5xl lg:text-[3.5rem] font-extrabold tracking-tight text-brand-950 leading-[1.18] flex flex-col items-start gap-1 sm:gap-1.5">
              <span>Mercu Buana bisa lebih baik,</span>
              <span className="relative inline-flex items-center -ml-2 sm:-ml-3 h-[1.25em]">
                {/* Background Pod Kuning Stabil */}
                <span className="absolute inset-0 bg-amber-300 rounded-xl sm:rounded-2xl -z-0 shadow-xs"></span>
                <span className="relative z-10 px-3 sm:px-4 py-0.5 text-brand-950 inline-flex items-center whitespace-nowrap leading-none select-none">
                  {/* Teks Terketik dengan Tipografi Editorial Serif Miring yang Berwibawa */}
                  <span className="font-editorial-italic tracking-tight font-bold text-[0.93em] drop-shadow-[0_1px_1px_rgba(255,255,255,0.4)]">
                    {displayedText}
                  </span>
                  <span className="invisible w-0 overflow-hidden font-editorial-italic" aria-hidden="true">&#8203;M</span>
                  {/* Kursor Berkedip (Blinking Caret) */}
                  <span className="inline-block w-[3px] h-[0.82em] bg-brand-950 ml-1.5 rounded-full typewriter-caret align-middle shrink-0" />
                </span>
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
                    <span className="font-editorial-italic font-bold text-slate-900 text-xs tracking-tight">"{item.text}"</span>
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
      <section id="klaster" className="bg-[#f3ede2] border-y border-[#e6dccb] scroll-mt-20 reveal-on-scroll">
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
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16 reveal-on-scroll">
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
      <section id="cara-kerja" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24 scroll-mt-20 reveal-on-scroll">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12">
          {/* Sisi Kiri: Narasi Transparansi & Maklumat Standar Pelayanan */}
          <div className="lg:col-span-4 space-y-6">
            <div>
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-amber-700 bg-amber-100 px-2.5 py-1 rounded inline-block">
                Transparansi Pelaporan
              </span>
              <h2 className="font-heading text-3xl sm:text-4xl font-extrabold text-brand-950 tracking-tight mt-3">
                Dari aspirasi mahasiswa jadi aksi nyata kampus
              </h2>
              <p className="mt-3 text-sm sm:text-base text-slate-700 leading-relaxed">
                Alur perlindungan data dan penanganan berkas sejak tombol kirim ditekan hingga petugas biro UMB memberikan penyelesaian.
              </p>
            </div>

            {/* Kotak Ringkasan Standar Layanan (SLA Commitment Card) */}
            <div className="p-4 sm:p-5 rounded-xl bg-[#FAF8F5] border border-[#E5E1DE] space-y-3 text-xs">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                <span className="font-heading font-bold text-[#25252B] uppercase tracking-wider text-[11px]">
                  Maklumat Waktu Layanan
                </span>
              </div>
              <p className="text-slate-600 leading-relaxed">
                Setiap tiket dipantau otomatis oleh dewan admin. Jika biro terkait melebihi estimasi tindak lanjut 3 hari kerja, sistem memberikan pengingat eskalasi resmi.
              </p>
              <div className="pt-2 border-t border-[#E5E1DE] flex items-center justify-between font-mono text-[11px] text-slate-500">
                <span>Pelacakan Tiket</span>
                <Link to="/status" className="font-bold text-brand-900 hover:underline">
                  Cek Status →
                </Link>
              </div>
            </div>
          </div>

          {/* Sisi Kanan: Stepper Alur Interaktif & Informatif */}
          <ol className="lg:col-span-8 relative border-l-2 border-slate-200 ml-4 sm:ml-5 space-y-8">
            {STEPS.map((step) => (
              <li key={step.title} className="relative pl-7 sm:pl-9 group">
                {/* Marker Lingkaran Nomor Tahap */}
                <span
                  className={`absolute -left-[18px] top-0.5 w-8 h-8 rounded-full ${step.dot} text-brand-950 font-heading font-extrabold text-xs flex items-center justify-center ring-4 ring-white shadow-2xs`}
                >
                  {step.stepNo}
                </span>

                {/* Card Container Alur */}
                <div className="p-4 sm:p-5 rounded-xl bg-white border border-slate-200 hover:border-slate-300 shadow-2xs hover:shadow-soft-sm transition-all duration-200 space-y-3">
                  {/* Header Tahap + SLA Pill */}
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="font-heading font-bold text-base sm:text-lg text-slate-900">
                      {step.title}
                    </h3>
                    <div className="flex items-center gap-2">
                      <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${step.badge}`}>
                        SLA: {step.sla}
                      </span>
                    </div>
                  </div>

                  {/* Isi Penjelasan Utama */}
                  <p className="text-xs sm:text-sm text-slate-700 leading-relaxed">
                    {step.text}
                  </p>

                  {/* Baris Meta / PIC & Catatan Khusus */}
                  <div className="pt-2.5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                    <div className="flex items-center gap-1.5">
                      <span className="font-mono text-[9px] uppercase tracking-wider text-slate-400">Penanggung Jawab:</span>
                      <span className="font-medium text-slate-700">{step.pic}</span>
                    </div>
                    <span className="text-slate-400 text-[10px] italic hidden sm:inline">
                      {step.detail}
                    </span>
                  </div>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* ================= KSJ (SAFE HARBOR VAULT ENCLOSURE — SCULPTED SANCTUARY) ================= */}
      <section id="keamanan" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-16 scroll-mt-24 reveal-on-scroll">
        {/* ── Outer Vault Enclosure Card (Sculpted Rounded Vault) ── */}
        <div className="relative rounded-[2rem] sm:rounded-[2.75rem] lg:rounded-[3rem] overflow-hidden bg-gradient-to-b from-[#0b172e] via-[#070e1e] to-[#040813] border border-amber-500/25 shadow-[0_24px_80px_rgba(7,14,30,0.45),0_0_0_1px_rgba(214,170,85,0.08)]">
          {/* Pola guilloche halus & ambient security glow */}
          <div
            className="absolute inset-0 pointer-events-none opacity-[0.035]"
            style={{
              backgroundImage: `radial-gradient(rgba(214,170,85,0.6) 1px, transparent 1px)`,
              backgroundSize: '24px 24px'
            }}
          />
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[300px] bg-[radial-gradient(ellipse_at_50%_0%,rgba(214,170,85,0.12),transparent_70%)] pointer-events-none" />

          {/* Siku Brankas Pengaman Emas (Decorative Vault Corner Brackets) */}
          <div className="absolute top-4 left-4 w-6 h-6 border-t-2 border-l-2 border-[#d6aa55]/30 rounded-tl pointer-events-none hidden sm:block" />
          <div className="absolute top-4 right-4 w-6 h-6 border-t-2 border-r-2 border-[#d6aa55]/30 rounded-tr pointer-events-none hidden sm:block" />
          <div className="absolute bottom-4 left-4 w-6 h-6 border-b-2 border-l-2 border-[#d6aa55]/30 rounded-bl pointer-events-none hidden sm:block" />
          <div className="absolute bottom-4 right-4 w-6 h-6 border-b-2 border-r-2 border-[#d6aa55]/30 rounded-br pointer-events-none hidden sm:block" />

          {/* ── Top Security Header Row ── */}
          <div className="px-6 sm:px-10 lg:px-12 pt-10 sm:pt-14 pb-7">
            <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
              <div className="space-y-3.5 max-w-2xl">
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className="inline-flex items-center gap-1.5 font-mono text-[9px] font-black tracking-widest text-[#d6aa55] uppercase bg-[#d6aa55]/10 px-3 py-1 rounded-full border border-[#d6aa55]/25 shadow-xs">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                    KANAL KHUSUS &amp; KESELAMATAN JIWA
                  </span>
                  <span className="font-mono text-[8px] text-slate-400/80 bg-white/[0.04] px-2.5 py-1 rounded-full border border-white/[0.06] hidden sm:inline">
                    Permendikbudristek No. 30/2021 • UU TPKS No. 12/2022
                  </span>
                </div>
                <h2 className="font-heading text-2xl sm:text-3xl lg:text-[2.25rem] font-black text-white tracking-tight leading-[1.18]">
                  Perlindungan Privasi <span className="text-transparent bg-clip-text bg-gradient-to-r from-amber-300 via-amber-400 to-[#d6aa55]">Bebas Ancaman</span> &amp; Konseling Tertutup
                </h2>
                <p className="text-[13px] sm:text-[13.5px] text-slate-400 leading-relaxed max-w-xl">
                  Kanal perlindungan etis bagi korban maupun saksi perundungan, kekerasan fisik, dan pelecehan seksual di lingkungan UMB. Identitas disanitasi otomatis, ditangani langsung oleh konselor resmi berlisensi.
                </p>
              </div>

              <div className="flex flex-col items-start lg:items-end gap-3 shrink-0">
                <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 font-mono text-[10px] font-bold">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
                  Bilik Konseling Aktif &amp; Tersegel
                </div>
                <div className="flex items-center gap-2 text-[11px] text-slate-400 font-mono">
                  <svg className="w-3.5 h-3.5 text-[#d6aa55]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  Posko: Menara Rektorat Lt. Dasar
                </div>
              </div>
            </div>
          </div>

          {/* ── Gold Security Divider ── */}
          <div className="px-6 sm:px-10 lg:px-12">
            <div className="h-px bg-gradient-to-r from-transparent via-[#d6aa55]/30 to-transparent" />
          </div>

          {/* ── Asymmetrical Heroic Layout (5 Cols Left + 7 Cols Right) ── */}
          <div className="px-6 sm:px-10 lg:px-12 py-8 sm:py-12 pb-10 sm:pb-14">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-7 items-stretch">

              {/* ═══ SISI KIRI (Col 1-5): HERO SAFE HARBOR SANCTUARY ═══ */}
              <div className="lg:col-span-5 rounded-3xl bg-gradient-to-b from-white/[0.06] via-white/[0.03] to-white/[0.02] border border-amber-500/20 p-6 sm:p-7 flex flex-col justify-between relative overflow-hidden shadow-lg group hover:border-[#d6aa55]/40 transition-all duration-300">
                {/* Ambient glow kartu kiri */}
                <div className="absolute top-0 right-0 w-48 h-48 bg-amber-500/5 rounded-full blur-3xl pointer-events-none" />

                <div className="space-y-5 relative z-10">
                  {/* Badge & Status Konselor */}
                  <div className="flex items-center justify-between gap-3">
                    <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-amber-500/20 to-amber-600/10 border border-amber-500/30 flex items-center justify-center shrink-0 shadow-inner">
                      <svg className="w-6 h-6 text-[#d6aa55]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                      </svg>
                    </div>
                    <span className="font-mono text-[8.5px] font-black text-amber-300 bg-amber-500/15 px-2.5 py-1 rounded-full border border-amber-500/30 tracking-wider">
                      NO BOT • 100% MANUSIA
                    </span>
                  </div>

                  {/* Narasi Bilik Konseling */}
                  <div className="space-y-2">
                    <h3 className="font-heading font-black text-lg sm:text-xl text-white group-hover:text-[#d6aa55] transition-colors leading-snug">
                      Konselor Asli Satgas PPKS (Bilik Tertutup)
                    </h3>
                    <p className="text-[12.5px] text-slate-300/90 leading-relaxed">
                      Kasus sensitif tidak pernah disentuh atau dibalas otomatis oleh bot/AI. Laporan dialihkan langsung ke meja konselor manusia berlisensi di Ruang Konseling Khusus Menara Rektorat dengan pintu kedap suara.
                    </p>
                  </div>

                  {/* Info Posko & Jam Kerja */}
                  <div className="p-3.5 rounded-2xl bg-[#070e1e]/80 border border-white/[0.08] space-y-2 text-xs">
                    <div className="flex items-center justify-between text-slate-400 pb-1.5 border-b border-white/[0.06]">
                      <span className="font-mono text-[10px] uppercase text-slate-500">Tempat Konseling:</span>
                      <span className="font-semibold text-slate-200">Ruang Tertutup PPKS</span>
                    </div>
                    <div className="flex items-center justify-between text-slate-400 pb-1.5 border-b border-white/[0.06]">
                      <span className="font-mono text-[10px] uppercase text-slate-500">Waktu Layanan:</span>
                      <span className="font-mono text-[11px] text-[#d6aa55]">08.30 – 16.30 WIB</span>
                    </div>
                    <div className="flex items-center justify-between text-slate-400">
                      <span className="font-mono text-[10px] uppercase text-slate-500">Akses Konseling:</span>
                      <span className="font-semibold text-emerald-400">Tatap Muka &amp; Daring</span>
                    </div>
                  </div>
                </div>

                {/* Tombol Tindakan CTA & Jaminan Hukum */}
                <div className="pt-6 space-y-3 relative z-10">
                  <Link
                    to="/kirim"
                    state={{ prefillText: '[Kanal Tertutup Satgas PPKS UMB] Saya ingin menyampaikan kendala kekerasan/pelecehan yang terjadi di lingkungan kampus...' }}
                    className="w-full inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded-xl bg-gradient-to-r from-[#d6aa55] to-amber-500 hover:from-[#c49a48] hover:to-amber-600 text-[#070e1e] font-heading font-black text-xs tracking-wide shadow-[0_4px_24px_rgba(214,170,85,0.25)] hover:shadow-[0_6px_32px_rgba(214,170,85,0.35)] hover:scale-[1.02] active:scale-[0.99] transition-all duration-200 group"
                  >
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                    Buat Laporan Tertutup Sekarang
                    <span className="group-hover:translate-x-1 transition-transform font-bold">&rarr;</span>
                  </Link>
                  <p className="text-[10px] text-center text-slate-500 font-mono">
                    🛡️ 100% Hak Korban &amp; Saksi Dilindungi UU TPKS No. 12/2022
                  </p>
                </div>
              </div>

              {/* ═══ SISI KANAN (Col 6-12): DUA MEKANISME PROTEKSI BERTINGKAT ═══ */}
              <div className="lg:col-span-7 flex flex-col justify-between gap-5">

                {/* Modul 1: Simulasi Visual Sensor Identitas (Zero-Knowledge Masking Engine) */}
                <div className="rounded-3xl bg-gradient-to-b from-emerald-950/20 via-white/[0.04] to-white/[0.02] border border-emerald-500/20 hover:border-emerald-500/40 p-6 sm:p-7 relative overflow-hidden transition-all duration-300">
                  <div className="flex items-start justify-between gap-3 mb-4">
                    <div className="flex items-center gap-2.5">
                      <div className="w-9 h-9 rounded-xl bg-emerald-500/10 border border-emerald-500/25 flex items-center justify-center text-emerald-400">
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 11c0 3.517-1.009 6.799-2.753 9.571m-3.44-2.04l.054-.09A13.916 13.916 0 008 11a4 4 0 118 0c0 1.017-.07 2.019-.203 3m-2.118 6.844A21.88 21.88 0 0015.171 17m3.839 1.132c.645-2.266.99-4.659.99-7.132A8 8 0 004 11a8.003 8.003 0 0015.3 3.655" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-mono text-[9px] font-bold text-emerald-400 uppercase tracking-wider block">
                          Modul 01 • Zero-Knowledge Shield
                        </span>
                        <h4 className="font-heading font-black text-sm sm:text-base text-white">
                          Sanitasi Identitas Berlapis (Sebelum Masuk Server)
                        </h4>
                      </div>
                    </div>
                    <span className="font-mono text-[8px] font-bold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                      PII MASKED
                    </span>
                  </div>

                  <p className="text-[12px] text-slate-300/90 leading-relaxed mb-4">
                    Nama, NIM, nomor ponsel, dan identitas dosen otomatis disaring oleh modul sanitasi PII lokal sebelum teks disimpan. Identitas asli tidak pernah tercatat di basis data publik.
                  </p>

                  {/* Cuplikan Visual Before & After Sanitasi */}
                  <div className="p-3.5 rounded-2xl bg-[#060c18] border border-white/[0.08] space-y-2">
                    <div className="text-[11px] text-slate-400 flex items-start gap-2">
                      <span className="font-mono text-[9px] font-bold text-rose-400 bg-rose-500/10 px-1.5 py-0.5 rounded border border-rose-500/20 shrink-0 mt-0.5">
                        TEKS ASLI
                      </span>
                      <span className="italic text-slate-400 leading-snug line-clamp-1">
                        "Saya mahasiswa Fasilkom NIM 41521010099 melapor pelecehan oleh oknum..."
                      </span>
                    </div>
                    <div className="h-px bg-white/[0.05]" />
                    <div className="text-[11px] text-slate-200 flex items-start gap-2">
                      <span className="font-mono text-[9px] font-bold text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/20 shrink-0 mt-0.5">
                        TERSIMPAN
                      </span>
                      <span className="font-mono text-[11px] text-emerald-300 leading-snug">
                        "Saya mahasiswa [FAKULTAS] <span className="underline decoration-emerald-400 font-bold bg-emerald-500/15 px-1 rounded">[NIM_TERTUTUP]</span> melapor pelecehan oleh [TERLAPOR]..."
                      </span>
                    </div>
                  </div>

                  {/* Feature Badges */}
                  <div className="flex flex-wrap gap-2 pt-3.5">
                    <span className="inline-flex items-center gap-1.5 text-[10px] text-slate-400 font-mono bg-white/[0.04] px-2.5 py-1 rounded-md border border-white/[0.06]">
                      <svg className="w-3 h-3 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" /></svg>
                      Tanpa Perlu Login
                    </span>
                    <span className="inline-flex items-center gap-1.5 text-[10px] text-slate-400 font-mono bg-white/[0.04] px-2.5 py-1 rounded-md border border-white/[0.06]">
                      <svg className="w-3 h-3 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z" /></svg>
                      Pelacakan Hanya Kode Tiket
                    </span>
                    <span className="inline-flex items-center gap-1.5 text-[10px] text-slate-400 font-mono bg-white/[0.04] px-2.5 py-1 rounded-md border border-white/[0.06]">
                      <svg className="w-3 h-3 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" /></svg>
                      Data Tak Pernah Disebar
                    </span>
                  </div>
                </div>

                {/* Modul 2: Pakta Jaminan Studi & Bukti Fleksibel (Amnesti Akademik Resmi) */}
                <div className="rounded-3xl bg-gradient-to-b from-sky-950/20 via-white/[0.04] to-white/[0.02] border border-sky-500/20 hover:border-sky-500/40 p-6 sm:p-7 relative overflow-hidden transition-all duration-300">
                  <div className="flex items-start justify-between gap-3 mb-4">
                    <div className="flex items-center gap-2.5">
                      <div className="w-9 h-9 rounded-xl bg-sky-500/10 border border-sky-500/25 flex items-center justify-center text-sky-400">
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                        </svg>
                      </div>
                      <div>
                        <span className="font-mono text-[9px] font-bold text-sky-400 uppercase tracking-wider block">
                          Modul 02 • Legal &amp; Academic Amnesty
                        </span>
                        <h4 className="font-heading font-black text-sm sm:text-base text-white">
                          Jaminan Kelanjutan Studi &amp; Bukti Fleksibel
                        </h4>
                      </div>
                    </div>
                    <span className="font-mono text-[8px] font-bold text-sky-400 bg-sky-500/10 px-2 py-0.5 rounded border border-sky-500/20">
                      AMNESTI RESMI
                    </span>
                  </div>

                  {/* 3 Poin Jaminan Perlindungan */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4">
                    <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] space-y-1">
                      <div className="flex items-center gap-1.5 text-sky-400 font-heading font-bold text-[12px]">
                        <span>🛡️</span> Bebas Ancaman Nilai
                      </div>
                      <p className="text-[11px] text-slate-400 leading-relaxed">
                        Surat perlindungan rektorat menjamin nilai kuliah dan status mahasiswa bebas dari intimidasi pihak mana pun.
                      </p>
                    </div>

                    <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] space-y-1">
                      <div className="flex items-center gap-1.5 text-sky-400 font-heading font-bold text-[12px]">
                        <span>📁</span> Bukti Fisik Fleksibel
                      </div>
                      <p className="text-[11px] text-slate-400 leading-relaxed">
                        Bukti rekaman/foto tidak wajib di awal. Fokus utama awal adalah pemulihan psikologis dan rasa aman pelapor.
                      </p>
                    </div>
                  </div>

                  {/* Footer Pendampingan */}
                  <div className="flex items-center justify-between pt-1 border-t border-white/[0.06] text-[11px] text-slate-400 font-mono">
                    <span className="flex items-center gap-1.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-sky-400" />
                      Pendampingan Advokasi &amp; Psikolog Klinis UMB Gratis
                    </span>
                    <span className="text-[#d6aa55] font-bold hidden sm:inline">
                      100% Hak Terlindungi
                    </span>
                  </div>
                </div>

              </div>

            </div>
          </div>
        </div>
      </section>


      {/* ================= FAQ (EDITORIAL INSTITUTIONAL DESIGN - 2-COLUMN CIVIC GUIDANCE) ================= */}
      <section id="faq" className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20 scroll-mt-24 reveal-on-scroll">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-start">
          
          {/* Kolom Kiri (5 Kolom): Narasi Panduan Resmi & Pusat Helpdesk Terpadu Kampus UMB */}
          <div className="lg:col-span-5 space-y-4 lg:sticky lg:top-28">
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-amber-600"></span>
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-amber-800 bg-amber-100 px-2 py-0.5 rounded">
                  PANDUAN &amp; TANYA JAWAB CIVITAS
                </span>
              </div>
              <h2 className="font-heading text-2xl sm:text-3xl font-extrabold text-brand-950 tracking-tight leading-tight">
                Pertanyaan seputar aspirasi &amp; privasi di KARMA.
              </h2>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed font-normal">
                Pelajari bagaimana sistem triase memproses laporan Anda, menyamarkan data pribadi, hingga berkoordinasi langsung dengan biro terkait di Universitas Mercu Buana.
              </p>
            </div>

            {/* Kotak Pusat Helpdesk Resmi & Jam Layanan Terpadu UMB */}
            <div className="p-4 sm:p-5 rounded-2xl bg-[#FAF8F5] border border-[#E5E1DE] shadow-2xs space-y-3.5 relative overflow-hidden">
              {/* Status Loket Daring Real-time */}
              <div className="flex items-center justify-between border-b border-[#E5E1DE] pb-2.5">
                <div className="flex items-center gap-2">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                  </span>
                  <span className="font-heading font-extrabold text-[11px] text-[#25252B] uppercase tracking-wider">
                    Posko Bantuan Biro Kampus
                  </span>
                </div>
                <span className="font-mono text-[9px] font-bold px-2 py-0.5 rounded bg-white text-emerald-800 border border-emerald-200">
                  08.00 – 16.30 WIB
                </span>
              </div>

              {/* Daftar Kontak Langsung Unit Biro Kampus */}
              <div className="space-y-2 text-xs">
                <div className="flex items-center justify-between p-2 rounded-xl bg-white border border-[#EAE6DF] hover:border-slate-300 transition-colors">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-lg bg-sky-50 text-sky-700 font-mono text-[9px] font-extrabold flex items-center justify-center border border-sky-200 shrink-0">
                      BAP
                    </span>
                    <div>
                      <p className="font-heading font-bold text-[11px] text-slate-900 leading-none">Biro Pembelajaran (SIA)</p>
                      <span className="text-[10px] text-slate-500 font-mono leading-none">bap@mercubuana.ac.id</span>
                    </div>
                  </div>
                  <span className="text-[10px] text-slate-400 font-medium">Gedung Menara Lt. 1</span>
                </div>

                <div className="flex items-center justify-between p-2 rounded-xl bg-white border border-[#EAE6DF] hover:border-slate-300 transition-colors">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-lg bg-amber-50 text-amber-800 font-mono text-[9px] font-extrabold flex items-center justify-center border border-amber-200 shrink-0">
                      BSP
                    </span>
                    <div>
                      <p className="font-heading font-bold text-[11px] text-slate-900 leading-none">Sarana Prasarana &amp; Fasilitas</p>
                      <span className="text-[10px] text-slate-500 font-mono leading-none">sarpras@mercubuana.ac.id</span>
                    </div>
                  </div>
                  <span className="text-[10px] text-slate-400 font-medium">Workshop Gedung D</span>
                </div>

                <div className="flex items-center justify-between p-2 rounded-xl bg-white border border-[#EAE6DF] hover:border-slate-300 transition-colors">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-lg bg-emerald-50 text-emerald-800 font-mono text-[9px] font-extrabold flex items-center justify-center border border-emerald-200 shrink-0">
                      BAK
                    </span>
                    <div>
                      <p className="font-heading font-bold text-[11px] text-slate-900 leading-none">Keuangan &amp; Kasir UKT</p>
                      <span className="text-[10px] text-slate-500 font-mono leading-none">bak@mercubuana.ac.id</span>
                    </div>
                  </div>
                  <span className="text-[10px] text-slate-400 font-medium">Loket Sirkulasi BAK</span>
                </div>
              </div>

              {/* Tautan Menulis Langsung */}
              <div className="pt-2 border-t border-[#E5E1DE] flex items-center justify-between text-xs">
                <span className="text-[11px] text-slate-600 font-medium">Punya aduan lain?</span>
                <Link
                  to="/kirim"
                  className="font-heading font-bold text-xs text-brand-900 hover:text-brand-950 hover:underline flex items-center gap-1 group"
                >
                  <span>Kirim Formulir Daring</span>
                  <span className="transition-transform group-hover:translate-x-0.5">→</span>
                </Link>
              </div>
            </div>
          </div>

          {/* Kolom Kanan (7 Kolom): Kartu Accordion Modern dengan Ikon Tematik & Tag Kategori Biro */}
          <div className="lg:col-span-7 space-y-3">
            {FAQS.map((item, i) => {
              const open = openFaq === i;
              return (
                <div
                  key={item.q}
                  className={`rounded-2xl transition-all duration-200 border ${
                    open
                      ? 'bg-white border-brand-900/30 shadow-soft-xs ring-1 ring-brand-900/10'
                      : 'bg-white hover:bg-slate-50/70 border-slate-200/90 hover:border-slate-300 shadow-2xs'
                  }`}
                >
                  <button
                    type="button"
                    id={`faq-btn-${i}`}
                    aria-expanded={open}
                    aria-controls={`faq-panel-${i}`}
                    onClick={() => setOpenFaq(open ? -1 : i)}
                    className="w-full flex items-start justify-between gap-3 sm:gap-4 p-4 sm:p-5 text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-900 rounded-2xl"
                  >
                    <div className="flex items-start gap-3 sm:gap-3.5 pr-2">
                      {/* Avatar Ikon Tematik Institusional */}
                      <div className={`w-9 h-9 sm:w-10 sm:h-10 rounded-xl border flex items-center justify-center shrink-0 mt-0.5 shadow-2xs ${item.iconBg}`}>
                        {item.iconSvg}
                      </div>

                      {/* Header Teks & Tag Biro */}
                      <div className="space-y-1.5">
                        <div className="flex items-center gap-2">
                          <span className={`font-mono text-[9px] font-bold px-2 py-0.5 rounded border ${item.tagColor}`}>
                            {item.tag}
                          </span>
                        </div>
                        <h3 className="font-heading font-bold text-sm sm:text-base text-slate-900 leading-snug">
                          {item.q}
                        </h3>
                      </div>
                    </div>

                    {/* Ikon Toggle Interaktif */}
                    <span
                      className={`shrink-0 w-8 h-8 rounded-xl flex items-center justify-center font-heading font-bold text-sm transition-all duration-200 mt-0.5 ${
                        open
                          ? 'bg-brand-900 text-white rotate-180 shadow-2xs'
                          : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                      }`}
                      aria-hidden="true"
                    >
                      <svg
                        className="w-4 h-4 transition-transform duration-200"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth="2.5"
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
                      </svg>
                    </span>
                  </button>

                  {open && (
                    <div
                      id={`faq-panel-${i}`}
                      role="region"
                      aria-labelledby={`faq-btn-${i}`}
                      className="px-4 sm:px-5 pb-5 pt-0 text-xs sm:text-sm text-slate-700 leading-relaxed border-t border-slate-100 mt-1"
                    >
                      <p className="pt-3 pl-0 sm:pl-[3.25rem]">{item.a}</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ================= CTA PENUTUP (PANORAMIC ARCHITECTURAL CAMPUS BULLETIN) ================= */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pb-16 sm:pb-24 reveal-on-scroll">
        <div className="relative overflow-hidden rounded-3xl bg-slate-950 border border-slate-800 shadow-soft-lg text-white p-7 sm:p-10 lg:p-12 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 group">
          {/* Foto Gedung Kampus Utama UMB Panorama Penuh di Latar Belakang */}
          <div className="pointer-events-none absolute inset-0 -z-0 overflow-hidden select-none">
            <img
              src="/images/umb_gedung_depan_hd.jpg"
              alt="Gedung Kampus Universitas Mercu Buana"
              className="w-full h-full object-cover object-[center_40%] opacity-35 scale-105 transition-transform duration-700 group-hover:scale-100"
            />
            {/* Gradasi Warna Akademik Navy Menara Kampus & Vignette Elegan */}
            <div className="absolute inset-0 bg-gradient-to-r from-slate-950 via-slate-950/90 to-brand-950/75"></div>
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-transparent to-slate-950/40"></div>
          </div>

          {/* Konten Kiri: Teks Maklumat & Seruan Aksi Civitas */}
          <div className="relative z-10 space-y-2.5 max-w-xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse"></span>
              <span className="font-mono text-[10px] font-bold text-amber-300 uppercase tracking-widest bg-amber-950/70 border border-amber-500/30 px-2 py-0.5 rounded backdrop-blur-xs">
                MAKLUMAT RESMI CIVITAS AKADEMIKA • UMB
              </span>
            </div>
            <h2 className="font-heading text-2xl sm:text-3xl lg:text-[2rem] font-extrabold tracking-tight text-white leading-snug">
              Ada kendala perkuliahan yang mengganjal hari ini?
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-normal">
              Dua menit menulis aspirasimu secara anonim dapat memperbaiki fasilitas, kualitas pembelajaran, dan layanan satu angkatan di Universitas Mercu Buana.
            </p>
          </div>

          {/* Konten Kanan: Tombol Aksi Nyata */}
          <div className="relative z-10 flex flex-col sm:flex-row items-stretch sm:items-center gap-3 w-full md:w-auto shrink-0">
            <Link
              to="/kirim"
              className="inline-flex justify-center items-center gap-2.5 px-6 py-3.5 rounded-xl bg-amber-400 hover:bg-amber-300 text-brand-950 font-heading font-extrabold text-xs sm:text-sm transition-all duration-200 shadow-soft-sm hover:shadow-soft-md hover:-translate-y-0.5 group/btn"
            >
              <span>Mulai Tulis Aspirasi</span>
              <svg
                className="w-4 h-4 text-brand-950 transition-transform duration-200 group-hover/btn:translate-x-1"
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
              className="inline-flex justify-center items-center px-4 py-3.5 rounded-xl bg-white/10 hover:bg-white/15 text-white border border-white/20 hover:border-white/30 backdrop-blur-xs font-heading font-semibold text-xs sm:text-sm transition-colors text-center"
            >
              Pantau Berkas Masuk
            </Link>
          </div>
        </div>
      </section>
    </Layout>
    <ChatBotWidget />
    </div>
    </>
  );
}
