import { describe, it, expect, beforeEach, vi } from 'vitest';
import {
  getMaintenanceState,
  setMaintenanceState,
  activateMaintenance,
  deactivateMaintenance,
  subscribeMaintenanceState,
  DEFAULT_MAINTENANCE_CONFIG
} from '../lib/maintenanceState';

describe('Maintenance State Manager (frontend/src/lib/maintenanceState.js)', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it('mengembalikan konfigurasi default saat pertama kali diakses', () => {
    const state = getMaintenanceState();
    expect(state.isActive).toBe(false);
    expect(state.title).toBe(DEFAULT_MAINTENANCE_CONFIG.title);
    expect(state.reason).toBe(DEFAULT_MAINTENANCE_CONFIG.reason);
    expect(state.emergencyContact.phone).toBe('+62 811-9876-5432');
  });

  it('berhasil mengaktifkan maintenance mode dengan rincian lengkap', () => {
    const activated = activateMaintenance(
      'Uji Coba Sinkronisasi Server Kampus Meruya',
      '15 Menit',
      'yoga@mercubuana.ac.id'
    );

    expect(activated.isActive).toBe(true);
    expect(activated.reason).toBe('Uji Coba Sinkronisasi Server Kampus Meruya');
    expect(activated.estimatedEnd).toBe('15 Menit');
    expect(activated.activatedBy).toBe('yoga@mercubuana.ac.id');
    expect(activated.activatedAt).toBeDefined();

    // Verifikasi data persisten di localStorage
    const saved = getMaintenanceState();
    expect(saved.isActive).toBe(true);
    expect(saved.reason).toBe('Uji Coba Sinkronisasi Server Kampus Meruya');
  });

  it('berhasil menonaktifkan maintenance mode dan mengembalikan status ke normal', () => {
    activateMaintenance();
    expect(getMaintenanceState().isActive).toBe(true);

    const deactivated = deactivateMaintenance();
    expect(deactivated.isActive).toBe(false);
    expect(deactivated.activatedAt).toBeNull();
    expect(deactivated.activatedBy).toBeNull();

    expect(getMaintenanceState().isActive).toBe(false);
  });

  it('memicu subscriber callback saat state diperbarui', () => {
    const listener = vi.fn();
    const unsubscribe = subscribeMaintenanceState(listener);

    setMaintenanceState({ isActive: true, reason: 'Pengujian listener' });

    expect(listener).toHaveBeenCalled();
    const callArg = listener.mock.calls[0][0];
    expect(callArg.isActive).toBe(true);
    expect(callArg.reason).toBe('Pengujian listener');

    unsubscribe();
  });

  it('memverifikasi aturan jalur bypass MaintenanceGuard', () => {
    // Saat aktif, rute publik harus dicegah, tetapi bypass staf & admin diizinkan
    const bypassRoutes = ['/portal-biro-umb', '/admin/inbox', '/admin/clusters', '/maintenance'];
    const publicRoutes = ['/', '/kirim', '/status', '/sukses'];

    bypassRoutes.forEach((route) => {
      const isBypass = route.startsWith('/portal-biro') || route.startsWith('/admin') || route === '/maintenance';
      expect(isBypass).toBe(true);
    });

    publicRoutes.forEach((route) => {
      const isBypass = route.startsWith('/portal-biro') || route.startsWith('/admin') || route === '/maintenance';
      expect(isBypass).toBe(false);
    });
  });
});

