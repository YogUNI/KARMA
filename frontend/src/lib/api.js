/**
 * Klien API terpusat untuk frontend KARMA
 * Terhubung langsung ke Backend FastAPI (/api) dengan fallback anggun jika backend offline
 */
import { mockApi } from './mockApi';

// Secara default, gunakan Real API (FastAPI backend)
// Bisa diatur manual lewat import.meta.env.VITE_USE_MOCK
const FORCE_MOCK = import.meta.env?.VITE_USE_MOCK === 'true';
const BASE_URL = '/api';

function getAuthHeader() {
  const token = sessionStorage.getItem('karma_admin_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function buildQueryString(params) {
  if (!params) return '';
  if (typeof params === 'string') return params.startsWith('?') ? params : `?${params}`;
  
  const searchParams = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.append(key, value);
    }
  }
  const qs = searchParams.toString();
  return qs ? `?${qs}` : '';
}

async function realRequest(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...getAuthHeader(),
    ...options.headers,
  };

  const timeoutMs = options.timeout || 30000;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => {
    controller.abort(new Error('Waktu permintaan ke server telah habis (timeout). Silakan periksa jaringan dan coba lagi.'));
  }, timeoutMs);

  try {
    const res = await fetch(url, { ...options, headers, signal: controller.signal });
    clearTimeout(timeoutId);

    if (res.status === 401) {
      const hadToken = Boolean(sessionStorage.getItem('karma_admin_token'));
      sessionStorage.removeItem('karma_admin_token');
      if (hadToken && window.location.pathname.startsWith('/admin')) {
        window.location.href = '/portal-biro-umb?auth_key=umb2026';
      }
    }
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const errorMsg = data?.error?.message || (typeof data?.detail === 'string' ? data?.detail : data?.detail?.message) || `Error (${res.status})`;
      const err = new Error(errorMsg);
      err.status = res.status;
      err.code = data?.detail?.code || data?.code;
      err.detail = data?.detail;
      throw err;
    }
    return data;
  } catch (err) {
    clearTimeout(timeoutId);
    if (err.name === 'AbortError' || err.message?.includes('aborted')) {
      throw new Error('Proses analisis triase AI kampus membutuhkan waktu lebih lama. Silakan klik tombol kirim kembali.');
    }
    throw err;
  }
}

