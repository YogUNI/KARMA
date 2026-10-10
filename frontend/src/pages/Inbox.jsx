import { Link } from 'react-router-dom';

export default function Inbox() {
  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Inbox Keluhan Admin</h1>
          <Link to="/" className="text-sm font-medium text-slate-600 hover:text-slate-900">Keluar</Link>
        </div>
        <div className="bg-white p-8 rounded-2xl border border-slate-200 text-center text-slate-500">
          Placeholder Inbox & Filter Triase T-46
        </div>
      </div>
    </div>
  );
}
