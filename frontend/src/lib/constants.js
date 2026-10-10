/**
 * Kontrak taksonomi dan konstanta resmi KARMA (docs/04 & docs/06)
 */

export const CATEGORIES = {
  AKD: { code: 'AKD', label: 'Akademik', color: 'blue' },
  DSN: { code: 'DSN', label: 'Dosen / Pengajar', color: 'indigo' },
  FAS: { code: 'FAS', label: 'Fasilitas & Sarana', color: 'amber' },
  KEU: { code: 'KEU', label: 'Keuangan & Biaya', color: 'emerald' },
  ADM: { code: 'ADM', label: 'Administrasi & Layanan', color: 'cyan' },
  KMH: { code: 'KMH', label: 'Kemahasiswaan', color: 'purple' },
  KSJ: { code: 'KSJ', label: 'Keamanan & Kesejahteraan', color: 'rose', sensitive: true },
  LNN: { code: 'LNN', label: 'Lainnya', color: 'gray' },
};

export const PRIORITIES = {
  Rendah: { label: 'Rendah', color: 'slate', badgeClass: 'bg-slate-100 text-slate-700' },
  Sedang: { label: 'Sedang', color: 'amber', badgeClass: 'bg-amber-100 text-amber-800' },
  Tinggi: { label: 'Tinggi', color: 'rose', badgeClass: 'bg-rose-100 text-rose-800' },
};

export const STATUSES = {
  baru: { label: 'Baru Masuk', badgeClass: 'bg-blue-100 text-blue-800' },
  ditinjau: { label: 'Sedang Ditinjau', badgeClass: 'bg-amber-100 text-amber-800' },
  diproses: { label: 'Sedang Diproses', badgeClass: 'bg-indigo-100 text-indigo-800' },
  selesai: { label: 'Selesai', badgeClass: 'bg-emerald-100 text-emerald-800' },
};

export const EMOTIONS = {
  netral: 'Netral',
  kecewa: 'Kecewa',
  frustrasi: 'Frustrasi',
  marah: 'Marah',
  cemas: 'Cemas',
  berharap: 'Berharap',
};
