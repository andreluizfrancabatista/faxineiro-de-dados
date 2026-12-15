/*
 * Faxineiro de Dados - configuração do Umami (estatísticas de acesso).
 *
 * 1. No painel do Umami (https://stats.andrebatista.dev.br), crie um site
 *    "Faxineiro de Dados" com o domínio andrebatista.dev.br.
 * 2. Copie o "Website ID" e cole abaixo, no lugar de COLOQUE-AQUI-O-WEBSITE-ID.
 * 3. Faça commit, push e, na VPS, git pull + docker compose up -d --build.
 *
 * Enquanto o placeholder estiver aqui, nada é carregado nem enviado.
 */
export const CONFIG_UMAMI = {
  websiteId: 'ff50d4dd-107b-4ac4-9d25-e91da4a67860',
  scriptUrl: 'https://stats.andrebatista.dev.br/script.js',
  // só conta acessos vindos deste domínio (testes locais não entram nas estatísticas)
  domains: 'andrebatista.dev.br'
};
