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

  // Cek apakah rute saat ini adalah rute yang dikecualikan (Bypass)
  const isMaintenancePage = location.pathname === '/maintenance';
  const isBypassRoute = 
    location.pathname.startsWith('/portal-biro') || 
    location.pathname.startsWith('/admin') ||
    location.pathname === '/404';

  // 1. Selalu periksa dan sinkronkan state terkini dari localStorage & server jika bukan bypass route
  useEffect(() => {
    const currentState = getMaintenanceState();
    setMaintenance(currentState);
    if (!isBypassRoute) {
      syncMaintenanceWithServer().then((serverState) => {
        if (serverState) setMaintenance(serverState);
      });
    }
  }, [location.pathname, isBypassRoute]);

  // 2. Berlangganan event sinkronisasi lokal dan server polling (hanya untuk pengunjung publik)
  useEffect(() => {
    const unsubscribe = subscribeMaintenanceState((nextState) => {
      setMaintenance(nextState);
    });

    // Jika di halaman portal admin / biro, jangan lakukan polling server sama sekali
    if (isBypassRoute) {
      return unsubscribe;
    }

    // Polling server terpusat berkala untuk halaman publik mahasiswa (setiap 12 detik)
    const intervalId = setInterval(() => {
      syncMaintenanceWithServer().then((serverState) => {
        if (serverState) {
          setMaintenance(serverState);
        }
      });
    }, 12000);

    return () => {
      unsubscribe();
      clearInterval(intervalId);
    };
  }, [isBypassRoute]);

  const path = location.pathname;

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
