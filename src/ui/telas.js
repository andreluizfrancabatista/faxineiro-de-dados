/*
 * Faxineiro de Dados - telas de navegação: título, mapa de fases (campanha),
 * álbum de figurinhas, final, créditos e a janela de progresso.
 * Toda a interface é um álbum: páginas de papel e painéis como cromos colados.
 */
import { h, imagem } from './dom.js';
import { t } from '../i18n.js';
import { abrirModal, confirmar } from './modal.js';
import { narrativas, narrativaInfo, todasAsFases } from '../dados.js';
import * as P from '../progresso.js';
import { registrar } from '../eventos/eventos.js';
import { carregamento, figurinha, estrelas, tabelaLiga, painelColonia, retrato } from './componentes.js';
import { simular, estrelasPorRodada, RODADA_INICIAL, TAMANDUA } from '../narrativa/liga.js';
import { painel } from '../narrativa/colonia.js';
import { URL_PRIVACIDADE, URL_TERMOS } from './aviso-privacidade.js';
import { motor } from '../motor/executor.js';
import { apagarTudo, ehPersistente, todosOsDados } from '../armazenamento.js';
import { aceitouEstatisticas, registrarEscolha } from '../consentimento.js';
import { CONFIG_UMAMI } from '../analytics-config.js';

export const URL_REPOSITORIO = 'https://github.com/andreluizfrancabatista/faxineiro-de-dados';

let limpezas = [];
export function limparTela() {
  limpezas.forEach((fn) => { try { fn(); } catch (e) { /* ignora */ } });
  limpezas = [];
}
export function aoSair(fn) { limpezas.push(fn); }

function pagina(classe, ...filhos) {
  return h('main', { id: 'conteudo', class: ['pagina-album', classe], tabindex: '-1' }, ...filhos);
}

/* ================================================================ título */
export function telaTitulo(raiz, irPara) {
  // Barra de carregamento do Python: só aparece enquanto o motor ainda está
  // baixando; some sozinha quando ele fica pronto.
  let carga = null;
  if (motor.estado !== 'pronto') {
    carga = carregamento({ compacto: true });
    const tirar = motor.aoMudar(() => {
      if (motor.estado !== 'pronto' || !carga) return;
      tirar();
      const el = carga.el;
      el.classList.add('sumindo');
      setTimeout(() => { el.remove(); }, 1800);
    });
    aoSair(() => { tirar(); carga.destruir(); });
  }
  const cartoes = narrativas().map((n) => {
    const feitas = P.quantasConcluidas(n.id);
    const abrir = () => {
      P.marcarUltima(n.id);
      registrar('narrativa_escolhida', { narrativa: n.id });
      irPara(`#/${n.id}`);
    };
    return h('article', { class: ['capa-album', `capa-${n.id}`] },
      h('button', {
        type: 'button', class: 'capa-botao', 'aria-label': `${t(`narrativas.${n.id}.titulo`)}: ${t('titulo.comecar')}`,
        onClick: abrir
      },
      imagem(n.capa, ''),
      h('span', { class: 'capa-titulo' }, t(`narrativas.${n.id}.titulo`)),
      h('span', { class: 'capa-subtitulo' }, t(`narrativas.${n.id}.subtitulo`))),
      h('p', { class: 'sinopse' }, t(`narrativas.${n.id}.sinopse`)),
      h('button', { type: 'button', class: 'progresso-capa', onClick: abrir },
        `${feitas ? t('titulo.continuarAlbum', { feitas }) : t('titulo.comecar')} →`));
  });
  raiz.replaceChildren(pagina('tela-titulo',
    h('header', { class: 'titulo-topo' },
      imagem('assets/logo.webp', t('meta.titulo'), 'logo'),
      h('h1', { class: 'sr-only' }, t('meta.titulo')),
      h('p', { class: 'subtitulo' }, t('titulo.subtitulo')),
      h('p', { class: 'sobre' }, t('titulo.sobre'))),
    h('h2', { class: 'escolha' }, t('titulo.escolha')),
    h('div', { class: 'capas' }, ...cartoes),
    carga ? carga.el : null,
    rodape(irPara)));
}

