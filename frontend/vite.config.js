
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],

  preview: {
    host: '0.0.0.0',
    allowedHosts: [
      'ev-auto-marketplace-production-00fd4512.up.railway.app',
    ],
  },
})
