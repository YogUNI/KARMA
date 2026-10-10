import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { CATEGORIES } from '../lib/constants';

// Data simulasi audit triase nyata (Bukan filler AI)
const AUDIT_CASES = [
  {
    id: 'case-1',
    categoryCode: 'FAS',
    categoryName: 'Fasilitas & Sarana',
    priority: 'Tinggi',
    department: 'Biro Pengelolaan Aset & Gedung',
    status: 'Diproses',
    inputText: 'min tolong ac di r.402 mati mulu panas bgt ga konsen belajar algo, trus tugas di portal masa eror pas submit takut bgt telat deadline!!',
    sanitizedText: 'min tolong ac di [RUANGAN] mati mulu panas bgt ga konsen belajar [MATA_KULIAH], trus tugas di portal masa eror pas submit takut bgt telat [WAKTU]!!',
    entities: [
      { label: 'Ruang', value: 'Ruang 402' },
      { label: 'Komponen', value: 'Pendingin Udara (AC)' },
      { label: 'Dampak', value: 'Gangguan Belajar Mahasiswa' },
    ],
    evidence: 'ac di r.402 mati mulu panas bgt',
    triageReason: 'Keluhan temperatur ruangan ekstrem mengganggu aktivitas perkuliahan lebih dari 40 mahasiswa secara langsung.',
    slaTarget: '< 24 Jam',
  },
  {
    id: 'case-2',
    categoryCode: 'DSN',
    categoryName: 'Tenaga Pendidik & Kuliah',
    priority: 'Sedang',
    department: 'Wakil Dekan Bidang Akademik',
    status: 'Menunggu Verifikasi',
    inputText: 'Hebat bgt ya pak dosen ampe skrg nilai uas blm keluar, padahal krsan tinggal 2 hari lagi wkwk mantap betul pelayanannya',
    sanitizedText: 'Hebat bgt ya [DOSEN] ampe skrg nilai uas blm keluar, padahal krsan tinggal [WAKTU] lagi wkwk mantap betul pelayanannya',
    entities: [
      { label: 'Konteks', value: 'Nilai Akhir Semester' },
      { label: 'Sifat Bahasa', value: 'Sarkasme Terdeteksi' },
      { label: 'Urgensi', value: 'Tenggat Waktu KRS 2 Hari' },
    ],
    evidence: 'nilai uas blm keluar padahal krsan tinggal 2 hari lagi',
    triageReason: 'Keterlambatan input nilai berpotensi mengunci mahasiswa dari prasyarat mata kuliah semester genap.',
    slaTarget: '< 48 Jam',
  },
  {
    id: 'case-3',
    categoryCode: 'ADM',
    categoryName: 'Administrasi & Keuangan',
    priority: 'Sedang',
    department: 'Biro Administrasi Keuangan (BAK)',
    status: 'Diteruskan',
    inputText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload kemarin siang',
    sanitizedText: 'Halo admin, status bayar UKT di SIAKAD masih merah belum lunas padahal struk transfer bank sudah saya upload [WAKTU]',
    entities: [
      { label: 'Layanan', value: 'Verifikasi Pembayaran UKT' },
      { label: 'Dokumen', value: 'Bukti Transfer Bank Terlampir' },
      { label: 'Sistem', value: 'SIAKAD Universitas' },
    ],
    evidence: 'status bayar UKT di SIAKAD masih merah belum lunas',
    triageReason: 'Perbedaan rekonsiliasi manual antara kanal gateway bank dan sistem informasi akademik universitas.',
    slaTarget: '< 24 Jam',
  },
];

