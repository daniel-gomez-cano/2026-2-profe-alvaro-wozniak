import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// En desarrollo, /api se reenvía al backend local: la interfaz y la API quedan en el mismo origen
// (como en la EC2 con Caddy), sin CORS. Cambia el destino con BACKEND_URL si el backend no está en el puerto 8000.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': process.env.BACKEND_URL ?? 'http://127.0.0.1:8000' },
  },
})
