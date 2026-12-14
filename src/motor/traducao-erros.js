/*
 * Faxineiro de Dados - traduz os erros mais comuns do Python/pandas em dicas
 * em português. A mensagem original continua visível na tela.
 *
 * traduzirErro({ tipo, mensagem }, { arquivo }) -> { chave, params }
 * As frases ficam em public/i18n/pt-BR.json, seção "erros".
 * Para tratar um erro novo, acrescente uma regra em REGRAS (a primeira que casar vence).
 */
const REGRAS = [
  { tipo: 'NameError', re: /name 'pd' is not defined/, chave: 'erros.NameError_pd' },
  { tipo: 'NameError', re: /name '([^']+)' is not defined/, chave: 'erros.NameError', params: (m) => ({ nome: m[1] }) },
  { tipo: 'KeyError', re: /^(.*)$/s, chave: 'erros.KeyError', params: (m) => ({ chave: m[1] }) },
  { tipo: 'AttributeError', re: /Can only use \.str accessor/, chave: 'erros.AttributeError_str_accessor' },
  { tipo: 'AttributeError', re: /'Series' object has no attribute '(strip|lower|upper|replace|split|title|startswith|endswith|contains|normalize|lstrip|rstrip)'/, chave: 'erros.AttributeError_str', params: (m) => ({ metodo: m[1] }) },
  { tipo: 'AttributeError', re: /has no attribute '([^']+)'/, chave: 'erros.AttributeError', params: (m) => ({ atributo: m[1] }) },
  { tipo: 'IntCastingNaNError', re: /.*/, chave: 'erros.ValueError_int_nan' },
  { tipo: 'ValueError', re: /Cannot convert non-finite values|cannot convert float NaN to integer/i, chave: 'erros.ValueError_int_nan' },
  { tipo: 'ValueError', re: /could not convert string to float: '([^']*)'/, chave: 'erros.ValueError_float', params: (m) => ({ valor: m[1] }) },
  { tipo: 'ValueError', re: /invalid literal for int\(\) with base 10: '([^']*)'/, chave: 'erros.ValueError_float', params: (m) => ({ valor: m[1] }) },
  { tipo: 'ValueError', re: /Unable to parse string "([^"]*)"/, chave: 'erros.ValueError_float', params: (m) => ({ valor: m[1] }) },
  { tipo: 'ValueError', re: /time data|doesn't match format|Unknown datetime string|parse/i, chave: 'erros.ValueError_data' },
  { tipo: 'DateParseError', re: /.*/, chave: 'erros.ValueError_data' },
  { tipo: 'OutOfBoundsDatetime', re: /.*/, chave: 'erros.ValueError_data' },
  { tipo: 'TypeError', re: /'[<>]=?' not supported between instances of 'str' and '(int|float)'|unsupported operand type\(s\).*'str'|can only concatenate str/i, chave: 'erros.TypeError_str_int' },
  { tipo: 'TypeError', re: /.*/, chave: 'erros.TypeError' },
  { tipo: 'SyntaxError', re: /.*/, chave: 'erros.SyntaxError' },
  { tipo: 'IndentationError', re: /.*/, chave: 'erros.IndentationError' },
  { tipo: 'TabError', re: /.*/, chave: 'erros.IndentationError' },
  { tipo: 'FileNotFoundError', re: /.*/, chave: 'erros.FileNotFoundError' },
  { tipo: 'ParserError', re: /.*/, chave: 'erros.ParserError' },
  { tipo: 'MemoryError', re: /.*/, chave: 'erros.MemoryError' },
];

export function traduzirErro(erro, contexto = {}) {
  if (!erro) return null;
  for (const r of REGRAS) {
    if (r.tipo !== erro.tipo) continue;
    const m = String(erro.mensagem || '').match(r.re);
    if (m) return { chave: r.chave, params: { ...contexto, ...(r.params ? r.params(m) : {}) } };
  }
  return { chave: 'erros.generico', params: contexto };
}