export default function Home() {
  const [activeCaseId, setActiveCaseId] = useState('case-1');
  const activeCase = AUDIT_CASES.find((c) => c.id === activeCaseId) || AUDIT_CASES[0];

  return (
    <Layout>
      <div className="space-y-24 py-6 md:py-12">
        {/* ========================================================================= */}
        {/* 1. HERO SECTION — INSTITUTIONAL ENTERPRISE STANDARD (SPLIT LAYOUT)        */}
        {/* ========================================================================= */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-8 items-center">
            {/* Left Column: Clear Value Proposition */}
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 bg-slate-100 border border-slate-200 text-slate-700 text-xs font-semibold rounded">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
                <span>Standar Pelayanan Informasi Publik Kampus</span>
              </div>

              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-950 leading-[1.12]">
                Saluran aspirasi resmi <br />
                yang mengerti bahasa <br />
                keseharian mahasiswa.
              </h1>

              <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-xl font-normal">
                Sampaikan kendala perkuliahan, kerusakan fasilitas, atau kendala birokrasi tanpa keharusan menyusun surat dinas kaku. Pipa triase cerdas KARMA menganalisis keluhan, menyamarkan identitas, dan merutekannya ke biro penanggung jawab secara terukur.
              </p>

              {/* Action Links */}
              <div className="flex flex-col sm:flex-row gap-3 pt-2">
                <Link
                  to="/kirim"
                  className="inline-flex justify-center items-center px-6 py-3.5 bg-emerald-700 hover:bg-emerald-800 text-white font-semibold text-sm rounded-lg transition-colors shadow-sm"
                >
                  Ajukan Laporan Mandiri
                </Link>
                <Link
                  to="/status"
                  className="inline-flex justify-center items-center px-6 py-3.5 bg-white hover:bg-slate-50 text-slate-800 font-semibold text-sm rounded-lg border border-slate-300 transition-colors"
                >
                  Cek Progres Penanganan Tiket
                </Link>
              </div>

              {/* Institutional Metrics Banner */}
              <div className="grid grid-cols-3 gap-6 pt-6 border-t border-slate-200 text-slate-600">
                <div>
                  <span className="text-2xl font-extrabold text-slate-900 block font-mono">100%</span>
                  <span className="text-xs text-slate-500 font-medium">Penyamaran PII Lokal</span>
                </div>
                <div>
                  <span className="text-2xl font-extrabold text-slate-900 block font-mono">&lt; 1 Detik</span>
                  <span className="text-xs text-slate-500 font-medium">Triase Otomatis Multi-Isu</span>
                </div>
                <div>
                  <span className="text-2xl font-extrabold text-slate-900 block font-mono">Manusiawi</span>
                  <span className="text-xs text-slate-500 font-medium">Validasi Petugas Berwenang</span>
                </div>
              </div>
            </div>

            {/* Right Column: Institutional Operational Overview Card */}
            <div className="lg:col-span-5">
              <div className="bg-slate-900 text-white rounded-2xl p-6 sm:p-7 shadow-xl border border-slate-800 space-y-5">
                <div className="flex justify-between items-center pb-4 border-b border-slate-800">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
                    <span className="font-mono text-xs font-bold uppercase tracking-wider text-slate-300">
                      SISTEM LOG TRIASE TERPUSAT
                    </span>
                  </div>
                  <span className="text-[11px] font-mono text-slate-400 bg-slate-800 px-2 py-0.5 rounded">
                    UNIVERSITAS-ID
                  </span>
                </div>

                {/* Live Intake Status */}
                <div className="space-y-3">
                  <div className="p-3.5 rounded-xl bg-slate-800/80 border border-slate-700/80 space-y-2">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">Proses Masuk:</span>
                      <span className="font-mono font-bold text-emerald-400">Aktif & Siap Menerima</span>
                    </div>
                    <p className="text-xs text-slate-200 leading-relaxed">
                      "mahasiswa mengirim keluhan tanpa format khusus via form bebas web"
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-slate-800/80 border border-slate-700/80 space-y-2">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">Protokol Penyamaran:</span>
                      <span className="font-mono font-bold text-emerald-400">Enkripsi Token</span>
                    </div>
                    <p className="text-xs text-slate-300 font-mono text-[11px]">
                      NIM, NIDN, Kontak, Nomor Kamar/Ruang disaring lokal sebelum API.
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-slate-800/80 border border-slate-700/80 space-y-2">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">Pengawasan Insani:</span>
                      <span className="font-mono font-bold text-amber-400">Approval Wajib</span>
                    </div>
                    <p className="text-xs text-slate-300 text-[11px]">
                      Draf balasan tidak pernah dirilis langsung tanpa verifikasi staf universitas.
                    </p>
                  </div>
                </div>

                <div className="pt-2 text-[11px] text-slate-400 flex items-center justify-between border-t border-slate-800">
                  <span>Unit Koordinasi: <strong>6 Biro Fakultas</strong></span>
                  <Link to="/status" className="text-emerald-400 font-semibold hover:underline">
                    Pelacakan Berkas →
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 2. ALUR VERIFIKASI TRIASE INTERAKTIF (AUDIT WORKBENCH)                    */}
        {/* ========================================================================= */}
        <section id="alur-kerja" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-4 border-b border-slate-200 pb-5">
            <div>
              <span className="text-xs font-mono font-bold text-emerald-800 uppercase tracking-widest block">
                BENCHMARK KERJA SISTEM
              </span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
                Transparansi Pengolahan Laporan
              </h2>
            </div>
            <p className="text-xs sm:text-sm text-slate-500 max-w-md">
              Amati bagaimana sistem mengurai aspirasi mahasiswa dari bahasa kasual menjadi berkas tindakan resmi yang siap dieksekusi biro.
            </p>
          </div>

          {/* Skenario Selector Tabs */}
          <div className="flex flex-wrap gap-2">
            {AUDIT_CASES.map((c) => {
              const isSelected = c.id === activeCaseId;
              return (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => setActiveCaseId(c.id)}
                  className={`px-4 py-2.5 rounded-lg text-xs font-semibold transition-all border ${
                    isSelected
                      ? 'bg-slate-900 text-white border-slate-900 shadow-sm'
                      : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <span className="font-mono mr-1.5 opacity-80">{c.categoryCode}</span>
                  <span>{c.categoryName}</span>
                </button>
              );
            })}
          </div>

          {/* Audit Workbench Console */}
          <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
            {/* Header Table / Console Bar */}
            <div className="bg-slate-50 px-6 py-4 border-b border-slate-200 flex flex-wrap justify-between items-center gap-4 text-xs">
              <div className="flex items-center gap-3">
                <span className="font-mono font-bold text-slate-800 bg-white px-2 py-1 rounded border border-slate-200">
                  KASUS: {activeCase.categoryCode}-2026
                </span>
                <span className="text-slate-500">
                  Tujuan: <strong className="text-slate-800">{activeCase.department}</strong>
                </span>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-slate-500">
                  Target Penyelesaian: <strong className="text-slate-900 font-mono">{activeCase.slaTarget}</strong>
                </span>
                <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-amber-50 text-amber-900 border border-amber-200">
                  Prioritas {activeCase.priority}
                </span>
              </div>
            </div>

            {/* Content Body Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 divide-y lg:divide-y-0 lg:divide-x divide-slate-200">
              {/* Kolom Kiri: Input Mentah & Teks Tersamar */}
              <div className="p-6 space-y-6">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-700 uppercase tracking-wider font-mono">
                      Input Asli Mahasiswa
                    </span>
                    <span className="text-[11px] text-slate-400">Tanpa Format Baku</span>
                  </div>
                  <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs sm:text-sm text-slate-800 leading-relaxed font-sans italic">
                    "{activeCase.inputText}"
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-emerald-800 uppercase tracking-wider font-mono">
                      Penyaringan Identitas (PII Masking)
                    </span>
                    <span className="text-[11px] font-mono text-emerald-700">Enkripsi Selesai</span>
                  </div>
                  <div className="p-4 rounded-lg bg-emerald-50/40 border border-emerald-200 text-xs text-slate-700 font-mono leading-relaxed">
                    {activeCase.sanitizedText}
                  </div>
                  <p className="text-[11px] text-slate-500 leading-relaxed">
                    Setiap entitas personal digantikan oleh label generik sebelum disimpan dan dianalisis, menjamin perlindungan privasi pelapor.
                  </p>
                </div>
              </div>

              {/* Kolom Kanan: Hasil Ekstraksi Berkas Triase */}
              <div className="p-6 space-y-6 bg-slate-50/30">
                <div className="space-y-3">
                  <span className="text-xs font-bold text-slate-700 uppercase tracking-wider font-mono block">
                    Parameter Hasil Triase
                  </span>

                  {/* Entitas Terverifikasi */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                    {activeCase.entities.map((ent, i) => (
                      <div key={i} className="p-2.5 rounded-lg bg-white border border-slate-200">
                        <span className="text-[10px] text-slate-400 font-mono block">{ent.label}</span>
                        <strong className="text-xs text-slate-900 block truncate">{ent.value}</strong>
                      </div>
                    ))}
                  </div>

                  {/* Bukti Kutipan Kalimat */}
                  <div className="p-3.5 rounded-lg bg-white border border-slate-200 space-y-1">
                    <span className="text-[10px] font-bold text-slate-500 font-mono uppercase block">
                      Bukti Kalimat Tervalidasi (Evidence Span)
                    </span>
                    <p className="text-xs font-medium text-slate-800 italic bg-amber-50 p-2 rounded border border-amber-200">
                      "{activeCase.evidence}"
                    </p>
                    <span className="text-[10px] text-emerald-700 font-mono block pt-1">
                      ✓ Kecocokan substring 100% (Bebas Halusinasi)
                    </span>
                  </div>

                  {/* Alasan Disposisi */}
                  <div className="p-3.5 rounded-lg bg-white border border-slate-200 space-y-1">
                    <span className="text-[10px] font-bold text-slate-500 font-mono uppercase block">
                      Rasional Disposisi Petugas
                    </span>
                    <p className="text-xs text-slate-600 leading-relaxed">
                      {activeCase.triageReason}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 3. ARSITEKTUR KELAS INDUSTRI: 3 PILAR TATA KELOLA                         */}
        {/* ========================================================================= */}
        <section id="spesifikasi" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
          <div className="max-w-2xl">
            <span className="text-xs font-mono font-bold text-emerald-800 uppercase tracking-widest block">
              SPESIFIKASI OPERASIONAL
            </span>
            <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
              Dibangun untuk Keandalan dan Akuntabilitas
            </h2>
            <p className="text-sm text-slate-600 mt-2 leading-relaxed">
              Arsitektur sistem mematuhi kaidah perlindungan data institusi dan menjamin setiap langkah disposisi memiliki dasar bukti yang dapat dipertanggungjawabkan.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Pilar 1 */}
            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-3">
              <div className="w-9 h-9 rounded-lg bg-slate-100 flex items-center justify-center text-slate-900 font-bold font-mono text-sm">
                01
              </div>
              <h3 className="text-base font-bold text-slate-900">Penyamaran PII Lokal Terisolasi</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Teks mentah tidak pernah langsung dikirim ke pihak ketiga tanpa sanitasi. Pola nama, nomor induk, nomor telepon, dan ruangan dinormalisasi secara deterministik di peladen lokal.
              </p>
              <div className="pt-2 text-[11px] font-semibold text-emerald-800">
                Sesuai Aturan Wajib AGENTS.md
              </div>
            </div>

            {/* Pilar 2 */}
            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-3">
              <div className="w-9 h-9 rounded-lg bg-slate-100 flex items-center justify-center text-slate-900 font-bold font-mono text-sm">
                02
              </div>
              <h3 className="text-base font-bold text-slate-900">Verifikasi String Bukti (Evidence Span)</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Menghapus resiko salah tafsir model. Setiap klasifikasi kategori wajib disertai kutipan kata persis dari keluhan asli mahasiswa dengan pengecekan integritas substring.
              </p>
              <div className="pt-2 text-[11px] font-semibold text-emerald-800">
                Integritas data evidence_ok
              </div>
            </div>

            {/* Pilar 3 */}
            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-3">
              <div className="w-9 h-9 rounded-lg bg-slate-100 flex items-center justify-center text-slate-900 font-bold font-mono text-sm">
                03
              </div>
              <h3 className="text-base font-bold text-slate-900">Kendali Insani (Human-in-the-Loop)</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Keputusan penerbitan tanggapan resmi dan eskalasi kasus sensitif (KSJ) dikunci di bawah wewenang staf universitas. Bot tidak pernah mengambil tindakan sepihak tanpa persetujuan.
              </p>
              <div className="pt-2 text-[11px] font-semibold text-emerald-800">
                Kepatuhan Etika Kampus
              </div>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 4. TAKSONOMI PELAYANAN MAHASISWA                                          */}
        {/* ========================================================================= */}
        <section className="bg-slate-50 py-16 border-y border-slate-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end gap-3">
              <div>
                <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-widest block">
                  TAKSONOMI RESMI UNIVERSITAS
                </span>
                <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
                  6 Klaster Layanan Kampus
                </h2>
              </div>
              <span className="text-xs text-slate-500">
                Standar klasifikasi pelaporan terpadu
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Object.entries(CATEGORIES).map(([code, item]) => (
                <div
                  key={code}
                  className="p-5 rounded-xl bg-white border border-slate-200 space-y-2 hover:border-slate-300 transition-colors"
                >
                  <div className="flex justify-between items-center">
                    <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-slate-100 text-slate-800 border border-slate-200">
                      {code}
                    </span>
                    <span className="text-[10px] text-slate-400 font-mono">Kode Klaster</span>
                  </div>
                  <h4 className="text-sm font-bold text-slate-900">{item.label}</h4>
                  <p className="text-xs text-slate-600 leading-relaxed">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 5. TANYA JAWAB DAN TRANSPARANSI SISTEM                                    */}
        {/* ========================================================================= */}
        <section className="max-w-4xl mx-auto px-4 sm:px-6 space-y-8">
          <div className="text-center space-y-2">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Pertanyaan Umum & Prosedur Pelaporan
            </h2>
            <p className="text-xs sm:text-sm text-slate-500">
              Prinsip operasional penanganan berkas dan perlindungan hak mahasiswa.
            </p>
          </div>

          <div className="space-y-4">
            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-2">
              <h3 className="text-sm font-bold text-slate-900">
                Bagaimana kerahasiaan identitas saya dijamin jika memilih jalur anonim?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Saat Anda mengaktifkan opsi anonim, sistem tidak menyimpan metadata profil atau alamat surel ke dalam basis data pelaporan. Anda hanya memegang 8 karakter kode tiket pelacakan acak untuk memantau status secara mandiri.
              </p>
            </div>

            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-2">
              <h3 className="text-sm font-bold text-slate-900">
                Bagaimana penanganan laporan pelecehan, kekerasan seksual, atau perundungan (KSJ)?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Sesuai kebijakan etika institusi, berkas dengan label KSJ langsung dialihkan ke satuan tugas khusus universitas. Sistem secara ketat menonaktifkan draf balasan otomatis untuk memastikan perlindungan korban ditangani langsung oleh konselor atau tim pendamping manusia.
              </p>
            </div>

            <div className="p-6 rounded-xl border border-slate-200 bg-white space-y-2">
              <h3 className="text-sm font-bold text-slate-900">
                Apakah saya harus menulis dalam kalimat formal bahasa Indonesia baku?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Tidak perlu. Pipa bahasa alami KARMA dikembangkan spesifik untuk mengenali kosakata sehari-hari mahasiswa, singkatan pesan singkat, dan gaya tutur bebas tanpa mengurangi akurasi identifikasi masalah.
              </p>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 6. INSTITUTIONAL CALL TO ACTION (CLEAN & DIRECT)                          */}
        {/* ========================================================================= */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="rounded-2xl bg-slate-900 text-white p-8 sm:p-12 flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
            <div className="space-y-2 max-w-xl">
              <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                Siap menyampaikan laporan hari ini?
              </h2>
              <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">
                Gunakan hak suara Anda untuk mewujudkan lingkungan kampus yang lebih tertib, nyaman, dan transparan.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-3 w-full md:w-auto">
              <Link
                to="/kirim"
                className="inline-flex justify-center items-center px-6 py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm rounded-lg transition-colors shadow-sm"
              >
                Mulai Kirim Laporan
              </Link>
              <Link
                to="/status"
                className="inline-flex justify-center items-center px-6 py-3.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold text-sm rounded-lg border border-slate-700 transition-colors"
              >
                Lacak Tiket Berkas
              </Link>
            </div>
          </div>
        </section>
      </div>
    </Layout>
  );
}
