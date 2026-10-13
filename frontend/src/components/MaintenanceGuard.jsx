import { useState, useEffect } from 'react';
import { useLocation, Navigate } from 'react-router-dom';
import { getMaintenanceState, subscribeMaintenanceState } from '../lib/maintenanceState';

/**
 * MaintenanceGuard — Global Route Guard Pemeliharaan Sistem
 * Bertugas mengawasi navigasi seluruh rute publik mahasiswa.
 * 
 * Aturan Otoritas:
 * 1. Jika `maintenance.isActive === true`:
 *    - Seluruh rute publik ('/', '/kirim', '/status', '/sukses') otomatis dialihkan ke '/maintenance'.
 * 2. Pengecualian / Bypass Guard:
 *    - Rute '/maintenance' sendiri tidak boleh me-redirect dirinya sendiri (mencegah redirect loop).
 *    - Rute '/portal-biro-umb' (gerbang otentikasi biro) TIDAK PERNAH DIBLOKIR agar staf biro & Tim KARMA bisa login.
 *    - Seluruh rute internal '/admin/*' TIDAK DIBLOKIR agar admin bisa melakukan perbaikan & mengakses Mission Control.
 * 3. Jika `maintenance.isActive === false`:
 *    - Jika pengguna sedang berada di '/maintenance', otomatis diarahkan kembali ke beranda ('/').
 */
export default function MaintenanceGuard({ children }) {
  const location = useLocation();
  const [maintenance, setMaintenance] = useState(getMaintenanceState());

  useEffect(() => {
    // Berlangganan perubahan status maintenance (reaktif seketika lintas-tab)
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setMaintenance(nextState);
    });
    return () => unsubscribe();
  }, []);

  const path = location.pathname;

  // Cek apakah rute saat ini adalah rute yang dikecualikan (Bypass)
  const isMaintenancePage = path === '/maintenance';
  const isBypassRoute = 
    path.startsWith('/portal-biro') || 
    path.startsWith('/admin') ||
    path === '/404';

  // KONDISI 1: Mode Maintenance Aktif
  if (maintenance.isActive) {
    // Izinkan halaman maintenance itu sendiri dan rute bypass staf/admin
    if (isMaintenancePage || isBypassRoute) {
      return children;
    }
    // Alihkan seluruh mahasiswa yang membuka rute publik ke halaman pemeliharaan
    return <Navigate to="/maintenance" replace />;
  }

  // KONDISI 2: Mode Maintenance Tidak Aktif (Server Normal)
  if (!maintenance.isActive) {
    // Jika mahasiswa berada di /maintenance padahal server sudah aktif, kembalikan ke beranda
    if (isMaintenancePage) {
      return <Navigate to="/" replace />;
    }
  }

  // Render normal jika tidak ada pembatasan
  return children;
}
