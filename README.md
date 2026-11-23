# Compilador da Linguagem Simplificada

Projeto da disciplina de Compiladores (UFAPE), em Python puro e sem dependências
externas.

- **1ª VA**: analisador léxico (autômato finito escrito à mão) e analisador
  sintático **descendente preditivo com tabela M** (não recursivo, com pilha).
- **2ª VA**: as próximas fases entram em `Compiler.compile` e partem da árvore
  sintática que o parser já gera.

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
├── compiler.py          # Compiler: orquestra léxico -> sintático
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
| `SymbolTable` | fica para a 2ª VA (ver abaixo) |

## Como usar

Requer Python 3.10 ou superior.

```bash
python main.py examples/modelo.sa              # valida o programa
python main.py examples/modelo_erro.sa         # mostra os erros sintáticos
python main.py --tokens examples/modelo.sa     # lista os tokens
python main.py --tree examples/modelo.sa       # mostra a árvore sintática
python main.py --steps examples/modelo.sa      # simulação: pilha | entrada | ação
```

Códigos de saída: `0` para programa válido, `1` para erro léxico ou sintático e
`2` quando o arquivo não pode ser lido.

```
$ python main.py examples/modelo_erro.sa
3 erro(s) sintático(s):
  Erro sintático (linha 1, coluna 16): esperado ';', encontrado '-'
  Erro sintático (linha 5, coluna 3): esperado ';', encontrado 'se'
  Erro sintático (linha 6, coluna 5): esperado 'inicio', encontrado 'escreva'
```

Se houver erros léxicos, eles são todos listados e a análise sintática não roda,
porque ela só geraria erros em cascata.

Para regenerar as tabelas depois de mudar a gramática:

```bash
python -m syntax.report > docs/tabelas.md
```

### Uso como biblioteca

```python
from compiler import Compiler

r = Compiler().compile("programa P; inicio x := 1; fim.")
print(r.success)   # True
print(r.tree)      # árvore sintática
```

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes do sintático incluem:
- uma comparação dos FIRST/FOLLOW calculados com a tabela do PDF da gramática;
- a prova de que a tabela M não tem conflitos, ou seja, de que a gramática é LL(1);
- programas válidos e inválidos, conferindo a linha e a coluna do erro.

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

## Próximos passos (2ª VA)

- **Tabela de símbolos**: preenchida ao percorrer a árvore. O léxico não sabe se
  um ID está sendo declarado ou usado, nem seu tipo ou escopo.
- **Análise semântica**: tipos, declaração antes do uso, aridade das chamadas,
  `retorna` só em função, `pare`/`continue` só dentro de `enquanto`.
- Geração de código.

## Notebook

`analisador_lexico.ipynb` é a versão original do léxico, feita para o Google Colab.
Ela ainda usa a versão **antiga** da linguagem. O código atualizado é o deste
repositório.
