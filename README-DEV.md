# Faxineiro de Dados - guia de desenvolvimento

Documentação técnica para manter e estender o jogo. Para a visão de educador (objetivos, uso em aula),
veja o [README.md](README.md).

Sumário: [Arquitetura e stack](#arquitetura-e-stack) ·
[Estrutura de pastas](#estrutura-de-pastas) · [Rodar localmente](#rodar-localmente) · [Testes](#testes) ·
[Pyodide](#pyodide-python-no-navegador) · [Formato dos arquivos de fase](#formato-dos-arquivos-de-fase) ·
[Gerador de datasets](#gerador-de-datasets) · [Motor de validação](#motor-de-validação-e-dataset-oculto) ·
[Qualidade da limpeza](#módulo-de-qualidade-da-limpeza-reuso-na-liga-da-turma) · [i18n](#i18n-como-adicionar-o-inglês) ·
[Eventos](#camada-de-eventos-futuro-painel-do-professor) · [Umami](#estatísticas-de-uso-umami) ·
[Sprites](#sprites) · [Deploy](#deploy-na-vps-httpsandrebatistadevbrfaxineiro-de-dados)

---

## Arquitetura e stack

- **Sem backend.** Site estático: HTML, CSS e JavaScript (ES modules, sem framework), empacotado pelo
  **Vite**, servido por **Nginx** num container Docker.
- **Python de verdade no navegador:** **Pyodide 314.0.8** (Python 3.14.2) com **pandas 3.0.2** e
  **NumPy 2.4.6**, rodando num **Web Worker** para não travar a interface. Os arquivos do Pyodide ficam
  **dentro do container** (nada de CDN em tempo de execução).
- **Editor:** **CodeMirror 6** (destaque de Python, numeração de linhas, autocompletar com métodos do pandas e
  colunas do CSV da fase).
- **Validador em Python** (`public/py/faxina/`): o MESMO código roda no Pyodide (jogo) e no CPython (pytest).
- **Progresso** no `localStorage` (com `try/catch` e fallback em memória), exportável como código de texto.
- **Eventos** numa camada própria (`src/eventos/`), com adaptadores: local (navegador) e Umami (estatísticas
  anônimas, só com consentimento). Pronta para um adaptador HTTP (painel do professor).

```
 navegador ────────────────────────────────────────────────────────────────────────────
 │ página (src/)                                    Web Worker (src/motor/worker-pyodide.js)
 │  ├─ telas (ui/)  ──── motor (motor/executor.js) ──►  Pyodide + pandas
 │  ├─ progresso.js        │  limite de tempo:            └─ faxina/executor.py  (roda o código)
 │  ├─ eventos/ ──► Umami  │  terminate() + novo worker   └─ faxina/validador.py (compara o resultado)
 │  └─ qualidade/          │                              └─ faxina/jogo.py      (visível + oculto)
 │                         └─ fetch: public/fases/*, public/py/*, public/pyodide/<versão>/*
 ─────────────────────────────────────────────────────────────────────────────────────
```

### Por que não SharedArrayBuffer

O Pyodide consegue interromper um código em execução sem recriar o worker usando `SharedArrayBuffer`. Isso exige
os cabeçalhos `Cross-Origin-Opener-Policy: same-origin` e `Cross-Origin-Embedder-Policy: require-corp`. Com
`require-corp`, o navegador **bloqueia** o script do Umami (servido por `stats.andrebatista.dev.br`, outro
subdomínio) a menos que ele envie `Cross-Origin-Resource-Policy`, e a alternativa `credentialless` não funciona
no Safari (iPad está no escopo). Por isso o limite de tempo é feito assim: o JavaScript espera a resposta do
worker por `limite_segundos` (10 s por padrão; o dobro na validação, que roda dois datasets); se estourar,
`worker.terminate()` encerra o worker e um novo é criado. Os arquivos já estão no cache do navegador, então o
reinício leva poucos segundos, e o código do jogador continua no editor (e no rascunho salvo).

---

## Estrutura de pastas

```
faxineiro-de-dados/
├─ index.html                  página única (o Vite injeta o JS e o CSS)
├─ vite.config.js              base path /faxineiro-de-dados/
├─ Dockerfile                  3 estágios: Pyodide → build (Node) → nginx:alpine
├─ docker-compose.yml          porta 127.0.0.1:8094 (sem a chave "version")
├─ nginx.conf                  Nginx de dentro do container (MIME .wasm, gzip_static, cache)
├─ deploy/nginx-host-snippet.conf   bloco para o Nginx do host
├─ src/
│  ├─ main.js                  rotas (#/...), inicialização, consentimento
│  ├─ i18n.js                  textos (public/i18n/<idioma>.json)
│  ├─ dados.js                 leitura de índice, fases, CSVs e esperados
│  ├─ progresso.js             progresso por narrativa, exportar/importar, rascunhos
│  ├─ armazenamento.js         localStorage com fallback em memória
│  ├─ consentimento.js         escolha sobre as estatísticas
│  ├─ analytics-config.js      website-id do Umami  ◄── trocar aqui
│  ├─ motor/                   config.js, executor.js (worker + limite de tempo),
│  │                           worker-pyodide.js, traducao-erros.js
│  ├─ qualidade/qualidade.js   pontuação da fase (módulo isolado, reaproveitável)
│  ├─ narrativa/               liga.js (tabela do clube), colonia.js (painel da Vega-3)
│  ├─ eventos/                 eventos.js + adaptadores (local, umami, http.exemplo)
│  ├─ ui/                      telas.js, tela-fase.js, tela-resultado.js, editor.js,
│  │                           componentes.js, modal.js, dom.js, aviso-privacidade.js
│  └─ css/estilo.css           identidade visual (álbum de figurinhas retrô)
├─ public/                     copiado como está para o build
│  ├─ i18n/pt-BR.json          textos da interface
│  ├─ fases/indice.json        narrativas, ordem das fases, figurinhas e páginas do álbum
│  ├─ fases/<narrativa>/<nn>/  fase.json, textos.pt-BR.json, dados-*.csv, esperado-*.json
│  ├─ py/faxina/               executor.py, validador.py, jogo.py (rodam no Pyodide)
│  ├─ pyodide/<versão>/        NÃO versionado: baixado por tools/baixar_pyodide.py
│  ├─ assets/                  arte do jogo (WebP; PNG nos ícones; veja SPRITES.md)
│  ├─ legal/                   política de privacidade e termos de uso
│  └─ fonts/                   Oswald, Atkinson Hyperlegible, JetBrains Mono (+ licenças OFL)
├─ arte/                       JPEGs do Gemini a processar (entrada/, novas/...); originais/ e
│                              referencias/ ficam fora do git (.gitignore)
├─ tools/
│  ├─ gerar_datasets.py        gera os CSVs visíveis e ocultos (semente fixa)
│  ├─ gerar_esperados.py       roda as soluções de referência e grava os esperados
│  ├─ solucoes/<narrativa>/    soluções de referência (fora de public/: não vão para o site)
│  ├─ baixar_pyodide.py        baixa o Pyodide e copia só o necessário
│  ├─ arte.py                  lista única de todas as imagens (dimensões, prompts)
│  ├─ gerar_placeholders.py    cria os PNGs provisórios
│  ├─ ajustar_arte.py          arte/entrada/*.jpeg → PNG no tamanho certo, sem o fundo verde
│  └─ gerar_sprites_md.py      gera SPRITES.md a partir de arte.py
└─ tests/
   ├─ test_fases.py            todas as soluções nos dois datasets + diagnósticos
   ├─ js/*.test.js             liga, qualidade, chaves de i18n, tradução de erros
   └─ pre-commit.sh            hook: roda os testes antes de cada commit
```

---

## Rodar localmente

Requisitos: Node 20+ e Python 3.12+ com pandas 3.0.2 (a mesma versão do Pyodide).

```bash
npm install
pip install "pandas==3.0.2" "numpy==2.4.6" pytest pillow
npm run pyodide      # uma vez: baixa o Pyodide (~340 MB) e guarda só ~21 MB em public/pyodide/
npm run dev          # http://localhost:5173/faxineiro-de-dados/
```

Para testar o build de produção: `npm run build && npx vite preview` (http://localhost:4173/faxineiro-de-dados/).

Instale o hook de testes (uma vez por clone):

```bash
ln -sf ../../tests/pre-commit.sh .git/hooks/pre-commit
```

### Modo de teste

Acrescente `?teste` à URL (por exemplo `http://localhost:5173/faxineiro-de-dados/?teste#/clube/fase/07`):
todas as fases ficam liberadas, nada é gravado no navegador e nenhum evento é enviado.

---

## Testes

```bash
npm test             # = npm run test:py && npm run test:js
npm run test:py      # pytest: validador + todas as fases
npm run test:js      # node --test: liga, qualidade, i18n, tradução de erros
```

O `tests/test_fases.py` roda, para cada fase:

- cada **solução de referência** nos dois datasets, pelo mesmo caminho do jogo (`faxina.jogo.tentar`);
  alternativas rejeitadas devem receber `alternativa_rejeitada`;
- o **código inicial** (não pode passar e não pode dar erro);
- que o oculto é **diferente** do visível (tamanho e conteúdo) e que **cada resposta** das fases de perguntas
  muda no oculto;
- que os textos têm todos os campos (3 dicas, comentários e mensagens referenciados existem, sem travessão);
- casos de diagnóstico: solução chumbada pega no oculto, duplicatas por subconjunto, remoção exagerada,
  `dtype`, datas convertidas sem tratar os formatos, datas com `format="mixed"` e `dayfirst=True` (dia e mês trocados), variável ausente, erro do Python com número da linha.

O hook `tests/pre-commit.sh` roda tudo antes de cada commit.

---

## Pyodide (Python no navegador)

### Worker e carregamento

- `src/motor/executor.js` cria o worker **já na tela de título** (`motor.iniciar()` em `main.js`).
- O worker lê `pyodide/<versão>/manifesto.json` (gerado por `baixar_pyodide.py`, com o tamanho de cada
  arquivo), baixa os arquivos com `fetch` em streaming e manda o **progresso real** (bytes) para a página. Depois
  chama `loadPyodide` e `loadPackage`, que reaproveitam o cache HTTP.
- Em seguida grava `public/py/faxina/*.py` no sistema de arquivos virtual e importa o pandas.
- Mensagens do worker: `iniciar`, `executar`, `validar`, `inspecionar` (veja o cabeçalho de
  `worker-pyodide.js`).

### Limite de tempo

`limite_segundos` em cada `fase.json` (padrão 10). Executar: o limite; validar: o dobro + 2 s. Ao estourar:
`terminate()`, novo worker (`aquecido: true`, sem refazer a barra de progresso) e o aviso
`saida.tempoEsgotado` na tela.

### Hospedagem local

Os arquivos do Pyodide **não** ficam no git (`public/pyodide/` está no `.gitignore`):

- no **Docker**, o estágio `pyodide` do `Dockerfile` roda `tools/baixar_pyodide.py`, que baixa o pacote
  oficial do GitHub Releases, **confere o SHA-256** do pacote e de cada wheel (contra o `pyodide-lock.json`) e
  copia só: `pyodide.mjs`, `pyodide.asm.mjs`, `pyodide.asm.wasm`, `python_stdlib.zip`, `pyodide-lock.json` e
  as wheels de `numpy`, `pandas`, `python-dateutil`, `pytz` e `six`. A camada fica em cache: o download só
  acontece de novo quando o script muda;
- **localmente**, `npm run pyodide` faz o mesmo (aceita `--tarball arquivo.tar.bz2` para reaproveitar um
  pacote já baixado).

Tamanhos (314.0.8): 21,4 MB descomprimidos; **~14,3 MB trafegados** com gzip (o `.wasm` cai de 9,6 para 3,5 MB;
as wheels já são comprimidas). O `Dockerfile` pré-comprime os arquivos e o Nginx do container usa
`gzip_static`. `/pyodide/<versão>/` tem `Cache-Control: immutable` de 1 ano.

### Atualizar a versão do Pyodide

1. Escolha a versão em https://github.com/pyodide/pyodide/releases e anote o SHA-256 do
   `pyodide-<versão>.tar.bz2` (ou baixe e rode `sha256sum`).
2. Troque `VERSAO` e `SHA256_PACOTE` em `tools/baixar_pyodide.py` e `VERSAO_PYODIDE` em `src/motor/config.js`.
3. Veja no `pyodide-lock.json` a versão do pandas e instale a mesma no seu Python
   (`pip install pandas==<versão>`), depois `python tools/gerar_esperados.py` e `npm test`.
4. Teste no navegador as fases que mexem com tipos e datas (6, 7 e 12), que são as mais sensíveis a mudanças
   do pandas.

---

## Formato dos arquivos de fase

Cada fase é uma pasta `public/fases/<narrativa>/<nn>/`:

| Arquivo | Quem cria | O que é |
|---|---|---|
| `fase.json` | você | configuração (abaixo) |
| `textos.pt-BR.json` | você | textos da fase (abaixo) |
| `dados-visivel.csv` | gerador | dataset sujo que o jogador vê |
| `dados-oculto.csv` | gerador | mesmos problemas, outros valores e posições |
| `esperado-<id>-visivel.json`, `esperado-<id>-oculto.json` | `gerar_esperados.py` | resultado esperado de cada resposta aceita (ou rejeitada) |

A ordem das fases, as figurinhas e as páginas do álbum ficam em `public/fases/indice.json`.

### fase.json

```json
{
  "id": "clube-05",
  "narrativa": "clube",
  "numero": 5,
  "tipo": "limpeza",
  "conteudo": "duplicatas",
  "arquivo": "socios.csv",
  "variavel": "df",
  "limite_segundos": 10,
  "codigo_inicial": "import pandas as pd\n\ndf = pd.read_csv(\"socios.csv\")\n...",
  "comparacao": {"colunas": "exatas", "ordem_colunas": true, "dtypes": true,
                 "ordem_linhas": false, "indice": "ignorar", "tolerancia": 1e-6},
  "esperados": [{"id": "principal", "solucao": "05.py", "aceito": true, "comentario": null}],
  "diagnosticos": [
    {"tipo": "duplicatas"},
    {"tipo": "duplicatas", "subset": ["nome", "data_nascimento"]},
    {"tipo": "linhas"},
    {"tipo": "valores", "coluna": "plano", "mensagem": "keep_errado"}
  ],
  "figurinhas": ["clube-09", "clube-10"],
  "brilhante": "clube-b05"
}
```

| Campo | Significado |
|---|---|
| `tipo` | `limpeza` (compara o DataFrame em `variavel`) ou `perguntas` (compara variáveis listadas em `respostas`) |
| `conteudo` | rótulo do conteúdo (chave em `conteudos` no i18n) |
| `arquivo` | nome do CSV que o jogador usa no `read_csv` (o mesmo nome nos dois datasets) |
| `respostas` | (perguntas) `[{"variavel": "sem_posicao"}, ...]` |
| `comparacao.ordem_colunas` | a ordem das colunas importa? |
| `comparacao.dtypes` | o tipo (família) de cada coluna importa? |
| `comparacao.ordem_linhas` | a ordem das linhas importa? (`false`: as duas tabelas são ordenadas antes de comparar) |
| `comparacao.indice` | `ignorar` (padrão) faz `reset_index` antes de comparar |
| `comparacao.tolerancia` | tolerância para floats (relativa e absoluta) |
| `esperados` | respostas conhecidas. `solucao` é um arquivo em `tools/solucoes/<narrativa>/`. `aceito: false` marca uma alternativa **rejeitada** com comentário (ex.: preencher sinais vitais com a média). `comentario` é uma chave de `comentarios` nos textos |
| `diagnosticos` | verificações específicas, na ordem em que devem ser apontadas (abaixo) |
| `figurinhas`, `brilhante` | ids de `indice.json` ganhos ao concluir (a brilhante só sem dicas) |

**Tipos de diagnóstico** (todos aceitam `"mensagem": "<chave em textos.mensagens>"` para trocar a frase):

| `tipo` | Parâmetros | Código gerado |
|---|---|---|
| `duplicatas` | `subset` (opcional) | `duplicatas_restantes` |
| `nulos` | `coluna` | `nulos_restantes` (só se houver mais vazios que no esperado) |
| `espacos` | `coluna` | `espacos_restantes` |
| `caixa` | `coluna` | `caixa_mista` |
| `categorias` | `coluna`, `validos` (opcional) | `categorias_invalidas` / `categorias_sem_mapa` |
| `faixa` | `coluna`, `min`, `max` | `fora_da_faixa` |
| `regra` | `expressao` (sintaxe de `df.query`), `rotulo` | `regra_violada` |
| `dtype` | `coluna`, `esperado` (`int`, `float`, `bool`, `datetime`, `str`) | `dtype_errado` |
| `linhas` | | `linhas_a_menos` ("você removeu X, só Y eram inválidas") / `linhas_a_mais` |
| `valores` | `coluna` | `valores_diferentes` |

Sem diagnóstico específico, o validador ainda aponta, nesta ordem: colunas faltando/sobrando/fora de ordem,
tipo de cada coluna, número de linhas e a primeira coluna com valores diferentes.

### textos.pt-BR.json

```json
{
  "titulo": "Sócios em dobro",
  "resumo": "frase curta para o mapa",
  "falas": [{"quem": "celeste", "expressao": "neutro", "texto": "..."},
            {"quem": "protagonista", "expressao": "concentrado", "texto": "..."}],
  "objetivo": "...",
  "regras": ["regra de negócio 1", "..."],
  "perguntas": {"sem_posicao": "Quantos atletas estão com a posição vazia?"},
  "dicas": ["dica 1", "dica 2", "dica 3 (quase a resposta)"],
  "comentarios": {"marcar": "comentário mostrado ao escolher essa alternativa"},
  "mensagens": {"keep_errado": "frase própria para um diagnóstico, com {n} e outros parâmetros"},
  "conclusao": "o que melhorou na história com os dados limpos"
}
```

`quem`: `protagonista` ou um id de personagem (`valdir`, `tonhao`, `celeste`, `ravi`, `orbi`, `nadir`).
Expressões: protagonistas têm `neutro`, `concentrado`, `comemorando`, `frustrado`; os demais, `neutro` e
`comemorando` (as outras caem para `neutro`).

### Como criar uma fase nova

1. Crie a pasta `public/fases/<narrativa>/<nn>/` com `fase.json` e `textos.pt-BR.json` (copie uma fase
   parecida).
2. Crie os dois CSVs: acrescente uma função `<narrativa>_<nn>(r, v)` em `tools/gerar_datasets.py` (o nome da
   função registra a fase) e rode `python tools/gerar_datasets.py <narrativa> <nn>`. Também dá para escrever os
   CSVs à mão (`dados-visivel.csv` e `dados-oculto.csv`), desde que o oculto tenha outro tamanho e outros valores.
3. Escreva a solução de referência em `tools/solucoes/<narrativa>/<nn>.py` (ela deve ler `fase.arquivo` e
   deixar o resultado em `df`, ou nas variáveis de `respostas`).
4. `python tools/gerar_esperados.py <narrativa> <nn>`.
5. Acrescente o número em `fases` (e as figurinhas e a página) em `public/fases/indice.json`, e os nomes das
   figurinhas novas em `figurinhas` no `pt-BR.json` (e as imagens em `tools/arte.py`).
6. `npm test`. Se a fase tiver um erro comum que mereça frase própria, acrescente um diagnóstico.

Nenhuma linha de JavaScript precisa mudar.

---

## Gerador de datasets

`tools/gerar_datasets.py` gera todos os CSVs com **semente fixa** (`SEMENTE = 2026`). Cada fase tem uma função
que recebe um gerador aleatório e a variante (`visivel`/`oculto`); a semente de cada arquivo vem de
`SEMENTE + crc32("<narrativa>-<nn>-<variante>")`, então mudar uma fase não muda as outras.

- Nomes, clubes, cidades e tripulantes vêm das listas no topo do arquivo (combinações inventadas). Nenhum dado
  real de pessoas.
- O oculto tem os mesmos tipos de problema com tamanho, posições e valores diferentes (e, nas fases de
  perguntas, respostas diferentes; há um teste para isso).

Regenerar tudo (por exemplo, depois de mudar a semente):

```bash
python tools/gerar_datasets.py && python tools/gerar_esperados.py && npm test
```

Ao mudar a semente, revise os textos que citam números dos dados (por exemplo, a fala do ORBI na fase 1 da
Vega-3 fala em "60 leituras").

---

## Motor de validação e dataset oculto

Arquivos em `public/py/faxina/`:

- `executor.py`: grava o CSV com o nome de `fase.arquivo`, executa o código num namespace novo (capturando
  `print` e erros, com a linha do erro), limita a saída a 20 mil caracteres e gera a prévia do DataFrame.
- `validador.py`: compara o resultado com cada esperado. Agrupa os tipos em famílias (`int`, `float`, `bool`,
  `datetime`, `str`), normaliza (datas em ns, texto como `object`), ordena as linhas quando a ordem não
  importa e compara coluna a coluna (floats com tolerância, `NaN` igual a `NaN`). Se nenhum esperado bate,
  diagnostica contra o esperado aceito mais parecido (`diagnosticar`).
- `jogo.py` (`tentar`): roda no visível e valida; se passou, roda **o mesmo código** no oculto e valida de novo.
  Nas fases de decisão, a alternativa escolhida precisa ser a mesma nos dois (`estrategia_inconsistente`).

Os códigos de resultado viram frases em `public/i18n/pt-BR.json` (`validacao.*`) ou em `textos.mensagens` da
fase. Os erros do Python são traduzidos em `src/motor/traducao-erros.js` (lista de regras: tipo do erro +
expressão regular na mensagem → chave `erros.*`), sempre mostrando também a mensagem original.

Na primeira vez que um jogador chega à etapa do oculto, o jogo mostra a explicação `oculto.*` (uma vez por
navegador; fica marcado em `explicouOculto` no progresso).

---

## Módulo de qualidade da limpeza (reuso na Liga da turma)

`src/qualidade/qualidade.js` é **puro** (sem DOM, sem armazenamento, sem dependências) e documentado no
cabeçalho. Contrato:

```js
import { calcularQualidade, VERSAO_QUALIDADE, PESOS } from './qualidade/qualidade.js';

calcularQualidade({ aprovado: true, tentativasFalhas: 2, dicasUsadas: 1 });
// → { versao: 1, pontos: 75, estrelas: 2, brilhante: false,
//     componentes: { base: 100, penalidadeDicas: 15, penalidadeTentativas: 10 } }
```

Regras (versão 1): 100 pontos; -15 por dica; -5 por validação que falhou (no máximo 8); mínimo 10 para
aprovados; 3 estrelas com 90+, 2 com 65+, senão 1; brilhante = sem dicas. O tempo é registrado nos eventos, mas
não entra na nota. O progresso guarda `versaoQualidade` em cada fase: se mudar as regras, aumente
`VERSAO_QUALIDADE`.

Na Liga da turma, a ideia é o mesmo `calcularQualidade` alimentar a força do clube de cada aluno. Hoje,
`src/narrativa/liga.js` mostra como as estrelas viram placar (1 estrela = vitória apertada, 3 = goleada).

---

## i18n: como adicionar o inglês

1. Copie `public/i18n/pt-BR.json` para `public/i18n/en.json` e traduza os valores (as chaves ficam iguais).
2. Em cada fase, crie `textos.en.json` ao lado de `textos.pt-BR.json` (se faltar, o jogo usa o português).
3. Em `src/i18n.js`, acrescente `'en'` em `IDIOMAS`. O idioma vem de `?lang=en` na URL; para um seletor na
   tela de título, chame `carregarIdioma('en')` e recarregue a tela.
4. Crie `public/legal/privacidade.en.html` e `termos.en.html` e ajuste `URL_PRIVACIDADE`/`URL_TERMOS` em
   `src/ui/aviso-privacidade.js` para escolher pelo idioma.
5. Os nomes de colunas e os valores dos CSVs estão em português. Para uma versão totalmente em inglês, gere
   datasets próprios (por exemplo, uma variante de `gerar_datasets.py`) e soluções correspondentes.

O teste `tests/js/textos.test.js` confere que toda chave `t('...')` usada no código existe no `pt-BR.json`.

---

## Camada de eventos (futuro painel do professor)

O jogo só chama `registrar(tipo, dados)` (`src/eventos/eventos.js`); cada adaptador decide o que fazer.
Eventos emitidos (nunca com o código digitado):

| Evento | Dados |
|---|---|
| `narrativa_escolhida` | `narrativa` |
| `fase_iniciada` | `narrativa, fase, retomada` |
| `codigo_executado` | `narrativa, fase, ok, erroTipo, segundos` |
| `tentativa_validacao` | `narrativa, fase, etapa` (`visivel`/`oculto`), `aprovado, tipoErro` (código do validador ou `python:<Erro>`) |
| `dica_usada` | `narrativa, fase, numero` |
| `fase_concluida` | `narrativa, fase, tempoMs, tentativas, dicas, pontos, estrelas, brilhante, esperado` |
| `jogo_concluido` | `narrativa, tempoMs` |
| `motor_reiniciado` | `motivo, segundos` |
| `progresso_exportado`, `progresso_importado`, `progresso_reiniciado`, `estatisticas_escolha` | |

Hoje: `adaptador-local.js` guarda os últimos 500 eventos em `localStorage["faxineiro-de-dados:eventos"]`.

Para o painel do professor: renomeie `adaptador-http.exemplo.js` para `adaptador-http.js`, registre-o em
`src/main.js` (`adicionarAdaptador(criarAdaptadorHttp({ url }))`) e informe turma e aluno com
`definirContexto({ turma, aluno })`. Os eventos são agrupados e enviados com `sendBeacon`. O adaptador local
pode servir para reenviar o que aconteceu offline.

---

## Estatísticas de uso (Umami)

**Onde trocar o website-id:** `src/analytics-config.js`, campo `websiteId` (hoje
`COLOQUE-AQUI-O-WEBSITE-ID`). Crie o site "Faxineiro de Dados" no Umami (https://stats.andrebatista.dev.br),
cole o id, faça commit e push, e na VPS `git pull && docker compose up -d --build`.

Enquanto o placeholder estiver lá, o script do Umami não é carregado e o aviso de estatísticas nem aparece.
Com o id configurado, o aviso aparece na primeira visita; o Umami só é carregado depois do aceite (e nunca com
Do Not Track/Global Privacy Control ligados).

Eventos enviados ao Umami (`src/eventos/adaptador-umami.js`):

| Umami | Dados |
|---|---|
| `narrativa_escolhida` | `narrativa` |
| `fase_iniciada` | `narrativa, fase` |
| `fase_concluida` | `narrativa, fase, minutos, tentativas, dicas, estrelas` |
| `erro_validacao` | `narrativa, fase, etapa, tipo` |
| `dica_usada` | `narrativa, fase, numero` |
| `jogo_concluido` | `narrativa, minutos` |

Nenhum dado pessoal e nenhum código digitado.

---

## Sprites

A arte está completa (124 imagens). Antes dela, cada arquivo era um **placeholder** (retângulo com o nome do
arquivo e as dimensões). Para trocar uma imagem, salve a arte
final em `public/assets/` **com o mesmo nome e as mesmas dimensões**. Guia de estilo, paletas e os prompts de
cada imagem: [SPRITES.md](SPRITES.md).

- **Fluxo:** baixe o JPEG do Gemini com o nome final em `arte/entrada/` e rode `python3 tools/ajustar_arte.py`.
  Ele tira o fundo verde (só o ligado às bordas e o verde puro, preservando roupas verdes), encaixa nas
  dimensões finais, grava o PNG em `public/assets/` e move o original para `arte/originais/`. Opções:
  `--pendentes` (lista o que ainda é placeholder), `--refazer NOME ... [--tolerancia N]`. A pasta `arte/` não
  vai para a imagem Docker (`.dockerignore`); `arte/originais/` e `arte/referencias/` nem vão para o git
  (`.gitignore`), para o repositório não crescer. Os originais antigos continuam no histórico do git: para
  recuperar um, `git log --all -- arte/originais/NOME.jpeg` e `git checkout <commit>^ -- arte/originais/NOME.jpeg`.
- Formatos finais: WebP (quase tudo), PNG (ícones, favicon, cantoneira) e JPEG (card do site), definidos no
  fim de `tools/arte.py`. Toda a arte do jogo soma cerca de 4,5 MB.
- A lista de imagens fica em `tools/arte.py` (fonte única). `python tools/gerar_sprites_md.py` regenera a tabela
  do SPRITES.md; `python tools/gerar_placeholders.py` cria só os placeholders que faltam (não sobrescreve a sua
  arte; use `--forcar` para recriar todos).
- As folhas de referência (`*-referencia.png`) não aparecem no jogo; servem para manter a consistência dos
  personagens nas gerações.

---

## Deploy na VPS (https://andrebatista.dev.br/faxineiro-de-dados/)

O container escuta **só em `127.0.0.1:8094`** (o SQL Planet usa a 8090 e o Normaliza Aí a 8092). Diferente
dos jogos anteriores, o Nginx do host repassa o caminho **inteiro** (`/faxineiro-de-dados/...`, sem remover o
prefixo), porque o build do Vite usa esse caminho base em todos os endereços.

### Primeira instalação

1. Conferir se a porta 8094 está livre (sem saída = livre):
   ```bash
   ss -ltnp | grep ':8094 '
   docker ps --format '{{.Names}}\t{{.Ports}}' | grep 8094
   ```
   Se estiver ocupada, troque a porta em `docker-compose.yml` (localmente, commit e push) e no `proxy_pass`
   do passo 4.

2. Clonar e subir o container (o primeiro build baixa o Pyodide, ~340 MB, e leva alguns minutos):
   ```bash
   cd /root
   git clone https://github.com/andreluizfrancabatista/faxineiro-de-dados.git
   cd faxineiro-de-dados
   docker compose up -d --build
   docker compose ps                                                       # espera: healthy
   curl -sI http://127.0.0.1:8094/faxineiro-de-dados/ | head -1           # HTTP/1.1 200 OK
   curl -sI -H 'Accept-Encoding: gzip' \
     http://127.0.0.1:8094/faxineiro-de-dados/pyodide/314.0.8/pyodide.asm.wasm \
     | grep -iE 'content-type|content-encoding'                           # application/wasm + gzip
   ```

3. Conferir o arquivo do Nginx do host **antes** de editar (fazer backup):
   ```bash
   cp /etc/nginx/sites-available/andrebatista /etc/nginx/sites-available/andrebatista.bak-$(date +%F)
   grep -n "location" /etc/nginx/sites-available/andrebatista
   grep -n "(?!/" /etc/nginx/sites-available/andrebatista          # a regex de cache (perto da linha 47)
   sed -n '40,55p' /etc/nginx/sites-available/andrebatista
   grep -n "normaliza-ai" /etc/nginx/sites-available/andrebatista  # onde estão os blocos do Normaliza Aí
   ```

4. Editar `/etc/nginx/sites-available/andrebatista` (`nano`):
   - dentro do `server { ... }` do HTTPS (porta 443), junto aos blocos do `/normaliza-ai/`, colar os blocos de
     `deploy/nginx-host-snippet.conf`:
     ```nginx
     location = /faxineiro-de-dados {
         return 301 /faxineiro-de-dados/;
     }

     location /faxineiro-de-dados/ {
         proxy_pass http://127.0.0.1:8094;
         proxy_http_version 1.1;
         proxy_set_header Host $host;
         proxy_set_header X-Real-IP $remote_addr;
         proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
         proxy_set_header X-Forwarded-Proto $scheme;
         proxy_buffering on;
         proxy_buffer_size 64k;
         proxy_buffers 32 64k;
         proxy_busy_buffers_size 256k;
         proxy_max_temp_file_size 64m;
         proxy_connect_timeout 10s;
         proxy_send_timeout 120s;
         proxy_read_timeout 120s;
         send_timeout 120s;
     }
     ```
     Atenção: **sem barra** no fim do `proxy_pass` (diferente do Normaliza Aí).
   - na regex de cache de arquivos estáticos (perto da linha 47), acrescentar `(?!/faxineiro-de-dados/)` ao
     lado das exceções que já existem. Por exemplo, se hoje estiver
     `location ~* ^(?!/horarios-escolares/)(?!/sql-planet/)(?!/normaliza-ai/).*\.(css|js|png|...)$`, fica
     `location ~* ^(?!/horarios-escolares/)(?!/sql-planet/)(?!/normaliza-ai/)(?!/faxineiro-de-dados/).*\.(css|js|png|...)$`.
     Sem essa exceção, o Nginx do host tenta servir os `.js`, `.css`, `.png` (e `.wasm`, se estiver na lista)
     do jogo do próprio disco e eles dão 404.

5. Testar e recarregar:
   ```bash
   nginx -t && systemctl reload nginx
   curl -sI https://andrebatista.dev.br/faxineiro-de-dados/ | head -1                    # 200
   curl -sI https://andrebatista.dev.br/faxineiro-de-dados/assets/logo.png | head -1     # 200 (404 = falta a exceção da regex)
   curl -sI https://andrebatista.dev.br/faxineiro-de-dados/fases/indice.json | head -1   # 200
   curl -sI -H 'Accept-Encoding: gzip' \
     https://andrebatista.dev.br/faxineiro-de-dados/pyodide/314.0.8/pyodide.asm.wasm \
     | grep -iE '^HTTP|content-type|content-encoding|cache-control'                     # 200, application/wasm, gzip, immutable
   ```
   Abra o jogo no navegador, entre numa fase e clique em Executar.

### Atualizações

Edite localmente, rode `npm test` (o hook roda sozinho no commit), faça commit e push. Na VPS:

```bash
cd /root/faxineiro-de-dados && git pull && docker compose up -d --build
```

Não edite arquivos do projeto diretamente na VPS: o `git pull` seguinte pode dar conflito.

### Comandos úteis

```bash
docker compose ps                     # estado do container (healthy)
docker compose logs --tail 50         # logs do Nginx do container
docker image prune -f                 # limpa imagens antigas depois de várias atualizações
docker builder prune -f               # limpa o cache de build (o Pyodide será baixado de novo no próximo build)
```

Regra do projeto: o `docker-compose.yml` **não** usa a chave `version`.
