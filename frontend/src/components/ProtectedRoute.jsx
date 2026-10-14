import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    // Siapapun yang belum terotentikasi dan mencoba mengakses /admin/* langsung dibuang ke 404
    // Mahasiswa atau pihak luar tidak boleh melihat bahwa rute admin ini ada
    return <Navigate to="/404" replace />;
  }

  return children;
}
