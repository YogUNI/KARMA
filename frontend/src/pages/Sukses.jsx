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
      <div className="max-w-xl mx-auto px-4 sm:px-0 py-6 sm:py-10 text-center space-y-6 sm:space-y-8 animate-in fade-in duration-200">
        {/* Verification Icon Badge */}
        <div className="w-14 h-14 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded-2xl flex items-center justify-center mx-auto shadow-soft-xs">
          <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
          </svg>
        </div>

        {/* Header Title */}
        <div className="space-y-2">
          <span className="text-[11px] font-mono font-semibold text-slate-500 uppercase tracking-widest bg-slate-100 px-3 py-1 rounded">
            STATUS: TERSIMPAN & TERVERIFIKASI
          </span>
          <h1 className="font-heading text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Laporan Anda Berhasil Diterima
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 max-w-md mx-auto leading-relaxed">
            Data kendala Anda telah dienkripsi dan disalurkan ke sistem triase kampus. Simpan kode tiket di bawah untuk memantau perkembangan tindak lanjut.
          </p>
        </div>

        {/* Ticket Card Box */}
        <Card className="p-6 sm:p-8 space-y-6 text-left">
          <div className="flex flex-col items-center justify-center text-center space-y-3 pb-6 border-b border-slate-100">
            <TicketBadge code={ticketCode} />
            <p className="text-xs text-slate-500">
              Gunakan tombol <strong>Salin</strong> di atas untuk menyimpan kode ke catatan ponsel Anda.
            </p>
          </div>

          <div className="space-y-3 text-xs text-slate-600">
            <span className="font-heading font-bold text-slate-800 text-xs block uppercase tracking-wider">
              Tahapan Penanganan Biro UMB:
            </span>
            <ul className="space-y-2 text-slate-600">
              <li className="flex items-start gap-2">
                <span className="text-slate-400 font-mono font-bold">1.</span>
                <span>Sistem KARMA menyaring PII dan memetakan aduan ke biro UMB yang bertanggung jawab (BAA, Sarpras, BIMA, BIAKU, Satgas PPKS).</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-slate-400 font-mono font-bold">2.</span>
                <span>Petugas berwenang menelaah laporan dan menyusun solusi resmi kampus.</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-slate-400 font-mono font-bold">3.</span>
                <span>Hasil penanganan dapat dicek kapan saja melalui menu <strong>Pantau Berkas</strong>.</span>
              </li>
            </ul>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <Link to={`/status?ticket=${ticketCode}`} className="flex-1">
              <Button size="md" className="w-full text-xs font-heading font-bold">
                Lacak Status Tiket Ini Sekarang
              </Button>
            </Link>
            <Link to="/kirim" className="flex-1">
              <Button variant="secondary" size="md" className="w-full text-xs">
                Kirim Laporan Lain
              </Button>
            </Link>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
