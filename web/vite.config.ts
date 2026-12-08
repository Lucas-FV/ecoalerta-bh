import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  // No GitHub Pages o site fica em /ecoalerta-bh/.
  base: process.env.BASE_PATH ?? '/',
  // No modo de desenvolvimento, as previsões vêm do servidor da demo.
  server: {
    proxy: {
      '/previsoes.geojson': 'http://127.0.0.1:8080',
      '/temporal.geojson': 'http://127.0.0.1:8080',
    },
  },
})
