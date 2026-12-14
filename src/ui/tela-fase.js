/*
 * Faxineiro de Dados - tela da fase: história, regras, editor, saída e validação.
 */
import { h, icone, anunciar } from './dom.js';
import { t, tLista, existe, formatar } from '../i18n.js';
import { abrirModal, confirmar } from './modal.js';
import { faseResumo, dadosValidacao, faseParaValidador, narrativaInfo } from '../dados.js';
import * as P from '../progresso.js';
import { registrar } from '../eventos/eventos.js';
import { motor } from '../motor/executor.js';
import { traduzirErro } from '../motor/traducao-erros.js';
import { calcularQualidade } from '../qualidade/qualidade.js';
import { criarEditor } from './editor.js';
import { fala, carregamento } from './componentes.js';
import { aoSair } from './telas.js';
import { mostrarResultado } from './tela-resultado.js';

function colunasDoCsv(csv) {
  const primeira = csv.split(/\r?\n/, 1)[0] || '';
  const cols = [];
  let atual = '', aspas = false;
  for (const c of primeira) {
    if (c === '"') aspas = !aspas;
    else if (c === ',' && !aspas) { cols.push(atual); atual = ''; } else atual += c;
  }
  cols.push(atual);
  return cols;
}

/** Texto da validação: mensagem própria da fase > mensagem geral > genérica. */
export function mensagemValidacao(v, textos) {
  const p = v.params || {};
  if (textos.mensagens && textos.mensagens[v.codigo]) return formatar(textos.mensagens[v.codigo], p);
  if (v.codigo === 'duplicatas_restantes' && p.colunas) return t('validacao.duplicatas_restantes_subset', p);
  if (v.codigo === 'alternativa_rejeitada') {
    return (textos.comentarios && textos.comentarios[p.comentario]) || t('validacao.alternativa_rejeitada');
  }
  return existe(`validacao.${v.codigo}`) ? t(`validacao.${v.codigo}`, p) : t('validacao.diferente');
}

function tabelaPrevia(previa) {
  if (!previa) return null;
  return h('div', { class: 'previa' },
    h('p', { class: 'dimensoes' }, t('saida.dimensoes', {
      linhas: previa.linhas_total, colunas: previa.colunas_total, mostradas: previa.valores.length
    })),
    h('div', { class: 'rolagem-tabela', tabindex: '0' },
      h('table', { class: 'tabela-df' },
        h('thead', {},
          h('tr', {}, h('th', {}, ''), ...previa.colunas.map((c) => h('th', { scope: 'col' }, c))),
          h('tr', { class: 'linha-dtypes' }, h('th', {}, ''), ...previa.dtypes.map((d) => h('th', {}, d)))),
        h('tbody', {}, ...previa.valores.map((linha, i) => h('tr', {},
          h('th', { scope: 'row' }, previa.indice[i]),
          ...linha.map((v) => h('td', { class: v === null ? 'nulo' : '' }, v === null ? 'NaN' : v))))))));
}

