# Tabelas do analisador sintático

Arquivo gerado por `python -m syntax.report`. Não edite à mão.

## Gramática em BNF

```
<programa> → PROGRAMA ID SEMICOLON <bloco> DOT
<bloco> → <etapa_variaveis_opc> <etapa_subrotinas_opc> <comandos>
<etapa_variaveis_opc> → <etapa_variaveis>
<etapa_variaveis_opc> → ε
<etapa_variaveis> → VAR <declaracao_variaveis> SEMICOLON <lista_declaracoes_variaveis>
<lista_declaracoes_variaveis> → <declaracao_variaveis> SEMICOLON <lista_declaracoes_variaveis>
<lista_declaracoes_variaveis> → ε
<declaracao_variaveis> → ID <lista_ids> COLON <tipo>
<lista_ids> → COMMA ID <lista_ids>
<lista_ids> → ε
<tipo> → INTEIRO
<tipo> → BOOLEANO
<etapa_subrotinas_opc> → <etapa_subrotinas>
<etapa_subrotinas_opc> → ε
<etapa_subrotinas> → <subrotina> SEMICOLON <lista_subrotinas>
<lista_subrotinas> → <subrotina> SEMICOLON <lista_subrotinas>
<lista_subrotinas> → ε
<subrotina> → <declaracao_procedimento>
<subrotina> → <declaracao_funcao>
<declaracao_procedimento> → PROCEDIMENTO ID <parametros_opc> SEMICOLON <bloco>
<declaracao_funcao> → FUNCAO ID <parametros_opc> COLON <tipo> SEMICOLON <bloco>
<parametros_opc> → LPAREN <parametros> RPAREN
<parametros_opc> → ε
<parametros> → <parametro> <lista_parametros>
<lista_parametros> → COMMA <parametro> <lista_parametros>
<lista_parametros> → ε
<parametro> → ID COLON <tipo>
<comandos> → INICIO <lista_comandos> FIM
<lista_comandos> → <comando> SEMICOLON <lista_comandos>
<lista_comandos> → ε
<comando> → ID <resto_comando>
<comando> → <comando_condicional>
<comando> → <comando_enquanto>
<comando> → <comando_retorno>
<comando> → <comando_escrita>
<comando> → PARE
<comando> → CONTINUE
<resto_comando> → ASSIGN <expressao>
<resto_comando> → LPAREN <argumentos_opc> RPAREN
<resto_comando> → ε
<comando_condicional> → SE <expressao> ENTAO <comandos> <senao_opc>
<senao_opc> → SENAO <comandos>
<senao_opc> → ε
<comando_enquanto> → ENQUANTO <expressao> FACA <comandos>
<comando_retorno> → RETORNA <expressao>
<comando_escrita> → ESCREVA LPAREN <item_escrita> <lista_itens_escrita> RPAREN
<lista_itens_escrita> → COMMA <item_escrita> <lista_itens_escrita>
<lista_itens_escrita> → ε
<item_escrita> → <expressao>
<item_escrita> → CADEIA
<argumentos_opc> → <argumentos>
<argumentos_opc> → ε
<argumentos> → <expressao> <lista_argumentos>
<lista_argumentos> → COMMA <expressao> <lista_argumentos>
<lista_argumentos> → ε
<expressao> → <expressao_simples> <relacao_opc>
<relacao_opc> → <operador_relacional> <expressao_simples>
<relacao_opc> → ε
<operador_relacional> → EQUAL
<operador_relacional> → NOT_EQUAL
<operador_relacional> → GREATER
<operador_relacional> → GREATER_EQUAL
<operador_relacional> → LESS
<operador_relacional> → LESS_EQUAL
<expressao_simples> → <sinal_opc> <termo> <lista_termos>
<sinal_opc> → PLUS
<sinal_opc> → MINUS
<sinal_opc> → ε
<lista_termos> → <operador_aditivo> <termo> <lista_termos>
<lista_termos> → ε
<operador_aditivo> → PLUS
<operador_aditivo> → MINUS
<operador_aditivo> → OU
<termo> → <fator> <lista_fatores>
<lista_fatores> → <operador_multiplicativo> <fator> <lista_fatores>
<lista_fatores> → ε
<operador_multiplicativo> → TIMES
<operador_multiplicativo> → DIVIDE
<operador_multiplicativo> → E
<fator> → ID <chamada_opc>
<fator> → NUM
<fator> → VERDADEIRO
<fator> → FALSO
<fator> → LPAREN <expressao> RPAREN
<fator> → NAO <fator>
<chamada_opc> → LPAREN <argumentos_opc> RPAREN
<chamada_opc> → ε
```

