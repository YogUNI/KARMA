import { describe, it, expect, vi, beforeEach } from 'vitest';
import { api } from '../lib/api';

describe('Frontend API Bridge (lib/api.js)', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('kirimKeluhan successfully sends payload and returns ticket', async () => {
    const payload = {
      text: 'AC di laboratorium komputer B-202 mati total dan pengap.',
      is_anonymous: true,
      contact: null,
    };

    const res = await api.kirimKeluhan(payload);
    expect(res).toBeDefined();
    expect(res.ticket_code).toBeDefined();
    expect(res.ticket_code.length).toBe(8);
  });

  it('cekStatus successfully returns status for valid ticket', async () => {
    const res = await api.cekStatus('B4N8K19L');
    expect(res).toBeDefined();
    expect(res.status).toBeDefined();
  });

  it('login admin formats credentials and token structure', async () => {
    const res = await api.login({
      email: 'admin@karma.ac.id',
      password: 'admin123',
    });
    expect(res).toBeDefined();
    expect(res.access_token).toBeDefined();
    expect(res.user).toBeDefined();
  });

  it('getComplaints returns items list structure', async () => {
    const res = await api.getComplaints({ status: 'baru' });
    expect(res).toBeDefined();
    expect(Array.isArray(res.items)).toBe(true);
  });

  it('getDashboardStats returns stats counts', async () => {
    const res = await api.getDashboardStats();
    expect(res).toBeDefined();
    expect(typeof res.total).toBe('number');
  });
});
