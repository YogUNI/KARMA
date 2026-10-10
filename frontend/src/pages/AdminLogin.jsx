import { Link } from 'react-router-dom';

export default function AdminLogin() {
  return (
    <div className="min-h-screen bg-slate-900 p-6 flex flex-col items-center justify-center text-white">
      <div className="max-w-md w-full bg-slate-800 p-8 rounded-2xl shadow-xl border border-slate-700">
        <h1 className="text-2xl font-bold">Masuk Portal Admin</h1>
        <p className="text-slate-400 text-sm mt-1">Panel Triase Keluhan Mahasiswa KARMA</p>

        <div className="mt-6 p-4 bg-slate-750 border border-slate-700 rounded-xl text-center text-slate-400">
          Placeholder Login Form T-45
        </div>

        <Link to="/" className="block text-center mt-6 text-sm text-slate-400 hover:text-white">
          ← Kembali ke Halaman Utama
        </Link>
      </div>
    </div>
  );
}
