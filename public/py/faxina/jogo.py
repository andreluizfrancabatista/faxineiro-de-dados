"""
Faxineiro de Dados - uma tentativa completa de validação.

1. roda o código no dataset VISÍVEL e valida;
2. se passou, roda o MESMO código no dataset OCULTO (mesmos problemas, outros
   valores e posições) e valida de novo.
Só conclui a fase quem passa nos dois: limpeza deve ser regra, não remendo.
"""
from .executor import executar, linhas_do_csv
from .validador import validar


def _publico(r):
    return {"saida": r["saida"], "erro": r["erro"]}


def tentar(codigo, fase, dados):
    """
    dados = {"visivel": {"csv": str, "esperados": [...]}, "oculto": {...}}
    Cada esperado: {"id", "aceito", "comentario", "dados": <JSON>}.
    Devolve {"etapa": "visivel"|"oculto", "aprovado": bool, "validacao": {...}, "execucao": {...}, "ns": ...}
    """
    arquivo = fase["arquivo"]
    vis = dados["visivel"]
    r1 = executar(codigo, arquivo, vis["csv"])
    if r1["erro"]:
        return {"etapa": "visivel", "aprovado": False, "validacao": None, "execucao": _publico(r1), "ns": r1["ns"]}
    v1 = validar(r1["ns"], fase, vis["esperados"], linhas_do_csv(vis["csv"]))
    if not v1["ok"]:
        return {"etapa": "visivel", "aprovado": False, "validacao": v1, "execucao": _publico(r1), "ns": r1["ns"]}

    oc = dados["oculto"]
    r2 = executar(codigo, arquivo, oc["csv"])
    if r2["erro"]:
        return {"etapa": "oculto", "aprovado": False, "validacao": None, "execucao": _publico(r2), "ns": r1["ns"],
                "visivel": v1}
    v2 = validar(r2["ns"], fase, oc["esperados"], linhas_do_csv(oc["csv"]))
    if v2["ok"] and v2.get("esperado") != v1.get("esperado"):
        v2 = {"ok": False, "codigo": "estrategia_inconsistente", "params": {}}
    return {"etapa": "oculto", "aprovado": bool(v2["ok"]), "validacao": v2, "execucao": _publico(r2),
            "ns": r1["ns"], "visivel": v1}
