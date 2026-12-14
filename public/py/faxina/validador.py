"""
Faxineiro de Dados - motor de validação.

Compara o RESULTADO do código do jogador (nunca o texto do código) com a
resposta esperada da fase. Roda no Pyodide (jogo) e no CPython (testes).

Resultado de validar():
  {"ok": True,  "esperado": "<id>", "comentario": "<chave i18n ou None>"}
  {"ok": False, "codigo": "<código do erro>", "params": {...}}

Os códigos viram frases em public/i18n/pt-BR.json (seção "validacao").
Um diagnóstico pode trazer "mensagem": "<chave>" para usar outra frase.

Esperados (gerados por tools/gerar_esperados.py):
  limpeza:   {"tipo": "dataframe", "colunas": [...], "familias": {...}, "linhas": [[...]]}
  perguntas: {"tipo": "variaveis", "valores": {"nome": valor}}
"""
import math

import numpy as np
import pandas as pd
from pandas.api import types as pdt

# ------------------------------------------------------------------ famílias
FAMILIAS_LEGIVEIS = {"int": "inteiro (int)", "float": "decimal (float)", "bool": "booleano (bool)",
                     "datetime": "data (datetime)", "str": "texto (str)", "category": "categoria",
                     "objeto": "object misturado"}


def familia(serie):
    """Agrupa dtypes parecidos: int64/Int64/int32 -> 'int', datetime64[ns]/[us] -> 'datetime'..."""
    d = serie.dtype
    if pdt.is_bool_dtype(d):
        return "bool"
    if pdt.is_integer_dtype(d):
        return "int"
    if pdt.is_float_dtype(d):
        return "float"
    if pdt.is_datetime64_any_dtype(d):
        return "datetime"
    if isinstance(d, pd.CategoricalDtype):
        return "category"
    if pdt.is_string_dtype(d):
        nao_nulos = serie.dropna()
        if all(isinstance(v, str) for v in nao_nulos):
            return "str"
        return "objeto"
    return "objeto"


def _normalizar(df):
    """Leva o DataFrame a uma forma comparável: datetime em ns, texto como object."""
    out = {}
    for c in df.columns:
        s = df[c]
        fam = familia(s)
        if fam == "datetime":
            s = pd.to_datetime(s).dt.tz_localize(None) if getattr(s.dt, "tz", None) else pd.to_datetime(s)
            out[c] = s.astype("datetime64[ns]")
        elif fam in ("int", "float"):
            out[c] = s.astype("float64")
        elif fam == "bool":
            out[c] = s.astype(object)
        else:
            out[c] = s.astype(object).where(s.notna(), None)
    return pd.DataFrame(out, columns=list(df.columns))


# ---------------------------------------------------------- (de)serialização
def serializar(obj, respostas=None):
    """Transforma o resultado de uma solução de referência em JSON."""
    if respostas is not None:
        valores = {}
        for r in respostas:
            v = obj[r["variavel"]]
            if isinstance(v, (np.integer,)):
                v = int(v)
            elif isinstance(v, (np.floating,)):
                v = float(v)
            elif isinstance(v, (np.str_,)):
                v = str(v)
            valores[r["variavel"]] = v
        return {"tipo": "variaveis", "valores": valores}
    df = obj
    fams = {str(c): familia(df[c]) for c in df.columns}
    linhas = []
    for linha in df.itertuples(index=False, name=None):
        nova = []
        for c, v in zip(df.columns, linha):
            if v is None or (not isinstance(v, str) and pd.isna(v)):
                nova.append(None)
            elif fams[str(c)] == "datetime":
                nova.append(pd.Timestamp(v).isoformat())
            elif fams[str(c)] == "int":
                nova.append(int(v))
            elif fams[str(c)] == "float":
                nova.append(float(v))
            elif fams[str(c)] == "bool":
                nova.append(bool(v))
            else:
                nova.append(str(v))
        linhas.append(nova)
    return {"tipo": "dataframe", "colunas": [str(c) for c in df.columns], "familias": fams, "linhas": linhas}


