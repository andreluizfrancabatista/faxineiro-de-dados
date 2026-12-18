/*
 * Faxineiro de Dados - peças visuais reaproveitadas pelas telas:
 * figurinhas, cromos de personagem, estrelas, carregamento (pacotinho),
 * tabela da liga e painel da colônia.
 */
import { h, imagem } from './dom.js';
import { t, tLista } from '../i18n.js';
import { motor } from '../motor/executor.js';
import { narrativaInfo } from '../dados.js';
import { INDICADORES } from '../narrativa/colonia.js';

// expressões disponíveis por personagem (as outras caem para "neutro")
const EXPRESSOES = {
  'clube-protagonista': ['neutro', 'concentrado', 'comemorando', 'frustrado'],
  'vega3-protagonista': ['neutro', 'concentrado', 'comemorando', 'frustrado'],
};

export function idPersonagem(quem, narr) {
  return quem === 'protagonista' ? narrativaInfo(narr).protagonista : quem;
}

export function retrato(quem, expressao, narr, classe = '') {
  const id = idPersonagem(quem, narr);
  const lista = EXPRESSOES[id] || ['neutro', 'comemorando'];
  const e = lista.includes(expressao) ? expressao : 'neutro';
  return imagem(`assets/personagens/${id}-${e}.webp`, t(`personagens.${id}`), ['retrato', classe].join(' '));
}

/** Uma fala da história: retrato num cromo + balão. */
export function fala({ quem, expressao, texto }, narr) {
  const id = idPersonagem(quem, narr);
  return h('div', { class: ['fala', quem === 'protagonista' ? 'fala-protagonista' : ''] },
    h('div', { class: 'cromo-retrato' }, retrato(quem, expressao, narr), h('span', { class: 'cantoneira' })),
    h('div', { class: 'balao' }, h('strong', {}, t(`personagens.${id}`)), h('p', {}, texto)));
}

/** Figurinha colada (ou espaço vazio numerado). */
export function figurinha(fig, colada, { grande = false } = {}) {
  const brilhante = fig.tipo === 'brilhante';
  if (!colada) {
    return h('div', {
      class: ['figurinha', 'vazia', brilhante ? 'brilhante' : '', grande ? 'grande' : ''],
      'aria-label': t('album.faltando', { n: fig.numero })
    }, h('span', { class: 'numero' }, String(fig.numero)));
  }
  return h('figure', { class: ['figurinha', 'colada', brilhante ? 'brilhante' : '', grande ? 'grande' : ''] },
    h('div', { class: 'figurinha-arte' },
      imagem(`assets/figurinhas/${fig.id}.webp`, t(`figurinhas.${fig.id}`)),
      imagem(`assets/ui/${brilhante ? 'moldura-brilhante' : 'moldura-figurinha'}.webp`, '', 'moldura'),
      brilhante ? h('span', { class: 'foil', 'aria-hidden': 'true' }) : null),
    h('figcaption', {}, h('span', { class: 'numero' }, String(fig.numero)), ' ', t(`figurinhas.${fig.id}`),
      brilhante ? h('em', {}, ` (${t('album.brilhante')})`) : null));
}

export function estrelas(n, total = 3) {
  return h('span', { class: 'estrelas', 'aria-label': t('resultado.estrelas', { n }) },
    ...Array.from({ length: total }, (_, i) => h('span', { class: i < n ? 'cheia' : 'vazia', 'aria-hidden': 'true' }, '★')));
}

/* ---------------------------------------------------------------- carregamento */
const MB = (b) => (b / 1e6).toFixed(1).replace('.', ',');

/**
 * Pacotinho de figurinhas sendo aberto + barra de progresso REAL do download
 * do Pyodide. Atualiza sozinho; devolve { el, destruir }.
 */
