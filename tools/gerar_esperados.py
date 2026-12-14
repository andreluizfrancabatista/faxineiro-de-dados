"""
Faxineiro de Dados - gera as respostas esperadas de cada fase.

Para cada public/fases/<narrativa>/<nn>/fase.json, roda cada solução de
referência listada em "esperados" (arquivos em tools/solucoes/<narrativa>/)
contra os dois datasets e grava:
  esperado-<id>-visivel.json
  esperado-<id>-oculto.json

As soluções ficam FORA de public/ para não serem servidas aos alunos.

Uso:
  python tools/gerar_esperados.py            # todas as fases
  python tools/gerar_esperados.py clube 05   # só uma fase
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "public" / "py"))

from faxina.executor import executar  # noqa: E402
from faxina.validador import serializar  # noqa: E402

FASES = RAIZ / "public" / "fases"
SOLUCOES = RAIZ / "tools" / "solucoes"


def pastas_de_fase():
    return sorted(p.parent for p in FASES.glob("*/*/fase.json"))


def gerar_fase(pasta):
    fase = json.loads((pasta / "fase.json").read_text(encoding="utf-8"))
    narr = fase["narrativa"]
    for e in fase["esperados"]:
        codigo = (SOLUCOES / narr / e["solucao"]).read_text(encoding="utf-8")
        for variante in ("visivel", "oculto"):
            csv = (pasta / f"dados-{variante}.csv").read_text(encoding="utf-8")
            r = executar(codigo, fase["arquivo"], csv, pasta="/tmp/faxina-gerador")
            if r["erro"]:
                raise SystemExit(f"ERRO na solução {narr}/{e['solucao']} ({variante}):\n{r['erro']['texto']}")
            if fase["tipo"] == "perguntas":
                dados = serializar(r["ns"], fase["respostas"])
            else:
                dados = serializar(r["ns"][fase.get("variavel", "df")])
            destino = pasta / f"esperado-{e['id']}-{variante}.json"
            destino.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return fase["id"]


def main(argv):
    pastas = pastas_de_fase()
    if len(argv) == 2:
        pastas = [FASES / argv[0] / argv[1]]
    for p in pastas:
        print("ok ", gerar_fase(p))


if __name__ == "__main__":
    main(sys.argv[1:])
