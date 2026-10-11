import { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Textarea from '../components/Textarea';
import Input from '../components/Input';
import Card from '../components/Card';
import { api } from '../lib/api';

export default function Kirim() {
  const navigate = useNavigate();
  const location = useLocation();

  const [text, setText] = useState(location.state?.prefillText || '');
  const [isAnonymous, setIsAnonymous] = useState(true);
  const [contact, setContact] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const charCount = text.length;
  const isSubmitDisabled = charCount < 10 || charCount > 3000 || isLoading;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (isSubmitDisabled) return;

    setError('');
    setIsLoading(true);

    try {
      const res = await api.kirimKeluhan({
        text,
        is_anonymous: isAnonymous,
        contact: isAnonymous ? null : contact.trim() || null,
      });

      // Arahkan ke halaman sukses membawa ticket_code
      navigate(`/sukses?ticket=${res.ticket_code}`, {
        state: { ticket_code: res.ticket_code, is_anonymous: isAnonymous },
      });
    } catch (err) {
      setError(err.message || 'Gagal mengirim aspirasi. Silakan periksa koneksi dan coba lagi.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-2xl mx-auto px-4 sm:px-0 py-4 sm:py-8 space-y-6 sm:space-y-8">
        {/* Header Section */}
        <div className="space-y-2">
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-slate-900 transition-colors"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Kembali ke Beranda
          </Link>
          <h1 className="font-heading text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Formulir Aspirasi Mahasiswa Universitas Mercu Buana
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
            Sampaikan kendala fasilitas Kampus Meruya/Menteng, kendala portal SIA UMB, perkuliahan, administrasi BAA, maupun layanan kemahasiswaan tanpa ragu. Tulis apa adanya dengan bahasa santai.
          </p>
        </div>

        {/* Banner Identitas Visual UMB */}
        <div className="relative rounded-2xl overflow-hidden border border-slate-200/90 shadow-soft-xs">
          <img
            src="/images/umb_meruya_campus.jpg"
            alt="Kampus Universitas Mercu Buana"
            className="w-full h-32 sm:h-36 object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-brand-950/90 via-brand-950/40 to-transparent flex items-end p-4">
            <div className="text-white">
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-amber-300 block">
                SENTRA ASPIRASI CIVITAS AKADEMIKA
              </span>
              <p className="font-heading font-bold text-sm text-white">
                Universitas Mercu Buana • Kampus Meruya &amp; Menteng
              </p>
            </div>
          </div>
        </div>

        {/* Notice Jaminan Kerahasiaan (Trust & Calm) */}
        <div className="p-4 bg-white border border-slate-200 rounded-xl space-y-1.5 shadow-soft-xs">
          <div className="flex items-center gap-2 text-xs font-heading font-bold text-slate-800">
            <svg className="w-4 h-4 text-emerald-700 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
            <span>Kerahasiaan Identitas Dijamin Sistem UMB</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Data pribadi (seperti nama mahasiswa, NIM UMB, nomor telepon, dan nomor ruang) secara otomatis disaring dan disamarkan secara lokal sebelum ditelaah oleh biro kampus terkait.
          </p>
        </div>

        {/* Main Form Card */}
        <Card className="p-5 sm:p-7 space-y-6">
          <form onSubmit={handleSubmit} className="space-y-6">
            <Textarea
              label="Tuliskan kendala atau aspirasi Anda di Universitas Mercu Buana"
              required
              id="keluhan-text"
              name="text"
              rows={6}
              value={text}
              onChange={(e) => setText(e.target.value)}
              charCount={charCount}
              minChar={10}
              maxChar={3000}
              placeholder="Ceritakan kendala yang Anda alami. Boleh menggunakan bahasa sehari-hari atau singkatan. Contoh: 'AC di ruang D-202 Kampus Meruya mati sudah 2 hari pas kuliah, dan waktu bayar UKT virtual account BIAKU kemarin belum update statusnya di SIA UMB...'"
              helperText={
                charCount < 10
                  ? 'Ketik minimal 10 karakter agar sistem dapat mengenali konteks keluhan Anda.'
                  : 'Sistem dapat mengenali beberapa masalah sekaligus (multi-kategori) dalam satu pesan.'
              }
            />

            {/* Opsi Kirim Anonim (FR-02) */}
            <div className="pt-3 border-t border-slate-100 space-y-4">
              <label className="flex items-start gap-3 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={isAnonymous}
                  onChange={(e) => setIsAnonymous(e.target.checked)}
                  className="mt-1 w-4 h-4 text-brand-900 rounded border-slate-300 focus:ring-brand-900 cursor-pointer"
                />
                <div className="flex flex-col">
                  <span className="text-sm font-heading font-bold text-slate-800">
                    Kirim secara Anonim (Sangat Disarankan)
                  </span>
                  <span className="text-xs text-slate-500 leading-relaxed">
                    Identitas Anda tidak akan disimpan maupun ditampilkan ke petugas penelaah kampus.
                  </span>
                </div>
              </label>

              {/* Input Kontak Opsional jika memilih tidak anonim */}
              {!isAnonymous && (
                <div className="pt-2 pl-7 animate-in fade-in duration-150">
                  <Input
                    label="Kontak / Alamat Surel Mahasiswa (Opsional)"
                    id="contact"
                    name="contact"
                    type="email"
                    placeholder="Contoh: nama@kampus.ac.id atau 0812xxxx"
                    value={contact}
                    onChange={(e) => setContact(e.target.value)}
                    helperText="Hanya diisi jika Anda menghendaki petugas menghubungi Anda kembali untuk konfirmasi lanjutan."
                  />
                </div>
              )}
            </div>

            {/* Error Banner */}
            {error && (
              <div className="p-3.5 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2">
                <svg className="w-4 h-4 text-rose-600 shrink-0" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
                <span>{error}</span>
              </div>
            )}

            {/* Action Button */}
            <div className="pt-1">
              <Button
                type="submit"
                size="lg"
                isLoading={isLoading}
                disabled={isSubmitDisabled}
                className="w-full text-sm font-heading font-bold"
              >
                {isLoading ? 'Sedang Memproses & Mengirim Laporan...' : 'Kirim Aspirasi / Keluhan'}
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </Layout>
  );
}