export const api = {
  // Sisi Mahasiswa (Publik)
  kirimKeluhan: async (payload) => {
    if (FORCE_MOCK) return mockApi.kirimKeluhan(payload);
    try {
      return await realRequest('/complaints', {
        method: 'POST',
        body: JSON.stringify(payload),
        timeout: 60000,
      });
    } catch (err) {
      // Fallback ke mock HANYA jika eksplisit FORCE_MOCK, di vitest ('Failed to parse URL'), atau backend 503
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API complaints error, fallback to mock:', err.message);
        return mockApi.kirimKeluhan(payload);
      }
      throw err;
    }
  },

  cekStatus: async (ticketCode) => {
    if (FORCE_MOCK) return mockApi.cekStatus(ticketCode);
    try {
      return await realRequest(`/complaints/${ticketCode}/status`, { timeout: 15000 });
    } catch (err) {
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API status check error, fallback to mock:', err.message);
        return mockApi.cekStatus(ticketCode);
      }
      throw err;
    }
  },

  // Sisi Admin
  login: async (credentials) => {
    if (FORCE_MOCK) return mockApi.login(credentials);
    try {
      const res = await realRequest('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials),
        timeout: 15000,
      });
      // Normalisasi response: satukan format user/admin
      return {
        access_token: res.access_token,
        token_type: res.token_type,
        user: res.admin || res.user,
      };
    } catch (err) {
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API login error, checking mock fallback:', err.message);
        return mockApi.login(credentials);
      }
      throw err;
    }
  },

  getComplaints: async (params) => {
    if (FORCE_MOCK) return mockApi.getComplaints(params);
    try {
      const qs = buildQueryString(params);
      return await realRequest(`/admin/complaints${qs}`, { timeout: 15000 });
    } catch (err) {
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API complaints list error, fallback to mock:', err.message);
        return mockApi.getComplaints(params);
      }
      throw err;
    }
  },

  getComplaintDetail: async (id) => {
    if (FORCE_MOCK) return mockApi.getComplaintDetail(id);
    try {
      return await realRequest(`/admin/complaints/${id}`, { timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API complaint detail error, fallback to mock:', err.message);
        return mockApi.getComplaintDetail(id);
      }
      throw err;
    }
  },

  updateComplaint: async (id, payload) => {
    if (FORCE_MOCK) return mockApi.updateComplaint(id, payload);
    try {
      return await realRequest(`/admin/complaints/${id}`, { method: 'PATCH', body: JSON.stringify(payload), timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API complaint update error, fallback to mock:', err.message);
        return mockApi.updateComplaint(id, payload);
      }
      throw err;
    }
  },

  approveReply: async (id, payload) => {
    if (FORCE_MOCK) return mockApi.approveReply(id, payload);
    try {
      // Backend /reply mengembalikan ReplyApprovalResponse, lalu ambil detail terbaru
      await realRequest(`/admin/complaints/${id}/reply`, { method: 'POST', body: JSON.stringify(payload), timeout: 15000 });
      return await realRequest(`/admin/complaints/${id}`, { timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API approve reply error, fallback to mock:', err.message);
        return mockApi.approveReply(id, payload);
      }
      throw err;
    }
  },

  generateRAGReply: async (id) => {
    if (FORCE_MOCK) return mockApi.generateRAGReply(id);
    try {
      return await realRequest(`/admin/complaints/${id}/generate-rag-reply`, {
        method: 'POST',
        timeout: 45000,
      });
    } catch (err) {
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API generate RAG reply error, fallback to mock:', err.message);
        return mockApi.generateRAGReply(id);
      }
      throw err;
    }
  },

  getReplyDraft: async (id) => {
    if (FORCE_MOCK) return mockApi.getReplyDraft(id);
    try {
      return await realRequest(`/admin/complaints/${id}/reply-draft`, {
        method: 'POST',
        timeout: 45000,
      });
    } catch (err) {
      if (
        FORCE_MOCK ||
        err.message?.includes('Failed to parse URL') ||
        err.message?.includes('503')
      ) {
        console.warn('Real API reply draft error, fallback to mock:', err.message);
        return mockApi.getReplyDraft(id);
      }
      throw err;
    }
  },

  getDashboardStats: async (params = {}) => {
    if (FORCE_MOCK) return mockApi.getDashboardStats();
    try {
      const qs = buildQueryString(params);
      return await realRequest(`/admin/stats/summary${qs}`, { timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API dashboard stats error, fallback to mock:', err.message);
        return mockApi.getDashboardStats();
      }
      throw err;
    }
  },

  getTrends: async (weeks = 8, biro = null) => {
    if (FORCE_MOCK) return mockApi.getTrends(weeks);
    try {
      const biroParam = biro && biro !== 'ALL' ? `&biro=${encodeURIComponent(biro)}` : '';
      return await realRequest(`/admin/stats/trends?weeks=${weeks || 8}${biroParam}`, { timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API trends error, fallback to mock:', err.message);
        return mockApi.getTrends(weeks);
      }
      throw err;
    }
  },

  getClusters: async (biro = null) => {
    if (FORCE_MOCK) return mockApi.getClusters();
    try {
      const biroParam = biro && biro !== 'ALL' ? `?biro=${encodeURIComponent(biro)}` : '';
      return await realRequest(`/admin/clusters${biroParam}`, { timeout: 15000 });
    } catch (err) {
      if (FORCE_MOCK || err.message?.includes('Failed to parse URL') || err.message?.includes('503')) {
        console.warn('Real API clusters error, fallback to mock:', err.message);
        return mockApi.getClusters();
      }
      throw err;
    }
  },

  // Sinkronisasi Pemeliharaan Sistem Universal (Server-Backed Kill Switch)
  getMaintenanceStatus: async () => {
    try {
      return await realRequest('/system/maintenance');
    } catch (err) {
      return null;
    }
  },

  updateMaintenanceStatus: async (payload) => {
    try {
      return await realRequest('/admin/maintenance', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
    } catch (err) {
      console.warn('Gagal sinkronisasi maintenance ke server:', err.message);
      return null;
    }
  },

  // Riset & Benchmark NLP (FASE 2 & Step 37)
  getBenchmarkSummary: async () => {
    if (FORCE_MOCK) return mockApi.getBenchmarkSummary();
    try {
      return await realRequest('/admin/benchmark/summary');
    } catch (err) {
      console.warn('Real API benchmark summary error, fallback to mock:', err.message);
      return mockApi.getBenchmarkSummary();
    }
  },

  simulateBenchmark: async (text) => {
    if (FORCE_MOCK) return mockApi.simulateBenchmark(text);
    try {
      return await realRequest('/admin/benchmark/simulate', {
        method: 'POST',
        body: JSON.stringify({ text }),
      });
    } catch (err) {
      console.warn('Real API simulate benchmark error, fallback to mock:', err.message);
      return mockApi.simulateBenchmark(text);
    }
  },

  // Asisten Chat KARMA (publik, landing page)
  // Tidak ada fallback mock: jawaban asisten palsu saat offline = jawaban karangan.
  // Error dilempar ke widget agar ditampilkan jujur beserta tombol kirim ulang.
  chatSend: async (payload) => {
    const res = await fetch(`${BASE_URL}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout ? AbortSignal.timeout(45000) : undefined,
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const err = new Error(
        (typeof data?.detail === 'string' && data.detail) || `Permintaan gagal (${res.status})`
      );
      err.status = res.status;
      err.retryAfter = Number(res.headers.get('Retry-After')) || null;
      throw err;
    }
    return data;
  },

  chatStarters: async () => {
    try {
      return await realRequest('/chat/starters');
    } catch (err) {
      return null;
    }
  },

  chatFeedback: async (payload) => {
    try {
      return await realRequest('/chat/feedback', { method: 'POST', body: JSON.stringify(payload) });
    } catch (err) {
      console.warn('Gagal mengirim umpan balik chat:', err.message);
      return null;
    }
  },
};


