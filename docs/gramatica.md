# Gramática da Linguagem Simplificada

Versão corrigida da gramática de `GRAMÁTICA_SO.pdf`. Ela é a referência para o
analisador léxico (`lexical/`) e para o sintático (`syntax/grammar.py`).

## Correções em relação ao PDF

1. **⟨bloco⟩**: no PDF as três partes estavam separadas por `|`. Assim o bloco
   teria uma só delas e poderia até ser vazio, o que é ambíguo e não é LL(1).
   O programa de exemplo do PDF usa as três juntas, e as tabelas FIRST/FOLLOW e de
   pontos de decisão já supunham uma **sequência**.
2. **⟨etapa de declaração de variáveis⟩**: `var ⟨decl⟩ ; | { ⟨decl⟩ ; }` virou
   `var ⟨decl⟩ ; { ⟨decl⟩ ; }`. A versão com `|` aceitava declarações sem `var`.
3. **⟨etapa de declaração de sub-rotinas⟩**: mesma correção. A primeira sub-rotina
   é obrigatória e as demais vêm em `{ }`.
4. **Exemplo não aceito, linha 1**: `MODELO-ERRADO` **não** é erro léxico. O
   léxico gera `ID(MODELO) - ID(ERRADO)`, e o erro só aparece no sintático, que
   esperava `;` e encontrou `-`.

## Gramática (EBNF)

```
⟨programa⟩                  ::= programa ID ; ⟨bloco⟩ .
⟨bloco⟩                     ::= [ ⟨etapa de declaração de variáveis⟩ ]
                                [ ⟨etapa de declaração de sub-rotinas⟩ ]
                                ⟨comandos⟩

⟨etapa de declaração de variáveis⟩ ::= var ⟨declaração de variáveis⟩ ; { ⟨declaração de variáveis⟩ ; }
⟨declaração de variáveis⟩   ::= ID { , ID } : ⟨tipo⟩
⟨tipo⟩                      ::= ( inteiro | booleano )
⟨etapa de declaração de sub-rotinas⟩ ::= ( ⟨declaração de procedimento⟩ | ⟨declaração de função⟩ ) ;
                                         { ( ⟨declaração de procedimento⟩ | ⟨declaração de função⟩ ) ; }
⟨declaração de procedimento⟩ ::= procedimento ID [ ( ⟨parâmetros⟩ ) ] ; ⟨bloco⟩
⟨declaração de função⟩      ::= funcao ID [ ( ⟨parâmetros⟩ ) ] : ⟨tipo⟩ ; ⟨bloco⟩
⟨parâmetros⟩                ::= ⟨parâmetro⟩ { , ⟨parâmetro⟩ }
⟨parâmetro⟩                 ::= ID : ⟨tipo⟩

⟨comandos⟩                  ::= inicio { ⟨comando⟩ ; } fim
⟨comando⟩                   ::= ( ID ⟨resto do comando⟩ | ⟨comando condicional⟩ | ⟨comando enquanto⟩
                                | ⟨comando retorno⟩ | ⟨comando escrita⟩ | pare | continue )
⟨resto do comando⟩          ::= ( := ⟨expressão⟩ | [ ( [ ⟨argumentos⟩ ] ) ] )
⟨comando condicional⟩       ::= se ⟨expressão⟩ entao ⟨comandos⟩ [ senao ⟨comandos⟩ ]
⟨comando enquanto⟩          ::= enquanto ⟨expressão⟩ faca ⟨comandos⟩
⟨comando retorno⟩           ::= retorna ⟨expressão⟩
⟨comando escrita⟩           ::= escreva ( ⟨item escrita⟩ { , ⟨item escrita⟩ } )
⟨item escrita⟩              ::= ( ⟨expressão⟩ | CADEIA )
⟨argumentos⟩                ::= ⟨expressão⟩ { , ⟨expressão⟩ }

⟨expressão⟩                 ::= ⟨expressão simples⟩ [ ⟨operador relacional⟩ ⟨expressão simples⟩ ]
⟨operador relacional⟩       ::= ( == | != | > | >= | < | <= )
⟨expressão simples⟩         ::= [ + | - ] ⟨termo⟩ { ( + | - | ou ) ⟨termo⟩ }
⟨termo⟩                     ::= ⟨fator⟩ { ( * | / | e ) ⟨fator⟩ }
⟨fator⟩                     ::= ( ID [ ( [ ⟨argumentos⟩ ] ) ] | NUM | verdadeiro | falso
                                | ( ⟨expressão⟩ ) | nao ⟨fator⟩ )
```

Tokens: `ID ::= letra { letra | dígito | _ }`, `NUM ::= dígito { dígito }`,
`CADEIA ::= " { qualquer caractere exceto " } "`. Comentários `{ ... }` são
descartados pelo léxico.

Decisão de implementação: a CADEIA precisa fechar na mesma linha. Assim, uma aspa
esquecida gera um erro léxico naquela linha, em vez de engolir o resto do
arquivo.

## Gramática em BNF pura (usada pela tabela M)

O parser preditivo com tabela só trabalha com produções simples. Por isso cada
`[ ]` e `{ }` virou um não-terminal novo com produção ε. A fonte de verdade é
`syntax/grammar.py`. Rode `python -m syntax.report` para gerar esta
listagem junto com FIRST, FOLLOW e a tabela M (`docs/tabelas.md`).
