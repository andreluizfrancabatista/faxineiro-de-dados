/*
 * Faxineiro de Dados - campanha do Tamanduá F.C. na Copa do Planalto.
 *
 * 10 clubes fictícios, turno e returno (18 rodadas). O jogo começa depois da
 * rodada 6 (Tamanduá em último). Cada fase concluída = uma rodada (7 a 17),
 * sempre com vitória do Tamanduá; as estrelas da fase definem o placar.
 * A fase 12 é a GRANDE FINAL contra o Ipê Roxo (líder), também sempre vencida.
 *
 * Os outros jogos são sorteados com semente fixa: a tabela é a mesma para
 * todo mundo, só o saldo de gols do Tamanduá muda com a qualidade.
 * tests/js/liga.test.js garante que o Tamanduá chega à final em qualquer caso.
 */
export const TIMES = 10;
export const TAMANDUA = 0;
export const IPE = 1;
export const RODADA_INICIAL = 6;

// força de cada time (índice = posição em liga.times no i18n)
const FORCA = [0, 0.85, 0.55, 0.5, 0.45, 0.4, 0.4, 0.35, 0.3, 0.3];

function prng(semente) {
  let s = semente >>> 0;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Tabela de jogos (método do círculo): rodada -> lista de [mandante, visitante]. */
export function calendario() {
  const ids = [...Array(TIMES).keys()];
  const rodadas = [];
  for (let r = 0; r < TIMES - 1; r++) {
    const jogos = [];
    for (let i = 0; i < TIMES / 2; i++) {
      const a = ids[i], b = ids[TIMES - 1 - i];
      jogos.push(r % 2 ? [b, a] : [a, b]);
    }
    rodadas.push(jogos);
    ids.splice(1, 0, ids.pop());
  }
  return [...rodadas, ...rodadas.map((js) => js.map(([a, b]) => [b, a]))];
}

function placarSorteado(rnd, fa, fb) {
  const ga = Math.floor(rnd() * 3 + fa * 2.2 * rnd());
  const gb = Math.floor(rnd() * 3 + fb * 2.2 * rnd());
  return [ga, gb];
}

/** Placar do Tamanduá numa rodada jogada antes do início do jogo (fase ruim). */
const ANTES = [[0, 2], [1, 1], [0, 3], [2, 2], [0, 1], [1, 2]];

/** Placar da vitória do Tamanduá conforme as estrelas da fase (1 a 3). */
export function placarVitoria(estrelas, rodada) {
  const op = [[1, 0], [2, 1]];
  const dois = [[2, 0], [3, 1]];
  const tres = [[3, 0], [4, 1], [5, 2]];
  const lista = estrelas >= 3 ? tres : estrelas === 2 ? dois : op;
  return lista[rodada % lista.length];
}

/**
 * Calcula a classificação depois de `ultimaRodada` rodadas.
 * estrelasPorRodada: { 7: 3, 8: 1, ... } (rodadas do Tamanduá já disputadas no jogo).
 */
export function simular(ultimaRodada, estrelasPorRodada = {}) {
  const cal = calendario();
  const rnd = prng(2026);
  const tab = [...Array(TIMES).keys()].map((id) => ({ id, j: 0, v: 0, e: 0, d: 0, gp: 0, gc: 0, p: 0 }));
  const resultados = [];
  for (let r = 0; r < cal.length; r++) {
    const rodada = r + 1;
    const jogos = [];
    for (const [a, b] of cal[r]) {
      let [ga, gb] = placarSorteado(rnd, FORCA[a], FORCA[b]);
      const temTamandua = a === TAMANDUA || b === TAMANDUA;
      if (temTamandua) {
        let [gt, go] = rodada <= RODADA_INICIAL ? ANTES[r] : placarVitoria(estrelasPorRodada[rodada] || 1, rodada);
        if (a === TAMANDUA) { ga = gt; gb = go; } else { ga = go; gb = gt; }
      } else if (rodada > RODADA_INICIAL && (a === IPE || b === IPE)) {
        // o Ipê Roxo segue forte: não perde no returno (é o rival da final)
        if (a === IPE && ga < gb) [ga, gb] = [gb, ga];
        if (b === IPE && gb < ga) [ga, gb] = [gb, ga];
      }
      jogos.push({ mandante: a, visitante: b, gm: ga, gv: gb });
      if (rodada > ultimaRodada) continue;
      for (const [t, gp, gc] of [[a, ga, gb], [b, gb, ga]]) {
        const l = tab[t];
        l.j++; l.gp += gp; l.gc += gc;
        if (gp > gc) { l.v++; l.p += 3; } else if (gp === gc) { l.e++; l.p += 1; } else l.d++;
      }
    }
    resultados.push(jogos);
  }
  const ordem = [...tab].sort((x, y) => y.p - x.p || y.v - x.v || (y.gp - y.gc) - (x.gp - x.gc) || y.gp - x.gp || x.id - y.id);
  return { classificacao: ordem.map((l, i) => ({ ...l, pos: i + 1, saldo: l.gp - l.gc })), resultados };
}

/** Rodada da liga que corresponde a uma fase (1..11). A fase 12 é a final. */
export function rodadaDaFase(numFase) { return RODADA_INICIAL + numFase; }

/** Placar da final conforme as estrelas: 1 -> pênaltis, 2 -> 2x1, 3 -> 3x1. */
export function placarFinal(estrelas) {
  if (estrelas >= 3) return { gt: 3, go: 1 };
  if (estrelas === 2) return { gt: 2, go: 1 };
  return { gt: 2, go: 2, penaltis: [5, 4] };
}

export function estrelasPorRodada(fasesProgresso) {
  const out = {};
  for (const [num, f] of Object.entries(fasesProgresso || {})) {
    const n = Number(num);
    if (f.concluida && n <= 11) out[rodadaDaFase(n)] = f.estrelas;
  }
  return out;
}
