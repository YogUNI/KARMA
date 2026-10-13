import { useState, useEffect } from 'react';
import { useLocation, useNavigate, Navigate } from 'react-router-dom';
import { getMaintenanceState, subscribeMaintenanceState, syncMaintenanceWithServer } from '../lib/maintenanceState';

/**
 * MaintenanceGuard — Global Route Guard Pemeliharaan Sistem
 * Bertugas mengawasi navigasi seluruh rute publik mahasiswa secara instan dan tanpa jeda.
 * 
 * Aturan Otoritas:
 * 1. Jika `maintenance.isActive === true`:
 *    - Seluruh rute publik ('/', '/kirim', '/status', '/sukses', dll.) otomatis seketika dialihkan ke '/maintenance'.
 * 2. Pengecualian / Bypass Guard:
 *    - Rute '/maintenance' sendiri tidak boleh me-redirect dirinya sendiri (mencegah loop).
 *    - Rute '/portal-biro-umb' (gerbang otentikasi biro) TIDAK PERNAH DIBLOKIR agar staf biro & Tim KARMA bisa login.
 *    - Seluruh rute internal '/admin/*' TIDAK DIBLOKIR agar admin bisa melakukan perbaikan & mengakses Mission Control.
 * 3. Jika `maintenance.isActive === false`:
 *    - Jika pengguna sedang berada di '/maintenance', otomatis diarahkan kembali ke beranda ('/').
 */
export default function MaintenanceGuard({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const [maintenance, setMaintenance] = useState(getMaintenanceState());

  // 1. Selalu periksa dan sinkronkan state terkini dari localStorage & server setiap rute berubah
  useEffect(() => {
    const currentState = getMaintenanceState();
    setMaintenance(currentState);
    syncMaintenanceWithServer().then((serverState) => {
      if (serverState) setMaintenance(serverState);
    });
  }, [location.pathname]);

  // 2. Berlangganan event sinkronisasi lokal dan server polling (lintas semua profil browser & perangkat)
  useEffect(() => {
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setMaintenance(nextState);
    });

    // Polling server terpusat berkala (setiap 2 detik)
    const intervalId = setInterval(() => {
      syncMaintenanceWithServer().then((serverState) => {
        if (serverState) {
          setMaintenance(serverState);
        }
      });
    }, 2000);

    return () => {
      unsubscribe();
      clearInterval(intervalId);
    };
  }, []);

  const path = location.pathname;

  // Cek apakah rute saat ini adalah rute yang dikecualikan (Bypass)
  const isMaintenancePage = path === '/maintenance';
  const isBypassRoute = 
    path.startsWith('/portal-biro') || 
    path.startsWith('/admin') ||
    path === '/404';

  // 3. Efek navigasi imperatif seketika (Memastikan peramban langsung berpindah tanpa menunggu interaksi)
  useEffect(() => {
    if (maintenance.isActive) {
      if (!isMaintenancePage && !isBypassRoute) {
        navigate('/maintenance', { replace: true });
      }
    } else {
      if (isMaintenancePage) {
        navigate('/', { replace: true });
      }
    }
  }, [maintenance.isActive, path, isMaintenancePage, isBypassRoute, navigate]);

  // KONDISI 1: Mode Maintenance Aktif
  if (maintenance.isActive) {
    if (isMaintenancePage || isBypassRoute) {
      return children;
    }
    return <Navigate to="/maintenance" replace />;
  }

  // KONDISI 2: Mode Maintenance Tidak Aktif (Server Normal)
  if (!maintenance.isActive) {
    if (isMaintenancePage) {
      return <Navigate to="/" replace />;
    }
  }

  // Render normal
  return children;
}
