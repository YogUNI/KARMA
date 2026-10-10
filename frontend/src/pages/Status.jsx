import { Link } from 'react-router-dom';

export default function Status() {
  return (
    <div className="min-h-screen bg-slate-50 p-6 flex flex-col items-center justify-center">
      <div className="max-w-md w-full bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
        <Link to="/" className="text-sm font-medium text-emerald-600 hover:underline">← Kembali ke Beranda</Link>
        <h1 className="text-2xl font-bold text-slate-900 mt-4">Pantau Status Keluhan</h1>
        <p className="text-slate-600 text-sm mt-1">Masukkan 8 karakter kode tiket keluhanmu.</p>
        
        <div className="mt-6 p-4 bg-slate-50 border border-slate-200 rounded-xl text-center text-slate-500">
          Placeholder Status Checker T-44.2
        </div>
      </div>
    </div>
  );
}
