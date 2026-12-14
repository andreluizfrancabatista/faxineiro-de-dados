import { test } from 'node:test';
import assert from 'node:assert/strict';
import { calcularQualidade } from '../../src/qualidade/qualidade.js';

test('sem dicas e sem erros: 100 pontos, 3 estrelas, brilhante', () => {
  const r = calcularQualidade({ aprovado: true, tentativasFalhas: 0, dicasUsadas: 0 });
  assert.equal(r.pontos, 100); assert.equal(r.estrelas, 3); assert.equal(r.brilhante, true);
});

test('dicas tiram a brilhante e pontos', () => {
  const r = calcularQualidade({ aprovado: true, tentativasFalhas: 1, dicasUsadas: 1 });
  assert.equal(r.pontos, 80); assert.equal(r.estrelas, 2); assert.equal(r.brilhante, false);
});

test('mínimo de 10 pontos e 1 estrela para quem foi aprovado', () => {
  const r = calcularQualidade({ aprovado: true, tentativasFalhas: 50, dicasUsadas: 3 });
  assert.equal(r.pontos, 15); assert.equal(r.estrelas, 1);
  assert.equal(calcularQualidade({ aprovado: true, tentativasFalhas: 8, dicasUsadas: 5 }).pontos, 10);
});

test('não aprovado: zero', () => {
  const r = calcularQualidade({ aprovado: false, dicasUsadas: 0 });
  assert.equal(r.pontos, 0); assert.equal(r.estrelas, 0); assert.equal(r.brilhante, false);
});
