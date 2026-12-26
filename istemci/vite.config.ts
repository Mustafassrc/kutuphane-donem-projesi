import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// Ön yüz /api/... çağırır; vekil sunucu "/api" önekini atıp FastAPI'ye iletir.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        rewrite: (yol) => yol.replace(/^\/api/, ''),
      },
      '/ws': { target: 'ws://127.0.0.1:8000', ws: true },
    },
  },
});