export function carregamento({ compacto = false } = {}) {
  const frases = tLista('carregamento.frases');
  let iFrase = Math.floor(Math.random() * frases.length);
  const frase = h('p', { class: 'frase' }, frases[iFrase] || '');
  const barra = h('div', { class: 'barra-preenchida' });
  const detalhe = h('p', { class: 'detalhe' });
  const coladas = h('div', { class: 'mini-album', 'aria-hidden': 'true' },
    ...Array.from({ length: 8 }, () => h('span', { class: 'slot' })));
  const el = h('section', { class: ['carregamento', compacto ? 'compacto' : ''], 'aria-live': 'polite' },
    h('div', { class: 'pacote-anim', 'aria-hidden': 'true' },
      imagem('assets/ui/pacotinho.webp', '', 'pacote'),
      h('span', { class: 'voando v1' }), h('span', { class: 'voando v2' }), h('span', { class: 'voando v3' })),
    h('div', { class: 'carregamento-texto' },
      h('h2', {}, t('carregamento.titulo')),
      h('div', { class: 'barra', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': '100' }, barra),
      detalhe, frase, coladas));

  const atualizar = () => {
    const { bytes, total } = motor.progresso;
    const pct = total ? Math.round((bytes / total) * 100) : 0;
    barra.style.width = `${motor.estado === 'pronto' ? 100 : pct}%`;
    el.querySelector('.barra').setAttribute('aria-valuenow', String(motor.estado === 'pronto' ? 100 : pct));
    const n = Math.round(((motor.estado === 'pronto' ? 100 : pct) / 100) * 8);
    coladas.querySelectorAll('.slot').forEach((s, i) => s.classList.toggle('cheio', i < n));
    if (motor.estado === 'pronto') {
      el.classList.add('pronto');
      detalhe.textContent = t('carregamento.pronto');
    } else if (motor.estado === 'falha') {
      el.classList.add('falha');
      detalhe.textContent = t('carregamento.falha', { erro: motor.erro });
    } else {
      detalhe.textContent = t('carregamento.detalhe', { atual: MB(bytes), total: total ? MB(total) : '?' });
    }
  };
  const tirar = motor.aoMudar(atualizar);
  const timer = setInterval(() => {
    if (!frases.length) return;
    iFrase = (iFrase + 1) % frases.length;
    frase.textContent = frases[iFrase];
  }, 3200);
  atualizar();
  return { el, destruir: () => { tirar(); clearInterval(timer); } };
}

/* ---------------------------------------------------------------- painéis */
export function tabelaLiga(classificacao, { destaque = 0, anteriores = null } = {}) {
  const times = tLista('liga.times');
  return h('table', { class: 'tabela-liga' },
    h('caption', {}, t('liga.tabela')),
    h('thead', {}, h('tr', {},
      ...['pos', 'time', 'pontos', 'jogos', 'vitorias', 'saldo'].map((k) => h('th', { scope: 'col' }, t(`liga.${k}`))))),
    h('tbody', {}, ...classificacao.map((l) => {
      let mov = null;
      if (anteriores) {
        const antes = anteriores.find((a) => a.id === l.id)?.pos;
        if (antes && antes !== l.pos) {
          mov = h('span', { class: antes > l.pos ? 'subiu' : 'desceu' },
            antes > l.pos ? ` ▲ ${t('liga.subiu', { n: antes - l.pos })}` : ` ▼ ${t('liga.desceu', { n: l.pos - antes })}`);
        }
      }
      return h('tr', { class: [l.id === destaque ? 'destaque' : '', l.pos <= 2 ? 'zona-final' : ''] },
        h('td', {}, String(l.pos)), h('td', {}, times[l.id], mov), h('td', {}, String(l.p)),
        h('td', {}, String(l.j)), h('td', {}, String(l.v)), h('td', {}, String(l.saldo)));
    })));
}

export function painelColonia(valores, anteriores = null) {
  return h('div', { class: 'painel-colonia' },
    ...INDICADORES.map((k) => {
      const v = valores[k];
      const ganho = anteriores ? v - anteriores[k] : 0;
      return h('div', { class: 'indicador' },
        h('span', { class: 'rotulo' }, t(`colonia.${k}`)),
        h('div', { class: ['medidor', v < 40 ? 'critico' : v < 70 ? 'atencao' : 'bom'] },
          h('span', { style: `width:${v}%` })),
        h('span', { class: 'valor' }, `${v}%`, ganho > 0 ? h('em', {}, ` +${ganho}`) : null));
    }));
}
