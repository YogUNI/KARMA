import { Link } from 'react-router-dom';

export default function Sukses() {
  return (
    <div className="min-h-screen bg-slate-50 p-6 flex flex-col items-center justify-center">
      <div className="max-w-md w-full bg-white p-8 rounded-2xl shadow-sm border border-slate-200 text-center">
        <div className="w-12 h-12 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mx-auto mb-4 font-bold text-xl">
          ✓
        </div>
        <h1 className="text-2xl font-bold text-slate-900">Keluhan Terkirim!</h1>
        <p className="text-slate-600 text-sm mt-2">Simpan kode tiket ini untuk memantau respons kampus.</p>
        
        <div className="my-6 p-4 bg-slate-100 rounded-xl font-mono text-xl font-bold tracking-wider text-slate-800">
          KRM-XXXX
        </div>

        <Link to="/status" className="block w-full py-3 bg-emerald-600 text-white font-semibold rounded-xl hover:bg-emerald-700">
          Cek Status Keluhan
        </Link>
      </div>
    </div>
  );
}
