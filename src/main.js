/*
 * Faxineiro de Dados - ponto de entrada.
 *
 * Rotas (hash):
 *   #/                       título (escolha da narrativa)
 *   #/<narrativa>            mapa de fases (campanha)
 *   #/<narrativa>/fase/<nn>  fase
 *   #/<narrativa>/album      álbum de figurinhas
 *   #/<narrativa>/final      tela de vitória
 *   #/creditos               créditos
 * Modo de teste: ?teste na URL (todas as fases liberadas, nada é gravado nem enviado).
 */
import './css/estilo.css';
import { carregarIdioma, idiomaPreferido, t } from './i18n.js';
import { carregarIndice, narrativaInfo } from './dados.js';
import { motor } from './motor/executor.js';
import * as P from './progresso.js';
import { usarSomenteMemoria } from './armazenamento.js';
import { adicionarAdaptador, definirContexto, desligar, novaSessao } from './eventos/eventos.js';
import { criarAdaptadorLocal } from './eventos/adaptador-local.js';
import { criarAdaptadorUmami } from './eventos/adaptador-umami.js';
import { CONFIG_UMAMI } from './analytics-config.js';
import { escolha, aceitouEstatisticas, navegadorPedeNaoRastrear } from './consentimento.js';
import { mostrarAvisoPrivacidade } from './ui/aviso-privacidade.js';
import { telaTitulo, telaMapa, telaAlbum, telaFinal, telaCreditos, limparTela } from './ui/telas.js';
import { telaFase } from './ui/tela-fase.js';
import { h } from './ui/dom.js';

const modoTeste = new URLSearchParams(location.search).has('teste');
const raiz = document.getElementById('app');

function irPara(hash) {
  if (location.hash === hash) rotear(); else location.hash = hash;
}

let rodando = Promise.resolve();
function rotear() {
  rodando = rodando.then(async () => {
    limparTela();
    document.querySelectorAll('dialog.resultado').forEach((d) => d.close());
    const partes = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean);
    const [a, b, c] = partes;
    // qual tela está aberta (o CSS usa para escolher o fundo: título, mapa, álbum, fase...)
    document.body.dataset.tela = !a ? 'titulo' : a === 'creditos' ? 'creditos' : (b || 'mapa');
    try {
      if (!a) { delete document.body.dataset.narrativa; telaTitulo(raiz, irPara); }
      else if (a === 'creditos') { delete document.body.dataset.narrativa; telaCreditos(raiz); }
      else if (narrativaInfo(a)) {
        P.marcarUltima(a);
        if (!b) await telaMapa(raiz, irPara, a, modoTeste);
        else if (b === 'album') telaAlbum(raiz, irPara, a);
        else if (b === 'final' && (modoTeste || P.narrativa(a).concluida)) telaFinal(raiz, irPara, a);
        else if (b === 'fase' && narrativaInfo(a).fases.includes(c)
          && (modoTeste || P.faseLiberada(a, c, narrativaInfo(a).fases))) await telaFase(raiz, irPara, a, c);
        else { irPara(`#/${a}`); return; }
      } else { irPara('#/'); return; }
      window.scrollTo(0, 0);
      document.getElementById('conteudo')?.focus({ preventScroll: true });
    } catch (e) {
      console.error(e);
      raiz.replaceChildren(h('main', { class: 'pagina-album' }, h('p', {}, String(e.message || e)),
        h('a', { href: '#/', class: 'btn' }, t('mapa.inicio'))));
    }
  });
}

async function iniciar() {
  if (modoTeste) { usarSomenteMemoria(); desligar(); document.body.classList.add('modo-teste'); }
  // o Pyodide começa a baixar JÁ, enquanto o jogador lê a tela de título
  motor.iniciar().catch(() => {});
  await carregarIdioma(idiomaPreferido());
  await carregarIndice();
  document.title = t('meta.titulo');
  P.carregar();

  definirContexto({ sessao: novaSessao(), idioma: idiomaPreferido() });
  adicionarAdaptador(criarAdaptadorLocal());
  const umamiConfigurado = CONFIG_UMAMI.websiteId && !CONFIG_UMAMI.websiteId.startsWith('COLOQUE');
  const ligarUmami = () => {
    const a = criarAdaptadorUmami(CONFIG_UMAMI, aceitouEstatisticas);
    if (a) adicionarAdaptador(a);
  };
  if (!modoTeste && umamiConfigurado) {
    if (aceitouEstatisticas()) ligarUmami();
    else if (!escolha() && !navegadorPedeNaoRastrear()) mostrarAvisoPrivacidade({ aoAceitar: ligarUmami });
  }

  addEventListener('hashchange', rotear);
  rotear();
}

iniciar().catch((e) => {
  raiz.textContent = `Erro ao iniciar o jogo: ${e.message || e}`;
});
