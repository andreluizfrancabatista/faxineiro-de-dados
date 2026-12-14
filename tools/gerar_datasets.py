"""
Faxineiro de Dados - gerador dos datasets sintéticos.

Gera, para cada fase, dois CSVs sujos com os MESMOS tipos de problema:
  public/fases/<narrativa>/<nn>/dados-visivel.csv  (o jogador vê e explora)
  public/fases/<narrativa>/<nn>/dados-oculto.csv   (só o validador usa)

O oculto muda tamanho, posições e valores, para pegar soluções "chumbadas"
(ex.: apagar a linha 17 porque se viu que ela era duplicada).

Nenhum dado real de pessoas: nomes, clubes, cidades e tripulantes são
combinações inventadas a partir das listas abaixo.

Uso:
  python tools/gerar_datasets.py            # todas as fases
  python tools/gerar_datasets.py clube 05   # só uma fase
Depois rode tools/gerar_esperados.py para recalcular as respostas esperadas.

Para mudar os dados, troque SEMENTE (e rode os dois scripts e os testes).
"""
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 2026
RAIZ = Path(__file__).resolve().parent.parent
FASES_DIR = RAIZ / "public" / "fases"

# ---------------------------------------------------------------- listas
PRENOMES = ["Ademir", "Bruno", "Caio", "Davi", "Edson", "Fábio", "Gilson", "Hugo", "Ícaro", "Jairo",
            "Kleber", "Lauro", "Márcio", "Nilo", "Otávio", "Paulo", "Renan", "Sávio", "Tiago", "Ulisses",
            "Vítor", "Wesley", "Yuri", "Zeca", "Anderson", "Benício", "Cláudio", "Diogo", "Élton", "Fernando",
            "Geraldo", "Henrique", "Igor", "Júlio", "Leandro", "Mateus", "Nícolas", "Orlando", "Pedro", "Rogério"]
SOBRENOMES = ["Albuquerque", "Barros", "Cardoso", "Dantas", "Esteves", "Fagundes", "Guimarães", "Holanda",
              "Inácio", "Jardim", "Lacerda", "Macedo", "Nogueira", "Otoni", "Pacheco", "Quintela", "Rezende",
              "Sampaio", "Toledo", "Uchoa", "Valadares", "Xavier", "Zanetti", "Brandão", "Coutinho", "Damasceno"]
TRIPULANTES_PRE = ["Kai", "Yara", "Tainá", "Ravi", "Nadir", "Oto", "Lia", "Bento", "Iris", "Teo", "Maya",
                   "Caetano", "Noa", "Jade", "Ulla", "Pietro", "Sol", "Elias", "Dara", "Ivo"]
POSICOES = ["goleiro", "zagueiro", "lateral", "volante", "meia", "atacante"]
ADVERSARIOS = ["Ipê Roxo E.C.", "Atlético Serra Azul", "União Buriti", "Vereda F.C.", "Real Pequi",
               "Lobeira E.C.", "Jatobá A.C.", "Carcará F.C.", "Sabiá E.C."]
MODULOS = ["M1", "M2", "M3", "M4", "M5", "M6"]
CULTURAS = ["alface", "tomate", "batata", "feijão", "espinafre", "rabanete"]


def rng_para(narr, num, variante):
    chave = f"{narr}-{num}-{variante}"
    return np.random.default_rng(SEMENTE + zlib.crc32(chave.encode()))


def nome_pessoa(r, usados=None):
    while True:
        n = f"{r.choice(PRENOMES)} {r.choice(SOBRENOMES)}"
        if usados is None or n not in usados:
            if usados is not None:
                usados.add(n)
            return n


def datas_temporada(r, n, inicio="2026-02-01", dias=200):
    base = pd.Timestamp(inicio)
    return sorted(base + pd.to_timedelta(r.integers(0, dias, n), unit="D"))


def furar(r, serie, frac, minimo=2):
    """Coloca NaN em uma fração das posições (pelo menos `minimo`)."""
    s = serie.astype(object).copy()
    k = max(minimo, int(round(len(s) * frac)))
    idx = r.choice(len(s), size=k, replace=False)
    s.iloc[idx] = np.nan
    return s


