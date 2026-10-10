import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../lib/auth';

export default function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    // Arahkan ke /admin/login sambil menyimpan rute asal agar bisa di-redirect balik
    return <Navigate to="/admin/login" state={{ from: location }} replace />;
  }

  return children;
}
