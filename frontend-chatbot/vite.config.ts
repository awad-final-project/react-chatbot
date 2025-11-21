import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5174,
    strictPort: false,
    allowedHosts: ['food-chat.nguyenanhhao.site', 'localhost'],
    cors: true,
    headers: {
      // Xóa X-Frame-Options để cho phép embed trong iframe từ các origin khác
      // Hoặc có thể sử dụng Content-Security-Policy thay thế
      // 'Content-Security-Policy': "frame-ancestors *;",
    },
  },
})
