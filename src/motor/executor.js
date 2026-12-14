/*
 * Faxineiro de Dados - controle do motor Python (lado da página).
 *
 * - cria o Web Worker do Pyodide já na tela de título;
 * - repassa o progresso do download para a tela de carregamento;
 * - aplica o LIMITE DE TEMPO: se o código não terminar a tempo (laço infinito),
 *   o worker é encerrado (terminate) e um novo é criado. O código do jogador
 *   está no editor e no rascunho salvo, então nada se perde.
 *
 * Decisão: não usamos SharedArrayBuffer (interrupção sem recriar o worker)
 * porque ele exige os cabeçalhos COOP/COEP, que bloqueariam o script do
 * Umami (outro subdomínio) e não funcionam bem no Safari/iPad.
 */
import { BASE, VERSAO_PYODIDE, PACOTES, ARQUIVOS_PY } from './config.js';

export class TempoEsgotado extends Error {
  constructor(segundos) { super('tempo esgotado'); this.segundos = segundos; this.tempoEsgotado = true; }
}

class Motor {
  constructor() {
    this.estado = 'parado';      // parado | carregando | pronto | falha
    this.progresso = { bytes: 0, total: 0 };
    this.ouvintes = new Set();
    this.worker = null;
    this.pendentes = new Map();
    this.seq = 0;
    this.prontoPromessa = null;
    this.aquecido = false;
    this.erro = null;
  }

  aoMudar(fn) { this.ouvintes.add(fn); return () => this.ouvintes.delete(fn); }

  avisar() { for (const fn of this.ouvintes) { try { fn(this); } catch (e) { /* ignora */ } } }

  iniciar() {
    if (this.prontoPromessa && this.estado !== 'falha') return this.prontoPromessa;
    this.estado = 'carregando';
    this.erro = null;
    this.avisar();
    this.worker = new Worker(new URL('./worker-pyodide.js', import.meta.url), { type: 'module' });
    this.worker.onmessage = (ev) => this.receber(ev.data);
    this.worker.onerror = (ev) => this.falhar(ev.message || 'erro no worker');
    this.prontoPromessa = this.enviar('iniciar', {
      base: new URL(BASE, location.origin).href, versao: VERSAO_PYODIDE, pacotes: PACOTES,
      arquivosPy: ARQUIVOS_PY, aquecido: this.aquecido
    }).then((r) => {
      this.estado = 'pronto';
      this.aquecido = true;
      this.avisar();
      return r;
    }).catch((e) => { this.falhar(e.message || String(e)); throw e; });
    return this.prontoPromessa;
  }

  falhar(msg) {
    this.estado = 'falha';
    this.erro = msg;
    this.avisar();
  }

  receber(msg) {
    if (msg.tipo === 'progresso') {
      this.progresso = { bytes: msg.bytes, total: msg.total };
      this.avisar();
      return;
    }
    const p = this.pendentes.get(msg.id);
    if (!p) return;
    this.pendentes.delete(msg.id);
    clearTimeout(p.timer);
    if (msg.ok) p.resolver(msg.resultado); else p.rejeitar(new Error(msg.erro));
  }

  enviar(tipo, args = {}, limiteMs = 0) {
    const id = ++this.seq;
    return new Promise((resolver, rejeitar) => {
      const p = { resolver, rejeitar, timer: null };
      if (limiteMs) {
        p.timer = setTimeout(() => {
          this.pendentes.delete(id);
          this.reiniciar();
          rejeitar(new TempoEsgotado(Math.round(limiteMs / 1000)));
        }, limiteMs);
      }
      this.pendentes.set(id, p);
      this.worker.postMessage({ id, tipo, ...args });
    });
  }

  /** Encerra o worker travado e sobe outro (arquivos já estão no cache do navegador). */
  reiniciar() {
    try { this.worker.terminate(); } catch (e) { /* ignora */ }
    for (const p of this.pendentes.values()) { clearTimeout(p.timer); p.rejeitar(new Error('motor reiniciado')); }
    this.pendentes.clear();
    this.prontoPromessa = null;
    this.estado = 'parado';
    this.iniciar().catch(() => {});
  }

  async pronto() { return this.prontoPromessa || this.iniciar(); }

  async executar({ codigo, arquivo, csv, variavel }, limiteS = 10) {
    await this.pronto();
    return this.enviar('executar', { codigo, arquivo, csv, variavel }, limiteS * 1000);
  }

  /** Roda nos dois datasets: o limite vale o dobro (são duas execuções). */
  async validar({ codigo, fase, dados }, limiteS = 10) {
    await this.pronto();
    return this.enviar('validar', { codigo, fase, dados }, limiteS * 2000 + 2000);
  }

  async inspecionar(nome, oque) {
    await this.pronto();
    return this.enviar('inspecionar', { nome, oque }, 10000);
  }
}

export const motor = new Motor();
