# Compilador da Linguagem Simplificada

Projeto da disciplina de Compiladores (UFAPE), em Python puro e sem dependências
externas.

- **1ª VA**: analisador léxico (autômato finito escrito à mão) e analisador
  sintático **descendente preditivo com tabela M** (não recursivo, com pilha) e
  **tabela de símbolos** com escopos aninhados.
- **2ª VA**: as próximas fases entram em `Compiler.compile` e partem da árvore
  sintática e da tabela de símbolos que já são geradas.

A gramática está em [docs/gramatica.md](docs/gramatica.md), que é a versão
corrigida do PDF. Os conjuntos FIRST/FOLLOW e a tabela M estão em
[docs/tabelas.md](docs/tabelas.md).

**Idioma:** o código do compilador é em inglês. Ficam em português a linguagem
compilada (palavras reservadas), os não-terminais da gramática e as mensagens
mostradas ao usuário.

## Estrutura

```
compilador_projeto/
├── lexical/
│   ├── chars.py         # classificação de caracteres (letra, dígito, espaço)
│   ├── errors.py        # LexicalError (com linha e coluna)
│   ├── tokens.py        # TokenType, Token, palavras reservadas e símbolos
│   └── analyzer.py      # autômato finito (LexicalAnalyzer)
├── syntax/
│   ├── grammar.py       # gramática em BNF pura (fonte de verdade)
│   ├── sets.py          # FIRST, FOLLOW e tabela M (+ detecção de conflitos LL(1))
│   ├── parser.py        # SyntaxAnalyzer: algoritmo preditivo com pilha
│   ├── tree.py          # nós da árvore sintática
│   ├── errors.py        # SyntacticError
│   └── report.py        # gera docs/tabelas.md
├── symbols/
│   ├── table.py         # SymbolTable, Scope, Symbol e Kind (categoria)
│   ├── builder.py       # SymbolTableBuilder: preenche a tabela percorrendo a árvore
│   └── errors.py        # SymbolError (redeclaração, não declarado)
├── compiler.py          # Compiler: orquestra léxico -> sintático -> tabela de símbolos
├── main.py              # linha de comando
├── docs/                # gramática corrigida e tabelas geradas
├── examples/            # programas .sa
└── tests/               # testes automatizados (unittest)
```

| Diagrama do projeto | Código |
|---|---|
| `Compiler` | `compiler.Compiler` |
| `LexicalAnalyzer.extractTokens` | `lexical.LexicalAnalyzer.extract_tokens` / `next_token` |
| First, Follow e tabela M | `syntax/sets.py`, calculados a partir da gramática |
| `SyntaxAnalyzer.verify` | `syntax.SyntaxAnalyzer.verify` |
| `SymbolTable` | `symbols.SymbolTable`, preenchida por `symbols.SymbolTableBuilder` |

## Como usar

Requer Python 3.10 ou superior.

```bash
python main.py examples/modelo.sa              # valida o programa
python main.py examples/modelo_erro.sa         # mostra os erros sintáticos
python main.py --tokens examples/modelo.sa     # lista os tokens
python main.py --tree examples/modelo.sa       # mostra a árvore sintática
python main.py --symbols examples/modelo.sa    # mostra a tabela de símbolos
python main.py examples/erros_simbolos.sa      # redeclarações e não declarados
python main.py --steps examples/modelo.sa      # simulação: pilha | entrada | ação
```

Códigos de saída: `0` para programa válido, `1` para erro léxico, sintático ou
da tabela de símbolos e
`2` quando o arquivo não pode ser lido.

```
$ python main.py examples/modelo_erro.sa
3 erro(s) sintático(s):
  Erro sintático (linha 1, coluna 16): esperado ';', encontrado '-'
  Erro sintático (linha 5, coluna 3): esperado ';', encontrado 'se'
  Erro sintático (linha 6, coluna 5): esperado 'inicio', encontrado 'escreva'
```

Se houver erros léxicos, eles são todos listados e a análise sintática não roda,
porque ela só geraria erros em cascata. Pelo mesmo motivo, a tabela de símbolos
só é montada quando não há erros sintáticos.

Para regenerar as tabelas depois de mudar a gramática:

```bash
python -m syntax.report > docs/tabelas.md
```

### Uso como biblioteca

```python
from compiler import Compiler

r = Compiler().compile("programa P; var x: inteiro; inicio x := 1; fim.")
print(r.success)   # True
print(r.tree)      # árvore sintática
print(r.symbol_table)  # tabela de símbolos
for s in r.symbol_table:
    print(s.scope.path, s.name, s.kind.value, s.type, s.uses)
```

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes do sintático incluem:
- uma comparação dos FIRST/FOLLOW calculados com a tabela do PDF da gramática;
- a prova de que a tabela M não tem conflitos, ou seja, de que a gramática é LL(1);
- programas válidos e inválidos, conferindo a linha e a coluna do erro.

