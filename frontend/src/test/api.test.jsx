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

  it('generateRAGReply returns draft text and retrieved SOP citations for regular complaint', async () => {
    const res = await api.generateRAGReply(101);
    expect(res).toBeDefined();
    expect(res.complaint_id).toBe(101);
    expect(res.draft_text).toBeDefined();
    expect(typeof res.draft_text).toBe('string');
    expect(res.is_sensitive).toBe(false);
    expect(Array.isArray(res.retrieved_sop)).toBe(true);
    expect(res.retrieved_sop.length).toBeGreaterThanOrEqual(1);
    expect(res.retrieved_sop[0].section_title).toBeDefined();
  });

  it('generateRAGReply strictly rejects sensitive KSJ complaint', async () => {
    await expect(api.generateRAGReply(105)).rejects.toThrow(/sensitif|KSJ/i);
  });

  it('getBenchmarkSummary returns full metadata and 3 methods', async () => {
    const res = await api.getBenchmarkSummary();
    expect(res).toBeDefined();
    expect(res.metadata).toBeDefined();
    expect(res.metadata.classes_count).toBe(11);
    expect(res.methods.method_a).toBeDefined();
    expect(res.methods.method_b).toBeDefined();
    expect(res.methods.method_c).toBeDefined();
  });

  it('simulateBenchmark predicts target bureau across 3 methods', async () => {
    const res = await api.simulateBenchmark('min ac d402 mati gerah bgt tolong benerin');
    expect(res).toBeDefined();
    expect(res.method_a.target_biro).toBe('BSP');
    expect(res.method_b.target_biro).toBe('BSP');
    expect(res.method_c.target_biro).toBe('BSP');
    expect(res.method_b.latency_ms).toBeGreaterThan(0);
  });
});

