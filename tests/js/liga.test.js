import { test } from 'node:test';
import assert from 'node:assert/strict';
import { simular, estrelasPorRodada, TAMANDUA, IPE, calendario } from '../../src/narrativa/liga.js';

test('calendário: cada time joga uma vez por rodada, 18 rodadas', () => {
  const cal = calendario();
  assert.equal(cal.length, 18);
  for (const r of cal) assert.equal(new Set(r.flat()).size, 10);
});

test('antes do jogo o Tamanduá está em último', () => {
  const { classificacao } = simular(6);
  assert.equal(classificacao.at(-1).id, TAMANDUA);
});

for (const estrelas of [1, 2, 3]) {
  test(`com ${estrelas} estrela(s) em todas as fases, Tamanduá e Ipê Roxo fazem a final`, () => {
    const fases = {};
    for (let f = 1; f <= 11; f++) fases[String(f).padStart(2, '0')] = { concluida: true, estrelas };
    const { classificacao } = simular(17, estrelasPorRodada(fases));
    const top2 = classificacao.slice(0, 2).map((l) => l.id).sort();
    assert.deepEqual(top2, [TAMANDUA, IPE].sort());
  });
}

test('o Tamanduá sobe ao longo da campanha', () => {
  const fases = {};
  let anterior = 10;
  for (let f = 1; f <= 11; f++) {
    fases[String(f).padStart(2, '0')] = { concluida: true, estrelas: 1 };
    const pos = simular(6 + f, estrelasPorRodada(fases)).classificacao.find((l) => l.id === TAMANDUA).pos;
    assert.ok(pos <= anterior, `rodada ${6 + f}: posição ${pos} pior que ${anterior}`);
    anterior = pos;
  }
});