## Conjuntos FIRST e FOLLOW

| Não-terminal | FIRST | FOLLOW |
|---|---|---|
| `<programa>` | PROGRAMA | $ |
| `<bloco>` | FUNCAO, INICIO, PROCEDIMENTO, VAR | DOT, SEMICOLON |
| `<etapa_variaveis_opc>` | VAR, ε | FUNCAO, INICIO, PROCEDIMENTO |
| `<etapa_variaveis>` | VAR | FUNCAO, INICIO, PROCEDIMENTO |
| `<lista_declaracoes_variaveis>` | ID, ε | FUNCAO, INICIO, PROCEDIMENTO |
| `<declaracao_variaveis>` | ID | SEMICOLON |
| `<lista_ids>` | COMMA, ε | COLON |
| `<tipo>` | BOOLEANO, INTEIRO | COMMA, RPAREN, SEMICOLON |
| `<etapa_subrotinas_opc>` | FUNCAO, PROCEDIMENTO, ε | INICIO |
| `<etapa_subrotinas>` | FUNCAO, PROCEDIMENTO | INICIO |
| `<lista_subrotinas>` | FUNCAO, PROCEDIMENTO, ε | INICIO |
| `<subrotina>` | FUNCAO, PROCEDIMENTO | SEMICOLON |
| `<declaracao_procedimento>` | PROCEDIMENTO | SEMICOLON |
| `<declaracao_funcao>` | FUNCAO | SEMICOLON |
| `<parametros_opc>` | LPAREN, ε | COLON, SEMICOLON |
| `<parametros>` | ID | RPAREN |
| `<lista_parametros>` | COMMA, ε | RPAREN |
| `<parametro>` | ID | COMMA, RPAREN |
| `<comandos>` | INICIO | DOT, SEMICOLON, SENAO |
| `<lista_comandos>` | CONTINUE, ENQUANTO, ESCREVA, ID, PARE, RETORNA, SE, ε | FIM |
| `<comando>` | CONTINUE, ENQUANTO, ESCREVA, ID, PARE, RETORNA, SE | SEMICOLON |
| `<resto_comando>` | ASSIGN, LPAREN, ε | SEMICOLON |
| `<comando_condicional>` | SE | SEMICOLON |
| `<senao_opc>` | SENAO, ε | SEMICOLON |
| `<comando_enquanto>` | ENQUANTO | SEMICOLON |
| `<comando_retorno>` | RETORNA | SEMICOLON |
| `<comando_escrita>` | ESCREVA | SEMICOLON |
| `<lista_itens_escrita>` | COMMA, ε | RPAREN |
| `<item_escrita>` | CADEIA, FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | COMMA, RPAREN |
| `<argumentos_opc>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO, ε | RPAREN |
| `<argumentos>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | RPAREN |
| `<lista_argumentos>` | COMMA, ε | RPAREN |
| `<expressao>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | COMMA, ENTAO, FACA, RPAREN, SEMICOLON |
| `<relacao_opc>` | EQUAL, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL, ε | COMMA, ENTAO, FACA, RPAREN, SEMICOLON |
| `<operador_relacional>` | EQUAL, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO |
| `<expressao_simples>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL, RPAREN, SEMICOLON |
| `<sinal_opc>` | MINUS, PLUS, ε | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO |
| `<lista_termos>` | MINUS, OU, PLUS, ε | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL, RPAREN, SEMICOLON |
| `<operador_aditivo>` | MINUS, OU, PLUS | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO |
| `<termo>` | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON |
| `<lista_fatores>` | DIVIDE, E, TIMES, ε | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON |
| `<operador_multiplicativo>` | DIVIDE, E, TIMES | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO |
| `<fator>` | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO | COMMA, DIVIDE, E, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON, TIMES |
| `<chamada_opc>` | LPAREN, ε | COMMA, DIVIDE, E, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON, TIMES |

## Tabela M

Cada linha lista as células preenchidas de M[A, a]. Uma célula vazia é erro sintático.

