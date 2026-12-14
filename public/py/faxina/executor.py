"""
Faxineiro de Dados - execução do código do jogador.

Roda igual no navegador (Pyodide, dentro do Web Worker) e no CPython (testes):
  - grava o CSV da fase com o nome que o jogador usa no read_csv;
  - executa o código num namespace novo, capturando print e erros;
  - devolve a saída, o erro (tipo, mensagem, linha) e o namespace.

O limite de tempo NÃO é tratado aqui: no navegador, quem estoura o tempo é o
worker inteiro, encerrado e recriado pelo JavaScript (src/motor/executor.js).
"""
import contextlib
import io
import linecache
import os
import traceback

import pandas as pd

NOME_ARQUIVO_CODIGO = "<seu código>"
LIMITE_SAIDA = 20000
PASTA_PADRAO = "/tmp/faxina"


class _SaidaLimitada(io.StringIO):
    """StringIO que para de guardar depois de LIMITE_SAIDA caracteres (print em laço)."""

    def __init__(self):
        super().__init__()
        self.cortada = False

    def write(self, s):
        if self.tell() >= LIMITE_SAIDA:
            self.cortada = True
            return len(s)
        return super().write(s)


def preparar_pasta(arquivo, conteudo, pasta=PASTA_PADRAO):
    os.makedirs(pasta, exist_ok=True)
    for nome in os.listdir(pasta):
        caminho = os.path.join(pasta, nome)
        if os.path.isfile(caminho):
            os.remove(caminho)
    with open(os.path.join(pasta, arquivo), "w", encoding="utf-8") as f:
        f.write(conteudo)
    return pasta


def _descrever_erro(exc):
    tb = traceback.extract_tb(exc.__traceback__)
    linha = None
    for quadro in tb:
        if quadro.filename == NOME_ARQUIVO_CODIGO:
            linha = quadro.lineno
    if isinstance(exc, SyntaxError) and exc.filename == NOME_ARQUIVO_CODIGO:
        linha = exc.lineno
    # traceback só com os quadros do código do jogador + a linha final do erro
    linhas = []
    for quadro in tb:
        if quadro.filename == NOME_ARQUIVO_CODIGO:
            linhas.append(f'  linha {quadro.lineno}: {(quadro.line or "").strip()}')
    texto = "".join(traceback.format_exception_only(type(exc), exc)).strip()
    return {
        "tipo": type(exc).__name__,
        "mensagem": str(exc) if not isinstance(exc, SyntaxError) else (exc.msg or str(exc)),
        "linha": linha,
        "texto": "\n".join(linhas + [texto]),
    }


def executar(codigo, arquivo, conteudo, pasta=PASTA_PADRAO):
    """Executa `codigo` com o CSV disponível como `arquivo`. Devolve um dicionário."""
    preparar_pasta(arquivo, conteudo, pasta)
    anterior = os.getcwd()
    os.chdir(pasta)
    ns = {"__name__": "__main__"}
    # registra o código no linecache para o traceback mostrar o texto de cada linha
    linecache.cache[NOME_ARQUIVO_CODIGO] = (len(codigo), None, codigo.splitlines(True), NOME_ARQUIVO_CODIGO)
    saida = _SaidaLimitada()
    erro = None
    try:
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            with pd.option_context("display.width", 120, "display.max_columns", 30):
                exec(compile(codigo, NOME_ARQUIVO_CODIGO, "exec"), ns)
    except BaseException as exc:  # noqa: BLE001 - inclusive SystemExit/KeyboardInterrupt do jogador
        erro = _descrever_erro(exc)
    finally:
        os.chdir(anterior)
    texto = saida.getvalue()
    if saida.cortada:
        texto += "\n[... saída cortada: muitas linhas impressas ...]"
    return {"saida": texto, "erro": erro, "ns": ns}


def linhas_do_csv(conteudo):
    """Quantas linhas de dados o CSV original tem (para dizer 'você removeu X linhas')."""
    try:
        return int(len(pd.read_csv(io.StringIO(conteudo), dtype=str)))
    except Exception:  # noqa: BLE001
        return None


# ------------------------------------------------------------ prévia na tela
def _celula(v):
    if v is None:
        return None
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(v, pd.Timestamp):
        return v.isoformat(sep=" ").replace(" 00:00:00", "")
    return str(v)


def previa(obj, n=50):
    """Resumo de um DataFrame/Series para o painel de saída (só textos simples)."""
    if isinstance(obj, pd.Series):
        obj = obj.to_frame()
    if not isinstance(obj, pd.DataFrame):
        return None
    parte = obj.head(n)
    return {
        "linhas_total": int(obj.shape[0]),
        "colunas_total": int(obj.shape[1]),
        "colunas": [str(c) for c in parte.columns],
        "dtypes": [str(t) for t in parte.dtypes],
        "indice": [str(i) for i in parte.index],
        "valores": [[_celula(v) for v in linha] for linha in parte.itertuples(index=False, name=None)],
    }


def inspecionar(ns, nome, oque):
    """df.info() ou df.dtypes de uma variável do último namespace."""
    obj = ns.get(nome) if ns else None
    if not isinstance(obj, pd.DataFrame):
        return None
    if oque == "info":
        buf = io.StringIO()
        obj.info(buf=buf)
        return buf.getvalue()
    if oque == "dtypes":
        return obj.dtypes.to_string()
    if oque == "describe":
        return obj.describe(include="all").to_string()
    return None
