"""
Faxineiro de Dados - baixa o Pyodide e copia SÓ o necessário para public/pyodide/<versão>/.

Os arquivos do Pyodide e do pandas são servidos pelo próprio container
(nenhuma CDN de terceiros em tempo de execução). Este script roda:
  - no build da imagem Docker (Dockerfile, estágio "pyodide");
  - na sua máquina, uma vez, para rodar o jogo localmente (npm run pyodide).

Ele baixa o pacote oficial do GitHub Releases (~340 MB, só no build), confere
o SHA-256 do pacote e de cada wheel (contra o pyodide-lock.json) e grava
public/pyodide/<versão>/manifesto.json com os tamanhos, usado pela barra de
progresso da tela de carregamento.

Uso:
  python3 tools/baixar_pyodide.py                     # baixa e extrai
  python3 tools/baixar_pyodide.py --tarball arq.tar.bz2  # usa um pacote já baixado
  python3 tools/baixar_pyodide.py --destino /caminho/public

Para atualizar a versão: troque VERSAO e SHA256_PACOTE (o SHA-256 aparece na
página do release no GitHub, ou rode sha256sum no arquivo baixado), mude
VERSAO_PYODIDE em src/motor/config.js e rode os testes com o pandas da nova
versão (veja README-DEV.md, seção Pyodide).
"""
import argparse
import hashlib
import json
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

VERSAO = "314.0.8"
SHA256_PACOTE = "ce4ac9b450c22b1cee278ddda7c12ee5b83acb1f967d0675fff189be6739e574"
URL = f"https://github.com/pyodide/pyodide/releases/download/{VERSAO}/pyodide-{VERSAO}.tar.bz2"

NUCLEO = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
PACOTES = ["numpy", "pandas", "python-dateutil", "pytz", "six"]

RAIZ = Path(__file__).resolve().parent.parent


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def baixar(destino):
    print(f"baixando {URL}")
    with urllib.request.urlopen(URL) as resp, open(destino, "wb") as f:
        shutil.copyfileobj(resp, f, 1 << 20)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarball")
    ap.add_argument("--destino", default=str(RAIZ / "public"))
    args = ap.parse_args()

    saida = Path(args.destino) / "pyodide" / VERSAO
    if (saida / "manifesto.json").exists():
        print(f"já existe: {saida}")
        return

    with tempfile.TemporaryDirectory() as tmp:
        tar = Path(args.tarball) if args.tarball else Path(tmp) / "pyodide.tar.bz2"
        if not args.tarball:
            baixar(tar)
        if sha256(tar) != SHA256_PACOTE:
            sys.exit("ERRO: SHA-256 do pacote do Pyodide não confere. Abortando.")

        with tarfile.open(tar, "r:bz2") as t:
            membros = {Path(m.name).name: m for m in t.getmembers() if m.isfile()}
            lock = json.load(t.extractfile(membros["pyodide-lock.json"]))
            wheels = {p: lock["packages"][p] for p in PACOTES}
            nomes = NUCLEO + [w["file_name"] for w in wheels.values()]
            saida.mkdir(parents=True, exist_ok=True)
            for nome in nomes:
                with t.extractfile(membros[nome]) as src, open(saida / nome, "wb") as dst:
                    shutil.copyfileobj(src, dst)

    for p, w in wheels.items():
        if sha256(saida / w["file_name"]) != w["sha256"]:
            sys.exit(f"ERRO: SHA-256 de {w['file_name']} não confere.")

    arquivos = [{"nome": n, "bytes": (saida / n).stat().st_size} for n in nomes]
    manifesto = {"versao": VERSAO, "python": lock["info"]["python"],
                 "pandas": wheels["pandas"]["version"], "pacotes": PACOTES,
                 "arquivos": arquivos, "total": sum(a["bytes"] for a in arquivos)}
    (saida / "manifesto.json").write_text(json.dumps(manifesto, indent=2), encoding="utf-8")
    print(f"ok: {saida} ({manifesto['total'] / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
