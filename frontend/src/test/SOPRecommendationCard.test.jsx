import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import SOPRecommendationCard from '../components/SOPRecommendationCard';

describe('SOPRecommendationCard Component (Sub-Step 36B)', () => {
  it('renders empty state when no chunks provided and triggers onGenerateRAG', () => {
    const onGenerate = vi.fn();
    render(
      <SOPRecommendationCard
        retrievedSop={[]}
        targetBiro="BSP"
        onGenerateRAG={onGenerate}
      />
    );

    expect(screen.getByText(/Belum Ada Rujukan SOP yang Dimuat/i)).toBeInTheDocument();
    expect(screen.getByText(/ENGINE RAG/i)).toBeInTheDocument();

    const generateBtn = screen.getByRole('button', { name: /Telusuri SOP & Buat Draf RAG/i });
    expect(generateBtn).toBeInTheDocument();
    fireEvent.click(generateBtn);
    expect(onGenerate).toHaveBeenCalledTimes(1);
  });

  it('renders loading state when isGenerating is true', () => {
    render(
      <SOPRecommendationCard
        retrievedSop={[]}
        targetBiro="BSP"
        isGenerating={true}
      />
    );

    expect(screen.getByText(/Menelusuri Bank Pengetahuan 10 SOP Resmi UMB/i)).toBeInTheDocument();
  });

  it('strictly renders Satgas PPKS sensitive protection when isSensitive is true (Aturan Wajib #5)', () => {
    render(
      <SOPRecommendationCard
        retrievedSop={[]}
        targetBiro="PPKS"
        isSensitive={true}
      />
    );

    expect(screen.getByText(/Protokol Satgas PPKS: Otomatisasi Regulasi Dibatasi/i)).toBeInTheDocument();
    expect(screen.getByText(/0897-6982-663/i)).toBeInTheDocument();
    // Empty state or regular generate button should NOT be shown
    expect(screen.queryByText(/Telusuri SOP & Buat Draf RAG/i)).not.toBeInTheDocument();
  });

  it('renders retrieved SOP chunks with similarity score, section title, and tags', () => {
    const mockChunks = [
      {
        chunk_id: 'BSP_001',
        biro: 'BSP',
        doc_title: 'SOP Pengelolaan Sarana Prasarana Kampus',
        section_title: 'Standar Waktu Layanan (SLA)',
        content: 'Inspeksi teknis ke Gedung D Lantai Dasar maksimal 30 menit. SLA penanganan 1x24 jam kerja.',
        source_file: 'sop_bsp_sarana.md',
        similarity: 0.88,
      },
    ];

    render(
      <SOPRecommendationCard
        retrievedSop={mockChunks}
        targetBiro="BSP"
      />
    );

    expect(screen.getByText(/Standar Waktu Layanan \(SLA\)/i)).toBeInTheDocument();
    expect(screen.getByText(/88% Relevan/i)).toBeInTheDocument();
    expect(screen.getByText(/sop_bsp_sarana.md/i)).toBeInTheDocument();
    expect(screen.getByText(/Ketentuan SLA/i)).toBeInTheDocument();
    expect(screen.getByText(/Lokasi & Loket/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Salin Pasal/i })).toBeInTheDocument();
  });
});
