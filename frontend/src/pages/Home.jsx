import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Card from '../components/Card';
import { CategoryBadge, PriorityBadge } from '../components/Badges';

export default function Home() {
  const exampleFeatures = [
    {
      title: 'Tulis Bebas Tanpa Template',
      desc: 'Pakai bahasa sehari-hari, slang, campur Inggris, atau singkatan. Sistem memahami tanpa perlu pilih kategori manual.',
      tag: 'Bebas & Santai',
    },
    {
      title: 'Multi-Isu & Kutipan Bukti',
      desc: 'Satu pesan curhat bisa berisi banyak keluhan sekaligus. AI mengurai isu dan mengutip bukti kalimat persisnya.',
      tag: 'Verifiable AI',
    },
    {
      title: 'Privasi Terjamin & Aman',
      desc: 'NIM, nama dosen, dan kontak disamarkan secara lokal sebelum dianalisis. Kasus sensitif langsung ditangani manusia.',
      tag: 'Privacy-First',
    },
  ];

  return (
    <Layout>
      <div className="space-y-16 py-6">
        {/* Hero Section */}
        <div className="text-center max-w-3xl mx-auto space-y-6">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-brand-50 border border-brand-200/80 text-brand-800 text-xs font-bold tracking-wide">
            <span className="w-2 h-2 rounded-full bg-brand-500 animate-pulse"></span>
            Sistem Triase Keluhan Mahasiswa Berbasis NLP & LLM
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
            Sampaikan Keluhan Kampus <br />
            <span className="bg-gradient-to-r from-brand-600 to-emerald-500 bg-clip-text text-transparent">
              Sebagaimana Kamu Menulisnya
            </span>
          </h1>

          <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            Tidak perlu pusing memilih birokrasi kampus. Tulis masalahmu apa adanya—singkatan, typo, sampai sindiran—sistem cerdas KARMA akan mengelompokkan dan meneruskannya ke pihak kampus secara transparan.
          </p>

          <div className="flex flex-col sm:flex-row gap-3.5 justify-center items-center pt-2">
            <Link to="/kirim" className="w-full sm:w-auto">
              <Button size="lg" className="w-full sm:w-auto text-base shadow-glow-emerald">
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
                Tulis Keluhan Sekarang
              </Button>
            </Link>
            <Link to="/status" className="w-full sm:w-auto">
              <Button variant="secondary" size="lg" className="w-full sm:w-auto text-base">
                <svg className="w-5 h-5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                Pantau Tiket Keluhan
              </Button>
            </Link>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {exampleFeatures.map((f, i) => (
            <Card key={i} hover className="space-y-3">
              <span className="text-[11px] font-bold text-brand-700 uppercase tracking-wider bg-brand-50 px-2.5 py-1 rounded-md inline-block">
                {f.tag}
              </span>
              <h3 className="text-lg font-bold text-slate-900">{f.title}</h3>
              <p className="text-sm text-slate-600 leading-relaxed">{f.desc}</p>
            </Card>
          ))}
        </div>

        {/* Demo Live Preview Banner */}
        <div className="bg-gradient-to-br from-slate-900 via-slate-850 to-slate-950 rounded-3xl p-6 sm:p-10 text-white shadow-soft-lg space-y-6">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-slate-800 pb-6">
            <div>
              <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider">Simulasi Deteksi Cerdas</span>
              <h2 className="text-2xl font-bold mt-1">Bagaimana KARMA Bekerja</h2>
            </div>
            <div className="flex gap-2">
              <PriorityBadge priority="Tinggi" />
              <CategoryBadge code="FAS" />
              <CategoryBadge code="AKD" />
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="space-y-2 bg-slate-850/80 p-5 rounded-2xl border border-slate-750">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Input Mahasiswa (Bahasa Gaul & Campur):</span>
              <p className="text-sm text-slate-200 leading-relaxed italic font-serif">
                "min tolong dong ac di ruang 402 gedung baru mati mulu dari kemaren, panas bgt ga konsen belajar matkul algo. trus tugas minggu lalu di portal masa eror pas submit, takut bgt telat deadline!!"
              </p>
            </div>

            <div className="space-y-3 bg-slate-850/80 p-5 rounded-2xl border border-slate-750">
              <span className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Hasil Analisis Terstruktur:</span>
              <div className="space-y-2 text-xs">
                <div className="p-2.5 rounded-xl bg-slate-800/90 border border-slate-700/80 flex justify-between items-center">
                  <span>Isu 1: <strong>AC di ruang 402 rusak</strong></span>
                  <CategoryBadge code="FAS" showLabel={false} />
                </div>
                <div className="p-2.5 rounded-xl bg-slate-800/90 border border-slate-700/80 flex justify-between items-center">
                  <span>Isu 2: <strong>Error submit tugas di portal</strong></span>
                  <CategoryBadge code="AKD" showLabel={false} />
                </div>
                <div className="text-[11px] text-slate-400 pt-1">
                  ✓ Bukti kalimat diverifikasi • Penyamaran identitas otomatis aktif
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