def desserializar(esp):
    if esp["tipo"] != "dataframe":
        return esp
    df = pd.DataFrame(esp["linhas"], columns=esp["colunas"])
    for c, fam in esp["familias"].items():
        if fam == "datetime":
            df[c] = pd.to_datetime(df[c])
        elif fam == "int":
            df[c] = df[c].astype("int64")
        elif fam == "float":
            df[c] = df[c].astype("float64")
        elif fam == "bool":
            df[c] = df[c].astype(bool)
        else:
            df[c] = df[c].astype(object)
    return df


# ---------------------------------------------------------------- comparação
CONFIG_PADRAO = {"colunas": "exatas", "ordem_colunas": True, "dtypes": True,
                 "ordem_linhas": False, "indice": "ignorar", "tolerancia": 1e-6}


def _config(cfg):
    c = dict(CONFIG_PADRAO)
    c.update(cfg or {})
    return c


def _ordenar(df, cfg):
    df = df.reset_index(drop=True) if cfg["indice"] == "ignorar" else df
    if cfg["ordem_linhas"]:
        return df.reset_index(drop=True)
    try:
        chave = df.copy()
        for c in chave.columns:
            chave[c] = chave[c].map(lambda v: "" if v is None else str(v)) if chave[c].dtype == object else chave[c]
        ordem = chave.sort_values(list(chave.columns), na_position="last", kind="mergesort").index
        return df.loc[ordem].reset_index(drop=True)
    except Exception:  # noqa: BLE001
        return df.reset_index(drop=True)


def _diferencas_coluna(a, b, tol):
    """Quantas posições diferem entre duas séries já normalizadas e alinhadas."""
    if a.dtype == "float64" and b.dtype == "float64":
        av, bv = a.to_numpy(), b.to_numpy()
        iguais = np.isclose(av, bv, rtol=tol, atol=tol, equal_nan=True)
        return int((~iguais).sum())
    if str(a.dtype).startswith("datetime") and str(b.dtype).startswith("datetime"):
        iguais = (a == b) | (a.isna() & b.isna())
        return int((~iguais).sum())
    n = 0
    for x, y in zip(a.tolist(), b.tolist()):
        xn = x is None or (isinstance(x, float) and math.isnan(x))
        yn = y is None or (isinstance(y, float) and math.isnan(y))
        if xn and yn:
            continue
        if xn != yn or x != y:
            n += 1
    return n


def iguais(df, esp, cfg):
    """True se `df` e `esp` são equivalentes segundo a configuração da fase."""
    cfg = _config(cfg)
    cols_df, cols_esp = [str(c) for c in df.columns], [str(c) for c in esp.columns]
    if cfg["ordem_colunas"] and cols_df != cols_esp:
        return False
    if set(cols_df) != set(cols_esp) or len(cols_df) != len(cols_esp):
        return False
    if len(df) != len(esp):
        return False
    if cfg["dtypes"] and any(familia(df[c]) != familia(esp[c]) for c in esp.columns):
        return False
    a = _ordenar(_normalizar(df[list(esp.columns)]), cfg)
    b = _ordenar(_normalizar(esp), cfg)
    for c in esp.columns:
        if _diferencas_coluna(a[c], b[c], cfg["tolerancia"]):
            return False
    return True


