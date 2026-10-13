/**
 * maintenanceState.js — Kontrak & State Manager Pemeliharaan Sistem KARMA
 * Bertanggung jawab mengelola sakelar server (Kill-Switch) secara persisten,
 * reaktif, dan tersinkronisasi lintas-tab secara real-time.
 */

const STORAGE_KEY = 'karma_maintenance_state';
const CUSTOM_EVENT_NAME = 'karma_maintenance_change';

// Konfigurasi default saat server beroperasi normal
export const DEFAULT_MAINTENANCE_CONFIG = {
  isActive: false,
  title: 'Pemeliharaan Terjadwal Sistem Kampus',
  reason: 'Penyelarasan Klaster Model AI & Peningkatan Infrastruktur Triase Biro UMB',
  estimatedEnd: '30 Menit Kedepan',
  emergencyContact: {
    label: 'Satgas PPKS UMB (Kasus Darurat/Sensitif)',
    phone: '+62 811-9876-5432',
    email: 'ppks@mercubuana.ac.id'
  },
  activatedAt: null,
  activatedBy: null
};

/**
 * Membaca status pemeliharaan terkini dari penyimpanan lokal (localStorage)
 * @returns {object} Status pemeliharaan terkini
 */
export function getMaintenanceState() {
  if (typeof window === 'undefined') return DEFAULT_MAINTENANCE_CONFIG;

  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_MAINTENANCE_CONFIG;
    const parsed = JSON.parse(raw);
    return {
      ...DEFAULT_MAINTENANCE_CONFIG,
      ...parsed
    };
  } catch (err) {
    console.error('Gagal membaca maintenance state, fallback ke default:', err);
    return DEFAULT_MAINTENANCE_CONFIG;
  }
}

/**
 * Memperbarui status pemeliharaan (Menghidupkan / Mematikan Server)
 * Memicu event sinkronisasi seketika di tab yang sama dan lintas-tab.
 * @param {object} updates Objek pembaruan status
 * @returns {object} State terbaru setelah disimpan
 */
export function setMaintenanceState(updates = {}) {
  if (typeof window === 'undefined') return DEFAULT_MAINTENANCE_CONFIG;

  try {
    const currentState = getMaintenanceState();
    const nextState = {
      ...currentState,
      ...updates,
      updatedAt: new Date().toISOString()
    };

    localStorage.setItem(STORAGE_KEY, JSON.stringify(nextState));

    // Picu event custom agar komponen dalam tab yang sama langsung bereaksi
    window.dispatchEvent(
      new CustomEvent(CUSTOM_EVENT_NAME, { detail: nextState })
    );

    return nextState;
  } catch (err) {
    console.error('Gagal menyimpan maintenance state:', err);
    return getMaintenanceState();
  }
}

/**
 * Mengaktifkan Maintenance Mode (Kill-Switch ON)
 * @param {string} reason Alasan teknis pemeliharaan
 * @param {string} estimatedEnd Estimasi durasi perbaikan
 * @param {string} adminEmail Email admin yang mengeksekusi
 */
export function activateMaintenance(
  reason = DEFAULT_MAINTENANCE_CONFIG.reason,
  estimatedEnd = DEFAULT_MAINTENANCE_CONFIG.estimatedEnd,
  adminEmail = 'super_admin@karma.ac.id'
) {
  return setMaintenanceState({
    isActive: true,
    reason,
    estimatedEnd,
    activatedAt: new Date().toISOString(),
    activatedBy: adminEmail
  });
}

/**
 * Menonaktifkan Maintenance Mode (Server Kembali Normal / ONLINE)
 */
export function deactivateMaintenance() {
  return setMaintenanceState({
    isActive: false,
    activatedAt: null,
    activatedBy: null
  });
}

/**
 * Helper listener untuk komponen React:
 * Memantau perubahan status pemeliharaan baik dari tab ini maupun tab lain.
 * @param {function} callback Fungsi yang dijalankan saat state berubah
 * @returns {function} Fungsi unsubscribe
 */
export function subscribeMaintenanceState(callback) {
  if (typeof window === 'undefined') return () => {};

  // 1. Handler untuk perubahan di tab yang sama via CustomEvent
  const handleCustomEvent = (e) => {
    callback(e.detail || getMaintenanceState());
  };

  // 2. Handler untuk perubahan dari tab lain via window StorageEvent
  const handleStorageEvent = (e) => {
    if (e.key === STORAGE_KEY) {
      callback(getMaintenanceState());
    }
  };

  window.addEventListener(CUSTOM_EVENT_NAME, handleCustomEvent);
  window.addEventListener('storage', handleStorageEvent);

  return () => {
    window.removeEventListener(CUSTOM_EVENT_NAME, handleCustomEvent);
    window.removeEventListener('storage', handleStorageEvent);
  };
}
