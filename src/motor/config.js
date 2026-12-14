/*
 * Faxineiro de Dados - configuração do motor Python.
 * Ao atualizar o Pyodide, troque VERSAO_PYODIDE aqui E em tools/baixar_pyodide.py.
 */
export const VERSAO_PYODIDE = '314.0.8';
export const PACOTES = ['numpy', 'python-dateutil', 'pytz', 'six', 'pandas'];
export const ARQUIVOS_PY = ['__init__.py', 'executor.py', 'validador.py', 'jogo.py'];

/** Caminho base do site (ex.: "/faxineiro-de-dados/"), definido no vite.config.js. */
export const BASE = import.meta.env.BASE_URL;

export function urlAbsoluta(caminho) {
  return new URL(BASE + caminho, location.origin).href;
}
