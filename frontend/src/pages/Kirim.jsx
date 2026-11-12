import { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { Layout } from '../components/Layout';
import Button from '../components/Button';
import Textarea from '../components/Textarea';
import Input from '../components/Input';
import Card from '../components/Card';
import { api } from '../lib/api';

const CONTOH_ASPIRASI = [
  {
    kategori: 'BSP • Sarpras Meruya',
    label: 'AC Kelas Mati',
    text: 'AC di ruang D-202 Kampus Meruya mati sudah 2 hari pas perkuliahan, ruangan pengap dan mengganggu konsentrasi belajar mahasiswa.',
  },
  {
    kategori: 'BAP • Akademik SIA',
    label: 'KRS Error & Bentrok',
    text: 'Saat registrasi KRS di portal SIA UMB terjadi error sistem dan jadwal matkul Pemrograman Web bentrok dengan Basis Data.',
  },
  {
    kategori: 'BAK • Keuangan UMB',
    label: 'Validasi UKT Tertunda',
    text: 'Sudah bayar UKT lewat Virtual Account Bank BCA 2 hari lalu tapi di status portal SIA belum terverifikasi lunas.',
  },
  {
    kategori: 'ULT • Layanan Loket',
    label: 'Legalisir Berkas',
    text: 'Permohonan surat pengantar riset dan legalisir ijazah di loket Gedung D belum selesai diproses padahal sudah lewat 3 hari kerja.',
  },
];

const DAFTAR_BIRO = [
  { kode: 'BSP', nama: 'Biro Sarana & Prasarana', desc: 'AC ruang kuliah, lift Menara UMB, kelistrikan, kursi/meja kelas & kebersihan toilet kampus Meruya/Menteng.' },
  { kode: 'BAP', nama: 'Biro Administrasi Pembelajaran', desc: 'Registrasi KRS di portal SIA, pembagian kuota kelas, kurikulum, perbaikan KHS, dan transkrip kelulusan.' },
  { kode: 'ULT', nama: 'Unit Layanan Terpadu', desc: 'Loket fisik Gedung D: legalisir cap basah, surat aktif kuliah, izin magang/riset, dan administrasi ruang.' },
  { kode: 'BTI', nama: 'Biro Teknologi Informasi', desc: 'Server portal SIA down, koneksi WiFi kampus, akun SSO terkunci, LCD proyektor & PC lab komputasi.' },
  { kode: 'BAK', nama: 'Biro Administrasi Keuangan', desc: 'Validasi pelunasan UKT/SPP, kendala Virtual Account perbankan, dispensasi cicilan, dan biaya sidang.' },
  { kode: 'BPM', nama: 'Biro Penjaminan Mutu & Dekanat', desc: 'Audit mutu pengajaran dosen, kehadiran jam tatap muka, transparansi bobot nilai, dan silabus RPS.' },
  { kode: 'DITMAWA', nama: 'Direktorat Kemahasiswaan', desc: 'Organisasi kemahasiswaan (BEM/HIMA/UKM), beasiswa KIP-K, sertifikasi SKP, dispensasi lomba & klinik.' },
  { kode: 'PPKS', nama: 'Satgas PPKS UMB', desc: 'Ruang aman pelaporan kasus kekerasan, pelecehan, dan perundungan dengan proteksi kerahasiaan penuh.' },
  { kode: 'HUMAS', nama: 'Biro Hubungan Masyarakat', desc: 'Informasi publik civitas akademika, kanal osTicket customer care, siaran pers, dan media sosial resmi kampus.' },
  { kode: 'PERPUS', nama: 'Perpustakaan & Riset', desc: 'Layanan literasi Menara Tower Lt. 3, cek plagiarisme Turnitin, akses e-journal Scopus/ScienceDirect & bebas pustaka.' },
  { kode: 'BKP', nama: 'Biro Kepuasan Pengguna / Rektorat', desc: 'Supervisi pengawasan mutu lintas biro, survei kepuasan civitas, dan pelaporan evaluasi pimpinan universitas.' },
];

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

  const handleTemplateClick = (tText) => {
    setText(tText);
  };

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

      navigate(`/sukses?ticket=${res.ticket_code}`, {
        state: { ticket_code: res.ticket_code, is_anonymous: isAnonymous, is_new_submission: true },
      });
    } catch (err) {
      setError(err.message || 'Gagal mengirim aspirasi. Silakan periksa koneksi dan coba lagi.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-8">
        {/* Header Breadcrumb & Judul Halaman */}
        <div className="space-y-2 border-b border-slate-200/90 pb-6">
          <div className="flex items-center gap-2 text-xs font-mono font-medium text-slate-500">
            <Link to="/" className="hover:text-brand-950 transition-colors">
              Beranda UMB
            </Link>
            <span>/</span>
            <span className="text-brand-950 font-bold">Formulir Aspirasi Mahasiswa</span>
          </div>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="font-heading text-2xl sm:text-3xl lg:text-4xl font-extrabold text-brand-950 tracking-tight">
                Ruang Suara Mahasiswa UMB
              </h1>
              <p className="mt-1 text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
                Tuliskan keluhan atau kendala perkuliahan dengan bahasa santaimu. Triase AI KARMA akan merapikan pesan, menyamarkan identitas secara otomatis, dan meneruskannya ke biro penanggung jawab resmi UMB.
              </p>
            </div>
            <div className="shrink-0 flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-heading font-semibold">
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                Sistem Masking Privasi Aktif
              </span>
            </div>
          </div>
        </div>

        {/* Layout 2 Kolom: Kolom Kiri (Form Utama), Kolom Kanan (Panduan Biro & Keamanan UMB) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* KOLOM KIRI (7 Kolom): Formulir Input Utama */}
          <div className="lg:col-span-7 space-y-6">
            {/* Banner Konteks Kampus Meruya & Menteng */}
            <div className="relative rounded-2xl overflow-hidden border border-slate-200/90 shadow-soft-xs bg-brand-950">
              <img
                src="/images/umb_kampus_asli.jpg"
                alt="Kampus Universitas Mercu Buana"
                className="w-full h-28 sm:h-32 object-cover opacity-35"
              />
              <div className="absolute inset-0 bg-gradient-to-r from-brand-950 via-brand-950/80 to-transparent flex items-center p-5">
                <div className="text-white space-y-0.5">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-amber-300">
                    UNIVERSITAS MERCU BUANA
                  </span>
                  <p className="font-heading font-bold text-sm sm:text-base text-white">
                    Sentra Aduan Kampus Meruya, Menteng, &amp; Pejaten
                  </p>
                  <p className="text-[11px] text-slate-300 font-normal">
                    Pesanmu dijamin tidak akan dipublikasikan ke publik secara sembarangan.
                  </p>
                </div>
              </div>
            </div>

            {/* Template Contoh Cepat (Membantu Mahasiswa yang Bingung Menulis) */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-heading font-bold text-slate-700">
                  Gunakan Contoh Keluhan Umum (Klik untuk Memuat):
                </span>
                <span className="text-[11px] text-slate-400 font-mono hidden sm:inline">Bisa disunting kembali</span>
                <span className="text-[10px] text-slate-400 font-mono sm:hidden flex items-center gap-1">
                  <span>Geser</span>
                  <span>→</span>
                </span>
              </div>
              <div className="flex sm:grid sm:grid-cols-2 gap-2 overflow-x-auto sm:overflow-visible no-scrollbar -mx-4 px-4 sm:mx-0 sm:px-0 py-1 scroll-smooth">
                {CONTOH_ASPIRASI.map((item, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => handleTemplateClick(item.text)}
                    className="shrink-0 w-[240px] sm:w-auto text-left p-3 rounded-xl border border-slate-200/80 bg-white hover:bg-amber-50/70 hover:border-amber-300 active:scale-[0.98] transition-all text-xs group shadow-2xs"
                  >
                    <div className="font-heading font-bold text-slate-800 group-hover:text-amber-950 flex items-center justify-between">
                      <span>{item.label}</span>
                      <span className="text-[10px] font-mono text-slate-400 group-hover:text-amber-700">
                        {item.kategori.split('•')[0]}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-500 line-clamp-2 sm:line-clamp-1 mt-1 font-normal leading-relaxed">
                      {item.text}
                    </p>
                  </button>
                ))}
              </div>
            </div>

            {/* Kartu Formulir Pengiriman */}
            <Card className="p-4 sm:p-6 space-y-5 sm:space-y-6">
              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="space-y-2">
                  <Textarea
                    label="Detail Aspirasi / Kendala Anda"
                    required
                    id="keluhan-text"
                    name="text"
                    rows={7}
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    charCount={charCount}
                    minChar={10}
                    maxChar={3000}
                    placeholder="Ceritakan detail kendala yang dialami. Cantumkan lokasi gedung/ruang bila ada fasilitas rusak, atau mata kuliah/kendala sistem jika urusan akademik..."
                    helperText={
                      charCount < 10
                        ? 'Ketik minimal 10 karakter agar sistem dapat mengenali konteks keluhan Anda.'
                        : 'Sistem mengenali beberapa masalah sekaligus (multi-kategori) dalam satu pesan.'
                    }
                  />

                  {/* Tips Singkat Menulis yang Efektif */}
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600 space-y-1">
                    <p className="font-heading font-bold text-slate-800">
                      Tips agar aspirasi cepat ditindaklanjuti biro:
                    </p>
                    <ul className="list-disc list-inside space-y-0.5 text-[11px] text-slate-600">
                      <li>Sebutkan lokasi spesifik (misal: <em>Gedung D Lt. 2</em> atau <em>Perpustakaan Tower</em>).</li>
                      <li>Jelaskan sudah berapa lama masalah berlangsung.</li>
                      <li>Gunakan bahasa wajar tanpa rasa takut, identitas Anda otomatis dirahasiakan.</li>
                    </ul>
                  </div>
                </div>

                {/* Pengaturan Privasi & Anonimitas */}
                <div className="pt-4 border-t border-slate-100 space-y-4">
                  <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                    <label className="flex items-start gap-3 cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={isAnonymous}
                        onChange={(e) => setIsAnonymous(e.target.checked)}
                        className="mt-1 w-4 h-4 text-brand-900 rounded border-slate-300 focus:ring-brand-900 cursor-pointer"
                      />
                      <div className="flex flex-col">
                        <span className="text-sm font-heading font-bold text-slate-800">
                          Kirim secara Anonim (Sangat Direkomendasikan)
                        </span>
                        <span className="text-xs text-slate-600 leading-relaxed mt-0.5">
                          Nama dan kontak mahasiswa tidak akan disertakan dalam berkas disposisi ke biro kampus UMB.
                        </span>
                      </div>
                    </label>
                  </div>

                  {/* Opsi Kontak Tambahan jika tidak anonim */}
                  {!isAnonymous && (
                    <div className="p-3.5 rounded-xl bg-amber-50/80 border border-amber-200 space-y-2 animate-in fade-in duration-150">
                      <Input
                        label="Kontak / Email Mahasiswa UMB (Opsional)"
                        id="contact"
                        name="contact"
                        type="email"
                        placeholder="Contoh: 4152xxxx@student.mercubuana.ac.id atau 0812xxxx"
                        value={contact}
                        onChange={(e) => setContact(e.target.value)}
                        helperText="Hanya digunakan jika tim penelaah biro memerlukan klarifikasi teknis secara langsung."
                      />
                    </div>
                  )}
                </div>

                {/* Banner Error jika gagal */}
                {error && (
                  <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2">
                    <svg className="w-4 h-4 text-rose-600 shrink-0" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                    <span>{error}</span>
                  </div>
                )}

                {/* Tombol Kirim */}
                <div className="pt-2">
                  <Button
                    type="submit"
                    size="lg"
                    isLoading={isLoading}
                    disabled={isSubmitDisabled}
                    className="w-full text-sm font-heading font-bold min-h-[48px] active:scale-[0.98] shadow-soft-sm"
                  >
                    {isLoading ? 'Sedang Memvalidasi & Menyamarkan Identitas...' : 'Kirim Aspirasi Mahasiswa UMB'}
                  </Button>
                </div>
              </form>
            </Card>
          </div>

          {/* KOLOM KANAN (5 Kolom): Direktori Biro UMB & Panduan Alur Penanganan */}
          <div className="lg:col-span-5 space-y-6">
            {/* Box Direktori Singkatan Biro UMB: Collapsible on Mobile, Expanded on Desktop */}
            <details className="group sm:open p-4 sm:p-5 rounded-2xl bg-white border border-slate-200/90 shadow-soft-xs space-y-3 open:space-y-3.5">
              <summary className="flex items-center justify-between cursor-pointer list-none select-none pb-2 sm:pb-3 border-b border-slate-100">
                <div className="space-y-0.5">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400">
                    DIREKTORI BIRO TUJUAN
                  </span>
                  <h3 className="font-heading font-bold text-base text-brand-950 flex items-center gap-2">
                    <span>Biro &amp; Unit Resmi UMB</span>
                    <span className="sm:hidden text-xs text-slate-400 font-normal">
                      (Ketuk Buka)
                    </span>
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-brand-50 text-brand-900 border border-brand-200">
                    11 Unit
                  </span>
                  <svg className="w-4 h-4 text-slate-400 sm:hidden transition-transform group-open:rotate-180" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M19 9l-7 7-7-7" />
                  </svg>
                </div>
              </summary>

              <div className="space-y-2.5 pt-1">
                {DAFTAR_BIRO.map((biro) => (
                  <div
                    key={biro.kode}
                    className="p-3 rounded-xl bg-slate-50/70 border border-slate-200/70 hover:bg-slate-50 transition-colors space-y-1"
                  >
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-extrabold px-1.5 py-0.5 rounded bg-white text-slate-800 border border-slate-200 shadow-2xs">
                        {biro.kode}
                      </span>
                      <span className="font-heading font-bold text-xs text-slate-900">
                        {biro.nama}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600 leading-relaxed pl-0.5">
                      {biro.desc}
                    </p>
                  </div>
                ))}
              </div>
            </details>

            {/* Kartu Jaminan Masking & Satgas PPKS */}
            <div className="p-5 rounded-2xl bg-amber-50/60 border border-amber-200/80 space-y-3">
              <div className="flex items-center gap-2">
                <svg className="w-5 h-5 text-amber-700 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
                <h4 className="font-heading font-bold text-sm text-amber-950">
                  Perlindungan Kasus Sensitif &amp; PPKS
                </h4>
              </div>
              <p className="text-xs text-amber-900/90 leading-relaxed">
                Keluhan terkait kekerasan seksual (Satgas PPKS) atau ancaman psikologis langsung dialihkan ke kanal penanganan khusus bertanda merah dan ditinjau secara personal oleh admin manusia.
              </p>
              <div className="pt-2 border-t border-amber-200/60 flex items-center justify-between text-[11px] text-amber-900 font-mono">
                <span>Standar Etika Kemendikbudristek</span>
                <span className="font-bold">Privasi Terjaga</span>
              </div>
            </div>

            {/* Kartu Alur Setelah Dikirim */}
            <div className="p-5 rounded-2xl bg-white border border-slate-200/90 shadow-soft-xs space-y-3">
              <h4 className="font-heading font-bold text-sm text-slate-900">
                Apa yang terjadi setelah dikirim?
              </h4>
              <ol className="space-y-2.5 text-xs text-slate-600">
                <li className="flex items-start gap-2.5">
                  <span className="w-5 h-5 rounded-full bg-brand-900 text-white font-mono text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                    1
                  </span>
                  <span>Anda akan memperoleh <strong>Kode Tiket 8 Karakter</strong> untuk memantau status aduan.</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <span className="w-5 h-5 rounded-full bg-brand-900 text-white font-mono text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                    2
                  </span>
                  <span>Triase AI mengelompokkan kategori, menilai urgensi, dan mendisposisikan ke biro terkait.</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <span className="w-5 h-5 rounded-full bg-brand-900 text-white font-mono text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                    3
                  </span>
                  <span>Admin UMB memverifikasi tindak lanjut dan memberikan tanggapan resmi yang dapat dicek kapan saja.</span>
                </li>
              </ol>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}

