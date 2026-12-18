"""
Testes de todas as fases: cada solução de referência deve passar nos DOIS
datasets (visível e oculto) pelo mesmo caminho que o jogo usa (faxina.jogo).

Também confere que:
  - soluções "chumbadas" (que só funcionam no visível) são pegas no oculto;
  - alternativas rejeitadas recebem o código alternativa_rejeitada;
  - os arquivos de fase têm os campos e textos obrigatórios.
"""
import json
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parent.parent
import sys  # noqa: E402

sys.path.insert(0, str(RAIZ / "public" / "py"))
from faxina.jogo import tentar  # noqa: E402
from faxina.executor import executar  # noqa: E402

FASES = sorted(p.parent for p in (RAIZ / "public" / "fases").glob("*/*/fase.json"))
SOLUCOES = RAIZ / "tools" / "solucoes"


def carregar(pasta):
    fase = json.loads((pasta / "fase.json").read_text(encoding="utf-8"))
    textos = json.loads((pasta / "textos.pt-BR.json").read_text(encoding="utf-8"))
    dados = {}
    for v in ("visivel", "oculto"):
        dados[v] = {
            "csv": (pasta / f"dados-{v}.csv").read_text(encoding="utf-8"),
            "esperados": [dict(e, dados=json.loads((pasta / f"esperado-{e['id']}-{v}.json").read_text(encoding="utf-8")))
                          for e in fase["esperados"]],
        }
    return fase, textos, dados


@pytest.mark.parametrize("pasta", FASES, ids=lambda p: f"{p.parent.name}-{p.name}")
def test_solucoes_de_referencia(pasta):
    fase, _, dados = carregar(pasta)
    for e in fase["esperados"]:
        codigo = (SOLUCOES / fase["narrativa"] / e["solucao"]).read_text(encoding="utf-8")
        r = tentar(codigo, fase, dados)
        if e["aceito"]:
            assert r["aprovado"], f"{e['solucao']}: {r['etapa']} {r['validacao']} {r['execucao']['erro']}"
            assert r["validacao"]["esperado"] == e["id"]
        else:
            assert not r["aprovado"]
            assert r["validacao"]["codigo"] == "alternativa_rejeitada"


@pytest.mark.parametrize("pasta", FASES, ids=lambda p: f"{p.parent.name}-{p.name}")
def test_codigo_inicial_nao_passa(pasta):
    fase, _, dados = carregar(pasta)
    r = tentar(fase["codigo_inicial"], fase, dados)
    assert not r["aprovado"]
    assert r["execucao"]["erro"] is None, r["execucao"]["erro"]


@pytest.mark.parametrize("pasta", FASES, ids=lambda p: f"{p.parent.name}-{p.name}")
def test_datasets_diferentes(pasta):
    """O oculto não pode ser igual ao visível (senão a solução chumbada passa)."""
    vis = (pasta / "dados-visivel.csv").read_text(encoding="utf-8")
    oc = (pasta / "dados-oculto.csv").read_text(encoding="utf-8")
    assert vis != oc
    assert len(pd.read_csv(pasta / "dados-visivel.csv")) != len(pd.read_csv(pasta / "dados-oculto.csv"))


@pytest.mark.parametrize("pasta", FASES, ids=lambda p: f"{p.parent.name}-{p.name}")
def test_textos_completos(pasta):
    fase, textos, _ = carregar(pasta)
    for campo in ("titulo", "resumo", "falas", "objetivo", "regras", "dicas", "conclusao"):
        assert textos.get(campo), f"falta {campo}"
    assert len(textos["dicas"]) == 3
    if fase["tipo"] == "perguntas":
        assert set(textos["perguntas"]) == {r["variavel"] for r in fase["respostas"]}
    for e in fase["esperados"]:
        if e.get("comentario"):
            assert e["comentario"] in textos.get("comentarios", {})
    for d in fase.get("diagnosticos", []):
        if d.get("mensagem"):
            assert d["mensagem"] in textos.get("mensagens", {})
    texto = json.dumps(textos, ensure_ascii=False)
    assert "—" not in texto, "use hífen, não travessão"


