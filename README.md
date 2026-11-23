# Analisador léxico da Linguagem Simplificada

Projeto da disciplina de Compiladores (UFAPE). Implementa, em Python puro e sem
dependências externas, o analisador léxico da **Linguagem Simplificada** como um
autômato finito escrito à mão.

## Estrutura

```
compilador_projeto/
├── lexico/
│   ├── __init__.py      # interface pública do pacote
│   ├── caracteres.py    # classificação de caracteres (letra, dígito, espaço)
│   ├── erros.py         # exceção ErroLexico (com linha e coluna)
│   ├── tokens.py        # TipoToken, Token, palavras reservadas e símbolos simples
│   └── lexer.py         # autômato finito (Lexer)
├── testes/              # testes automatizados (unittest)
├── exemplos/            # programas .sa de exemplo
├── main.py              # programa de linha de comando
├── analisador_lexico.ipynb  # notebook original (Google Colab)
└── pyproject.toml
```

## Requisitos

- Python 3.10 ou superior

## Como usar

Analisar um arquivo-fonte e listar os tokens:

```bash
python main.py exemplos/modelo.sa
```

Cada token sai no formato `<TIPO, 'lexema', linha:coluna>`:

```
<ALGORITMO, 'algoritmo', 1:1>
<ID, 'MODELO', 1:11>
<PONTO_VIRGULA, ';', 1:17>
...
<EOF, '$', 45:1>
```

Os erros léxicos vão para a saída de erro e o programa termina com código `1`.
A análise não para no primeiro erro: o lexer registra o erro, descarta o
caractere problemático e continua.

```bash
python main.py exemplos/erros_lexicos.sa
```

Opcionalmente, instale o pacote para ter o comando `lexico`:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
lexico exemplos/modelo.sa
```

### Uso como biblioteca

```python
from lexico import Lexer

tokens, erros = Lexer('imprime("oi");').analisar()
for t in tokens:
    print(t.tipo.name, t.lexema, t.linha, t.coluna)
```

## Testes

```bash
python -m unittest discover -s testes -v
```

## Tokens reconhecidos

| Categoria | Tokens |
|---|---|
| Identificador | letra seguida de letras, dígitos ou `_` (ex.: `a_1b2`) |
| Número | sequência de dígitos |
| Cadeia | texto entre aspas duplas, em uma única linha |
| Palavras reservadas | `algoritmo declare inteiro logico vazio proc func comeca termina se senao enquanto devolve interrompe proximo imprime certo errado` |
| Relacionais e lógicos | `= == != > >= < <= && \|\| !` |
| Aritméticos | `+ - * /` |
| Pontuação | `( ) , ; : .` |
| Fim de arquivo | `$` (token `EOF`) |

Espaços, tabulações, quebras de linha e comentários (`// ...` e `/* ... */`) são
descartados. As palavras reservadas diferenciam maiúsculas de minúsculas.

## Erros léxicos detectados

- caractere inválido (ex.: `@`, `_` no início de um identificador)
- `&` ou `|` isolados (esperado `&&` / `||`)
- cadeia não fechada (inclusive quebra de linha dentro da cadeia)
- comentário de bloco não fechado

A posição informada em cada erro é a do **início** do token.

## Notebook

O arquivo `analisador_lexico.ipynb` é a versão original do projeto, feita para o
Google Colab: ele grava os mesmos arquivos em `/content/projeto_lexico` com
`%%writefile`, roda os testes e mostra os tokens em tabelas (`pandas`). O código
deste repositório foi extraído dele.
