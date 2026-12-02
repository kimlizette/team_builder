import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'fs';
import path from 'path';

function copySpritesPlugin() {
  return {
    name: 'copy-sprites',
    closeBundle() {
      const srcDir = path.resolve(__dirname, 'sprites');
      const destDir = path.resolve(__dirname, 'dist', 'sprites');
      if (fs.existsSync(srcDir)) {
        fs.cpSync(srcDir, destDir, { recursive: true });
      }
    },
  };
}

// https://vitejs.dev/config/
export default defineConfig({
  base: process.env.VITE_BASE_PATH || '/',
  plugins: [react(), copySpritesPlugin()],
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