export async function telaFase(raiz, irPara, narr, num) {
  const info = narrativaInfo(narr);
  const { cfg, textos } = await faseResumo(narr, num);
  const dados = await dadosValidacao(narr, num);
  document.body.dataset.narrativa = narr;
  const inicio = Date.now();
  const retomada = Boolean(P.lerRascunho(narr, num));
  registrar('fase_iniciada', { narrativa: narr, fase: num, retomada });

  /* ------------------------------------------------------------ painel esquerdo */
  const listaDicas = h('ol', { class: 'dicas-abertas' });
  const mostrarDicas = () => {
    const n = P.dicasVistas(narr, num);
    listaDicas.replaceChildren(...textos.dicas.slice(0, n).map((d, i) =>
      h('li', {}, h('strong', {}, t('fase.dicaTitulo', { n: i + 1 })), ' ', d)));
    btnDica.querySelector('span').textContent = n >= 3 ? t('fase.semDicas') : t('fase.dica', { usadas: n });
    btnDica.disabled = n >= 3;
  };

  const blocoPerguntas = cfg.tipo === 'perguntas'
    ? h('section', { class: 'cromo bloco' }, h('h2', {}, t('fase.perguntas')),
      h('dl', { class: 'perguntas' }, ...cfg.respostas.flatMap((r) => [
        h('dt', {}, h('code', {}, r.variavel)), h('dd', {}, textos.perguntas[r.variavel])])))
    : null;

  const esquerda = h('section', { class: 'fase-historia', 'aria-label': textos.titulo },
    h('div', { class: 'falas' }, ...textos.falas.map((f) => fala(f, narr))),
    h('section', { class: 'cromo bloco objetivo' },
      h('h2', {}, t('fase.objetivo')), h('p', {}, textos.objetivo),
      h('p', { class: 'pequeno' }, t('fase.arquivoRotulo'), ' ', h('code', {}, cfg.arquivo),
        cfg.tipo === 'perguntas' ? null : [' · ', t('fase.variavelRotulo'), ' ', h('code', {}, cfg.variavel)])),
    h('section', { class: 'cromo bloco' }, h('h2', {}, t('fase.regras')),
      h('ul', { class: 'regras' }, ...textos.regras.map((r) => h('li', {}, r)))),
    blocoPerguntas,
    listaDicas);

  /* ------------------------------------------------------------ editor */
  const codigoInicial = P.lerRascunho(narr, num) ?? cfg.codigo_inicial;
  let salvarTimer = null;
  const areaEditor = h('div', { class: 'editor' });
  const btn = (nome, rotulo, aoClicar, extra = {}) => h('button', { type: 'button', class: ['btn', extra.classe || ''], onClick: aoClicar, title: extra.title },
    icone(nome, ''), h('span', {}, rotulo));
  const btnExecutar = btn('executar', t('fase.executar'), () => executar(), { title: t('fase.executarAtalho') });
  const btnValidar = btn('validar', t('fase.validar'), () => validar(), { classe: 'btn-primario', title: 'Ctrl+Shift+Enter' });
  const btnDica = btn('dica', '', () => usarDica(), { title: t('fase.brilhanteAviso') });
  const btnRestaurar = h('button', { type: 'button', class: 'btn btn-fantasma pequeno', onClick: async () => {
    if (await confirmar(t('fase.restaurar'), t('fase.restaurarConfirma'))) { editor.definir(cfg.codigo_inicial); }
  } }, t('fase.restaurar'));
  const estadoMotor = h('span', { class: 'estado-motor', 'aria-live': 'polite' });

  /* ------------------------------------------------------------ saída */
  const feedback = h('div', { class: 'feedback', 'aria-live': 'polite' });
  const abas = {
    saida: h('div', { class: 'aba-conteudo', role: 'tabpanel' }, h('p', { class: 'vazio' }, t('saida.vazia'))),
    tabela: h('div', { class: 'aba-conteudo', role: 'tabpanel', hidden: true }, h('p', { class: 'vazio' }, t('saida.semTabela', { variavel: cfg.variavel }))),
    inspecao: h('div', { class: 'aba-conteudo', role: 'tabpanel', hidden: true })
  };
  const botoesAba = {};
  const trocarAba = (nome) => {
    for (const [k, el] of Object.entries(abas)) {
      el.hidden = k !== nome;
      botoesAba[k].setAttribute('aria-selected', String(k === nome));
    }
  };
  for (const [k, rot] of [['saida', 'saida.abaSaida'], ['tabela', 'saida.abaTabela'], ['inspecao', 'saida.abaInspecao']]) {
    botoesAba[k] = h('button', { type: 'button', role: 'tab', class: 'aba', onClick: () => trocarAba(k) }, t(rot));
  }
  const textoInspecao = h('pre', { class: 'texto-saida' }, t('saida.semInspecao'));
  const btnsInspecao = ['info', 'dtypes', 'describe'].map((oque) => h('button', {
    type: 'button', class: 'btn pequeno', onClick: async () => {
      try {
        const r = await motor.inspecionar(cfg.variavel, oque);
        textoInspecao.textContent = r.texto || t('saida.semInspecao');
      } catch (e) { textoInspecao.textContent = String(e.message || e); }
    }
  }, icone('info', ''), t(`fase.${oque}`)));
  abas.inspecao.append(h('div', { class: 'acoes-inspecao' }, ...btnsInspecao), textoInspecao);

  const painelSaida = h('section', { class: 'saida cromo', 'aria-label': t('saida.abaSaida') },
    feedback,
    h('div', { class: 'abas', role: 'tablist' }, ...Object.values(botoesAba)),
    ...Object.values(abas));
  trocarAba('saida');

  /* ------------------------------------------------------------ montagem */
  raiz.replaceChildren(h('main', { id: 'conteudo', class: 'pagina-album tela-fase', tabindex: '-1' },
    h('nav', { class: 'barra-topo' },
      h('a', { href: `#/${narr}`, class: 'btn btn-fantasma' }, `← ${t('fase.voltarMapa')}`),
      h('h1', {}, h('span', { class: 'numero-fase' }, String(cfg.numero)), ' ', textos.titulo,
        h('small', {}, ` · ${t(`conteudos.${cfg.conteudo}`)}`)),
      estadoMotor),
    h('div', { class: 'fase-grade' },
      esquerda,
      h('section', { class: 'fase-trabalho' },
        h('div', { class: 'cromo editor-cromo' },
          h('div', { class: 'barra-editor' }, btnExecutar, btnValidar, btnDica, btnRestaurar),
          areaEditor),
        painelSaida))));

  const editor = criarEditor(areaEditor, {
    codigo: codigoInicial,
    colunas: colunasDoCsv(dados.visivel.csv),
    variaveis: ['df', 'pd', ...(cfg.respostas || []).map((r) => r.variavel)],
    rotulo: t('fase.editor'),
    aoMudar: (txt) => { clearTimeout(salvarTimer); salvarTimer = setTimeout(() => P.salvarRascunho(narr, num, txt), 400); },
    aoExecutar: () => executar(),
    aoValidar: () => validar()
  });
  aoSair(() => { clearTimeout(salvarTimer); P.salvarRascunho(narr, num, editor.valor()); editor.destruir(); });
  mostrarDicas();

  /* ------------------------------------------------------------ motor */
  let overlay = null;
  const atualizarMotor = () => {
    const pronto = motor.estado === 'pronto';
    estadoMotor.textContent = pronto ? '' : motor.estado === 'falha' ? t('carregamento.falha', { erro: motor.erro }) : t('fase.aguardandoMotor');
    estadoMotor.classList.toggle('visivel', !pronto);
    if (pronto && overlay) { overlay.destruir(); overlay.el.remove(); overlay = null; anunciar(t('tela.anuncioPronto')); }
  };
  aoSair(motor.aoMudar(atualizarMotor));
  if (motor.estado !== 'pronto' && !motor.aquecido) {
    overlay = carregamento();
    overlay.el.classList.add('sobreposto');
    document.querySelector('.tela-fase').append(overlay.el);
    aoSair(() => { if (overlay) overlay.destruir(); });
  }
  atualizarMotor();

  let ocupado = false;
  const ocupar = (sim, msg) => {
    ocupado = sim;
    [btnExecutar, btnValidar].forEach((b) => { b.disabled = sim; });
    if (sim) feedback.replaceChildren(h('p', { class: 'trabalhando' }, msg));
  };

  function mostrarErroPython(erro, destino) {
    const tr = traduzirErro(erro, { arquivo: cfg.arquivo });
    destino.append(h('div', { class: 'erro-python' },
      h('h3', {}, icone('erro', ''), erro.linha ? t('saida.erroTitulo', { linha: erro.linha }) : t('saida.erroTituloSemLinha')),
      h('p', { class: 'dica-erro' }, t(tr.chave, tr.params)),
      h('details', { open: true }, h('summary', {}, t('saida.erroOriginal')), h('pre', {}, erro.texto))));
  }

  function mostrarExecucao(r) {
    abas.saida.replaceChildren();
    if (r.saida) abas.saida.append(h('pre', { class: 'texto-saida' }, r.saida));
    if (r.erro) mostrarErroPython(r.erro, abas.saida);
    if (!r.saida && !r.erro) abas.saida.append(h('p', { class: 'vazio' }, t('saida.semPrint')));
    if (r.previa) abas.tabela.replaceChildren(tabelaPrevia(r.previa));
    trocarAba(r.erro || r.saida || !r.previa ? 'saida' : 'tabela');
  }

  function tempoEsgotado(e) {
    abas.saida.replaceChildren(h('div', { class: 'erro-python' }, h('p', {}, t('saida.tempoEsgotado', { s: cfg.limite_segundos }))));
    trocarAba('saida');
    feedback.replaceChildren();
    registrar('motor_reiniciado', { motivo: 'tempo', segundos: e.segundos });
  }

  async function executar() {
    if (ocupado) return;
    if (motor.estado !== 'pronto') { feedback.replaceChildren(h('p', {}, t('carregamento.aguarde'))); return; }
    ocupar(true, t('fase.executando'));
    const t0 = performance.now();
    try {
      const r = await motor.executar({ codigo: editor.valor(), arquivo: cfg.arquivo, csv: dados.visivel.csv, variavel: cfg.variavel },
        cfg.limite_segundos);
      feedback.replaceChildren();
      mostrarExecucao(r);
      registrar('codigo_executado', { narrativa: narr, fase: num, ok: !r.erro, erroTipo: r.erro?.tipo || null,
        segundos: Math.round((performance.now() - t0) / 100) / 10 });
    } catch (e) {
      if (e.tempoEsgotado) tempoEsgotado(e); else feedback.replaceChildren(h('p', {}, String(e.message || e)));
    } finally { ocupar(false); }
  }

  function usarDica() {
    if (P.dicasVistas(narr, num) >= 3) return;
    const n = P.registrarDica(narr, num);
    registrar('dica_usada', { narrativa: narr, fase: num, numero: n });
    mostrarDicas();
    listaDicas.lastElementChild?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function explicarOculto() {
    return new Promise((resolver) => {
      const dlg = abrirModal({
        titulo: t('oculto.titulo'),
        conteudo: tLista('oculto.texto').map((txt) => h('p', {}, txt)),
        acoes: [{ texto: t('oculto.entendi'), classe: 'btn-primario' }]
      });
      dlg.addEventListener('close', resolver);
    });
  }

  async function validar() {
    if (ocupado) return;
    if (motor.estado !== 'pronto') { feedback.replaceChildren(h('p', {}, t('carregamento.aguarde'))); return; }
    ocupar(true, t('fase.validando'));
    let r;
    try {
      r = await motor.validar({ codigo: editor.valor(), fase: faseParaValidador(cfg), dados }, cfg.limite_segundos);
    } catch (e) {
      ocupar(false);
      if (e.tempoEsgotado) tempoEsgotado(e); else feedback.replaceChildren(h('p', {}, String(e.message || e)));
      return;
    }
    ocupar(false);
    if (r.previa) abas.tabela.replaceChildren(tabelaPrevia(r.previa));
    if (r.etapa === 'oculto' && !P.explicouOculto()) {
      P.marcarExplicouOculto();
      await explicarOculto();
    }
    const tipoErro = r.execucao.erro ? `python:${r.execucao.erro.tipo}` : (r.validacao && !r.validacao.ok ? r.validacao.codigo : null);
    registrar('tentativa_validacao', { narrativa: narr, fase: num, etapa: r.etapa, aprovado: r.aprovado, tipoErro });

    if (r.aprovado) { concluir(r); return; }

    P.registrarFalha(narr, num);
    const titulo = r.etapa === 'oculto' ? t('validacao.titulo_oculto') : t('validacao.titulo_erro');
    const corpo = [];
    if (r.etapa === 'oculto') corpo.push(h('p', {}, t('validacao.oculto_explicacao')));
    if (r.execucao.erro) {
      mostrarExecucao({ saida: r.execucao.saida, erro: r.execucao.erro, previa: null });
      corpo.push(h('p', { class: 'msg-validacao' }, t(traduzirErro(r.execucao.erro, { arquivo: cfg.arquivo }).chave,
        traduzirErro(r.execucao.erro, { arquivo: cfg.arquivo }).params)));
    } else {
      corpo.push(h('p', { class: 'msg-validacao' }, mensagemValidacao(r.validacao, textos)));
      if (r.etapa === 'oculto' && r.validacao.codigo === 'resposta_errada') corpo.push(h('p', {}, t('validacao.resposta_oculto_dica')));
    }
    feedback.replaceChildren(h('div', { class: ['carimbo', 'carimbo-erro'] }, icone('erro', ''), h('div', {}, h('h3', {}, titulo), ...corpo)));
    anunciar(titulo);
  }

  function concluir(r) {
    const dicas = P.dicasVistas(narr, num);
    const falhas = P.tentativas(narr, num);
    const q = calcularQualidade({ aprovado: true, tentativasFalhas: falhas, dicasUsadas: dicas });
    const anterior = structuredClone(P.narrativa(narr).fases);
    const figs = [...cfg.figurinhas, ...(q.brilhante ? [cfg.brilhante] : [])];
    const tempoMs = Date.now() - inicio;
    const novas = P.concluirFase(narr, num, {
      pontos: q.pontos, estrelas: q.estrelas, brilhante: q.brilhante, dicas, tentativas: falhas + 1, tempoMs,
      esperado: r.validacao.esperado, versaoQualidade: q.versao
    }, figs);
    P.apagarRascunho(narr, num);
    registrar('fase_concluida', { narrativa: narr, fase: num, tempoMs, tentativas: falhas + 1, dicas,
      pontos: q.pontos, estrelas: q.estrelas, brilhante: q.brilhante, esperado: r.validacao.esperado });
    const ultima = info.fases.at(-1) === num;
    if (ultima && !P.narrativa(narr).concluida) {
      P.marcarNarrativaConcluida(narr);
      const total = Object.values(P.narrativa(narr).fases).reduce((s, f) => s + (f.tempoMs || 0), 0);
      registrar('jogo_concluido', { narrativa: narr, tempoMs: total });
    }
    feedback.replaceChildren(h('div', { class: ['carimbo', 'carimbo-ok'] }, icone('sucesso', ''), h('h3', {}, t('validacao.titulo_ok'))));
    mostrarResultado({ narr, num, cfg, textos, qualidade: q, figurinhasGanhas: figs, novas, anterior, esperado: r.validacao.esperado,
      comentario: r.validacao.comentario, ultima, irPara });
  }
}
