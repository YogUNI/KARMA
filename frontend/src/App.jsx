import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './lib/auth';
import ProtectedRoute from './components/ProtectedRoute';
import PageTransitionLoader from './components/PageTransitionLoader';

import Home from './pages/Home';
import Kirim from './pages/Kirim';
import Sukses from './pages/Sukses';
import Status from './pages/Status';
import NotFound from './pages/NotFound';
import AdminLogin from './pages/AdminLogin';
import Inbox from './pages/Inbox';
import Detail from './pages/Detail';
import Dashboard from './pages/Dashboard';
import Clusters from './pages/Clusters';
import Operations from './pages/Operations';
import ModelEvaluation from './pages/ModelEvaluation';

import Maintenance from './pages/Maintenance';
import MaintenanceGuard from './components/MaintenanceGuard';

export default function App() {
  return (
    <AuthProvider>
      {/* Transisi Halus & Feedback Visual Antar Halaman Tingkat Industri */}
      <PageTransitionLoader />
      
      {/* Penjaga Global Status Pemeliharaan Server (Kill-Switch Guard) */}
      <MaintenanceGuard>
        <Routes>
          {/* Halaman Resmi Pemeliharaan Server Sistem */}
          <Route path="/maintenance" element={<Maintenance />} />

        {/* Rute Publik Mahasiswa */}
        <Route path="/" element={<Home />} />
        <Route path="/kirim" element={<Kirim />} />
        <Route path="/sukses" element={<Sukses />} />
        <Route path="/status" element={<Status />} />

        {/* Portal Gerbang Rahasia Staf Biro & Tim KARMA (Secret Key Guarded) */}
        <Route path="/portal-biro-umb" element={<AdminLogin />} />

        {/* Jalur Tebakan Publik (/admin/login) Disamarkan Total Menjadi 404 */}
        <Route path="/admin/login" element={<NotFound />} />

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
          path="/admin/operations"
          element={
            <ProtectedRoute>
              <Operations />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/evaluasi"
          element={
            <ProtectedRoute>
              <ModelEvaluation />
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

        {/* Halaman 404 Resmi Kampus */}
        <Route path="/404" element={<NotFound />} />

        {/* Catch-All Fallback ke Halaman 404 */}
        <Route path="*" element={<NotFound />} />
      </Routes>
      </MaintenanceGuard>
    </AuthProvider>
  );
}