def _chumbada_pelo_visivel(pasta):
    """Monta uma 'solução' que lê o esperado do visível e o devolve pronto."""
    fase, _, dados = carregar(pasta)
    esp = dados["visivel"]["esperados"][0]["dados"]
    return fase, dados, esp


def test_solucao_chumbada_falha_no_oculto():
    pasta = RAIZ / "public" / "fases" / "clube" / "05"
    fase, _, dados = carregar(pasta)
    vis = pd.read_csv(pasta / "dados-visivel.csv")
    # apagar as linhas pela POSIÇÃO em que as duplicatas estão no visível
    dup = vis[vis.duplicated(subset=["nome", "data_nascimento"], keep="last")].index.tolist()
    codigo = f'import pandas as pd\ndf = pd.read_csv("socios.csv")\ndf = df.drop(index={dup})\n'
    r = tentar(codigo, fase, dados)
    assert r["etapa"] == "oculto" and not r["aprovado"]


def test_pergunta_chumbada_falha_no_oculto():
    pasta = RAIZ / "public" / "fases" / "clube" / "01"
    fase, _, dados = carregar(pasta)
    v = dados["visivel"]["esperados"][0]["dados"]["valores"]
    codigo = "\n".join(f"{k} = {v[k]!r}" for k in v)
    r = tentar(codigo, fase, dados)
    assert r["etapa"] == "oculto" and not r["aprovado"]
    assert r["validacao"]["codigo"] == "resposta_errada"


def test_diagnostico_duplicatas_especifico():
    pasta = RAIZ / "public" / "fases" / "clube" / "05"
    fase, _, dados = carregar(pasta)
    r = tentar('import pandas as pd\ndf = pd.read_csv("socios.csv").drop_duplicates()\n', fase, dados)
    assert r["validacao"]["codigo"] == "duplicatas_restantes"
    assert r["validacao"]["params"]["colunas"] == "nome, data_nascimento"
    assert r["validacao"]["params"]["n"] > 0


def test_diagnostico_remocao_exagerada():
    pasta = RAIZ / "public" / "fases" / "clube" / "10"
    fase, _, dados = carregar(pasta)
    codigo = ('import pandas as pd\ndf = pd.read_csv("scout.csv")\n'
              'df = df[(df.idade >= 16) & (df.idade <= 45) & (df.gols <= df.finalizacoes)]\n'
              'df = df[(df.minutos >= 0) & (df.minutos <= 120)]\n')
    r = tentar(codigo, fase, dados)
    assert r["validacao"]["codigo"] == "linhas_a_menos"
    p = r["validacao"]["params"]
    assert p["removidas"] > p["deveriam"]


def test_diagnostico_dtype():
    pasta = RAIZ / "public" / "fases" / "clube" / "07"
    fase, _, dados = carregar(pasta)
    r = tentar('import pandas as pd\ndf = pd.read_csv("calendario.csv")\n', fase, dados)
    assert r["validacao"]["codigo"] == "dtype_errado"
    assert r["validacao"]["params"]["coluna"] == "data_jogo"


def test_diagnostico_datas_sem_mixed():
    pasta = RAIZ / "public" / "fases" / "clube" / "07"
    fase, _, dados = carregar(pasta)
    codigo = ('import pandas as pd\ndf = pd.read_csv("calendario.csv")\n'
              'df["data_jogo"] = pd.to_datetime(df["data_jogo"], dayfirst=True, errors="coerce")\n')
    r = tentar(codigo, fase, dados)
    assert r["validacao"]["codigo"] == "nat_demais"


