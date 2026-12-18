# Faxineiro de Dados

Um jogo para aprender limpeza de dados com pandas. O aluno escolhe uma de duas narrativas: a de **cientista de
dados do Tamanduá F.C.**, um clube de futebol amador em último lugar que volta a vencer à medida que suas
planilhas ficam limpas, ou a da **Kai, nova cientista de dados da Colônia Vega-3** (o mesmo universo do
[Normaliza Aí](https://andrebatista.dev.br/normaliza-ai/)), que precisa limpar dados de sensores, estoque,
estufa e enfermaria antes de uma tempestade solar. Nas duas, o aluno escreve **Python e pandas de verdade**,
e cada fase concluída rende figurinhas para um álbum retrô.

**Jogar:** https://andrebatista.dev.br/faxineiro-de-dados/

Funciona no navegador, sem instalação e sem cadastro. O Python roda dentro do próprio navegador. Basta passar o
link para a turma.

---

## O que o jogo é, e o que não é

**O Faxineiro de Dados é:**

- uma prática guiada de limpeza de dados com pandas: explorar, tratar ausentes, duplicatas, tipos, texto,
  categorias, valores impossíveis e colunas;
- um ambiente onde o aluno escreve código real (o mesmo pandas que ele usará no Jupyter ou no Colab), com
  feedback específico sobre o **resultado** do código, e não sobre o texto do código;
- um treino do raciocínio de limpeza: cada fase tem regras de negócio que explicam **por que** aquela limpeza
  importa para uma decisão (escalar um time, racionar suprimentos, escolher um abrigo);
- um complemento às suas aulas, para algumas aulas práticas, para o laboratório ou para atividade extraclasse.

**O Faxineiro de Dados não é:**

- um curso de Python: o jogo supõe que o aluno já sabe Python básico (variáveis, listas, dicionários, funções);
- um curso completo de pandas: `merge`/`join`, `groupby` e visualização de dados ficam de fora;
- um substituto do professor: o jogo dá dicas e explica erros, mas não discute métodos estatísticos com a
  profundidade de uma aula;
- uma ferramenta de avaliação formal: ainda não há registro do desempenho dos alunos para o professor
  (veja [Funcionalidades futuras](#funcionalidades-futuras)).

---

## Para quem e quanto tempo

- **Público:** estudantes de Ciência da Computação e de cursos superiores de TI (Sistemas de Informação,
  Engenharia de Software, Análise e Desenvolvimento de Sistemas, Ciência de Dados).
- **Pré-requisito:** Python básico. Não é preciso saber pandas.
- **Duração:** de 3 a 5 horas para as 12 fases de uma narrativa, dependendo da turma (veja a tabela abaixo).
- **Equipamento:** computador com navegador atualizado (Chrome, Edge, Firefox ou Safari recentes). Funciona em
  tablet; no celular, escrever código é desconfortável.
- **Idioma:** português.

---

## Conteúdo e objetivos de aprendizagem

As duas narrativas têm as **mesmas 12 fases**, com os mesmos conceitos e datasets diferentes. Quem terminou uma
pode jogar a outra como revisão.

| Fase | Conteúdo | Ao final, o aluno sabe... | Tempo estimado |
|---|---|---|---|
| 1 | Exploração | usar `head`, `shape`, `info`, `describe`, `value_counts` e `isna().sum()` para responder perguntas sobre um dataset antes de limpá-lo | 15 min |
| 2 | Exploração | resumir colunas numéricas e contar ausentes por coluna | 15 min |
| 3 | Valores ausentes | remover linhas sem informação essencial (`dropna(subset=...)`), preencher com a mediana (`fillna`) e converter a coluna de volta para inteiro | 20 min |
| 4 | Ausentes: decisão | escolher entre preencher com o valor anterior (`ffill`), marcar com uma coluna booleana ou remover, e justificar a escolha pelo uso dos dados | 20 min |
| 5 | Duplicatas | distinguir duplicatas exatas de duplicatas por subconjunto de colunas (`duplicated`, `drop_duplicates` com `subset` e `keep`) | 20 min |
| 6 | Tipos: números | converter números guardados como texto ("R$ 1.234,50", "1.315,4 kWh", "87%") com métodos `.str` e `astype` | 25 min |
| 7 | Tipos: datas | converter datas em formatos misturados com `pd.to_datetime`, um `format` exato por formato e `errors="coerce"`, juntando com `fillna` (e entender por que `format="mixed"` com `dayfirst=True` troca dia e mês em aaaa-mm-dd) | 20 min |
| 8 | Texto | padronizar maiúsculas e minúsculas e espaços (`str.strip`, `str.lower`, `str.replace` com regex) | 15 min |
| 9 | Categorias | unificar a mesma categoria escrita de várias formas (acentos, siglas, variações) com `replace`/`map` e `str.extract` | 25 min |
| 10 | Valores impossíveis | aplicar regras de negócio com filtros booleanos e `clip` (idade negativa, 37 gols num jogo, temperatura abaixo do zero absoluto) | 20 min |
| 11 | Colunas | renomear para `snake_case` e remover colunas inúteis ou redundantes (`rename`, `drop`) | 15 min |
| 12 | Desafio final | combinar tudo num dataset com todos os problemas misturados, sem roteiro passo a passo | 40 min |

**Fora do escopo:** `merge`/`join`, `groupby` e visualização de dados.

### Como é uma fase

1. **Abertura:** uma conversa curta entre os personagens mostra o problema e por que ele importa
   ("a planilha diz que enfrentamos 21 times; a Copa tem 10").
2. **Objetivo e regras de negócio:** o que precisa ser feito e as regras do domínio
   ("atletas do elenco têm entre 16 e 45 anos").
3. **Editor de código:** o aluno escreve pandas, clica em **Executar** (Ctrl+Enter) quantas vezes quiser e vê a
   saída, os erros (traduzidos para dicas em português, com a mensagem original do Python) e uma prévia do
   DataFrame. Os botões `df.info()`, `df.dtypes` e `describe()` ajudam a investigar.
4. **Validar** (Ctrl+Shift+Enter): o jogo confere o resultado e, se algo estiver errado, diz **o quê**, sem
   entregar o código ("ainda restam 4 linhas duplicadas considerando nome e data de nascimento";
   "a coluna data_jogo ainda é do tipo texto"; "você removeu 37 linhas, mas só 5 eram inválidas").
5. **Até 3 dicas progressivas**, a última quase uma explicação.
6. **Pacotinho de figurinhas:** cada fase concluída rende 2 figurinhas; quem conclui **sem dicas** ganha uma
   figurinha **brilhante** extra. O álbum de cada narrativa tem 36 espaços: as 24 figurinhas normais
   nas páginas 1 a 4 e as 12 brilhantes nas páginas 5 e 6.

---

## Como o jogo corrige as respostas

- **O resultado, nunca o texto do código.** O código do aluno deve deixar o resultado numa variável (em geral
  `df`). O jogo compara esse DataFrame com o esperado: colunas e sua ordem, tipos de dado, número de linhas e
  valores (com tolerância para números decimais). Em geral a ordem das linhas e o índice não importam.
  Soluções diferentes que chegam ao mesmo resultado são aceitas.
- **Tipos parecidos contam como iguais:** `int64` e `Int64` são "inteiro"; `datetime64[ns]` e
  `datetime64[us]` são "data". O jogo usa o pandas 3, em que colunas de texto têm o tipo `str`.
- **Feedback do mais estrutural ao mais fino:** colunas que faltam ou sobram, depois o problema específico da
  fase (duplicatas, ausentes, espaços, categorias fora da lista, valores fora da faixa), depois o tipo de cada
  coluna, depois o número de linhas e, por fim, quais colunas têm valores diferentes.
- **Fases de decisão (fase 4):** mais de uma resposta é defensável. O jogo aceita as alternativas válidas e
  comenta as consequências da escolha. Na narrativa do clube, repetir o peso da semana anterior é aceito; na
  enfermaria da Vega-3, repetir a frequência cardíaca anterior **não** é, porque inventa medições de uma
  paciente. A mesma técnica pode ser boa ou ruim conforme o domínio, e essa é a discussão.
- **Fases de exploração (1 e 2):** o aluno guarda cada resposta numa variável (por exemplo,
  `sem_posicao = df["posicao"].isna().sum()`).

### O dataset oculto (e por que ele existe)

Quando o código passa no dataset que o aluno vê, o jogo roda **o mesmo código** num **segundo dataset,
oculto**, com os mesmos tipos de problema em outras linhas, com outros valores e outro tamanho. Só conclui a
fase quem passa nos dois.

Isso pega soluções "chumbadas", como apagar a linha 17 porque se viu que ela estava duplicada, ou digitar
`sem_posicao = 5` depois de contar na tabela. Na primeira vez que isso acontece, o jogo explica a ideia ao
aluno: **limpeza de dados deve ser uma regra, não um remendo**. A mesma regra precisa funcionar nos dados do
mês que vem. Vale discutir isso com a turma: é exatamente o que acontece num pipeline de dados real.

---

## Sugestões de uso em aula

- **Introdução:** antes de apresentar o pandas, deixe a turma jogar as fases 1 e 2 com a documentação aberta.
  Elas mostram o vocabulário básico (`head`, `info`, `value_counts`, `isna`). Cerca de 30 minutos.
- **Prática:** um bloco por aula, por exemplo fases 3 a 5 (ausentes e duplicatas), 6 e 7 (tipos), 8 a 10
  (texto, categorias e valores impossíveis), 11 e 12 (colunas e desafio final).
- **Revisão:** quem terminou uma narrativa joga a outra, que tem os mesmos conceitos com dados novos. O desafio
  final (fase 12) sozinho também funciona como revisão antes da prova.
- **Em duplas:** um aluno lê as regras de negócio e investiga os dados (`value_counts`, `describe`); o outro
  escreve a limpeza. Revezem a cada fase.
- **Pausas para discussão** que costumam render:
  - por que preencher com a média apaga uma tendência (fase 4 do clube) e por que repetir o valor anterior é
    perigoso em dado clínico (fase 4 da Vega-3);
  - por que o pandas leu "1.315" como 1,315 (fase 6 do clube) e o que isso diz sobre confiar no `read_csv`
    sem olhar o resultado;
  - remover ou limitar (`clip`)? Quando um valor impossível é erro de digitação e quando é teto de medição
    (fase 10);
  - qual ocorrência manter numa duplicata (`keep`) e como a ordem do arquivo entra na regra (fase 5);
  - o dataset oculto: o que é uma regra de limpeza reaproveitável.
- **Desafio extra:** peça que o aluno escreva, em comentários no código, a regra de negócio que justifica cada
  linha da sua solução.

### Cuidados

- O progresso fica no navegador. Em computadores de laboratório compartilhados, outro aluno verá o jogo salvo;
  oriente a usar **Progresso e privacidade > Reiniciar** ao começar. Numa janela anônima, o progresso se perde
  ao fechá-la.
- Para continuar em outro computador, o aluno usa **Exportar progresso** (gera um código de texto) e depois
  **Importar progresso** no outro computador.
- O primeiro acesso baixa o Python e o pandas (cerca de 15 MB com as imagens da tela inicial). Num laboratório com muitos alunos e internet
  fraca, peça que abram o jogo alguns minutos antes. Nos acessos seguintes, os arquivos já estão no navegador.

---

## Como interpretar o progresso dos alunos

Enquanto não há painel do professor, o acompanhamento é feito com o próprio aluno:

- **Mapa da campanha:** mostra as fases concluídas e as estrelas de cada uma. Uma fase só libera a seguinte
  depois de concluída.
- **Qualidade da limpeza:** cada fase vale até 100 pontos. Cada dica tira 15 e cada validação que falhou tira 5
  (no máximo 8 contam). Erros ao clicar em **Executar** não contam: experimentar é incentivado. 90 pontos ou mais
  valem 3 estrelas; 65 ou mais, 2; abaixo disso, 1. O tempo é registrado, mas não entra na nota.
- **Álbum:** figurinhas brilhantes indicam fases concluídas sem dicas.
- **Código de progresso:** o aluno pode enviar o código de **Exportar progresso**. Para ver o mapa dele, abra o
  jogo numa **janela anônima** (para não substituir o seu progresso) e use **Importar progresso**.
- **Como ler os números:**
  - muitas validações numa fase de tipos (6 e 7) costumam indicar que o aluno converte sem olhar o resultado
    com `info()` ou `dtypes`;
  - falhas só no dataset oculto indicam solução chumbada ou uma regra incompleta (por exemplo, um dicionário de
    categorias que não cobre todas as variações);
  - dicas usadas não são ruins: a terceira dica de cada fase é quase uma explicação, útil para quem travou.
    Vale combinar com a turma quando usá-las.

---

## Privacidade

- O jogo não tem cadastro: não pede nome, e-mail, idade nem senha.
- O progresso e o código do aluno ficam só no navegador. O Python roda no próprio navegador; nenhum código é
  enviado a servidor algum.
- Estatísticas de uso (quantas pessoas jogam, fases concluídas, tempo, dicas, tipos de erro) só são enviadas se a
  pessoa aceitar no aviso da primeira visita. Elas vão para um servidor do próprio autor (Umami), sem cookies e
  sem guardar o endereço IP. O código digitado nunca é enviado.
- Na janela **Progresso e privacidade**, o aluno pode mudar essa escolha, baixar e apagar os próprios dados.
- Detalhes na [política de privacidade](https://andrebatista.dev.br/faxineiro-de-dados/legal/privacidade.pt-BR.html).

## Requisitos

- Navegador moderno com WebAssembly e Web Workers (Chrome, Edge, Firefox ou Safari dos últimos anos).
- **Primeiro acesso mais pesado:** cerca de 15 MB: o Python e o pandas compilados para o navegador (Pyodide,
  ~14 MB) e as imagens da tela inicial (~0,6 MB). Numa conexão de 10 Mbit/s, de 15 a 25 segundos até o motor
  ficar pronto; numa conexão rápida, menos de 10 segundos. O download começa já na tela de título, enquanto o
  aluno escolhe a narrativa. As outras imagens (cerca de 4 MB no total) são baixadas aos poucos, conforme as
  telas abrem. Nos acessos seguintes, tudo vem do cache do navegador e o motor fica pronto em poucos segundos.
- Algumas centenas de MB de memória livre no navegador (computadores de laboratório com 4 GB de RAM dão conta).

## Limitações

- O jogo usa o pandas 3, que roda no navegador com o Pyodide. Algumas mensagens de erro e o tipo das colunas de
  texto (`str` em vez de `object`) podem diferir de versões antigas do pandas que o aluno tenha no computador.
- Só a biblioteca padrão do Python, o NumPy e o pandas estão disponíveis (sem `matplotlib`, `scikit-learn` etc.).
- Cada execução tem limite de 10 segundos. Um laço infinito é interrompido e o motor é reiniciado (o código
  continua no editor).
- Como não há servidor, as respostas esperadas das fases são baixadas pelo navegador. Um aluno que souber usar
  as ferramentas de desenvolvedor pode encontrá-las. Isso é aceitável num jogo formativo, mas impede o uso do
  jogo como prova.
- O progresso fica só no navegador usado (veja Cuidados).
- Por enquanto, só em português.

---

## Funcionalidades futuras

- **Painel do professor:** turmas com código de acesso, acompanhamento por aluno e por fase, os erros mais
  frequentes da turma e exportação de relatório. O jogo já registra os eventos necessários numa camada própria.
- **Versão em inglês**, com seletor de idioma (todos os textos já estão em arquivos de idioma).
- **Liga da turma:** outro jogo, em que cada aluno é o cientista de dados de um clube num campeonato e a
  qualidade da limpeza influencia os resultados. O cálculo de qualidade deste jogo já foi pensado para ser
  reaproveitado.

---

## Licença

Código aberto sob a [licença MIT](LICENSE). Você pode usar, copiar, modificar e distribuir, inclusive em outras
instituições, mantendo o aviso de copyright.

O **conteúdo** (histórias, textos das fases, datasets e arte) está sob a licença
[Creative Commons Atribuição-NãoComercial 4.0 Internacional (CC BY-NC 4.0)](LICENSE-CONTEUDO.md): você pode
copiar, adaptar e redistribuir em aulas e materiais didáticos, dando o crédito e sem fins comerciais.

## Como citar

Se usar o Faxineiro de Dados em aulas, materiais ou trabalhos, cite o repositório:

**ABNT (NBR 6023):**

BATISTA, André Luiz França. **Faxineiro de Dados**: jogo educacional para o ensino de limpeza de dados com
pandas. Ituiutaba, 2026. Software. Disponível em: https://github.com/andreluizfrancabatista/faxineiro-de-dados.
Acesso em: dia mês ano.

**BibTeX:**

```bibtex
@software{batista2026faxineiro,
  author  = {Batista, André Luiz França},
  title   = {{Faxineiro de Dados}: jogo educacional para o ensino de limpeza de dados com pandas},
  year    = {2026},
  url     = {https://github.com/andreluizfrancabatista/faxineiro-de-dados},
  license = {MIT}
}
```

---

## Créditos

<sub>Desenvolvido por André Luiz França Batista, professor do Instituto Federal do Triângulo Mineiro (IFTM),
campus Ituiutaba, como projeto pessoal. É o terceiro jogo de uma série; os anteriores são o
[SQL Planet](https://andrebatista.dev.br/sql-planet/) e o [Normaliza Aí](https://andrebatista.dev.br/normaliza-ai/).
Python e pandas no navegador com o [Pyodide](https://pyodide.org); editor [CodeMirror](https://codemirror.net).
Fontes: Oswald, Atkinson Hyperlegible e JetBrains Mono (SIL Open Font License; textos das licenças em
`public/fonts/`). Todos os dados, clubes, cidades e pessoas são fictícios. Arte gerada com inteligência
artificial e código escrito com o apoio do Claude, sob especificação e revisão do autor. Lista completa de
componentes de terceiros: [TERCEIROS.md](TERCEIROS.md).
Documentação técnica para desenvolvimento: [README-DEV.md](README-DEV.md).</sub>