def br_num(x, casas=2, milhar=True):
    """1234.5 -> '1.234,50' (formato brasileiro)."""
    txt = f"{x:,.{casas}f}" if milhar else f"{x:.{casas}f}"
    return txt.replace(",", "#").replace(".", ",").replace("#", ".")


def sujar_espacos(r, txt):
    return r.choice(["", " ", "  "]) + txt + r.choice(["", " ", "   "])


def variar_caixa(r, txt):
    return r.choice([txt, txt.upper(), txt.capitalize(), txt.lower()])


def data_formato_misto(r, d):
    fmt = r.choice(["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"])
    return d.strftime(fmt)


# ================================================================ CLUBE
def clube_01(r, v):
    n = 38 if v == "visivel" else 45
    usados = set()
    df = pd.DataFrame({
        "id": range(1, n + 1),
        "nome": [nome_pessoa(r, usados) for _ in range(n)],
        "posicao": r.choice(POSICOES, n, p=[.1, .2, .17, .17, .18, .18] if v == "visivel"
                            else [.08, .36, .14, .14, .14, .14]),
        "data_nascimento": [d.strftime("%Y-%m-%d") for d in
                            pd.Timestamp("1990-01-01") + pd.to_timedelta(r.integers(0, 6500, n), unit="D")],
        "altura_cm": r.integers(165, 196, n),
        "pe_preferido": r.choice(["direito", "esquerdo", "ambos"], n, p=[.65, .3, .05]),
        "numero_camisa": r.choice(range(1, 99), n, replace=False),
    })
    df["posicao"] = furar(r, df["posicao"], 0.12 if v == "visivel" else 0.2)
    df["altura_cm"] = furar(r, df["altura_cm"], 0.08)
    return df


def clube_02(r, v):
    n = 30 if v == "visivel" else 36
    datas = datas_temporada(r, n, "2025-03-01", 260)
    mand = r.choice(ADVERSARIOS + ["Tamanduá F.C."], n)
    vis = [r.choice([a for a in ADVERSARIOS + ["Tamanduá F.C."] if a != m]) for m in mand]
    df = pd.DataFrame({
        "rodada": range(1, n + 1),
        "data": [d.strftime("%Y-%m-%d") for d in datas],
        "mandante": mand,
        "visitante": vis,
        "gols_mandante": r.poisson(1.4, n),
        "gols_visitante": r.poisson(1.1, n),
        "publico": r.integers(120, 2400, n),
        "arbitro": [nome_pessoa(r) for _ in range(n)],
    })
    df["arbitro"] = furar(r, df["arbitro"], 0.15 if v == "visivel" else 0.25)
    df["publico"] = furar(r, df["publico"], 0.1)
    if v == "oculto":
        df["data"] = furar(r, df["data"], 0.05)   # uma coluna a mais com vazios
    return df


def clube_03(r, v):
    n = 48 if v == "visivel" else 57
    df = pd.DataFrame({
        "sessao_id": range(1, n + 1),
        "data": [d.strftime("%Y-%m-%d") for d in datas_temporada(r, n, "2026-03-01", 60)],
        "atleta_id": r.integers(1, 26, n),
        "distancia_km": np.round(r.normal(7.5, 1.4, n), 2),
        "sprints": r.integers(4, 30, n),
    })
    df["atleta_id"] = furar(r, df["atleta_id"], 0.1)
    df["distancia_km"] = furar(r, df["distancia_km"], 0.12)
    return df


def clube_04(r, v):
    n = 20 if v == "visivel" else 26
    peso = 86 + np.cumsum(r.normal(0.35, 0.25, n))  # goleiro ganhando peso: a comissão quer ver a tendência
    df = pd.DataFrame({
        "semana": range(1, n + 1),
        "peso_kg": np.round(peso, 1),
        "carga_treino": r.integers(300, 700, n),
    })
    s = df["peso_kg"].astype(object)
    # nunca na primeira semana (senão o ffill não teria valor anterior)
    idx = r.choice(range(1, n), size=4 if v == "visivel" else 5, replace=False)
    s.iloc[idx] = np.nan
    df["peso_kg"] = s
    return df


