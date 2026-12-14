/*
 * Faxineiro de Dados - painel da Colônia Vega-3.
 * Quatro indicadores (0 a 100) que sobem a cada fase concluída; as estrelas
 * da fase dão um pequeno bônus. Termina sempre com a colônia a salvo.
 */
export const INDICADORES = ['oxigenio', 'energia', 'suprimentos', 'moral'];
const INICIO = { oxigenio: 38, energia: 30, suprimentos: 25, moral: 30 };

// quanto cada fase ajuda cada indicador (fase -> indicador principal)
const FOCO = { 1: 'oxigenio', 2: 'suprimentos', 3: 'suprimentos', 4: 'moral', 5: 'suprimentos', 6: 'energia',
  7: 'energia', 8: 'suprimentos', 9: 'oxigenio', 10: 'oxigenio', 11: 'energia', 12: 'moral' };

export function painel(fasesProgresso) {
  const v = { ...INICIO };
  for (const [num, f] of Object.entries(fasesProgresso || {})) {
    if (!f.concluida) continue;
    const foco = FOCO[Number(num)];
    for (const k of INDICADORES) v[k] += k === foco ? 8 + 2 * f.estrelas : 3;
  }
  for (const k of INDICADORES) v[k] = Math.min(100, v[k]);
  return v;
}
