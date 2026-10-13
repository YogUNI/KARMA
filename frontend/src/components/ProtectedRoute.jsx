import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    // Jika gerbang rahasia biro belum dibuka atau dicoba tembak langsung oleh mahasiswa, samarkan sebagai 404
    const isGateUnlocked = typeof window !== 'undefined' && sessionStorage.getItem('karma_gate_unlocked') === 'true';
    if (!isGateUnlocked) {
      return <Navigate to="/404" replace />;
    }
    // Jika staf biro sebelumnya sudah membuka kunci gerbang tapi session habis, arahkan ke login gerbang
    return <Navigate to="/portal-biro-umb" state={{ from: location }} replace />;
  }

  return children;
}
