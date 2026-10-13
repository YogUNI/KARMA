import { api } from './api';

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
 * Memperbarui status pemeliharaan lokal & memicu event sinkronisasi seketika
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
 * Sinkronkan status pemeliharaan dari Central Backend API
 * Berjalan otomatis di semua browser mahasiswa (Chrome lain, Edge, Incognito, HP)
 * @returns {Promise<object>} Status terbaru dari server
 */
export async function syncMaintenanceWithServer() {
  try {
    const remote = await api.getMaintenanceStatus();
    if (remote && typeof remote.is_active === 'boolean') {
      const nextState = setMaintenanceState({
        isActive: remote.is_active,
        title: remote.title || DEFAULT_MAINTENANCE_CONFIG.title,
        reason: remote.reason || DEFAULT_MAINTENANCE_CONFIG.reason,
        estimatedEnd: remote.estimated_end || DEFAULT_MAINTENANCE_CONFIG.estimatedEnd,
        emergencyContact: remote.emergency_contact || DEFAULT_MAINTENANCE_CONFIG.emergencyContact,
        activatedAt: remote.activated_at,
        activatedBy: remote.activated_by,
      });
      return nextState;
    }
  } catch (err) {
    // Jika koneksi gagal, tetap gunakan local fallback
  }
  return getMaintenanceState();
}

/**
 * Mengaktifkan Maintenance Mode (Kill-Switch ON)
 * Mengembalikan state terkini secara langsung dan menyinkronkan ke Central Server di latar belakang.
 */
export function activateMaintenance(
  reason = DEFAULT_MAINTENANCE_CONFIG.reason,
  estimatedEnd = DEFAULT_MAINTENANCE_CONFIG.estimatedEnd,
  adminEmail = 'super_admin@karma.ac.id'
) {
  const local = setMaintenanceState({
    isActive: true,
    reason,
    estimatedEnd,
    activatedAt: new Date().toISOString(),
    activatedBy: adminEmail
  });

  // Kirim ke Central Server Backend (Fire & Forget di background)
  api.updateMaintenanceStatus({
    is_active: true,
    reason,
    estimated_end: estimatedEnd,
  }).catch(() => {});

  return local;
}

/**
 * Menonaktifkan Maintenance Mode (Server Kembali Normal / ONLINE)
 * Mengembalikan state terkini secara langsung dan menyinkronkan ke Central Server di latar belakang.
 */
export function deactivateMaintenance() {
  const local = setMaintenanceState({
    isActive: false,
    activatedAt: null,
    activatedBy: null
  });

  // Kirim ke Central Server Backend (Fire & Forget di background)
  api.updateMaintenanceStatus({
    is_active: false
  }).catch(() => {});

  return local;
}

/**
 * Helper listener untuk komponen React:
 * Memantau perubahan status pemeliharaan baik dari tab ini maupun tab lain.
 */
export function subscribeMaintenanceState(callback) {
  if (typeof window === 'undefined') return () => {};

  const handleCustomEvent = (e) => {
    callback(e.detail || getMaintenanceState());
  };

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
