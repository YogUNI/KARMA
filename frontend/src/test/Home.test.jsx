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

    expect(screen.getByText(/Sampaikan Keluhan Kampus/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Tulis Keluhan Sekarang/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Cek Status Tiket/i })).toBeInTheDocument();
  });
});
