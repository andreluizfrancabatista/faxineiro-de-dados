/*
 * Faxineiro de Dados - editor de código (CodeMirror 6).
 * Destaque de Python, numeração de linhas, histórico, autocompletar básico
 * (métodos do pandas + colunas do CSV da fase) e atalhos:
 *   Ctrl/Cmd+Enter        executar
 *   Ctrl/Cmd+Shift+Enter  validar
 */
import { EditorState } from '@codemirror/state';
import {
  EditorView, keymap, lineNumbers, highlightActiveLine, highlightActiveLineGutter, drawSelection
} from '@codemirror/view';
import { defaultKeymap, history, historyKeymap, indentWithTab } from '@codemirror/commands';
import { python, pythonLanguage } from '@codemirror/lang-python';
import { syntaxHighlighting, defaultHighlightStyle, indentUnit, bracketMatching } from '@codemirror/language';
import { autocompletion, closeBrackets, closeBracketsKeymap, completionKeymap } from '@codemirror/autocomplete';

const PANDAS = [
  // DataFrame / Series
  'head', 'tail', 'shape', 'info', 'describe', 'dtypes', 'columns', 'index', 'value_counts', 'unique', 'nunique',
  'isna', 'notna', 'isnull', 'notnull', 'sum', 'mean', 'median', 'mode', 'min', 'max', 'count', 'std',
  'dropna', 'fillna', 'ffill', 'bfill', 'duplicated', 'drop_duplicates', 'drop', 'rename', 'astype', 'copy',
  'replace', 'map', 'apply', 'clip', 'between', 'isin', 'query', 'loc', 'iloc', 'sort_values', 'reset_index',
  'idxmax', 'idxmin', 'any', 'all', 'where', 'mask', 'to_frame', 'tolist', 'str', 'dt',
  // .str
  'strip', 'lstrip', 'rstrip', 'lower', 'upper', 'title', 'capitalize', 'contains', 'startswith', 'endswith',
  'split', 'extract', 'normalize', 'encode', 'decode', 'len', 'zfill', 'slice',
  // pd.
  'read_csv', 'to_datetime', 'to_numeric', 'DataFrame', 'Series', 'NA', 'NaT', 'isna',
  // parâmetros comuns
  'subset=', 'keep=', 'inplace=', 'errors=', 'dayfirst=', 'format=', 'regex=', 'columns=', 'dtype=',
  'decimal=', 'thousands=', 'sep=', 'how=', 'axis=', 'ascending=',
  // formatos de data mais comuns (um format exato por formato; veja a fase 7)
  'format="%Y-%m-%d"', 'format="%d/%m/%Y"'
];

function fonteCompletar(colunas, variaveis) {
  return (ctx) => {
    const aspas = ctx.matchBefore(/["'][^"'\n]*/);
    if (aspas) {
      const prefixo = aspas.text.slice(1);
      return {
        from: aspas.from + 1,
        options: colunas.filter((c) => c.startsWith(prefixo)).map((c) => ({ label: c, type: 'property', detail: 'coluna' }))
      };
    }
    const palavra = ctx.matchBefore(/[\w=]+/);
    if (!palavra || (palavra.from === palavra.to && !ctx.explicit)) return null;
    const depoisDoPonto = ctx.state.sliceDoc(palavra.from - 1, palavra.from) === '.';
    const opcoes = depoisDoPonto
      ? PANDAS.map((p) => ({ label: p, type: p.endsWith('=') ? 'variable' : 'method' }))
      : [...variaveis.map((v) => ({ label: v, type: 'variable' })),
        ...PANDAS.filter((p) => p.endsWith('=')).map((p) => ({ label: p, type: 'variable' }))];
    return { from: palavra.from, options: opcoes, validFor: /^[\w=]*$/ };
  };
}

export function criarEditor(pai, { codigo, colunas = [], variaveis = ['df', 'pd'], aoMudar, aoExecutar, aoValidar, rotulo }) {
  const atalhos = keymap.of([
    { key: 'Mod-Enter', run: () => { aoExecutar(); return true; } },
    { key: 'Mod-Shift-Enter', run: () => { aoValidar(); return true; } },
    ...closeBracketsKeymap, ...completionKeymap, ...historyKeymap, indentWithTab, ...defaultKeymap
  ]);
  const view = new EditorView({
    parent: pai,
    state: EditorState.create({
      doc: codigo,
      extensions: [
        lineNumbers(), highlightActiveLineGutter(), highlightActiveLine(), drawSelection(), history(),
        bracketMatching(), closeBrackets(), indentUnit.of('    '),
        python(), syntaxHighlighting(defaultHighlightStyle, { fallback: true }),
        pythonLanguage.data.of({ autocomplete: fonteCompletar(colunas, variaveis) }),
        autocompletion({ activateOnTyping: true }),
        atalhos,
        EditorView.lineWrapping,
        EditorView.contentAttributes.of({ 'aria-label': rotulo || 'editor', spellcheck: 'false', autocapitalize: 'off' }),
        EditorView.updateListener.of((u) => { if (u.docChanged && aoMudar) aoMudar(u.state.doc.toString()); })
      ]
    })
  });
  return {
    view,
    valor: () => view.state.doc.toString(),
    definir: (txt) => view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: txt } }),
    focar: () => view.focus(),
    destruir: () => view.destroy()
  };
}
