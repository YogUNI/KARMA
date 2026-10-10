/**
 * Klien API terpusat untuk frontend KARMA
 * Semua request keluar wajib melalui modul ini (Rule 04 & docs/09)
 */

const BASE_URL = '/api';

function getAuthHeader() {
  const token = sessionStorage.getItem('karma_admin_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...getAuthHeader(),
    ...options.headers,
  };

  try {
    const res = await fetch(url, { ...options, headers });
    
    // Auto logout on 401 Unauthorized
    if (res.status === 401) {
      sessionStorage.removeItem('karma_admin_token');
      if (window.location.pathname.startsWith('/admin') && window.location.pathname !== '/admin/login') {
        window.location.href = '/admin/login';
      }
    }

    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const errorMsg = data?.detail || data?.message || `Terjadi kesalahan (Kode: ${res.status})`;
      throw new Error(errorMsg);
    }

    return data;
  } catch (err) {
    throw err;
  }
}

export const api = {
  // Sisi Mahasiswa (Publik)
  kirimKeluhan: (payload) => request('/complaints', { method: 'POST', body: JSON.stringify(payload) }),
  cekStatus: (ticketCode) => request(`/complaints/${ticketCode}/status`),

  // Sisi Admin
  login: (credentials) => request('/admin/login', { method: 'POST', body: JSON.stringify(credentials) }),
  getComplaints: (params = '') => request(`/admin/complaints${params}`),
  getComplaintDetail: (id) => request(`/admin/complaints/${id}`),
  updateComplaint: (id, payload) => request(`/admin/complaints/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  approveReply: (id, payload) => request(`/admin/complaints/${id}/reply`, { method: 'POST', body: JSON.stringify(payload) }),
  getDashboardStats: () => request('/admin/stats'),
};