function rodape(irPara) {
  return h('footer', { class: 'rodape' },
    h('button', { type: 'button', class: 'link', onClick: () => abrirProgresso(irPara) }, t('titulo.progresso')),
    h('a', { href: '#/creditos' }, t('titulo.creditos')),
    h('a', { href: URL_PRIVACIDADE, target: '_blank', rel: 'noopener' }, t('titulo.privacidade')),
    h('a', { href: URL_TERMOS, target: '_blank', rel: 'noopener' }, t('titulo.termos')),
    h('a', { href: URL_REPOSITORIO, target: '_blank', rel: 'noopener' }, t('creditos.codigo')));
}

/* ================================================================ mapa */
export function painelNarrativa(narr, fasesProg, anterior = null) {
  if (narr === 'clube') {
    const concl = Object.entries(fasesProg).filter(([n, f]) => f.concluida && Number(n) <= 11).length;
    const { classificacao } = simular(RODADA_INICIAL + concl, estrelasPorRodada(fasesProg));
    let ant = null;
    if (anterior) ant = simular(RODADA_INICIAL + concl - 1, estrelasPorRodada(anterior)).classificacao;
    return tabelaLiga(classificacao, { destaque: TAMANDUA, anteriores: ant });
  }
  return painelColonia(painel(fasesProg), anterior ? painel(anterior) : null);
}

export async function telaMapa(raiz, irPara, narr, modoTeste) {
  const info = narrativaInfo(narr);
  const fases = await todasAsFases(narr);
  const prog = P.narrativa(narr);
  document.body.dataset.narrativa = narr;
  const cromos = fases.map(({ cfg, textos }) => {
    const num = String(cfg.numero).padStart(2, '0');
    const feita = prog.fases[num];
    const liberada = modoTeste || P.faseLiberada(narr, num, info.fases);
    const conteudo = h('div', { class: 'cromo-fase-corpo' },
      h('span', { class: 'numero-fase' }, String(cfg.numero)),
      h('span', { class: 'conteudo-fase' }, t(`conteudos.${cfg.conteudo}`)),
      h('strong', { class: 'titulo-fase' }, textos.titulo),
      feita?.concluida ? estrelas(feita.estrelas) : h('span', { class: 'estado' }, liberada ? t('mapa.nova') : '🔒'));
    return liberada
      ? h('a', { class: ['cromo-fase', feita?.concluida ? 'feita' : 'aberta'], href: `#/${narr}/fase/${num}`,
        'aria-label': `${t('comum.fase', { n: cfg.numero })}: ${textos.titulo}` }, conteudo)
      : h('div', { class: 'cromo-fase bloqueada', title: t('mapa.bloqueada'), 'aria-disabled': 'true' }, conteudo);
  });
  raiz.replaceChildren(pagina('tela-mapa',
    h('nav', { class: 'barra-topo' },
      h('a', { href: '#/', class: 'btn btn-fantasma' }, `← ${t('mapa.inicio')}`),
      h('h1', {}, t(`narrativas.${narr}.titulo`), h('small', {}, ` · ${t('mapa.titulo')}`)),
      h('a', { href: `#/${narr}/album`, class: 'btn' }, t('mapa.album'))),
    h('div', { class: 'mapa-grade' },
      h('section', { class: 'mapa-fases', 'aria-label': t('mapa.titulo') }, ...cromos),
      h('aside', { class: 'mapa-lado cromo' },
        retrato('protagonista', P.quantasConcluidas(narr) ? 'comemorando' : 'concentrado', narr, 'retrato-mapa'),
        h('h2', {}, t(`narrativas.${narr}.painel`)),
        painelNarrativa(narr, prog.fases),
        h('p', { class: 'contagem' }, t('album.coladas', { n: prog.figurinhas.length, total: info.figurinhas.length }))))));
}

