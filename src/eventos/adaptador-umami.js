/*
 * Adaptador do Umami (estatísticas de uso, sem dados pessoais).
 *
 * Carrega o script do Umami (configuração em src/analytics-config.js) e envia
 * apenas estes eventos:
 *   narrativa_escolhida { narrativa }
 *   fase_iniciada       { narrativa, fase }
 *   fase_concluida      { narrativa, fase, minutos, tentativas, dicas, estrelas }
 *   erro_validacao      { narrativa, fase, etapa, tipo }
 *   dica_usada          { narrativa, fase, numero }
 *   jogo_concluido      { narrativa, minutos }
 * Nada do que o jogador digita (código, nomes de variáveis) é enviado.
 *
 * Só é criado depois que a pessoa aceita as estatísticas (src/consentimento.js).
 */
const PLACEHOLDER = 'COLOQUE-AQUI-O-WEBSITE-ID';

export function criarAdaptadorUmami(config, podeEnviar = () => true) {
  if (!config || !config.websiteId || config.websiteId === PLACEHOLDER) return null;

  const s = document.createElement('script');
  s.defer = true;
  s.src = config.scriptUrl;
  s.setAttribute('data-website-id', config.websiteId);
  if (config.domains) s.setAttribute('data-domains', config.domains);
  s.setAttribute('data-do-not-track', 'true');
  s.setAttribute('data-exclude-search', 'true');
  document.head.appendChild(s);

  const pendentes = [];
  const enviar = (nome, dados) => {
    if (!podeEnviar()) return;
    if (window.umami && typeof window.umami.track === 'function') {
      try { window.umami.track(nome, dados); } catch (e) { /* ignora */ }
    } else if (pendentes.length < 50) {
      pendentes.push([nome, dados]);
    }
  };
  s.addEventListener('load', () => { while (pendentes.length) enviar(...pendentes.shift()); });

  const minutos = (ms) => Math.max(1, Math.round((ms || 0) / 60000));

  return ({ tipo, dados }) => {
    switch (tipo) {
      case 'narrativa_escolhida':
        enviar('narrativa_escolhida', { narrativa: dados.narrativa });
        break;
      case 'fase_iniciada':
        enviar('fase_iniciada', { narrativa: dados.narrativa, fase: dados.fase });
        break;
      case 'tentativa_validacao':
        if (!dados.aprovado) {
          enviar('erro_validacao', { narrativa: dados.narrativa, fase: dados.fase, etapa: dados.etapa, tipo: dados.tipoErro });
        }
        break;
      case 'dica_usada':
        enviar('dica_usada', { narrativa: dados.narrativa, fase: dados.fase, numero: dados.numero });
        break;
      case 'fase_concluida':
        enviar('fase_concluida', {
          narrativa: dados.narrativa, fase: dados.fase, minutos: minutos(dados.tempoMs),
          tentativas: dados.tentativas, dicas: dados.dicas, estrelas: dados.estrelas
        });
        break;
      case 'jogo_concluido':
        enviar('jogo_concluido', { narrativa: dados.narrativa, minutos: minutos(dados.tempoMs) });
        break;
      default:
        break;
    }
  };
}
