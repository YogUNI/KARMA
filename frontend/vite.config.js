import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.js',
  },
  server: {
    port: 4040,
    proxy: {
      '/api': {
        target: process.env.VITE_BACKEND_URL || 'http://127.0.0.1:8001',
        changeOrigin: true,
        configure: (proxy, _options) => {
          proxy.on('error', (err, _req, res) => {
            // Tangani koneksi backend offline dengan anggun (graceful fallback)
            if (res && !res.headersSent && typeof res.writeHead === 'function') {
              res.writeHead(503, { 'Content-Type': 'application/json' });
              res.end(JSON.stringify({
                error: 'Backend API sedang tidak aktif',
                message: 'Pastikan backend FastAPI berjalan pada http://127.0.0.1:8001 (atau set VITE_BACKEND_URL). Jalankan: python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload',
                offline: true,
                code: 'BACKEND_OFFLINE'
              }));
            }
          });
        },
      }
    }
  }
})
