# Faxineiro de Dados - site estático servido por Nginx.
# Todo o jogo (Python/pandas via Pyodide, validação, progresso) roda no navegador; não há backend.

# ---------------------------------------------------------------- 1. Pyodide
# Baixa o pacote oficial do Pyodide (GitHub Releases), confere o SHA-256 e
# guarda SÓ o núcleo + numpy, pandas e dependências (~21 MB). Esta camada fica
# em cache: só roda de novo quando tools/baixar_pyodide.py mudar (troca de versão).
FROM python:3.12-alpine AS pyodide
WORKDIR /w
COPY tools/baixar_pyodide.py tools/baixar_pyodide.py
RUN python3 tools/baixar_pyodide.py --destino /w/out

# ---------------------------------------------------------------- 2. build do front
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY index.html vite.config.js ./
COPY src ./src
COPY public ./public
RUN rm -rf public/pyodide && npm run build
COPY --from=pyodide /w/out/pyodide ./dist/pyodide
# pré-compressão (gzip_static no Nginx): o .wasm cai de 9,6 MB para ~3,5 MB
RUN find dist -type f \( -name '*.js' -o -name '*.mjs' -o -name '*.css' -o -name '*.json' -o -name '*.wasm' \
      -o -name '*.csv' -o -name '*.html' -o -name '*.py' -o -name '*.txt' \) -size +1k -exec gzip -9 -k {} \;

# ---------------------------------------------------------------- 3. servidor
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# o jogo fica no MESMO subcaminho do site público: /faxineiro-de-dados/
COPY --from=build /app/dist /usr/share/nginx/html/faxineiro-de-dados

# Trava de segurança: não publica enquanto houver [PREENCHER] nas páginas legais.
RUN if grep -rl "\[PREENCHER" /usr/share/nginx/html; then \
      echo "ERRO: complete os campos [PREENCHER] dos arquivos acima antes do deploy."; exit 1; \
    fi

EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/faxineiro-de-dados/ || exit 1
