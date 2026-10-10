import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './lib/auth';
import ProtectedRoute from './components/ProtectedRoute';

import Home from './pages/Home';
import Kirim from './pages/Kirim';
import Sukses from './pages/Sukses';
import Status from './pages/Status';
import AdminLogin from './pages/AdminLogin';
import Inbox from './pages/Inbox';
import Detail from './pages/Detail';
import Dashboard from './pages/Dashboard';
import Clusters from './pages/Clusters';

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Rute Publik Mahasiswa */}
        <Route path="/" element={<Home />} />
        <Route path="/kirim" element={<Kirim />} />
        <Route path="/sukses" element={<Sukses />} />
        <Route path="/status" element={<Status />} />

        {/* Portal Login Admin */}
        <Route path="/admin/login" element={<AdminLogin />} />

        {/* Rute Terlindungi Admin (Protected) */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/inbox"
          element={
            <ProtectedRoute>
              <Inbox />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/clusters"
          element={
            <ProtectedRoute>
              <Clusters />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/keluhan/:id"
          element={
            <ProtectedRoute>
              <Detail />
            </ProtectedRoute>
          }
        />

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  );
}
