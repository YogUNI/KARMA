import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import AdminReplyEditor from '../components/AdminReplyEditor';

describe('AdminReplyEditor Component (Sub-Step 36C)', () => {
  const baseComplaint = {
    id: 101,
    sensitive: false,
    reply: {
      draft_text: 'Halo Mahasiswa, teknisi Biro Sarana telah menjadwalkan perbaikan AC di ruang D-302.',
      final_text: null,
      approved_at: null,
    },
  };

  it('renders editor with draft text, character/word count, and RAG status badge', () => {
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={vi.fn()}
      />
    );

    expect(screen.getByText(/Tanggapan Resmi Kampus/i)).toBeInTheDocument();
    expect(screen.getByText(/Rujukan SOP Resmi/i)).toBeInTheDocument();
    expect(screen.getByText(/karakter/i)).toBeInTheDocument();
    expect(screen.getByText(/kata/i)).toBeInTheDocument();
  });

  it('renders RAG generate button and fires onGenerateRAG on click', () => {
    const handleGenerate = vi.fn();
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={vi.fn()}
        onGenerateRAG={handleGenerate}
      />
    );

    const ragBtn = screen.getByRole('button', { name: /Generasi Ulang Draf SOP/i });
    expect(ragBtn).toBeInTheDocument();
    fireEvent.click(ragBtn);
    expect(handleGenerate).toHaveBeenCalledTimes(1);
  });

  it('renders loading indicator when isGeneratingRAG is true', () => {
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={vi.fn()}
        onGenerateRAG={vi.fn()}
        isGeneratingRAG={true}
      />
    );

    expect(screen.getByText(/Menelusuri SOP & Merumuskan/i)).toBeInTheDocument();
    const ragBtn = screen.getByRole('button', { name: /Menelusuri SOP & Merumuskan/i });
    expect(ragBtn).toBeDisabled();
  });

  it('displays Telah Disunting and allows resetting to initial SOP draft', () => {
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={vi.fn()}
        onGenerateRAG={vi.fn()}
      />
    );

    const textarea = screen.getByPlaceholderText(/Tulis atau sunting draf/i);
    fireEvent.change(textarea, { target: { value: 'Teks diubah oleh staf biro manual.' } });

    expect(screen.getByText(/Telah Disunting/i)).toBeInTheDocument();
    const resetBtn = screen.getByRole('button', { name: /Reset ke draf SOP semula/i });
    expect(resetBtn).toBeInTheDocument();

    fireEvent.click(resetBtn);
    expect(textarea.value).toBe(baseComplaint.reply.draft_text);
    expect(screen.getByText(/Rujukan SOP Resmi/i)).toBeInTheDocument();
  });

  it('strictly disables RAG automation for sensitive KSJ complaints (Aturan Wajib #5)', () => {
    const sensitiveComplaint = {
      id: 105,
      sensitive: true,
      reply: {
        draft_text: null,
        final_text: null,
        approved_at: null,
      },
    };

    const handleGenerate = vi.fn();
    render(
      <AdminReplyEditor
        complaint={sensitiveComplaint}
        onApprove={vi.fn()}
        onGenerateRAG={handleGenerate}
      />
    );

    expect(screen.getByText(/Protokol Perlindungan Khusus: Satgas PPKS UMB/i)).toBeInTheDocument();
    expect(screen.getByText(/Draf RAG Otomatis Terkunci/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Draf via RAG SOP/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Generasi Ulang Draf SOP/i })).not.toBeInTheDocument();
  });

  it('opens confirmation modal and triggers onApprove when submitted', async () => {
    const handleApprove = vi.fn().mockResolvedValue();
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={handleApprove}
      />
    );

    const approveBtn = screen.getByRole('button', { name: /Setujui & Publikasikan Balasan/i });
    fireEvent.click(approveBtn);

    expect(screen.getByText(/Konfirmasi Persetujuan Tanggapan Resmi/i)).toBeInTheDocument();
    const confirmBtn = screen.getByRole('button', { name: /Ya, Setujui & Kirim/i });
    await act(async () => {
      fireEvent.click(confirmBtn);
    });

    expect(handleApprove).toHaveBeenCalledWith(baseComplaint.reply.draft_text);
  });

  it('disables submission when text is under 10 characters and displays warning', () => {
    render(
      <AdminReplyEditor
        complaint={{ ...baseComplaint, reply: { draft_text: '' } }}
        onApprove={vi.fn()}
      />
    );

    const textarea = screen.getByPlaceholderText(/Tulis atau sunting draf/i);
    fireEvent.change(textarea, { target: { value: 'Halo' } }); // 4 karakter

    expect(screen.getByText(/Minimal 10 karakter/i)).toBeInTheDocument();
    const approveBtn = screen.getByRole('button', { name: /Setujui & Publikasikan Balasan/i });
    expect(approveBtn).toBeDisabled();
  });

  it('triggers confirmation modal on Ctrl+Enter shortcut in textarea', () => {
    render(
      <AdminReplyEditor
        complaint={baseComplaint}
        onApprove={vi.fn()}
      />
    );

    const textarea = screen.getByPlaceholderText(/Tulis atau sunting draf/i);
    fireEvent.keyDown(textarea, { key: 'Enter', ctrlKey: true });

    expect(screen.getByText(/Konfirmasi Persetujuan Tanggapan Resmi/i)).toBeInTheDocument();
  });
});