/* ================================================================ álbum */
export function telaAlbum(raiz, irPara, narr, paginaInicial = 0) {
  const info = narrativaInfo(narr);
  const prog = P.narrativa(narr);
  document.body.dataset.narrativa = narr;
  const porId = Object.fromEntries(info.figurinhas.map((f) => [f.id, f]));
  let atual = paginaInicial;
  const area = h('div', { class: 'album-pagina' });
  const rotulo = h('p', { class: 'album-rotulo', 'aria-live': 'polite' });
  const aviso = h('p', { class: 'album-secao' });
  const ant = h('button', { type: 'button', class: 'btn', onClick: () => mostrar(atual - 1) }, `← ${t('album.anterior')}`);
  const prox = h('button', { type: 'button', class: 'btn', onClick: () => mostrar(atual + 1) }, `${t('album.proxima')} →`);
  function mostrar(i) {
    atual = Math.max(0, Math.min(info.paginas.length - 1, i));
    area.replaceChildren(...info.paginas[atual].map((id) => figurinha(porId[id], prog.figurinhas.includes(id))));
    const soBrilhantes = info.paginas[atual].every((id) => porId[id].tipo === 'brilhante');
    aviso.textContent = soBrilhantes ? t('album.secaoBrilhantes') : '';
    aviso.hidden = !soBrilhantes;
    rotulo.textContent = t('album.pagina', { n: atual + 1, total: info.paginas.length });
    ant.disabled = atual === 0;
    prox.disabled = atual === info.paginas.length - 1;
  }
  raiz.replaceChildren(pagina('tela-album',
    h('nav', { class: 'barra-topo' },
      h('a', { href: `#/${narr}`, class: 'btn btn-fantasma' }, `← ${t('comum.voltar')}`),
      h('h1', {}, t('album.titulo'), h('small', {}, ` · ${t(`narrativas.${narr}.titulo`)}`)),
      h('span', { class: 'contagem' }, t('album.coladas', { n: prog.figurinhas.length, total: info.figurinhas.length }))),
    aviso,
    area,
    h('div', { class: 'album-navegacao' }, ant, rotulo, prox)));
  mostrar(atual);
}

/* ================================================================ final */
export function telaFinal(raiz, irPara, narr) {
  const info = narrativaInfo(narr);
  const prog = P.narrativa(narr);
  document.body.dataset.narrativa = narr;
  raiz.replaceChildren(pagina('tela-final',
    h('div', { class: 'final-fundo', style: `background-image:url(${info.fundos.final})` }),
    h('section', { class: 'final-cromo cromo' },
      retrato('protagonista', 'comemorando', narr, 'retrato-final'),
      h('h1', {}, t(`narrativas.${narr}.final.titulo`)),
      h('p', {}, t(`narrativas.${narr}.final.texto`)),
      painelNarrativa(narr, prog.fases),
      h('p', { class: 'contagem' }, t('album.coladas', { n: prog.figurinhas.length, total: info.figurinhas.length })),
      h('div', { class: 'acoes' },
        h('a', { href: `#/${narr}/album`, class: 'btn' }, t('mapa.album')),
        h('a', { href: '#/creditos', class: 'btn btn-primario' }, t('titulo.creditos'))))));
}

/* ================================================================ créditos */
export function telaCreditos(raiz) {
  raiz.replaceChildren(pagina('tela-creditos',
    h('div', { class: 'final-fundo', style: 'background-image:url(assets/fundos/creditos.webp)' }),
    h('section', { class: 'cromo creditos' },
      imagem('assets/logo.webp', t('meta.titulo'), 'logo'),
      h('h1', {}, t('creditos.titulo')),
      ...['autor', 'serie', 'dados', 'tecnologia', 'apoio', 'licenca'].map((k) => h('p', {}, t(`creditos.${k}`))),
      h('p', {}, h('a', { href: URL_REPOSITORIO, target: '_blank', rel: 'noopener' }, t('creditos.codigo')), ' · ',
        h('a', { href: URL_PRIVACIDADE, target: '_blank', rel: 'noopener' }, t('titulo.privacidade')), ' · ',
        h('a', { href: URL_TERMOS, target: '_blank', rel: 'noopener' }, t('titulo.termos'))),
      h('a', { href: '#/', class: 'btn btn-primario' }, t('mapa.inicio')))));
}

