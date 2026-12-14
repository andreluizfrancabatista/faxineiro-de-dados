/*
 * Faxineiro de Dados - progresso do jogador, separado por narrativa.
 *
 * localStorage["faxineiro-de-dados:progresso"] = {
 *   versao: 1,
 *   narrativas: {
 *     clube: {
 *       fases: { "01": { concluida, pontos, estrelas, brilhante, dicas, tentativas, tempoMs, esperado, versaoQualidade, em } },
 *       dicasVistas: { "03": 2 },          // dicas abertas na fase (contam mesmo antes de concluir)
 *       tentativas:  { "03": 4 },          // validações que falharam
 *       figurinhas: ["clube-01", ...],
 *       concluida: false
 *     },
 *     vega3: { ... }
 *   },
 *   explicouOculto: false,
 *   ultimaNarrativa: "clube"
 * }
 * Rascunhos de código: "faxineiro-de-dados:rascunho:<narrativa>-<nn>".
 */
import { ler, gravar, remover, codificar, decodificar } from './armazenamento.js';

const CHAVE = 'progresso';
const VERSAO = 1;

function vazio() {
  return { versao: VERSAO, narrativas: {}, explicouOculto: false, ultimaNarrativa: null };
}

let estado = null;

export function carregar() {
  const p = ler(CHAVE);
  estado = p && p.versao === VERSAO ? p : vazio();
  return estado;
}

function salvar() { gravar(CHAVE, estado); }

export function narrativa(id) {
  if (!estado) carregar();
  if (!estado.narrativas[id]) {
    estado.narrativas[id] = { fases: {}, dicasVistas: {}, tentativas: {}, figurinhas: [], concluida: false };
  }
  return estado.narrativas[id];
}

export function geral() { if (!estado) carregar(); return estado; }

export function marcarUltima(id) { geral().ultimaNarrativa = id; salvar(); }

export function faseConcluida(narr, num) { return Boolean(narrativa(narr).fases[num]?.concluida); }

export function quantasConcluidas(narr) {
  return Object.values(narrativa(narr).fases).filter((f) => f.concluida).length;
}

/** A fase está liberada se é a primeira ou se a anterior foi concluída. */
export function faseLiberada(narr, num, ordem) {
  const i = ordem.indexOf(num);
  return i <= 0 || faseConcluida(narr, ordem[i - 1]);
}

export function dicasVistas(narr, num) { return narrativa(narr).dicasVistas[num] || 0; }

export function registrarDica(narr, num) {
  const n = narrativa(narr);
  n.dicasVistas[num] = Math.min(3, (n.dicasVistas[num] || 0) + 1);
  salvar();
  return n.dicasVistas[num];
}

export function tentativas(narr, num) { return narrativa(narr).tentativas[num] || 0; }

export function registrarFalha(narr, num) {
  const n = narrativa(narr);
  n.tentativas[num] = (n.tentativas[num] || 0) + 1;
  salvar();
}

/** Guarda a conclusão. Se a fase já tinha sido concluída, mantém a melhor pontuação. */
export function concluirFase(narr, num, dados, figurinhas) {
  const n = narrativa(narr);
  const anterior = n.fases[num];
  if (!anterior || !anterior.concluida || (dados.pontos > anterior.pontos)) {
    n.fases[num] = { concluida: true, ...dados, em: new Date().toISOString() };
  }
  const novas = figurinhas.filter((f) => !n.figurinhas.includes(f));
  n.figurinhas.push(...novas);
  // nova tentativa da fase recomeça a contagem de dicas e falhas
  delete n.dicasVistas[num];
  delete n.tentativas[num];
  salvar();
  return novas;
}

export function marcarNarrativaConcluida(narr) { narrativa(narr).concluida = true; salvar(); }

export function explicouOculto() { return geral().explicouOculto; }
export function marcarExplicouOculto() { geral().explicouOculto = true; salvar(); }

export function lerRascunho(narr, num) { return ler(`rascunho:${narr}-${num}`); }
export function salvarRascunho(narr, num, codigo) { gravar(`rascunho:${narr}-${num}`, codigo); }
export function apagarRascunho(narr, num) { remover(`rascunho:${narr}-${num}`); }

export function exportar() {
  return codificar({ app: 'faxineiro-de-dados', progresso: geral() });
}

export function importar(codigo) {
  const obj = decodificar(codigo);
  if (!obj || obj.app !== 'faxineiro-de-dados' || !obj.progresso || obj.progresso.versao !== VERSAO) {
    throw new Error('conteudo');
  }
  estado = obj.progresso;
  salvar();
}

export function reiniciarNarrativa(narr, fases) {
  delete geral().narrativas[narr];
  fases.forEach((f) => apagarRascunho(narr, f));
  salvar();
}
