import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { traduzirErro } from '../../src/motor/traducao-erros.js';

const raiz = new URL('../../', import.meta.url);
const pt = JSON.parse(readFileSync(new URL('public/i18n/pt-BR.json', raiz)));
const buscar = (k) => k.split('.').reduce((o, p) => o?.[p], pt);

test('todas as chaves de erro usadas na tradução existem no pt-BR.json', () => {
  const src = readFileSync(new URL('src/motor/traducao-erros.js', raiz), 'utf8');
  for (const [, chave] of src.matchAll(/chave: '([^']+)'/g)) assert.equal(typeof buscar(chave), 'string', chave);
});

test('todas as chaves t("...") do código existem no pt-BR.json', () => {
  const arquivos = [];
  const varrer = (dir) => {
    for (const e of readdirSync(dir, { withFileTypes: true })) {
      const p = new URL(e.name + (e.isDirectory() ? '/' : ''), dir);
      if (e.isDirectory()) varrer(p); else if (e.name.endsWith('.js')) arquivos.push(p);
    }
  };
  varrer(new URL('src/', raiz));
  for (const a of arquivos) {
    const src = readFileSync(a, 'utf8');
    for (const [, chave] of src.matchAll(/\bt\('([a-zA-Z0-9_.]+)'/g)) {
      assert.equal(typeof buscar(chave), 'string', `${a.pathname}: ${chave}`);
    }
  }
});

test('nenhum travessão nos textos', () => {
  assert.ok(!JSON.stringify(pt).includes('—'));
});

test('tradução de erros comuns', () => {
  assert.equal(traduzirErro({ tipo: 'NameError', mensagem: "name 'pd' is not defined" }).chave, 'erros.NameError_pd');
  const e = traduzirErro({ tipo: 'ValueError', mensagem: "could not convert string to float: 'R$ 30,00'" });
  assert.equal(e.chave, 'erros.ValueError_float'); assert.equal(e.params.valor, 'R$ 30,00');
  assert.equal(traduzirErro({ tipo: 'AttributeError', mensagem: "'Series' object has no attribute 'strip'" }).params.metodo, 'strip');
  assert.equal(traduzirErro({ tipo: 'Xyz', mensagem: '' }).chave, 'erros.generico');
});

test('figurinhas numeradas 1..36 na ordem em que aparecem nas páginas do álbum', () => {
  const ind = JSON.parse(readFileSync(new URL('public/fases/indice.json', raiz)));
  for (const n of ind.narrativas) {
    const porId = Object.fromEntries(n.figurinhas.map((f) => [f.id, f.numero]));
    const ordem = n.paginas.flat().map((id) => porId[id]);
    assert.deepEqual(ordem, Array.from({ length: n.figurinhas.length }, (_, i) => i + 1));
  }
});

test('toda imagem citada no código e no índice existe em public/', () => {
  const arquivos = ['src/ui/componentes.js', 'src/ui/telas.js', 'src/ui/tela-resultado.js', 'src/css/estilo.css',
    'index.html', 'public/fases/indice.json', 'public/legal/legal.css'];
  for (const a of arquivos) {
    const txt = readFileSync(new URL(a, raiz), 'utf8');
    for (const [m] of txt.matchAll(/assets\/[A-Za-z0-9_/.-]+\.(png|webp|jpg)/g)) {
      assert.ok(existsSync(new URL('public/' + m, raiz)), `${a}: ${m}`);
    }
  }
});