| Não-terminal | Terminal(is) | Produção |
|---|---|---|
| `<programa>` | PROGRAMA | `<programa> → PROGRAMA ID SEMICOLON <bloco> DOT` |
| `<bloco>` | FUNCAO, INICIO, PROCEDIMENTO, VAR | `<bloco> → <etapa_variaveis_opc> <etapa_subrotinas_opc> <comandos>` |
| `<etapa_variaveis_opc>` | VAR | `<etapa_variaveis_opc> → <etapa_variaveis>` |
| `<etapa_variaveis_opc>` | FUNCAO, INICIO, PROCEDIMENTO | `<etapa_variaveis_opc> → ε` |
| `<etapa_variaveis>` | VAR | `<etapa_variaveis> → VAR <declaracao_variaveis> SEMICOLON <lista_declaracoes_variaveis>` |
| `<lista_declaracoes_variaveis>` | ID | `<lista_declaracoes_variaveis> → <declaracao_variaveis> SEMICOLON <lista_declaracoes_variaveis>` |
| `<lista_declaracoes_variaveis>` | FUNCAO, INICIO, PROCEDIMENTO | `<lista_declaracoes_variaveis> → ε` |
| `<declaracao_variaveis>` | ID | `<declaracao_variaveis> → ID <lista_ids> COLON <tipo>` |
| `<lista_ids>` | COMMA | `<lista_ids> → COMMA ID <lista_ids>` |
| `<lista_ids>` | COLON | `<lista_ids> → ε` |
| `<tipo>` | INTEIRO | `<tipo> → INTEIRO` |
| `<tipo>` | BOOLEANO | `<tipo> → BOOLEANO` |
| `<etapa_subrotinas_opc>` | FUNCAO, PROCEDIMENTO | `<etapa_subrotinas_opc> → <etapa_subrotinas>` |
| `<etapa_subrotinas_opc>` | INICIO | `<etapa_subrotinas_opc> → ε` |
| `<etapa_subrotinas>` | FUNCAO, PROCEDIMENTO | `<etapa_subrotinas> → <subrotina> SEMICOLON <lista_subrotinas>` |
| `<lista_subrotinas>` | FUNCAO, PROCEDIMENTO | `<lista_subrotinas> → <subrotina> SEMICOLON <lista_subrotinas>` |
| `<lista_subrotinas>` | INICIO | `<lista_subrotinas> → ε` |
| `<subrotina>` | PROCEDIMENTO | `<subrotina> → <declaracao_procedimento>` |
| `<subrotina>` | FUNCAO | `<subrotina> → <declaracao_funcao>` |
| `<declaracao_procedimento>` | PROCEDIMENTO | `<declaracao_procedimento> → PROCEDIMENTO ID <parametros_opc> SEMICOLON <bloco>` |
| `<declaracao_funcao>` | FUNCAO | `<declaracao_funcao> → FUNCAO ID <parametros_opc> COLON <tipo> SEMICOLON <bloco>` |
| `<parametros_opc>` | LPAREN | `<parametros_opc> → LPAREN <parametros> RPAREN` |
| `<parametros_opc>` | COLON, SEMICOLON | `<parametros_opc> → ε` |
| `<parametros>` | ID | `<parametros> → <parametro> <lista_parametros>` |
| `<lista_parametros>` | COMMA | `<lista_parametros> → COMMA <parametro> <lista_parametros>` |
| `<lista_parametros>` | RPAREN | `<lista_parametros> → ε` |
| `<parametro>` | ID | `<parametro> → ID COLON <tipo>` |
| `<comandos>` | INICIO | `<comandos> → INICIO <lista_comandos> FIM` |
| `<lista_comandos>` | CONTINUE, ENQUANTO, ESCREVA, ID, PARE, RETORNA, SE | `<lista_comandos> → <comando> SEMICOLON <lista_comandos>` |
| `<lista_comandos>` | FIM | `<lista_comandos> → ε` |
| `<comando>` | ID | `<comando> → ID <resto_comando>` |
| `<comando>` | SE | `<comando> → <comando_condicional>` |
| `<comando>` | ENQUANTO | `<comando> → <comando_enquanto>` |
| `<comando>` | RETORNA | `<comando> → <comando_retorno>` |
| `<comando>` | ESCREVA | `<comando> → <comando_escrita>` |
| `<comando>` | PARE | `<comando> → PARE` |
| `<comando>` | CONTINUE | `<comando> → CONTINUE` |
| `<resto_comando>` | ASSIGN | `<resto_comando> → ASSIGN <expressao>` |
| `<resto_comando>` | LPAREN | `<resto_comando> → LPAREN <argumentos_opc> RPAREN` |
| `<resto_comando>` | SEMICOLON | `<resto_comando> → ε` |
| `<comando_condicional>` | SE | `<comando_condicional> → SE <expressao> ENTAO <comandos> <senao_opc>` |
| `<senao_opc>` | SENAO | `<senao_opc> → SENAO <comandos>` |
| `<senao_opc>` | SEMICOLON | `<senao_opc> → ε` |
| `<comando_enquanto>` | ENQUANTO | `<comando_enquanto> → ENQUANTO <expressao> FACA <comandos>` |
| `<comando_retorno>` | RETORNA | `<comando_retorno> → RETORNA <expressao>` |
| `<comando_escrita>` | ESCREVA | `<comando_escrita> → ESCREVA LPAREN <item_escrita> <lista_itens_escrita> RPAREN` |
| `<lista_itens_escrita>` | COMMA | `<lista_itens_escrita> → COMMA <item_escrita> <lista_itens_escrita>` |
| `<lista_itens_escrita>` | RPAREN | `<lista_itens_escrita> → ε` |
| `<item_escrita>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | `<item_escrita> → <expressao>` |
| `<item_escrita>` | CADEIA | `<item_escrita> → CADEIA` |
| `<argumentos_opc>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | `<argumentos_opc> → <argumentos>` |
| `<argumentos_opc>` | RPAREN | `<argumentos_opc> → ε` |
| `<argumentos>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | `<argumentos> → <expressao> <lista_argumentos>` |
| `<lista_argumentos>` | COMMA | `<lista_argumentos> → COMMA <expressao> <lista_argumentos>` |
| `<lista_argumentos>` | RPAREN | `<lista_argumentos> → ε` |
| `<expressao>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | `<expressao> → <expressao_simples> <relacao_opc>` |
| `<relacao_opc>` | EQUAL, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL | `<relacao_opc> → <operador_relacional> <expressao_simples>` |
| `<relacao_opc>` | COMMA, ENTAO, FACA, RPAREN, SEMICOLON | `<relacao_opc> → ε` |
| `<operador_relacional>` | EQUAL | `<operador_relacional> → EQUAL` |
| `<operador_relacional>` | NOT_EQUAL | `<operador_relacional> → NOT_EQUAL` |
| `<operador_relacional>` | GREATER | `<operador_relacional> → GREATER` |
| `<operador_relacional>` | GREATER_EQUAL | `<operador_relacional> → GREATER_EQUAL` |
| `<operador_relacional>` | LESS | `<operador_relacional> → LESS` |
| `<operador_relacional>` | LESS_EQUAL | `<operador_relacional> → LESS_EQUAL` |
| `<expressao_simples>` | FALSO, ID, LPAREN, MINUS, NAO, NUM, PLUS, VERDADEIRO | `<expressao_simples> → <sinal_opc> <termo> <lista_termos>` |
| `<sinal_opc>` | PLUS | `<sinal_opc> → PLUS` |
| `<sinal_opc>` | MINUS | `<sinal_opc> → MINUS` |
| `<sinal_opc>` | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO | `<sinal_opc> → ε` |
| `<lista_termos>` | MINUS, OU, PLUS | `<lista_termos> → <operador_aditivo> <termo> <lista_termos>` |
| `<lista_termos>` | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, NOT_EQUAL, RPAREN, SEMICOLON | `<lista_termos> → ε` |
| `<operador_aditivo>` | PLUS | `<operador_aditivo> → PLUS` |
| `<operador_aditivo>` | MINUS | `<operador_aditivo> → MINUS` |
| `<operador_aditivo>` | OU | `<operador_aditivo> → OU` |
| `<termo>` | FALSO, ID, LPAREN, NAO, NUM, VERDADEIRO | `<termo> → <fator> <lista_fatores>` |
| `<lista_fatores>` | DIVIDE, E, TIMES | `<lista_fatores> → <operador_multiplicativo> <fator> <lista_fatores>` |
| `<lista_fatores>` | COMMA, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON | `<lista_fatores> → ε` |
| `<operador_multiplicativo>` | TIMES | `<operador_multiplicativo> → TIMES` |
| `<operador_multiplicativo>` | DIVIDE | `<operador_multiplicativo> → DIVIDE` |
| `<operador_multiplicativo>` | E | `<operador_multiplicativo> → E` |
| `<fator>` | ID | `<fator> → ID <chamada_opc>` |
| `<fator>` | NUM | `<fator> → NUM` |
| `<fator>` | VERDADEIRO | `<fator> → VERDADEIRO` |
| `<fator>` | FALSO | `<fator> → FALSO` |
| `<fator>` | LPAREN | `<fator> → LPAREN <expressao> RPAREN` |
| `<fator>` | NAO | `<fator> → NAO <fator>` |
| `<chamada_opc>` | LPAREN | `<chamada_opc> → LPAREN <argumentos_opc> RPAREN` |
| `<chamada_opc>` | COMMA, DIVIDE, E, ENTAO, EQUAL, FACA, GREATER, GREATER_EQUAL, LESS, LESS_EQUAL, MINUS, NOT_EQUAL, OU, PLUS, RPAREN, SEMICOLON, TIMES | `<chamada_opc> → ε` |

