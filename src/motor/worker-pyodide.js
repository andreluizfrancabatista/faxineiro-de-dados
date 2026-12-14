/*
 * Faxineiro de Dados - Web Worker que roda Python/pandas com o Pyodide.
 *
 * Mensagens recebidas: { id, tipo, ... }
 *   iniciar      { base, versao, pacotes, arquivosPy }
 *   executar     { codigo, arquivo, csv, variavel }
 *   validar      { codigo, fase, dados }
 *   inspecionar  { nome, oque }   (info | dtypes | describe)
 * Mensagens enviadas:
 *   { tipo: 'progresso', bytes, total }       durante o download
 *   { id, ok: true, resultado }  ou  { id, ok: false, erro }
 *
 * O limite de tempo é aplicado de fora (src/motor/executor.js): se estourar,
 * este worker é encerrado com terminate() e um novo é criado.
 */
let pyodide = null;
let fx = null;

async function baixarComProgresso(indexURL) {
  const resp = await fetch(indexURL + 'manifesto.json', { cache: 'no-cache' });
  const manifesto = await resp.json();
  let bytes = 0;
  const total = manifesto.total;
  postMessage({ tipo: 'progresso', bytes, total });
  // baixa em paralelo (2 por vez) só para aquecer o cache HTTP e medir o progresso real
  const fila = [...manifesto.arquivos];
  async function trabalhador() {
    while (fila.length) {
      const arq = fila.shift();
      const r = await fetch(indexURL + arq.nome);
      if (!r.ok) throw new Error(`${arq.nome}: HTTP ${r.status}`);
      const leitor = r.body.getReader();
      let lidos = 0;
      for (;;) {
        const { done, value } = await leitor.read();
        if (done) break;
        lidos += value.length;
        bytes += value.length;
        postMessage({ tipo: 'progresso', bytes: Math.min(bytes, total), total });
      }
      // se o tamanho real for diferente do manifesto, corrige o total acumulado
      bytes += Math.max(0, arq.bytes - lidos);
    }
  }
  await Promise.all([trabalhador(), trabalhador()]);
  postMessage({ tipo: 'progresso', bytes: total, total });
}

async function iniciar({ base, versao, pacotes, arquivosPy, aquecido }) {
  const indexURL = `${base}pyodide/${versao}/`;
  if (!aquecido) await baixarComProgresso(indexURL);
  const { loadPyodide } = await import(/* @vite-ignore */ indexURL + 'pyodide.mjs');
  pyodide = await loadPyodide({ indexURL, stdout: () => {}, stderr: () => {} });
  await pyodide.loadPackage(pacotes, { messageCallback: () => {}, errorCallback: () => {} });
  pyodide.FS.mkdirTree('/home/pyodide/faxina');
  for (const nome of arquivosPy) {
    const r = await fetch(`${base}py/faxina/${nome}`, { cache: 'no-cache' });
    pyodide.FS.writeFile(`/home/pyodide/faxina/${nome}`, await r.text());
  }
  pyodide.runPython(`
import sys, json
sys.path.insert(0, "/home/pyodide")
import pandas as pd
from faxina import executor as _ex, jogo as _jg

_ns = {}

def _dfs(ns):
    return [k for k, v in ns.items() if isinstance(v, pd.DataFrame) and not k.startswith("_")]

def fx_executar(js):
    global _ns
    a = json.loads(js)
    r = _ex.executar(a["codigo"], a["arquivo"], a["csv"])
    _ns = r["ns"]
    return json.dumps({"saida": r["saida"], "erro": r["erro"],
                       "previa": _ex.previa(_ns.get(a["variavel"])), "dataframes": _dfs(_ns)}, default=str)

def fx_validar(js):
    global _ns
    a = json.loads(js)
    r = _jg.tentar(a["codigo"], a["fase"], a["dados"])
    _ns = r.pop("ns")
    r["previa"] = _ex.previa(_ns.get(a["fase"].get("variavel", "df")))
    r["dataframes"] = _dfs(_ns)
    return json.dumps(r, default=str)

def fx_inspecionar(js):
    a = json.loads(js)
    return json.dumps({"texto": _ex.inspecionar(_ns, a["nome"], a["oque"])})
`);
  fx = {
    executar: pyodide.globals.get('fx_executar'),
    validar: pyodide.globals.get('fx_validar'),
    inspecionar: pyodide.globals.get('fx_inspecionar'),
  };
  return { python: pyodide.version };
}

self.onmessage = async (ev) => {
  const { id, tipo, ...args } = ev.data;
  try {
    let resultado;
    if (tipo === 'iniciar') resultado = await iniciar(args);
    else if (!fx) throw new Error('motor não iniciado');
    else resultado = JSON.parse(fx[tipo](JSON.stringify(args)));
    postMessage({ id, ok: true, resultado });
  } catch (e) {
    postMessage({ id, ok: false, erro: String(e && e.message ? e.message : e) });
  }
};