def clube_05(r, v):
    n = 34 if v == "visivel" else 41
    usados = set()
    pessoas = []
    for i in range(n):
        nm = nome_pessoa(r, usados)
        nasc = (pd.Timestamp("1955-01-01") + pd.Timedelta(days=int(r.integers(0, 22000)))).strftime("%Y-%m-%d")
        pessoas.append((nm, nasc))
    linhas = []
    for nm, nasc in pessoas:
        linhas.append({"nome": nm, "data_nascimento": nasc, "bairro": r.choice(
            ["Centro", "Vila Nova", "Jardim Serena", "Alto do Ipê", "Beira-Rio"]),
            "plano": r.choice(["arquibancada", "cadeira", "família"])})
    # recadastros (mesma pessoa, cadastro mais novo, plano possivelmente diferente)
    k = 5 if v == "visivel" else 6
    for i in r.choice(n, size=k, replace=False):
        nova = dict(linhas[i])
        nova["plano"] = r.choice(["arquibancada", "cadeira", "família"])
        nova["bairro"] = r.choice(["Centro", "Vila Nova", "Jardim Serena", "Alto do Ipê", "Beira-Rio"])
        linhas.append(nova)
    ordem = r.permutation(len(linhas))
    linhas = [linhas[i] for i in ordem]
    datas = datas_temporada(r, len(linhas), "2024-01-10", 700)
    for i, l in enumerate(linhas):
        l["socio_id"] = 1000 + i
        l["data_adesao"] = datas[i].strftime("%Y-%m-%d")
    df = pd.DataFrame(linhas)[["socio_id", "nome", "data_nascimento", "bairro", "plano", "data_adesao"]]
    # cópias exatas (a planilha foi colada duas vezes)
    copias = df.iloc[r.choice(len(df), size=3 if v == "visivel" else 4, replace=False)]
    df = pd.concat([df, copias]).sort_values("socio_id", kind="stable").reset_index(drop=True)
    return df


