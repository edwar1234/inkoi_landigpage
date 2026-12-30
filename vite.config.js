import { defineConfig } from 'vite';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/**
 * Copia la carpeta raíz `images/` hacia `dist/images/` al finalizar `vite build`
 * para no duplicar ~106 MB de videos e imágenes dentro de `public/`.
 * En desarrollo (`vite dev`), Vite sirve `/images/...` directamente desde la raíz.
 */
function copyRootImagesPlugin() {
  return {
    name: 'copy-root-images',
    apply: 'build',
    closeBundle() {
      const srcDir = path.resolve(__dirname, 'images');
      const destDir = path.resolve(__dirname, 'dist', 'images');

      if (!fs.existsSync(srcDir)) {
        this.warn(`No se encontró la carpeta de imágenes en: ${srcDir}`);
        return;
      }

      fs.cpSync(srcDir, destDir, {
        recursive: true,
        force: true,
      });
    },
  };
}

export default defineConfig({
  publicDir: 'public',
  plugins: [copyRootImagesPlugin()],
  server: {
    host: true,
    port: 5173,
    open: false,
  },
  preview: {
    port: 4173,
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
});