# -------------------------------------------------------------- diagnósticos
def _diag(tipo, df, esp, d, contexto):
    col = d.get("coluna")
    if col is not None and (col not in df.columns):
        return None
    if tipo == "duplicatas":
        subset = d.get("subset")
        if subset and any(c not in df.columns for c in subset):
            return None
        n = int(df.duplicated(subset=subset).sum())
        if n > 0:
            return "duplicatas_restantes", {"n": n, "colunas": ", ".join(subset) if subset else None}
    elif tipo == "nulos":
        n_df, n_esp = int(df[col].isna().sum()), int(esp[col].isna().sum()) if col in esp.columns else 0
        if n_df > n_esp:
            return "nulos_restantes", {"coluna": col, "n": n_df - n_esp, "n_df": n_df, "n_esp": n_esp}
    elif tipo == "espacos":
        s = df[col].dropna().astype(str)
        n = int((s.str.strip().ne(s) | s.str.contains("  ", regex=False)).sum())
        if n:
            return "espacos_restantes", {"coluna": col, "n": n}
    elif tipo == "caixa":
        s = df[col].dropna().astype(str)
        n = int(s.ne(s.str.lower()).sum())
        if n:
            return "caixa_mista", {"coluna": col, "n": n}
    elif tipo == "categorias":
        validos = set(esp[col].dropna().astype(str)) if col in esp.columns else set()
        validos |= set(d.get("validos", []))
        s = df[col].dropna()
        ruins = [v for v in s.astype(str).unique() if v not in validos]
        n_nulos = int(df[col].isna().sum()) - (int(esp[col].isna().sum()) if col in esp.columns else 0)
        if ruins:
            return "categorias_invalidas", {"coluna": col, "n": len(ruins),
                                             "exemplos": ", ".join(f'"{v}"' for v in ruins[:3])}
        if n_nulos > 0:
            return "categorias_sem_mapa", {"coluna": col, "n": n_nulos}
    elif tipo == "faixa":
        s = pd.to_numeric(df[col], errors="coerce")
        n = int(((s < d["min"]) | (s > d["max"])).sum())
        if n:
            return "fora_da_faixa", {"coluna": col, "n": n, "min": d["min"], "max": d["max"]}
    elif tipo == "regra":
        n = int(len(df.query(d["expressao"])))
        if n:
            return "regra_violada", {"n": n, "regra": d["rotulo"]}
    elif tipo == "dtype":
        fam = familia(df[col])
        if fam != d["esperado"]:
            return "dtype_errado", {"coluna": col, "atual": FAMILIAS_LEGIVEIS.get(fam, fam),
                                    "esperado": FAMILIAS_LEGIVEIS.get(d["esperado"], d["esperado"]),
                                    "dtype_real": str(df[col].dtype)}
    elif tipo == "linhas":
        return _diag_linhas(df, esp, contexto)
    elif tipo == "valores":
        cfg = contexto["cfg"]
        if len(df) == len(esp) and col in esp.columns:
            try:
                a = _ordenar(_normalizar(df[list(esp.columns)]), cfg)
                b = _ordenar(_normalizar(esp), cfg)
                n = _diferencas_coluna(a[col], b[col], cfg["tolerancia"])
            except Exception:  # noqa: BLE001
                return None
            if n:
                return "valores_diferentes", {"coluna": col, "n": n}
    return None


def _diag_linhas(df, esp, contexto):
    n_orig = contexto.get("linhas_originais")
    if len(df) < len(esp):
        if n_orig is not None:
            return "linhas_a_menos", {"removidas": n_orig - len(df), "deveriam": n_orig - len(esp),
                                      "faltam": len(esp) - len(df)}
        return "linhas_a_menos_simples", {"faltam": len(esp) - len(df)}
    if len(df) > len(esp):
        return "linhas_a_mais", {"sobram": len(df) - len(esp), "esperadas": len(esp), "atuais": len(df)}
    return None


