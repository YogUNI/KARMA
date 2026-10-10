import { useLocation, useSearchParams, Link, Navigate } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Card from '../components/Card';
import Button from '../components/Button';
import TicketBadge from '../components/TicketBadge';

export default function Sukses() {
  const [searchParams] = useSearchParams();
  const location = useLocation();

  const ticketCode = searchParams.get('ticket') || location.state?.ticket_code;

  if (!ticketCode) {
    return <Navigate to="/kirim" replace />;
  }

  return (
    <Layout>
      <div className="max-w-xl mx-auto py-8 text-center space-y-8 animate-in fade-in duration-300">
        <div className="w-16 h-16 bg-brand-100 text-brand-600 rounded-3xl flex items-center justify-center mx-auto shadow-soft-sm shadow-brand-500/10">
          <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
          </svg>
        </div>

        <div className="space-y-2">
          <span className="text-xs font-bold text-brand-700 uppercase tracking-widest bg-brand-50 px-3 py-1 rounded-full">
            Berhasil Diproses Sistem
          </span>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Keluhan Kamu Telah Terkirim!</h1>
          <p className="text-sm text-slate-600 max-w-md mx-auto leading-relaxed">
            Data keluhanmu telah dienkripsi & disamarkan. Simpan kode tiket di bawah untuk memantau status atau melihat balasan dari pihak kampus.
          </p>
        </div>

        {/* Ticket Box */}
        <Card className="p-8 space-y-6 bg-gradient-to-b from-white to-slate-50/50">
          <div className="flex flex-col items-center justify-center gap-3">
            <TicketBadge code={ticketCode} className="scale-110" />
            <p className="text-xs text-slate-400 mt-2">
              Klik tombol <strong className="text-slate-600">Salin</strong> untuk menyimpan ke clipboard ponsel / komputermu.
            </p>
          </div>

          <div className="p-4 bg-slate-100/80 rounded-xl text-xs text-slate-600 text-left space-y-2 border border-slate-200/80">
            <span className="font-bold text-slate-800 flex items-center gap-1.5">
              <svg className="w-4 h-4 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Apa langkah selanjutnya?
            </span>
            <ul className="list-disc pl-5 space-y-1 text-slate-500">
              <li>Sistem telah membedah keluhanmu ke kategori dan prioritas yang relevan.</li>
              <li>Admin kampus akan meninjau dan menyiapkan tanggapan resmi.</li>
              <li>Kamu bisa mengecek status kapan saja di halaman <strong>Cek Status</strong> menggunakan kode tiket ini.</li>
            </ul>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <Link to={`/status?ticket=${ticketCode}`} className="flex-1">
              <Button size="md" className="w-full">
                Lihat Status Tiket Ini
              </Button>
            </Link>
            <Link to="/kirim" className="flex-1">
              <Button variant="secondary" size="md" className="w-full">
                Tulis Keluhan Lain
              </Button>
            </Link>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
