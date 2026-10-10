/**
 * Klien API terpusat untuk frontend KARMA
 * Mendukung mode Mock (development frontend mandiri) dan Real API
 */
import { mockApi } from './mockApi';

const USE_MOCK = true; // Mode mock aktif untuk T-75 (dapat diubah via env VITE_USE_MOCK)
const BASE_URL = '/api';

function getAuthHeader() {
  const token = sessionStorage.getItem('karma_admin_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function realRequest(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...getAuthHeader(),
    ...options.headers,
  };

  try {
    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) {
      sessionStorage.removeItem('karma_admin_token');
      if (window.location.pathname.startsWith('/admin') && window.location.pathname !== '/admin/login') {
        window.location.href = '/admin/login';
      }
    }
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const errorMsg = data?.error?.message || data?.detail || `Error (${res.status})`;
      throw new Error(errorMsg);
    }
    return data;
  } catch (err) {
    throw err;
  }
}

export const api = {
  // Sisi Mahasiswa (Publik)
  kirimKeluhan: (payload) => (USE_MOCK ? mockApi.kirimKeluhan(payload) : realRequest('/complaints', { method: 'POST', body: JSON.stringify(payload) })),
  cekStatus: (ticketCode) => (USE_MOCK ? mockApi.cekStatus(ticketCode) : realRequest(`/complaints/${ticketCode}/status`)),

  // Sisi Admin
  login: (credentials) => (USE_MOCK ? mockApi.login(credentials) : realRequest('/auth/login', { method: 'POST', body: JSON.stringify(credentials) })),
  getComplaints: (params) => (USE_MOCK ? mockApi.getComplaints(params) : realRequest(`/admin/complaints${params || ''}`)),
  getComplaintDetail: (id) => (USE_MOCK ? mockApi.getComplaintDetail(id) : realRequest(`/admin/complaints/${id}`)),
  updateComplaint: (id, payload) => (USE_MOCK ? mockApi.updateComplaint(id, payload) : realRequest(`/admin/complaints/${id}`, { method: 'PATCH', body: JSON.stringify(payload) })),
  approveReply: (id, payload) => (USE_MOCK ? mockApi.approveReply(id, payload) : realRequest(`/admin/complaints/${id}/reply`, { method: 'POST', body: JSON.stringify(payload) })),
  getDashboardStats: () => (USE_MOCK ? mockApi.getDashboardStats() : realRequest('/admin/stats/summary')),
  getTrends: (weeks) => (USE_MOCK ? mockApi.getTrends(weeks) : realRequest(`/admin/stats/trends?weeks=${weeks || 8}`)),
  getClusters: () => (USE_MOCK ? mockApi.getClusters() : realRequest('/admin/clusters')),
};