/* ================================================================ progresso */
export function abrirProgresso(irPara) {
  const codigo = P.exportar();
  const saida = h('textarea', { class: 'codigo-progresso', readonly: true, rows: 4, 'aria-label': t('progresso.exportarTitulo') }, codigo);
  const entrada = h('textarea', { class: 'codigo-progresso', rows: 4, 'aria-label': t('progresso.importarTitulo') });
  const aviso = h('p', { class: 'aviso', 'aria-live': 'polite' });
  const copiar = h('button', {
    type: 'button', class: 'btn',
    onClick: async () => {
      try { await navigator.clipboard.writeText(codigo); } catch (e) { saida.select(); document.execCommand('copy'); }
      copiar.textContent = t('comum.copiado');
      registrar('progresso_exportado', {});
    }
  }, t('comum.copiar'));
  const conteudo = [
    ehPersistente() ? null : h('p', { class: 'aviso' }, t('progresso.semPersistencia')),
    h('h3', {}, t('progresso.exportarTitulo')), h('p', {}, t('progresso.exportarTexto')), saida, copiar,
    h('h3', {}, t('progresso.importarTitulo')), h('p', {}, t('progresso.importarTexto')), entrada,
    h('button', {
      type: 'button', class: 'btn',
      onClick: () => {
        try {
          P.importar(entrada.value);
          aviso.textContent = t('progresso.importado');
          registrar('progresso_importado', {});
          setTimeout(() => { location.hash = '#/'; location.reload(); }, 600);
        } catch (e) { aviso.textContent = t('progresso.invalido'); }
      }
    }, t('progresso.importar')),
    aviso,
    h('h3', {}, t('progresso.reiniciarTitulo')), h('p', {}, t('progresso.reiniciarTexto')),
    ...narrativas().map((n) => h('button', {
      type: 'button', class: 'btn btn-perigo',
      onClick: async () => {
        const nome = t(`narrativas.${n.id}.titulo`);
        if (await confirmar(t('progresso.reiniciarTitulo'), t('progresso.reiniciarConfirma', { narrativa: nome }), t('comum.confirmar'))) {
          P.reiniciarNarrativa(n.id, n.fases);
          registrar('progresso_reiniciado', { narrativa: n.id });
          aviso.textContent = t('progresso.reiniciado');
          setTimeout(() => location.reload(), 600);
        }
      }
    }, t('progresso.reiniciar', { narrativa: t(`narrativas.${n.id}.titulo`) }))),
    h('h3', {}, t('progresso.estatisticasTitulo')),
    CONFIG_UMAMI.websiteId.startsWith('COLOQUE')
      ? h('p', {}, t('progresso.estatisticasNaoConfiguradas'))
      : [h('p', {}, aceitouEstatisticas() ? t('progresso.estatisticasLigadas') : t('progresso.estatisticasDesligadas')),
        h('button', { type: 'button', class: 'btn', onClick: () => { registrarEscolha(!aceitouEstatisticas()); location.reload(); } },
          aceitouEstatisticas() ? t('progresso.desligar') : t('progresso.ligar'))],
    h('h3', {}, t('progresso.dadosTitulo')),
    h('button', {
      type: 'button', class: 'btn',
      onClick: () => {
        const blob = new Blob([JSON.stringify(todosOsDados(), null, 2)], { type: 'application/json' });
        const a = h('a', { href: URL.createObjectURL(blob), download: 'faxineiro-de-dados-meus-dados.json' });
        document.body.append(a); a.click(); a.remove();
      }
    }, t('progresso.baixarDados')),
    h('p', { class: 'pequeno' },
      h('button', {
        type: 'button', class: 'link',
        onClick: async () => {
          if (await confirmar(t('progresso.reiniciarTitulo'), t('progresso.apagarTudoConfirma'), t('comum.confirmar'))) {
            apagarTudo();
            location.reload();
          }
        }
      }, t('progresso.apagarTudo')))
  ];
  abrirModal({ titulo: t('progresso.titulo'), conteudo });
  void irPara;
}
