import { defineConfig } from 'vite';

// Todo o jogo é servido em https://andrebatista.dev.br/faxineiro-de-dados/
// Para mudar o subcaminho: troque BASE aqui (e no Nginx do host).
const BASE = '/faxineiro-de-dados/';

export default defineConfig({
  base: BASE,
  build: {
    outDir: 'dist',
    assetsDir: 'app',
    target: 'es2022',
    chunkSizeWarningLimit: 900
  },
  worker: { format: 'es' },
  server: { port: 5173 }
});
