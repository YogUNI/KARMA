import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from '../lib/auth';
import ModelEvaluation from '../pages/ModelEvaluation';
import { api } from '../lib/api';

// Mock Recharts ResponsiveContainer for JSDOM
vi.mock('recharts', async () => {
  const original = await vi.importActual('recharts');
  return {
    ...original,
    ResponsiveContainer: ({ children }) => <div data-testid="recharts-mock">{children}</div>,
  };
});

function renderWithProviders(ui) {
  return render(
    <AuthProvider>
      <BrowserRouter>
        {ui}
      </BrowserRouter>
    </AuthProvider>
  );
}

describe('ModelEvaluation Page (Halaman Evaluasi Riset NLP & Playground)', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders research header, hardware telemetry, and default 3-paradigm tab', async () => {
    renderWithProviders(<ModelEvaluation />);

    // Menunggu data termuat
    await waitFor(() => {
      expect(screen.getByText(/Evaluasi Ilmiah & Komparasi 3 Paradigma NLP/i)).toBeInTheDocument();
    });

    // Cek telemetry perangkat keras
    expect(screen.getAllByText(/NVIDIA RTX 4060/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Intel Core i7-12650H/i)).toBeInTheDocument();
    expect(screen.getByText(/44.550 Baris/i)).toBeInTheDocument();

    // Cek tab 1: Komparasi 3 Paradigma
    expect(screen.getByText(/Metode A • Baseline Klasik/i)).toBeInTheDocument();
    expect(screen.getByText(/MODEL PRODUKSI KARMA ⭐/i)).toBeInTheDocument();
    expect(screen.getByText(/IndoBERT Base Fine-Tuned/i)).toBeInTheDocument();
    expect(screen.getByText(/Tabel Komparasi Ilmiah 9 Dimensi Riset/i)).toBeInTheDocument();
  });

  it('switches to Ketahanan 6 Gaya Bahasa tab', async () => {
    renderWithProviders(<ModelEvaluation />);

    await waitFor(() => {
      expect(screen.getByText(/Evaluasi Ilmiah & Komparasi 3 Paradigma NLP/i)).toBeInTheDocument();
    });

    const stylesTabBtn = screen.getByRole('button', { name: /2\. Ketahanan 6 Gaya Bahasa/i });
    fireEvent.click(stylesTabBtn);

    expect(screen.getByText(/Evaluasi Ketahanan pada 6 Gaya Bahasa Otentik Mahasiswa UMB/i)).toBeInTheDocument();
    expect(screen.getByText(/Sarkasme & Sindiran Halus/i)).toBeInTheDocument();
    expect(screen.getByText(/Curhat Panjang Bertele-tele/i)).toBeInTheDocument();
    expect(screen.getByText(/Slang Jakarta \/ Gaul Jaksel/i)).toBeInTheDocument();
  });

  it('switches to Matriks Konfusi 11x11 tab and toggles method view', async () => {
    renderWithProviders(<ModelEvaluation />);

    await waitFor(() => {
      expect(screen.getByText(/Evaluasi Ilmiah & Komparasi 3 Paradigma NLP/i)).toBeInTheDocument();
    });

    const matrixTabBtn = screen.getByRole('button', { name: /3\. Matriks Konfusi 11×11/i });
    fireEvent.click(matrixTabBtn);

    expect(screen.getByText(/Matriks Konfusi 11 Biro Resmi UMB/i)).toBeInTheDocument();
    expect(screen.getByText(/Bias Disposisi Default ke ULT pada LLM/i)).toBeInTheDocument();
    expect(screen.getByText(/Sensitivitas PPKS: Zero False Negative/i)).toBeInTheDocument();

    // Toggle ke LLM Gemini matrix
    const llmToggleBtn = screen.getByRole('button', { name: /LLM Gemini \(2\.564 Galat\)/i });
    fireEvent.click(llmToggleBtn);
    expect(llmToggleBtn).toHaveClass('bg-amber-600');
  });

  it('interacts with Live Slang Playground and executes simulation', async () => {
    renderWithProviders(<ModelEvaluation />);

    await waitFor(() => {
      expect(screen.getByText(/Evaluasi Ilmiah & Komparasi 3 Paradigma NLP/i)).toBeInTheDocument();
    });

    const playgroundTabBtn = screen.getByRole('button', { name: /4\. Laboratorium Live Slang/i });
    fireEvent.click(playgroundTabBtn);

    expect(screen.getByText(/Laboratorium Uji Slang & Kalimat Ekstrem/i)).toBeInTheDocument();

    // Klik salah satu preset (AC Gedung D Mati -> BSP)
    const presetBtn = screen.getByRole('button', { name: /AC Gedung D Mati/i });
    fireEvent.click(presetBtn);

    // Tunggu hasil simulasi live tampil
    await waitFor(() => {
      expect(screen.getByText(/Hasil Prediksi Komparatif Tri-Model:/i)).toBeInTheDocument();
    });

    // Cek kartu hasil
    expect(screen.getByText(/Metode B \(IndoBERT GPU\) ⭐/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Biro Sarana & Prasarana/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Konsensus Sempurna/i)).toBeInTheDocument();
  });
});
