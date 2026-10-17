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

export const BIROS = {
  BSP: {
    code: 'BSP',
    name: 'Biro Sarana dan Prasarana',
    shortName: 'Sarpras & Fasilitas',
    badgeClass: 'bg-amber-50 text-amber-900 border-amber-300',
    color: 'amber',
  },
  BAP: {
    code: 'BAP',
    name: 'Biro Administrasi Pembelajaran',
    shortName: 'Akademik & KRS',
    badgeClass: 'bg-blue-50 text-blue-900 border-blue-300',
    color: 'blue',
  },
  BPM: {
    code: 'BPM',
    name: 'Biro Penjaminan Mutu',
    shortName: 'Mutu & Kinerja Dosen',
    badgeClass: 'bg-teal-50 text-teal-900 border-teal-300',
    color: 'teal',
  },
  BTI: {
    code: 'BTI',
    name: 'Biro Teknologi Informasi',
    shortName: 'IT, SIA & Jaringan',
    badgeClass: 'bg-indigo-50 text-indigo-900 border-indigo-300',
    color: 'indigo',
  },
  BAK: {
    code: 'BAK',
    name: 'Biro Administrasi Keuangan',
    shortName: 'Keuangan & UKT',
    badgeClass: 'bg-emerald-50 text-emerald-900 border-emerald-300',
    color: 'emerald',
  },
  ULT: {
    code: 'ULT',
    name: 'Unit Layanan Terpadu (Loket Gd. D)',
    shortName: 'Loket ULT Gedung D',
    badgeClass: 'bg-cyan-50 text-cyan-900 border-cyan-300',
    color: 'cyan',
  },
  BIMA: {
    code: 'DITMAWA',
    name: 'Direktorat Kemahasiswaan (DITMAWA)',
    shortName: 'DITMAWA (Ormawa & Beasiswa)',
    badgeClass: 'bg-purple-50 text-purple-900 border-purple-300',
    color: 'purple',
  },
  DITMAWA: {
    code: 'DITMAWA',
    name: 'Direktorat Kemahasiswaan (DITMAWA)',
    shortName: 'DITMAWA (Ormawa & Beasiswa)',
    badgeClass: 'bg-purple-50 text-purple-900 border-purple-300',
    color: 'purple',
  },
  PPKS: {
    code: 'PPKS',
    name: 'Satgas PPKS UMB',
    shortName: 'Satgas Pencegahan KS',
    badgeClass: 'bg-rose-50 text-rose-900 border-rose-300',
    color: 'rose',
    sensitive: true,
  },
  HUMAS: {
    code: 'HUMAS',
    name: 'Biro Humas & Customer Care',
    shortName: 'Humas & Informasi',
    badgeClass: 'bg-sky-50 text-sky-900 border-sky-300',
    color: 'sky',
  },
  PERPUS: {
    code: 'PERPUS',
    name: 'Perpustakaan UMB & Literasi Riset',
    shortName: 'Perpustakaan & Turnitin',
    badgeClass: 'bg-violet-50 text-violet-900 border-violet-300',
    color: 'violet',
  },
  BKP: {
    code: 'BKP',
    name: 'Biro Kepuasan Pengguna / Rektorat',
    shortName: 'BKP / Super Admin',
    badgeClass: 'bg-amber-100 text-amber-950 border-amber-400',
    color: 'amber',
  },
  LNN: {
    code: 'LNN',
    name: 'Layanan Umum Lainnya',
    shortName: 'Layanan Umum',
    badgeClass: 'bg-slate-100 text-slate-800 border-slate-300',
    color: 'gray',
  },
};

