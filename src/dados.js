/*
 * Faxineiro de Dados - leitura dos arquivos de dados (índice, fases, CSVs, esperados).
 * Tudo em public/fases/; nenhuma fase está "embutida" no código.
 */
import { idiomaAtual, PADRAO } from './i18n.js';

let indice = null;
const cacheFases = new Map();

async function json(url) {
  const r = await fetch(url, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return r.json();
}

async function texto(url) {
  const r = await fetch(url, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return r.text();
}

export async function carregarIndice() {
  indice = await json('fases/indice.json');
  return indice;
}

export function narrativaInfo(id) { return indice.narrativas.find((n) => n.id === id); }
export function narrativas() { return indice.narrativas; }

/** Configuração e textos de uma fase (sem os CSVs). */
export async function faseResumo(narr, num) {
  const chave = `${narr}/${num}`;
  if (cacheFases.has(chave)) return cacheFases.get(chave);
  const base = `fases/${narr}/${num}/`;
  const cfg = await json(base + 'fase.json');
  let textos;
  try { textos = await json(base + `textos.${idiomaAtual()}.json`); } catch (e) { textos = await json(base + `textos.${PADRAO}.json`); }
  const r = { cfg, textos };
  cacheFases.set(chave, r);
  return r;
}

export async function todasAsFases(narr) {
  const info = narrativaInfo(narr);
  return Promise.all(info.fases.map((n) => faseResumo(narr, n)));
}

/** Tudo que o validador precisa: CSVs visível e oculto e as respostas esperadas. */
export async function dadosValidacao(narr, num) {
  const { cfg } = await faseResumo(narr, num);
  const base = `fases/${narr}/${num}/`;
  const out = {};
  for (const v of ['visivel', 'oculto']) {
    const csv = await texto(base + `dados-${v}.csv`);
    const esperados = await Promise.all(cfg.esperados.map(async (e) => ({
      id: e.id, aceito: e.aceito, comentario: e.comentario,
      dados: await json(base + `esperado-${e.id}-${v}.json`)
    })));
    out[v] = { csv, esperados };
  }
  return out;
}

/** Fase "pública" para o validador (sem o nome dos arquivos de solução). */
export function faseParaValidador(cfg) {
  const { esperados, ...resto } = cfg;
  return resto;
}
