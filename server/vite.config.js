import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  css: {
    preprocessorOptions: {
      scss: {
        api: 'modern-compiler',
        silenceDeprecations: ['legacy-js-api'],
      },
    },
  },
  build: {
    rollupOptions: {
      onwarn(warning, warn) {
        // Suppress font file warnings from IBM Plex
        if (warning.code === 'UNRESOLVED_IMPORT' && warning.message.includes('@ibm/plex')) {
          return;
        }
        warn(warning);
      },
    },
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
    },
  },
  resolve: {
    alias: [
      {
        // Tells Vite to strip the '~' prefix so Carbon's font imports work
        find: /^~/,
        replacement: ''
      }
    ]
  }
});
