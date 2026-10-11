import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Home from '../pages/Home';

describe('Home Page', () => {
  it('renders heading and call-to-action links', () => {
    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>
    );

    expect(screen.getByText(/Mercu Buana bisa lebih baik/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Tulis Aspirasi Mahasiswa/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Cek Kode Tiket UMB/i })).toBeInTheDocument();
  });
});