def test_alternativa_rejeitada_media():
    pasta = RAIZ / "public" / "fases" / "vega3" / "04"
    fase, _, dados = carregar(pasta)
    codigo = (SOLUCOES / "vega3" / "04-media.py").read_text(encoding="utf-8")
    r = tentar(codigo, fase, dados)
    assert r["validacao"]["codigo"] == "alternativa_rejeitada"
    assert r["validacao"]["params"]["comentario"] == "media"


def test_variavel_ausente_e_erro_python():
    pasta = RAIZ / "public" / "fases" / "clube" / "03"
    fase, _, dados = carregar(pasta)
    r = tentar('import pandas as pd\ntabela = pd.read_csv("treino_gps.csv")\n', fase, dados)
    assert r["validacao"]["codigo"] == "variavel_ausente"
    r = tentar('import pandas as pd\ndf = pd.read_csv("treino_gps.csv")\ndf["xyz"].sum()\n', fase, dados)
    assert r["execucao"]["erro"]["tipo"] == "KeyError"
    assert r["execucao"]["erro"]["linha"] == 3


def test_executor_limita_saida():
    r = executar("for i in range(100000):\n    print(i)\n", "x.csv", "a\n1\n", pasta="/tmp/faxina-teste")
    assert len(r["saida"]) < 25000 and "cortada" in r["saida"]


@pytest.mark.parametrize("pasta", [p for p in FASES if json.loads((p / "fase.json").read_text())["tipo"] == "perguntas"],
                         ids=lambda p: f"{p.parent.name}-{p.name}")
def test_respostas_mudam_no_oculto(pasta):
    """Cada resposta precisa ser diferente no oculto, para pegar respostas digitadas à mão."""
    vis = json.loads((pasta / "esperado-principal-visivel.json").read_text())["valores"]
    oc = json.loads((pasta / "esperado-principal-oculto.json").read_text())["valores"]
    for k in vis:
        assert vis[k] != oc[k], f"{k} igual nos dois datasets"


@pytest.mark.parametrize("narr,num,col", [("clube", "07", "data_jogo"), ("vega3", "07", "recebido_em"),
                                          ("clube", "12", "data_avaliacao"), ("vega3", "12", "data_leitura")])
def test_datas_iso_com_dia_ate_12_saem_certas(narr, num, col):
    """aaaa-mm-dd com dia <= 12 não pode ter dia e mês trocados no esperado."""
    pasta = RAIZ / "public" / "fases" / narr / num
    fase = json.loads((pasta / "fase.json").read_text())
    for v in ("visivel", "oculto"):
        bruto = pd.read_csv(pasta / f"dados-{v}.csv", dtype=str)
        codigo = (SOLUCOES / narr / fase["esperados"][0]["solucao"]).read_text()
        r = executar(codigo, fase["arquivo"], (pasta / f"dados-{v}.csv").read_text(), pasta="/tmp/faxina-teste")
        df = r["ns"]["df"]
        origem = {c for c in bruto.columns if c.strip().lower().startswith(col.split("_")[0][:4])} or {col}
        coluna_bruta = bruto[[c for c in bruto.columns if c in origem or c.strip() in origem][0]]
        verificadas = 0
        for i, txt in coluna_bruta.items():
            if isinstance(txt, str) and len(txt) == 10 and txt[4] == "-" and i in df.index:
                esperado = pd.Timestamp(txt)
                assert df.loc[i, col] == esperado, f"{v}: {txt} virou {df.loc[i, col]}"
                verificadas += 1
        assert verificadas > 0


def test_mixed_com_dayfirst_e_reprovado():
    pasta = RAIZ / "public" / "fases" / "clube" / "07"
    fase, _, dados = carregar(pasta)
    codigo = ('import pandas as pd\ndf = pd.read_csv("calendario.csv")\n'
              'df["data_jogo"] = pd.to_datetime(df["data_jogo"], format="mixed", dayfirst=True, errors="coerce")\n')
    r = tentar(codigo, fase, dados)
    assert not r["aprovado"]
    assert r["validacao"]["codigo"] == "dia_mes"