def diagnosticar(df, esp, fase, contexto):
    """Primeiro problema encontrado, do mais estrutural ao mais fino."""
    cfg = contexto["cfg"]
    cols_df, cols_esp = [str(c) for c in df.columns], [str(c) for c in esp.columns]
    faltando = [c for c in cols_esp if c not in cols_df]
    sobrando = [c for c in cols_df if c not in cols_esp]
    if faltando:
        return "colunas_faltando", {"colunas": ", ".join(faltando), "n": len(faltando)}
    if sobrando:
        return "colunas_sobrando", {"colunas": ", ".join(sobrando), "n": len(sobrando)}
    if cfg["ordem_colunas"] and cols_df != cols_esp:
        return "ordem_colunas", {"esperada": ", ".join(cols_esp)}

    for d in fase.get("diagnosticos", []):
        try:
            r = _diag(d["tipo"], df, esp, d, contexto)
        except Exception:  # noqa: BLE001 - um diagnóstico que não se aplica não derruba a validação
            r = None
        if r:
            codigo, params = r
            if d.get("mensagem"):
                params = dict(params, mensagem_padrao=codigo)
                codigo = d["mensagem"]
            return codigo, params

    if cfg["dtypes"]:
        for c in cols_esp:
            fe, fd = familia(esp[c]), familia(df[c])
            if fe != fd:
                return "dtype_errado", {"coluna": c, "atual": FAMILIAS_LEGIVEIS.get(fd, fd),
                                        "esperado": FAMILIAS_LEGIVEIS.get(fe, fe), "dtype_real": str(df[c].dtype)}
    r = _diag_linhas(df, esp, contexto)
    if r:
        return r
    a = _ordenar(_normalizar(df[cols_esp]), cfg)
    b = _ordenar(_normalizar(esp), cfg)
    for c in cols_esp:
        n = _diferencas_coluna(a[c], b[c], cfg["tolerancia"])
        if n:
            return "valores_diferentes", {"coluna": c, "n": n}
    return "diferente", {}


# ------------------------------------------------------------------ perguntas
def _resposta_confere(valor, esperado):
    if isinstance(esperado, str):
        return isinstance(valor, str) and valor.strip().casefold() == esperado.strip().casefold()
    try:
        if isinstance(valor, (pd.Series, pd.DataFrame)):
            return False
        return math.isclose(float(valor), float(esperado), rel_tol=1e-6, abs_tol=1e-6)
    except (TypeError, ValueError):
        return False


def validar_perguntas(ns, fase, esperado):
    for r in fase["respostas"]:
        nome = r["variavel"]
        if nome not in ns:
            return {"ok": False, "codigo": "resposta_ausente", "params": {"variavel": nome}}
        valor = ns[nome]
        if isinstance(valor, (pd.Series, pd.DataFrame)):
            return {"ok": False, "codigo": "resposta_nao_escalar", "params": {"variavel": nome,
                                                                              "tipo": type(valor).__name__}}
        if not _resposta_confere(valor, esperado["valores"][nome]):
            return {"ok": False, "codigo": "resposta_errada", "params": {"variavel": nome}}
    return {"ok": True, "esperado": "principal", "comentario": None}


# ---------------------------------------------------------------- validação
def validar(ns, fase, esperados, linhas_originais=None):
    """
    ns: namespace depois de rodar o código do jogador.
    fase: conteúdo de fase.json.
    esperados: lista [{"id", "aceito", "comentario", "dados": <JSON do esperado>}].
    """
    if fase.get("tipo") == "perguntas":
        return validar_perguntas(ns, fase, esperados[0]["dados"])

    nome = fase.get("variavel", "df")
    if nome not in ns:
        return {"ok": False, "codigo": "variavel_ausente", "params": {"variavel": nome}}
    df = ns[nome]
    if not isinstance(df, pd.DataFrame):
        return {"ok": False, "codigo": "nao_eh_dataframe", "params": {"variavel": nome, "tipo": type(df).__name__}}

    cfg = _config(fase.get("comparacao"))
    carregados = [(e, desserializar(e["dados"])) for e in esperados]
    for e, esp in carregados:
        if iguais(df, esp, cfg):
            if e.get("aceito", True):
                return {"ok": True, "esperado": e["id"], "comentario": e.get("comentario")}
            return {"ok": False, "codigo": "alternativa_rejeitada",
                    "params": {"comentario": e.get("comentario"), "esperado": e["id"]}}

    aceitos = [(e, esp) for e, esp in carregados if e.get("aceito", True)]

    def distancia(par):
        esp = par[1]
        cols = len(set(map(str, esp.columns)) ^ set(map(str, df.columns)))
        return (cols, abs(len(esp) - len(df)))

    _, esp = min(aceitos, key=distancia)
    contexto = {"cfg": cfg, "linhas_originais": linhas_originais}
    codigo, params = diagnosticar(df, esp, fase, contexto)
    return {"ok": False, "codigo": codigo, "params": params}
