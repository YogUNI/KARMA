import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Textarea from '../components/Textarea';
import Input from '../components/Input';
import Card from '../components/Card';
import { api } from '../lib/api';

export default function Kirim() {
  const navigate = useNavigate();

  const [text, setText] = useState('');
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
      setError(err.message || 'Gagal mengirim keluhan. Silakan periksa koneksi dan coba lagi.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-2xl mx-auto py-4 space-y-8">
        {/* Header Section */}
        <div className="space-y-2">
          <Link to="/" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-brand-700 transition-colors">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Kembali ke Beranda
          </Link>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Formulir Keluhan Bebas</h1>
          <p className="text-sm text-slate-600 leading-relaxed">
            Sampaikan kendala akademik, perkuliahan, atau fasilitas kampusmu apa adanya. Sistem kami memahami bahasa sehari-hari, singkatan, dan multi-masalah.
          </p>
        </div>

        {/* Notice Privasi & Etika (FR-05) */}
        <div className="p-4 bg-emerald-50/70 border border-emerald-200/90 rounded-2xl flex items-start gap-3.5 text-emerald-900">
          <div className="p-1.5 bg-emerald-100 rounded-lg text-emerald-700 mt-0.5 shrink-0">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
          </div>
          <div className="text-xs space-y-1">
            <span className="font-bold text-emerald-950 block">Privasi Kamu Dilindungi</span>
            <p className="leading-relaxed opacity-90">
              Data keluhan digunakan untuk keperluan peningkatan layanan kampus & riset NLP. Data pribadi (nama, NIM, kontak) <strong>otomatis disamarkan</strong> secara lokal sebelum diproses. Mohon tidak mencantumkan data pribadi pihak lain yang tidak relevan.
            </p>
          </div>
        </div>

        {/* Main Form Card */}
        <Card className="p-6 sm:p-8 space-y-6">
          <form onSubmit={handleSubmit} className="space-y-6">
            <Textarea
              label="Apa yang ingin kamu keluhkan?"
              required
              id="keluhan-text"
              name="text"
              rows={6}
              value={text}
              onChange={(e) => setText(e.target.value)}
              charCount={charCount}
              minChar={10}
              maxChar={3000}
              placeholder="Ceritain aja masalahnya, bebas pakai bahasa sehari-hari. Contoh: 'min tolong dong proyektor di ruang 402 rusak pas matkul algo, terus ac-nya juga mati panas bgt ga konsen belajar...'"
              helperText={
                charCount < 10
                  ? 'Minimal 10 karakter agar sistem dapat memahami konteks masalahmu.'
                  : 'Tulis sejelas mungkin agar unit kampus terkait bisa cepat menindaklanjuti.'
              }
            />

            {/* Opsi Kirim Anonim (FR-02) */}
            <div className="pt-2 border-t border-slate-100 space-y-4">
              <label className="flex items-start gap-3 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={isAnonymous}
                  onChange={(e) => setIsAnonymous(e.target.checked)}
                  className="mt-1 w-4 h-4 text-brand-600 rounded border-slate-300 focus:ring-brand-500 focus:ring-2 cursor-pointer"
                />
                <div className="flex flex-col">
                  <span className="text-sm font-bold text-slate-800">Kirim secara Anonim (Rekomendasi)</span>
                  <span className="text-xs text-slate-500 leading-relaxed">
                    Identitasmu tidak akan dicatat atau ditampilkan ke admin kampus.
                  </span>
                </div>
              </label>

              {/* Input Kontak Opsional jika tidak anonim */}
              {!isAnonymous && (
                <div className="pt-2 pl-7 animate-in fade-in duration-200">
                  <Input
                    label="Kontak / Email Mahasiswa (Opsional)"
                    id="contact"
                    name="contact"
                    type="email"
                    placeholder="misal: nama@kampus.ac.id atau 0812xxxx"
                    value={contact}
                    onChange={(e) => setContact(e.target.value)}
                    helperText="Hanya diisi jika kamu ingin admin dapat menghubungi balik perihal tindak lanjut."
                  />
                </div>
              )}
            </div>

            {/* Error Banner */}
            {error && (
              <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2">
                <svg className="w-4 h-4 text-rose-600 shrink-0" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
                <span>{error}</span>
              </div>
            )}

            {/* Action Button */}
            <div className="pt-2">
              <Button
                type="submit"
                size="lg"
                isLoading={isLoading}
                disabled={isSubmitDisabled}
                className="w-full text-base font-bold shadow-soft-sm shadow-brand-500/20"
              >
                {isLoading ? 'Menganalisis & Mengirim...' : 'Kirim Keluhan'}
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </Layout>
  );
}
