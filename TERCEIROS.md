# Componentes de terceiros

O código em `src/`, `public/py/` e `tools/` foi escrito para o projeto e está sob a [licença MIT](LICENSE). Os
componentes de terceiros são estes:

| Componente | Onde | Licença | Recebe dados de quem joga? |
|---|---|---|---|
| Pyodide 314.0.8 (Python 3.14 para WebAssembly) | `public/pyodide/` (baixado no build e servido pelo próprio jogo) | MPL-2.0; o CPython incluído segue a PSF License | Não |
| pandas 3.0.2 | wheel servida pelo próprio jogo | BSD-3-Clause | Não |
| NumPy 2.4.6 | wheel servida pelo próprio jogo | BSD-3-Clause | Não |
| python-dateutil, pytz, six | wheels servidas pelo próprio jogo | Apache-2.0/BSD-3-Clause, MIT, MIT | Não |
| CodeMirror 6 (`@codemirror/*`, `@lezer/*`) | empacotado no JS do jogo | MIT | Não |
| Fonte Oswald | `public/fonts/` | SIL Open Font License 1.1 ([texto](public/fonts/OFL-oswald.txt)) | Não |
| Fonte Atkinson Hyperlegible | `public/fonts/` | SIL Open Font License 1.1 ([texto](public/fonts/OFL-atkinson-hyperlegible.txt)) | Não |
| Fonte JetBrains Mono | `public/fonts/` | SIL Open Font License 1.1 ([texto](public/fonts/OFL-jetbrains-mono.txt)) | Não |
| Nginx (imagem Docker `nginx:alpine`) | servidor web do container | BSD-2-Clause | Recebe as requisições HTTP normais de qualquer site (IP, navegador); os logs ficam na VPS do autor |
| Umami (instância própria em stats.andrebatista.dev.br) | não faz parte deste repositório; o jogo só carrega o script depois do aceite | MIT | Sim, só depois do aceite: páginas visitadas, eventos do jogo, navegador, sistema, tamanho de tela, idioma e país (o IP é usado para estimar o país e não é guardado) |

Ferramentas usadas só no desenvolvimento e no build (não vão para o servidor): Vite e Node.js (build e testes),
Python com pandas, pytest e Pillow (`tools/` e `tests/`).

Nenhum arquivo é carregado de CDN em tempo de execução: o Pyodide é baixado do GitHub Releases **no build da
imagem Docker**, com o SHA-256 conferido, e servido pelo próprio container.

**Arte:** gerada com inteligência artificial a partir dos prompts de `SPRITES.md` (até lá, placeholders).

**Código e documentação:** escritos com o apoio do Claude (Anthropic), sob especificação e revisão do autor.
