import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: '0.0.0.0', // Listen on all interfaces
    strictPort: true,
    allowedHosts: [
      'localhost',
      '127.0.0.1',
      'atles.clearpathops.net',
      '.clearpathops.net', // Allow all clearpathops.net subdomains
    ],
    hmr: {
      clientPort: 443, // Use HTTPS port for HMR through Cloudflare
      protocol: 'wss', // Use secure WebSocket
    },
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:5001',
        ws: true,
      },
    },
  },
  build: {
    outDir: '../backend/frontend_dist',
    emptyOutDir: true,
  },
})

