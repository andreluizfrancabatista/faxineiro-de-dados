/*
 * Faxineiro de Dados - QUALIDADE DA LIMPEZA (pontuação de uma fase).
 *
 * Módulo isolado e sem dependências, pensado para ser reaproveitado no jogo
 * futuro "Liga da turma" (cada aluno é o cientista de dados de um clube, e a
 * qualidade da limpeza influencia o desempenho do time).
 *
 * CONTRATO
 *   calcularQualidade(entrada) -> resultado
 *
 *   entrada = {
 *     aprovado: boolean,          // passou nos datasets visível E oculto
 *     tentativasFalhas: number,   // validações que falharam antes da aprovação
 *     dicasUsadas: number,        // 0 a 3
 *     dicasDisponiveis?: number,  // padrão 3
 *     tempoSegundos?: number      // registrado, mas NÃO entra na nota (ritmos diferentes não são punidos)
 *   }
 *
 *   resultado = {
 *     versao: 1,
 *     pontos: 0..100,             // 0 se não aprovado
 *     estrelas: 0..3,             // 0 se não aprovado; 1..3 se aprovado
 *     brilhante: boolean,         // aprovado sem nenhuma dica
 *     componentes: { base, penalidadeDicas, penalidadeTentativas }
 *   }
 *
 * REGRAS (versão 1)
 *   base 100; -15 por dica; -5 por validação que falhou (no máximo 8 contam);
 *   mínimo de 10 pontos para quem foi aprovado.
 *   Estrelas: >= 90 -> 3; >= 65 -> 2; senão 1.
 *   Erros de execução (ao clicar em Executar) não contam: experimentar é bom.
 *
 * Se mudar as regras, aumente VERSAO_QUALIDADE: o progresso salvo guarda a
 * versão usada em cada fase.
 */
export const VERSAO_QUALIDADE = 1;

export const PESOS = Object.freeze({
  base: 100, porDica: 15, porTentativa: 5, maxTentativasContadas: 8, minimoAprovado: 10,
  tresEstrelas: 90, duasEstrelas: 65
});

export function calcularQualidade({ aprovado, tentativasFalhas = 0, dicasUsadas = 0 } = {}) {
  const penalidadeDicas = PESOS.porDica * Math.max(0, dicasUsadas);
  const penalidadeTentativas = PESOS.porTentativa * Math.min(PESOS.maxTentativasContadas, Math.max(0, tentativasFalhas));
  if (!aprovado) {
    return { versao: VERSAO_QUALIDADE, pontos: 0, estrelas: 0, brilhante: false,
      componentes: { base: PESOS.base, penalidadeDicas, penalidadeTentativas } };
  }
  const pontos = Math.max(PESOS.minimoAprovado, PESOS.base - penalidadeDicas - penalidadeTentativas);
  const estrelas = pontos >= PESOS.tresEstrelas ? 3 : pontos >= PESOS.duasEstrelas ? 2 : 1;
  return {
    versao: VERSAO_QUALIDADE, pontos, estrelas, brilhante: dicasUsadas === 0,
    componentes: { base: PESOS.base, penalidadeDicas, penalidadeTentativas }
  };
}
