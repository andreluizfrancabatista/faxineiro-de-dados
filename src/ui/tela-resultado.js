/*
 * Faxineiro de Dados - resultado de uma fase concluída:
 * pacotinho aberto com as figurinhas, qualidade da limpeza, comentário sobre a
 * escolha (fases de decisão) e as consequências na história (partida e tabela
 * no clube; painel da colônia na Vega-3).
 */
import { h, imagem, anunciar } from './dom.js';
import { t, tLista } from '../i18n.js';
import { narrativaInfo } from '../dados.js';
import * as P from '../progresso.js';
import { figurinha, estrelas, retrato } from './componentes.js';
import { painelNarrativa } from './telas.js';
import { simular, estrelasPorRodada, rodadaDaFase, placarFinal, TAMANDUA, IPE } from '../narrativa/liga.js';

function partida(num, fases, estrelasFase) {
  const times = tLista('liga.times');
  const n = Number(num);
  if (n === 12) {
    const p = placarFinal(estrelasFase);
    return h('div', { class: 'partida final' },
      h('p', { class: 'rodada' }, t('liga.final')),
      h('p', { class: 'placar' }, `${times[TAMANDUA]} ${p.gt} x ${p.go} ${times[IPE]}`,
        p.penaltis ? h('small', {}, ` ${t('liga.penaltis', { a: p.penaltis[0], b: p.penaltis[1] })}`) : null),
      h('p', { class: 'narracao' }, t(`liga.narracaoFinal.${estrelasFase}`)));
  }
  const rodada = rodadaDaFase(n);
  const { resultados } = simular(rodada, estrelasPorRodada(fases));
  const jogo = resultados[rodada - 1].find((j) => j.mandante === TAMANDUA || j.visitante === TAMANDUA);
  return h('div', { class: 'partida' },
    h('p', { class: 'rodada' }, t('liga.rodada', { n: rodada })),
    h('p', { class: 'placar' }, `${times[jogo.mandante]} ${jogo.gm} x ${jogo.gv} ${times[jogo.visitante]}`),
    h('p', { class: 'narracao' }, t(`liga.narracao.${estrelasFase}`)));
}

export function mostrarResultado({ narr, num, cfg, textos, qualidade, figurinhasGanhas, anterior, comentario, ultima, irPara }) {
  const info = narrativaInfo(narr);
  const porId = Object.fromEntries(info.figurinhas.map((f) => [f.id, f]));
  const fases = P.narrativa(narr).fases;
  const proxima = info.fases[info.fases.indexOf(num) + 1];

  const pacote = h('div', { class: 'pacote-abrindo', 'aria-hidden': 'true' },
    imagem('assets/ui/pacotinho-aberto.webp', '', 'pacote'));
  const cartas = h('div', { class: 'figurinhas-ganhas' },
    ...figurinhasGanhas.map((id, i) => {
      const el = figurinha(porId[id], true, { grande: true });
      el.style.setProperty('--atraso', `${0.25 + i * 0.35}s`);
      return el;
    }));

  const consequencia = narr === 'clube'
    ? partida(num, fases, qualidade.estrelas)
    : h('p', { class: 'narracao' }, t(`colonia.narracao.${qualidade.estrelas}`));

  const dlg = h('dialog', { class: 'modal resultado', 'aria-labelledby': 'resultado-titulo' },
    h('div', { class: 'resultado-grade' },
      h('section', { class: 'resultado-pacote' },
        h('h2', { id: 'resultado-titulo', tabindex: '-1', autofocus: true }, t('validacao.titulo_ok')),
        pacote, h('h3', {}, t('resultado.figurinhasGanhas')), cartas,
        qualidade.brilhante ? h('p', { class: 'brilhante-msg' }, t('resultado.novaBrilhante')) : null),
      h('section', { class: 'resultado-texto' },
        retrato('protagonista', 'comemorando', narr, 'retrato-resultado'),
        h('p', { class: 'pontuacao' }, t('resultado.pontuacao', { pontos: qualidade.pontos }), ' ', estrelas(qualidade.estrelas)),
        h('p', { class: 'pequeno' }, t('resultado.detalhe', {
          tentativas: fases[num]?.tentativas ?? 1, dicas: fases[num]?.dicas ?? 0
        })),
        comentario && textos.comentarios?.[comentario]
          ? h('div', { class: 'comentario cromo' }, h('h3', {}, t('resultado.comentario')), h('p', {}, textos.comentarios[comentario]))
          : null,
        h('div', { class: 'cromo' }, h('h3', {}, t('resultado.porQue')), h('p', {}, textos.conclusao)),
        h('div', { class: 'consequencia cromo' }, h('h3', {}, t(`narrativas.${narr}.painel`)),
          consequencia, painelNarrativa(narr, fases, anterior)))),
    h('div', { class: 'modal-acoes' },
      h('button', { type: 'button', class: 'btn', onClick: () => { dlg.close(); irPara(`#/${narr}`); } }, t('resultado.mapa')),
      ultima
        ? h('button', { type: 'button', class: 'btn btn-primario', onClick: () => { dlg.close(); irPara(`#/${narr}/final`); } },
          t(`narrativas.${narr}.final.titulo`))
        : h('button', { type: 'button', class: 'btn btn-primario', onClick: () => { dlg.close(); irPara(`#/${narr}/fase/${proxima}`); } },
          t('resultado.proxima'))));
  dlg.addEventListener('close', () => dlg.remove());
  document.body.append(dlg);
  dlg.showModal();
  anunciar(t('validacao.titulo_ok'));
  void cfg;
}
