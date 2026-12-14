/*
 * Faxineiro de Dados - textos (internacionalização).
 *
 * Textos da interface: public/i18n/<idioma>.json.
 * Textos de cada fase:  public/fases/<narrativa>/<nn>/textos.<idioma>.json.
 * Para adicionar o inglês, crie en.json e os textos.en.json de cada fase com
 * as mesmas chaves e acrescente 'en' em IDIOMAS (veja README-DEV.md).
 */
export const IDIOMAS = ['pt-BR'];
export const PADRAO = 'pt-BR';

let dicionario = {};
let idioma = PADRAO;

export function idiomaPreferido() {
  try {
    const q = new URLSearchParams(location.search).get('lang');
    if (q && IDIOMAS.includes(q)) return q;
  } catch (e) { /* ignora */ }
  return PADRAO;
}

export async function carregarIdioma(codigo = PADRAO) {
  const resp = await fetch(`i18n/${codigo}.json`, { cache: 'no-cache' });
  if (!resp.ok) throw new Error(`idioma ${codigo}: HTTP ${resp.status}`);
  dicionario = await resp.json();
  idioma = codigo;
  document.documentElement.lang = codigo;
}

export function idiomaAtual() { return idioma; }

/** Só para testes: injeta um dicionário. */
export function definirDicionario(d) { dicionario = d; }

function buscar(chave, base = dicionario) {
  return chave.split('.').reduce((o, k) => (o == null ? undefined : o[k]), base);
}

export function formatar(texto, params = {}) {
  return String(texto).replace(/\{(\w+)\}/g, (_, k) => (params[k] !== undefined && params[k] !== null ? String(params[k]) : `{${k}}`));
}

/** Texto da chave, com {parametros} substituídos. Chave ausente aparece entre colchetes. */
export function t(chave, params = {}) {
  const v = buscar(chave);
  if (typeof v !== 'string') return `[${chave}]`;
  return formatar(v, params);
}

export function existe(chave) { return typeof buscar(chave) === 'string'; }

export function tLista(chave) {
  const v = buscar(chave);
  return Array.isArray(v) ? v : [];
}

export function tObj(chave) {
  const v = buscar(chave);
  return v && typeof v === 'object' ? v : {};
}
