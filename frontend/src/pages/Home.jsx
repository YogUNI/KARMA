import { Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { CATEGORIES } from '../lib/constants';

export default function Home() {
  return (
    <Layout>
      <div className="space-y-16 sm:space-y-24 py-6 sm:py-12">
        {/* ========================================================================= */}
        {/* 1. HERO SECTION — TENANG, TERPERCAYA, MOBILE-FIRST, ZERO AI SLOP         */}
        {/* ========================================================================= */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-3xl space-y-6 sm:space-y-8">
            {/* Status Keamanan Institusi */}
            <div className="inline-flex items-center gap-2 px-3 py-1 bg-white border border-slate-300 text-slate-700 text-xs font-medium rounded-md shadow-soft-xs">
              <span className="w-2 h-2 rounded-full bg-emerald-600"></span>
              <span>Kanal Resmi Penyaluran Aspirasi & Keluhan Kampus</span>
            </div>

            {/* Heading Otoritatif & Tenang */}
            <h1 className="font-heading text-3xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
              Ruang aman bersuara <br className="hidden sm:inline" />
              untuk perbaikan kampus kita.
            </h1>

            {/* Paragraf Nilai Nyata & Relevan */}
            <p className="text-base sm:text-lg text-slate-600 leading-relaxed font-normal max-w-2xl">
              Sampaikan kendala fasilitas, beban perkuliahan, administrasi, maupun perlakuan tidak pantas tanpa rasa cemas. Tulis dengan gaya bahasa sehari-hari Anda—sistem kami menjaga kerahasiaan identitas dan menyalurkannya langsung ke biro terkait.
            </p>

            {/* Aksi Utama (Mobile-First Stacking & Sizing) */}
            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              <Link
                to="/kirim"
                className="inline-flex justify-center items-center px-6 py-3.5 bg-brand-900 hover:bg-brand-950 text-white font-medium text-sm rounded-lg transition-colors shadow-soft-xs"
              >
                Tulis Aspirasi / Keluhan Sekarang
              </Link>
              <Link
                to="/status"
                className="inline-flex justify-center items-center px-6 py-3.5 bg-white hover:bg-slate-50 text-slate-800 font-medium text-sm rounded-lg border border-slate-300 transition-colors shadow-soft-xs"
              >
                Lacak Status Tiket Anda
              </Link>
            </div>

            {/* Banner Jaminan Privasi (Trust First) */}
            <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-soft-xs space-y-2">
              <div className="flex items-center gap-2 text-xs font-heading font-bold text-slate-800">
                <svg className="w-4 h-4 text-emerald-700 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
                <span>Komitmen Kerahasiaan & Keamanan Pelapor</span>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Anda dapat mengirim laporan secara <strong>sepenuhnya anonim</strong>. Identitas pribadi (nama, NIM, kontak, lokasi) secara otomatis disaring dan disamarkan di server internal sebelum diteruskan ke pihak pemeriksa.
              </p>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 2. ALUR PERLINDUNGAN & CARA KERJA (TENANG & TRANSPARAN)                   */}
        {/* ========================================================================= */}
        <section id="cara-kerja" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
          <div className="border-b border-slate-200 pb-4">
            <span className="text-xs font-mono font-semibold text-slate-500 uppercase tracking-wider block">
              ALUR PENANGANAN
            </span>
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
              Bagaimana Laporan Anda Ditindaklanjuti
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Langkah 1 */}
            <div className="p-6 rounded-xl bg-white border border-slate-200 space-y-3 shadow-soft-xs">
              <span className="font-heading font-extrabold text-sm text-brand-900 block font-mono">
                01 / PENGIRIMAN BEBAS
              </span>
              <h3 className="font-heading font-bold text-base text-slate-900">
                Tulis Apa Adanya
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Tidak perlu cemas menyusun bahasa formal. Tulis masalah perkuliahan atau fasilitas sesuai gaya bicara Anda. Sistem menerima keluhan tunggal maupun banyak masalah sekaligus dalam satu pesan.
              </p>
            </div>

            {/* Langkah 2 */}
            <div className="p-6 rounded-xl bg-white border border-slate-200 space-y-3 shadow-soft-xs">
              <span className="font-heading font-extrabold text-sm text-brand-900 block font-mono">
                02 / PENYAMARAN PRIVASI
              </span>
              <h3 className="font-heading font-bold text-base text-slate-900">
                Data Diri Disamarkan Lokal
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Sebelum dianalisis untuk penentuan prioritas, modul penyamar internal membersihkan nama orang, NIM, nomor telepon, dan nomor ruangan untuk memastikan perlindungan penuh bagi mahasiswa.
              </p>
            </div>

            {/* Langkah 3 */}
            <div className="p-6 rounded-xl bg-white border border-slate-200 space-y-3 shadow-soft-xs">
              <span className="font-heading font-extrabold text-sm text-brand-900 block font-mono">
                03 / PENANGANAN MANUSIAWI
              </span>
              <h3 className="font-heading font-bold text-base text-slate-900">
                Diverifikasi Petugas Kampus
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Laporan diteruskan ke biro penanggung jawab. Tanggapan resmi ditinjau langsung oleh petugas universitas sebelum diumumkan di halaman pemantauan tiket Anda.
              </p>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 3. PERLINDUNGAN KHUSUS KASUS SENSITIF (KSJ) — ETHICAL POLICY             */}
        {/* ========================================================================= */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="p-6 sm:p-8 rounded-xl bg-rose-50/60 border border-rose-200 space-y-4">
            <div className="flex items-center gap-2.5 text-rose-900">
              <svg className="w-5 h-5 text-rose-700 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
              <h3 className="font-heading font-bold text-base text-rose-950">
                Protokol Khusus Kasus Sensitif & Perundungan (KSJ)
              </h3>
            </div>
            <p className="text-xs sm:text-sm text-rose-900/90 leading-relaxed max-w-3xl">
              Kami memperlakukan kasus pelecehan, kekerasan seksual, ancaman, dan perundungan dengan tingkat kewaspadaan tertinggi. Pada kategori ini, <strong>sistem tidak pernah membuat balasan otomatis</strong>. Berkas langsung dialihkan ke satuan tugas konseling pendamping universitas untuk pendampingan aman dan tertutup.
            </p>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 4. KATEGORI LAYANAN / TAKSONOMI ASPIRASI KAMPUS                          */}
        {/* ========================================================================= */}
        <section id="klaster" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
          <div className="border-b border-slate-200 pb-4">
            <span className="text-xs font-mono font-semibold text-slate-500 uppercase tracking-wider block">
              BIDANG KELUHAN
            </span>
            <h2 className="font-heading text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
              Kategori yang Dapat Dilaporkan
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(CATEGORIES).map(([code, item]) => (
              <div
                key={code}
                className="p-5 rounded-xl bg-white border border-slate-200 space-y-2 shadow-soft-xs"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-slate-100 text-slate-800 border border-slate-200">
                    {code}
                  </span>
                  {item.sensitive && (
                    <span className="text-[10px] font-bold text-rose-800 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
                      Jalur Khusus
                    </span>
                  )}
                </div>
                <h4 className="font-heading font-bold text-sm text-slate-900">{item.label}</h4>
                <p className="text-xs text-slate-600 leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 5. TANYA JAWAB OPERASIONAL (FAQ) — DIRECT & CLEAR                         */}
        {/* ========================================================================= */}
        <section className="max-w-4xl mx-auto px-4 sm:px-6 space-y-6">
          <div className="text-center space-y-1">
            <h2 className="font-heading text-2xl font-extrabold text-slate-900 tracking-tight">
              Pertanyaan yang Sering Diajukan
            </h2>
            <p className="text-xs text-slate-500">
              Keterbukaan tata kelola perlindungan mahasiswa.
            </p>
          </div>

          <div className="space-y-3">
            <div className="p-5 rounded-xl bg-white border border-slate-200 space-y-1.5 shadow-soft-xs">
              <h3 className="font-heading font-bold text-sm text-slate-900">
                Apakah saya wajib mencantumkan nama atau NIM?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Tidak. Opsi pengiriman anonim tersedia secara penuh. Anda akan menerima 8 karakter kode tiket unik sebagai bukti untuk memantau proses tindak lanjut tanpa perlu mendaftar akun.
              </p>
            </div>

            <div className="p-5 rounded-xl bg-white border border-slate-200 space-y-1.5 shadow-soft-xs">
              <h3 className="font-heading font-bold text-sm text-slate-900">
                Berapa lama laporan saya akan mendapatkan respon?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Sistem mengelompokkan prioritas secara terukur sehingga kendala darurat (seperti fasilitas ruang kelas rusak atau kendala ujian) segera masuk ke antrean utama petugas biro terkait.
              </p>
            </div>

            <div className="p-5 rounded-xl bg-white border border-slate-200 space-y-1.5 shadow-soft-xs">
              <h3 className="font-heading font-bold text-sm text-slate-900">
                Bagaimana jika keluhan saya memuat lebih dari satu masalah?
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Anda cukup menulis semuanya sekaligus dalam satu formulir. Sistem secara otomatis memecah setiap permasalahan dan mendisposisikannya ke masing-masing unit yang bertanggung jawab.
              </p>
            </div>
          </div>
        </section>

        {/* ========================================================================= */}
        {/* 6. CALL TO ACTION BOTTOM BANNER (INSTITUTIONAL CALM)                     */}
        {/* ========================================================================= */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="rounded-xl bg-slate-900 text-white p-6 sm:p-10 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-6">
            <div className="space-y-1.5 max-w-lg">
              <h2 className="font-heading text-xl sm:text-2xl font-extrabold tracking-tight text-white">
                Sampaikan kendala kampus Anda hari ini.
              </h2>
              <p className="text-xs text-slate-300 leading-relaxed">
                Setiap laporan Anda tercatat, terverifikasi, dan membantu mewujudkan tata kelola universitas yang lebih baik.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-2.5 w-full sm:w-auto">
              <Link
                to="/kirim"
                className="inline-flex justify-center items-center px-5 py-3 bg-white text-slate-900 hover:bg-slate-100 font-medium text-xs rounded-lg transition-colors"
              >
                Kirim Aspirasi Mandiri
              </Link>
              <Link
                to="/status"
                className="inline-flex justify-center items-center px-5 py-3 bg-slate-800 text-slate-200 hover:bg-slate-700 font-medium text-xs rounded-lg border border-slate-700 transition-colors"
              >
                Cek Progres Tiket
              </Link>
            </div>
          </div>
        </section>
      </div>
    </Layout>
  );
}