def clube_06(r, v):
    n = 24 if v == "visivel" else 30
    setores = r.choice(["arquibancada", "cadeira coberta", "visitante"], n)
    precos = np.where(setores == "cadeira coberta", 40.0, np.where(setores == "visitante", 30.0, 20.0))
    ingressos = r.integers(40, 1800, n)
    receita = ingressos * precos
    df = pd.DataFrame({
        "jogo": np.repeat(range(1, n // 3 + 2), 3)[:n],
        "setor": setores,
        "ingressos": [sujar_espacos(r, br_num(x, 0)) for x in ingressos],
        "preco": ["R$ " + br_num(p) for p in precos],
        "receita": [r.choice(["R$ ", "R$", "R$  "]) + br_num(x) for x in receita],
    })
    # jogos com portões fechados: receita lançada como "-"
    for i in r.choice(n, size=2, replace=False):
        df.loc[i, "receita"] = "-"
        df.loc[i, "ingressos"] = "0"
    return df


def clube_07(r, v):
    n = 22 if v == "visivel" else 27
    datas = pd.date_range("2026-03-08", periods=n, freq="7D")
    df = pd.DataFrame({
        "rodada": range(1, n + 1),
        "adversario": r.choice(ADVERSARIOS, n),
        "data_jogo": [data_formato_misto(r, d) for d in datas],
        "local": r.choice(["casa", "fora"], n),
    })
    for i in r.choice(range(n - 6, n), size=2, replace=False):
        df.loc[i, "data_jogo"] = "a definir"
    return df


def clube_08(r, v):
    n = 30 if v == "visivel" else 36
    usados = set()
    nomes = []
    for _ in range(n):
        p, s = nome_pessoa(r, usados).split(" ", 1)
        meio = r.choice([" ", " ", "  ", "   "])
        nomes.append(r.choice(["", " ", "  "]) + p + meio + s + r.choice(["", " ", "  "]))
    df = pd.DataFrame({
        "nome": nomes,
        "posicao": [sujar_espacos(r, variar_caixa(r, p)) for p in r.choice(POSICOES, n)],
        "numero_camisa": r.choice(range(1, 99), n, replace=False),
    })
    return df


def clube_09(r, v):
    n = 34 if v == "visivel" else 40
    variantes = {
        "Ipê Roxo E.C.": ["Ipê Roxo E.C.", "ipe roxo", "IPÊ ROXO", "Ipê Roxo EC", " Ipe Roxo "],
        "Atlético Serra Azul": ["Atlético Serra Azul", "atletico serra azul", "ATLÉTICO SERRA AZUL", "Atletico Serra Azul "],
        "União Buriti": ["União Buriti", "uniao buriti", "UNIÃO BURITI", " Uniao Buriti"],
        "Vereda F.C.": ["Vereda F.C.", "vereda", "VEREDA FC", "Vereda FC "],
        "Carcará F.C.": ["Carcará F.C.", "carcara", "CARCARÁ F.C.", "Carcara FC"],
    }
    comp = {"Copa do Planalto": ["Copa do Planalto", "copa do planalto", "COPA PLANALTO", "Copa Planalto "],
            "Amistoso": ["Amistoso", "amistoso", "AMISTOSO ", "amist."]}
    adv = r.choice(list(variantes), n)
    cp = r.choice(list(comp), n, p=[.75, .25])
    df = pd.DataFrame({
        "jogo": range(1, n + 1),
        "adversario": [r.choice(variantes[a]) for a in adv],
        "competicao": [r.choice(comp[c]) for c in cp],
        "gols_sofridos": r.poisson(1.3, n),
    })
    return df


def clube_10(r, v):
    n = 44 if v == "visivel" else 52
    fin = r.integers(0, 7, n)
    df = pd.DataFrame({
        "atleta": [nome_pessoa(r) for _ in range(n)],
        "idade": r.integers(17, 39, n),
        "minutos": r.integers(10, 96, n),
        "finalizacoes": fin,
        "gols": np.minimum(fin, r.poisson(0.5, n)),
    })
    k = r.choice(n, size=9 if v == "visivel" else 11, replace=False)
    df.loc[k[0], "idade"] = -21
    df.loc[k[1], "idade"] = 230
    df.loc[k[2], "idade"] = 7
    df.loc[k[3], "minutos"] = 135
    df.loc[k[4], "minutos"] = 900
    df.loc[k[5], "minutos"] = -5
    df.loc[k[6], "gols"] = 37
    df.loc[k[6], "finalizacoes"] = 4
    df.loc[k[7], "gols"] = df.loc[k[7], "finalizacoes"] + 2
    df.loc[k[8], "minutos"] = 128
    for extra in k[9:]:
        df.loc[extra, "idade"] = 51
    return df


def clube_11(r, v):
    n = 20 if v == "visivel" else 24
    usados = set()
    nomes = [nome_pessoa(r, usados) for _ in range(n)]
    nasc = pd.Timestamp("1990-01-01") + pd.to_timedelta(r.integers(0, 6500, n), unit="D")
    df = pd.DataFrame({
        "Nome do Atleta": nomes,
        "Data Nasc.": [d.strftime("%Y-%m-%d") for d in nasc],
        "Nº Camisa": r.choice(range(1, 99), n, replace=False),
        "Posição": r.choice(POSICOES, n),
        "Clube": "Tamanduá F.C.",
        "Observações (uso interno)": r.choice(["", "conferir", "ok", "ver contrato"], n),
        "Idade (calc.)": [2026 - d.year for d in nasc],
        "Nome do Atleta (cópia)": nomes,
    })
    return df


def clube_12(r, v):
    n = 26 if v == "visivel" else 31
    usados = set()
    pos_var = {"goleiro": ["goleiro", "GOL", "Goleiro "], "zagueiro": ["zagueiro", "ZAG", " Zagueiro"],
               "meia": ["meia", "MEI", "Meia "], "atacante": ["atacante", "ATA", " Atacante "]}
    linhas = []
    for i in range(n):
        pos = r.choice(list(pos_var))
        d = pd.Timestamp("2026-09-01") + pd.Timedelta(days=int(r.integers(0, 40)))
        linhas.append({
            "Nome": nome_pessoa(r, usados),
            " Posição ": r.choice(pos_var[pos]),
            "Idade": int(r.integers(18, 36)),
            "Data Avaliação": data_formato_misto(r, d),
            "Nota Técnica": br_num(float(np.round(r.uniform(4, 9.8), 1)), 1, False),
            "Salário Pedido": "R$ " + br_num(float(r.integers(12, 60) * 100)),
            "Clube Atual": r.choice(ADVERSARIOS),
        })
    df = pd.DataFrame(linhas)
    # reavaliações: mesmo nome, avaliação mais nova no fim do arquivo
    reav = df.iloc[r.choice(n, size=3, replace=False)].copy()
    reav["Nota Técnica"] = [br_num(float(np.round(r.uniform(5, 9.9), 1)), 1, False) for _ in range(3)]
    reav["Data Avaliação"] = (pd.Timestamp("2026-10-20")).strftime("%d/%m/%Y")
    df = pd.concat([df, reav, df.iloc[[2]]]).reset_index(drop=True)   # + 1 cópia exata
    k = r.choice(n, size=4, replace=False)
    df.loc[k[0], "Idade"] = 4
    df.loc[k[1], "Idade"] = 330
    df.loc[k[2], "Nota Técnica"] = np.nan
    df.loc[k[3], "Nota Técnica"] = "12,5"
    return df


# ================================================================ VEGA-3
def vega3_01(r, v):
    n = 60 if v == "visivel" else 72
    tipos = ["temperatura", "oxigenio", "umidade", "pressao"] + (["radiacao"] if v == "oculto" else [])
    sensores = r.choice(tipos, n)
    faixas = {"temperatura": (19, 24), "oxigenio": (19.5, 21.5), "umidade": (35, 60), "pressao": (99, 102),
              "radiacao": (0.05, 0.3)}
    df = pd.DataFrame({
        "leitura_id": range(1, n + 1),
        "modulo": r.choice(MODULOS, n, p=[.1, .15, .25, .2, .15, .15] if v == "visivel"
                           else [.1, .15, .15, .3, .15, .15]),
        "sensor": sensores,
        "valor": [round(float(r.uniform(*faixas[s])), 2) for s in sensores],
        "ciclo": np.sort(r.integers(1, 30, n)),
    })
    df["valor"] = furar(r, df["valor"], 0.13 if v == "visivel" else 0.2)
    return df


def vega3_02(r, v):
    n = 40 if v == "visivel" else 47
    itens = {"alimento": ["ração liofilizada", "café solúvel", "arroz", "lentilha", "barra proteica"],
             "medicamento": ["analgésico", "antialérgico", "soro", "curativo"],
             "peça": ["filtro de CO2", "junta de vedação", "placa solar", "válvula"],
             "água": ["galão de água", "cartucho de purificação"]}
    cat = r.choice(list(itens), n, p=[.4, .2, .3, .1] if v == "visivel" else [.25, .2, .45, .1])
    df = pd.DataFrame({
        "item": [r.choice(itens[c]) for c in cat],
        "categoria": cat,
        "quantidade": r.integers(1, 250, n),
        "lote": [f"L{r.integers(100, 999)}" for _ in range(n)],
        "validade": [(pd.Timestamp("2187-01-01") + pd.Timedelta(days=int(x))).strftime("%Y-%m-%d")
                     for x in r.integers(30, 900, n)],
    })
    df["validade"] = furar(r, df["validade"], 0.15 if v == "visivel" else 0.22)
    return df


def vega3_03(r, v):
    n = 46 if v == "visivel" else 55
    df = pd.DataFrame({
        "colheita_id": range(1, n + 1),
        "canteiro": r.integers(1, 13, n),
        "cultura": r.choice(CULTURAS, n),
        "massa_kg": np.round(r.gamma(4, 0.6, n), 2),
        "ciclo": np.sort(r.integers(1, 40, n)),
    })
    df["canteiro"] = furar(r, df["canteiro"], 0.1)
    df["massa_kg"] = furar(r, df["massa_kg"], 0.12)
    return df


def vega3_04(r, v):
    n = 24 if v == "visivel" else 30
    fc = np.round(72 + np.cumsum(r.normal(0, 3, n)))
    df = pd.DataFrame({
        "hora": range(1, n + 1),
        "freq_cardiaca": fc.astype(int),
        "temperatura_c": np.round(r.normal(36.8, 0.35, n), 1),
    })
    s = df["freq_cardiaca"].astype(object)
    idx = r.choice(range(1, n), size=4 if v == "visivel" else 5, replace=False)
    s.iloc[idx] = np.nan
    df["freq_cardiaca"] = s
    return df


def vega3_05(r, v):
    n = 32 if v == "visivel" else 38
    itens = ["filtro de CO2", "ração liofilizada", "galão de água", "placa solar", "soro", "válvula",
             "semente de alface", "junta de vedação"]
    linhas = []
    for i in range(n):
        linhas.append({"item": r.choice(itens), "lote": f"L{100 + i * 7 + int(r.integers(0, 6))}",
                       "quantidade": int(r.integers(1, 120))})
    # correções: mesmo item+lote lançado de novo com a quantidade conferida
    k = 5 if v == "visivel" else 6
    for i in r.choice(n, size=k, replace=False):
        nova = dict(linhas[i])
        nova["quantidade"] = int(max(1, nova["quantidade"] + r.integers(-15, 15)))
        linhas.append(nova)
    df = pd.DataFrame(linhas)
    df.insert(0, "registro", range(1, len(df) + 1))
    copias = df.iloc[r.choice(len(df) - k, size=3 if v == "visivel" else 4, replace=False)]
    df = pd.concat([df, copias]).sort_values("registro", kind="stable").reset_index(drop=True)
    return df


def vega3_06(r, v):
    n = 24 if v == "visivel" else 30
    consumo = r.uniform(600, 2400, n)
    geracao = r.uniform(400, 2600, n)
    df = pd.DataFrame({
        "modulo": r.choice(MODULOS, n),
        "ciclo": np.sort(r.integers(1, 20, n)),
        "consumo": [sujar_espacos(r, br_num(x, 1)) + r.choice([" kWh", "kWh", " kwh"]) for x in consumo],
        "geracao_solar": [br_num(x, 2) + " kWh" for x in geracao],
        "bateria": [f"{int(x)}%" for x in r.integers(15, 100, n)],
    })
    return df


def vega3_07(r, v):
    n = 26 if v == "visivel" else 31
    inicio = pd.Timestamp("2187-03-02")
    dias = sorted(inicio + pd.to_timedelta(r.integers(0, 90, n), unit="D"))
    df = pd.DataFrame({
        "pacote": range(1, n + 1),
        "recebido_em": [data_formato_misto(r, d) for d in dias],
        "origem": r.choice(["sonda Kepler-Ø", "satélite Vigia", "nave de suprimento"], n),
        "bytes": r.integers(2_000, 90_000, n),
    })
    for i in r.choice(n, size=2, replace=False):
        df.loc[i, "recebido_em"] = "SINAL PERDIDO"
    return df


def vega3_08(r, v):
    n = 30 if v == "visivel" else 36
    nomes = []
    for _ in range(n):
        p = r.choice(TRIPULANTES_PRE)
        s = r.choice(SOBRENOMES)
        nomes.append(r.choice(["", " "]) + p + r.choice([" ", "  ", "   "]) + s + r.choice(["", "  "]))
    df = pd.DataFrame({
        "registro": range(1, n + 1),
        "responsavel": nomes,
        "cultura": [sujar_espacos(r, variar_caixa(r, c)) for c in r.choice(CULTURAS, n)],
        "massa_kg": np.round(r.gamma(4, 0.6, n), 2),
    })
    return df


def vega3_09(r, v):
    n = 36 if v == "visivel" else 42
    var_mod = {m: [m, m.lower(), f"Módulo {m[1]}", f"modulo {int(m[1]):02d}", f"mod-{m[1]}", f"MÓDULO {m[1]} "]
               for m in MODULOS}
    var_status = {"ok": ["ok", "OK", "Ok ", "nominal", "Nominal"],
                  "alerta": ["alerta", "ALERTA", "Alerta ", "atenção", "ATENÇÃO"],
                  "falha": ["falha", "FALHA", " Falha", "pane"]}
    mods = r.choice(MODULOS, n)
    st = r.choice(list(var_status), n, p=[.6, .3, .1])
    df = pd.DataFrame({
        "verificacao": range(1, n + 1),
        "modulo": [r.choice(var_mod[m]) for m in mods],
        "status": [r.choice(var_status[s]) for s in st],
    })
    return df


def vega3_10(r, v):
    n = 46 if v == "visivel" else 54
    df = pd.DataFrame({
        "leitura": range(1, n + 1),
        "modulo": r.choice(MODULOS, n),
        "temperatura_c": np.round(r.normal(21.5, 1.6, n), 1),
        "oxigenio_pct": np.round(r.normal(20.9, 0.4, n), 1),
        "pressao_kpa": np.round(r.normal(101, 0.8, n), 1),
    })
    k = r.choice(n, size=8 if v == "visivel" else 9, replace=False)
    df.loc[k[0], "temperatura_c"] = -300.0
    df.loc[k[1], "temperatura_c"] = -459.4
    df.loc[k[2], "oxigenio_pct"] = 140.0
    df.loc[k[3], "oxigenio_pct"] = -3.0
    df.loc[k[4], "oxigenio_pct"] = 101.5
    df.loc[k[5], "pressao_kpa"] = -12.0
    df.loc[k[6], "pressao_kpa"] = -0.5
    df.loc[k[7], "temperatura_c"] = -280.0
    for extra in k[8:]:
        df.loc[extra, "oxigenio_pct"] = 250.0
    return df


def vega3_11(r, v):
    n = 20 if v == "visivel" else 24
    pecas = ["filtro de CO2", "placa solar", "válvula", "junta de vedação", "bomba de água", "lâmpada de cultivo"]
    qtd = r.integers(1, 60, n)
    df = pd.DataFrame({
        "Código do Item": [f"SUP-{x:04d}" for x in r.choice(range(1, 9999), n, replace=False)],
        "Descrição": r.choice(pecas, n),
        "Qtd. Enviada": qtd,
        "Massa (kg)": np.round(r.uniform(0.2, 40, n), 2),
        "Nave": "Cargueira Albatroz",
        "Campo Reservado": "",
        "Qtd. Enviada (cópia)": qtd,
    })
    return df


def vega3_12(r, v):
    n = 28 if v == "visivel" else 33
    var_mod = {m: [m, f"Módulo {m[1]}", f"mod-{m[1]}", m.lower() + " "] for m in MODULOS}
    linhas = []
    for i in range(n):
        m = r.choice(MODULOS)
        d = pd.Timestamp("2187-06-10") + pd.Timedelta(days=int(r.integers(0, 12)))
        linhas.append({
            "Leitura": i + 1,
            " Módulo": r.choice(var_mod[m]),
            "Data Leitura": data_formato_misto(r, d),
            "Radiação (mSv)": br_num(float(np.round(r.uniform(0.05, 0.9), 2)), 2, False) + r.choice([" mSv", "mSv"]),
            "Blindagem": f"{int(r.integers(40, 100))}%",
            "Operador": r.choice(TRIPULANTES_PRE),
        })
    df = pd.DataFrame(linhas)
    rep = df.iloc[r.choice(n, size=3, replace=False)].copy()
    rep["Radiação (mSv)"] = [br_num(float(np.round(r.uniform(0.05, 0.9), 2)), 2, False) + " mSv" for _ in range(3)]
    df = pd.concat([df, rep, df.iloc[[1]]]).reset_index(drop=True)
    k = r.choice(n, size=3, replace=False)
    df.loc[k[0], "Radiação (mSv)"] = "-4,00 mSv"
    df.loc[k[1], "Radiação (mSv)"] = np.nan
    df.loc[k[2], "Blindagem"] = "180%"
    return df


GERADORES = {(nome.split("_")[0], nome.split("_")[1]): fn
             for nome, fn in dict(globals()).items()
             if callable(fn) and (nome.startswith("clube_") or nome.startswith("vega3_"))}


def gerar(narr, num):
    pasta = FASES_DIR / narr / num
    pasta.mkdir(parents=True, exist_ok=True)
    for variante in ("visivel", "oculto"):
        df = GERADORES[(narr, num)](rng_para(narr, num, variante), variante)
        df.to_csv(pasta / f"dados-{variante}.csv", index=False)
    return pasta


def main(argv):
    alvos = sorted(GERADORES)
    if len(argv) == 2:
        alvos = [(argv[0], argv[1])]
    for narr, num in alvos:
        p = gerar(narr, num)
        print(f"ok  {p.relative_to(RAIZ)}")


if __name__ == "__main__":
    main(sys.argv[1:])
