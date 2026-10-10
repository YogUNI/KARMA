import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-emerald-50/30 flex flex-col items-center justify-center p-6 text-slate-800">
      <div className="max-w-2xl w-full text-center space-y-8">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-100/80 text-emerald-800 text-sm font-semibold tracking-wide">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          KARMA • Keluhan Akademik & Respons Mahasiswa Otomatis
        </div>
        
        <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight">
          Sampaikan Keluhan Kampus <br />
          <span className="text-emerald-600">Bebas dengan Bahasa Sehari-hari</span>
        </h1>
        
        <p className="text-lg text-slate-600 max-w-xl mx-auto leading-relaxed">
          Punya unek-unek soal kuliah, dosen, atau fasilitas? Ceritain apa adanya. Sistem kami memahami bahasa santai, menjaga privasimu, dan menyalurkannya langsung ke pihak kampus.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center pt-4">
          <Link
            to="/kirim"
            className="w-full sm:w-auto px-8 py-4 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl shadow-lg shadow-emerald-600/20 transition-all text-center"
          >
            Tulis Keluhan Sekarang
          </Link>
          <Link
            to="/status"
            className="w-full sm:w-auto px-8 py-4 bg-white hover:bg-slate-50 text-slate-700 font-semibold border border-slate-200 rounded-xl shadow-sm transition-all text-center"
          >
            Cek Status Tiket
          </Link>
        </div>

        <div className="pt-12 border-t border-slate-200/80 text-sm text-slate-500 flex justify-between items-center">
          <span>Proyek Riset NLP Kampus • 2026</span>
          <Link to="/admin/login" className="hover:text-emerald-700 font-medium">
            Portal Admin →
          </Link>
        </div>
      </div>
    </div>
  );
}