Os testes da tabela de símbolos conferem escopos, níveis, categorias, tipos,
assinaturas, usos de cada símbolo e os erros de redeclaração e de identificador
não declarado.

## Analisador léxico

| Categoria | Lexemas | `TokenType` |
|---|---|---|
| Identificador | letra seguida de letras, dígitos ou `_` (ex.: `a_1b2`) | `ID` |
| Número | sequência de dígitos | `NUM` |
| Cadeia | texto entre aspas duplas, em uma única linha | `CADEIA` |
| Palavras reservadas | `programa var inteiro booleano procedimento funcao inicio fim se entao senao enquanto faca retorna escreva pare continue verdadeiro falso e ou nao` | o próprio nome em maiúsculas (`PROGRAMA`, `INICIO`...) |
| Atribuição e relacionais | `:= == != > >= < <=` | `ASSIGN EQUAL NOT_EQUAL GREATER GREATER_EQUAL LESS LESS_EQUAL` |
| Aritméticos | `+ - * /` | `PLUS MINUS TIMES DIVIDE` |
| Pontuação | `( ) , ; : .` | `LPAREN RPAREN COMMA SEMICOLON COLON DOT` |
| Fim de arquivo | `$` | `EOF` |

Espaços, quebras de linha e comentários `{ ... }` são descartados. Comentários
podem ocupar várias linhas e não se aninham. As palavras reservadas diferenciam
maiúsculas de minúsculas.

Erros léxicos detectados: caractere inválido (`@`, `_` no início, `}` solto...),
`=` ou `!` isolados, cadeia não fechada e comentário não fechado. A análise não
para no primeiro erro, e a posição informada é a do início do token.

## Analisador sintático

O algoritmo e a recuperação de erros (modo pânico) estão descritos no topo de
[syntax/parser.py](syntax/parser.py). Resumo:

- a tabela M é calculada ao importar o módulo; se a gramática deixar de ser
  LL(1), a importação falha e lista os conflitos;
- cada expansão de não-terminal cria um nó da árvore, então a árvore sai pronta
  ao final;
- depois de um erro, o parser descarta tokens até um ponto de sincronização e
  continua. Assim ele encontra vários erros independentes sem gerar cascata.

## Tabela de símbolos

O léxico não sabe se um ID está sendo declarado ou usado, nem seu tipo ou
escopo. Por isso a tabela é preenchida depois do sintático, percorrendo a árvore
([symbols/builder.py](symbols/builder.py)):

- o programa, cada procedimento e cada função abrem um **escopo**. A busca
  (`lookup`) começa no escopo atual e sobe pelos escopos envolventes (escopo
  estático). Os escopos fechados são guardados para a tabela ser mostrada no fim;
- cada símbolo guarda nome, categoria (programa, variável, parâmetro,
  procedimento, função), tipo, escopo, nível, posição da declaração, os
  parâmetros (para sub-rotinas) e as posições em que é usado;
- o nome de uma sub-rotina entra no escopo de fora **antes** do corpo dela, o que
  permite recursão. Os parâmetros e as variáveis locais entram no escopo dela;
- as declarações vêm antes dos comandos, então um nome precisa ser declarado
  antes de ser usado (uma sub-rotina não chama outra declarada depois dela).

Erros detectados pela própria tabela:

- **redeclaração**: o nome já existe no mesmo escopo (inclusive parâmetro
  repetido ou variável local com o nome de um parâmetro). Declarar no escopo
  interno um nome do escopo externo é permitido (sombreamento);
- **identificador não declarado**: o nome não é encontrado em nenhum escopo
  visível.

```
$ python main.py --symbols examples/modelo.sa
ESCOPO         | NÍVEL | NOME    | CATEGORIA    | TIPO     | PARÂMETROS         | DECLARAÇÃO | USOS (linha)
---------------+-------+---------+--------------+----------+--------------------+------------+-------------------------------
MODELO         | 0     | MODELO  | programa     | -        | -                  | 1:10       | -
MODELO         | 0     | x       | variável     | inteiro  | -                  | 2:5        | 16, 17, 19, 21, 26, 32
...
MODELO.soma    | 1     | a       | parâmetro    | inteiro  | -                  | 10:13      | 12
```

## Extensão para o VS Code

[vscode-extension/](vscode-extension/) dá destaque de sintaxe e snippets aos
arquivos `.sa`. Também marca em vermelho os erros léxicos mais comuns. Para
instalar:

```bash
python vscode-extension/build_vsix.py
code --install-extension vscode-extension/linguagem-simplificada.vsix
```

## Próximos passos (2ª VA)

- **Análise semântica**, consultando a tabela: compatibilidade de tipos, aridade
  e tipos dos argumentos nas chamadas, uso correto da categoria (atribuir a
  variável ou parâmetro, chamar procedimento ou função), `retorna` só em função,
  `pare`/`continue` só dentro de `enquanto`.
- Geração de código.
