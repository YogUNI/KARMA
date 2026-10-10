import { Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import Kirim from './pages/Kirim';
import Sukses from './pages/Sukses';
import Status from './pages/Status';
import AdminLogin from './pages/AdminLogin';
import Inbox from './pages/Inbox';

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/kirim" element={<Kirim />} />
      <Route path="/sukses" element={<Sukses />} />
      <Route path="/status" element={<Status />} />
      <Route path="/admin/login" element={<AdminLogin />} />
      <Route path="/admin/inbox" element={<Inbox />} />
      <Route path="*" element={<Home />} />
    </Routes>
  );
}
