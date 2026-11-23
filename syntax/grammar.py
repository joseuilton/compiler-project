"""Grammar of the Linguagem Simplificada in pure BNF (no [ ] or { }).

The non-terminal names come from the grammar (docs/gramatica.md) and are kept
in Portuguese.

Conventions:
- non-terminal: lowercase string (e.g. "expressao_simples");
- terminal: a TokenType member (e.g. T.SEMICOLON);
- each non-terminal maps to a list of alternatives, and each alternative is a
  list of symbols; the empty list [] is the ε production.

Each EBNF [ X ] became   x_opc   → X | ε
Each EBNF { X } became   lista_x → X lista_x | ε
"""
from lexical import TokenType as T

START_SYMBOL = "programa"
EPSILON: list = []

GRAMMAR: dict[str, list[list]] = {
    # ---------------- programa e bloco ----------------
    "programa": [[T.PROGRAMA, T.ID, T.SEMICOLON, "bloco", T.DOT]],
    "bloco": [["etapa_variaveis_opc", "etapa_subrotinas_opc", "comandos"]],

    # ---------------- declaração de variáveis ----------------
    "etapa_variaveis_opc": [["etapa_variaveis"], EPSILON],
    "etapa_variaveis": [[T.VAR, "declaracao_variaveis", T.SEMICOLON,
                         "lista_declaracoes_variaveis"]],
    "lista_declaracoes_variaveis": [
        ["declaracao_variaveis", T.SEMICOLON, "lista_declaracoes_variaveis"],
        EPSILON,
    ],
    "declaracao_variaveis": [[T.ID, "lista_ids", T.COLON, "tipo"]],
    "lista_ids": [[T.COMMA, T.ID, "lista_ids"], EPSILON],
    "tipo": [[T.INTEIRO], [T.BOOLEANO]],

    # ---------------- declaração de sub-rotinas ----------------
    "etapa_subrotinas_opc": [["etapa_subrotinas"], EPSILON],
    "etapa_subrotinas": [["subrotina", T.SEMICOLON, "lista_subrotinas"]],
    "lista_subrotinas": [["subrotina", T.SEMICOLON, "lista_subrotinas"], EPSILON],
    "subrotina": [["declaracao_procedimento"], ["declaracao_funcao"]],
    "declaracao_procedimento": [[T.PROCEDIMENTO, T.ID, "parametros_opc",
                                 T.SEMICOLON, "bloco"]],
    "declaracao_funcao": [[T.FUNCAO, T.ID, "parametros_opc", T.COLON, "tipo",
                           T.SEMICOLON, "bloco"]],
    "parametros_opc": [[T.LPAREN, "parametros", T.RPAREN], EPSILON],
    "parametros": [["parametro", "lista_parametros"]],
    "lista_parametros": [[T.COMMA, "parametro", "lista_parametros"], EPSILON],
    "parametro": [[T.ID, T.COLON, "tipo"]],

    # ---------------- comandos ----------------
    "comandos": [[T.INICIO, "lista_comandos", T.FIM]],
    "lista_comandos": [["comando", T.SEMICOLON, "lista_comandos"], EPSILON],
    "comando": [
        [T.ID, "resto_comando"],
        ["comando_condicional"],
        ["comando_enquanto"],
        ["comando_retorno"],
        ["comando_escrita"],
        [T.PARE],
        [T.CONTINUE],
    ],
    "resto_comando": [
        [T.ASSIGN, "expressao"],
        [T.LPAREN, "argumentos_opc", T.RPAREN],
        EPSILON,  # procedure call without parentheses
    ],
    "comando_condicional": [[T.SE, "expressao", T.ENTAO, "comandos", "senao_opc"]],
    "senao_opc": [[T.SENAO, "comandos"], EPSILON],
    "comando_enquanto": [[T.ENQUANTO, "expressao", T.FACA, "comandos"]],
    "comando_retorno": [[T.RETORNA, "expressao"]],
    "comando_escrita": [[T.ESCREVA, T.LPAREN, "item_escrita", "lista_itens_escrita",
                         T.RPAREN]],
    "lista_itens_escrita": [[T.COMMA, "item_escrita", "lista_itens_escrita"], EPSILON],
    "item_escrita": [["expressao"], [T.CADEIA]],
    "argumentos_opc": [["argumentos"], EPSILON],
    "argumentos": [["expressao", "lista_argumentos"]],
    "lista_argumentos": [[T.COMMA, "expressao", "lista_argumentos"], EPSILON],

    # ---------------- expressões ----------------
    "expressao": [["expressao_simples", "relacao_opc"]],
    "relacao_opc": [["operador_relacional", "expressao_simples"], EPSILON],
    "operador_relacional": [
        [T.EQUAL], [T.NOT_EQUAL], [T.GREATER], [T.GREATER_EQUAL],
        [T.LESS], [T.LESS_EQUAL],
    ],
    "expressao_simples": [["sinal_opc", "termo", "lista_termos"]],
    "sinal_opc": [[T.PLUS], [T.MINUS], EPSILON],
    "lista_termos": [["operador_aditivo", "termo", "lista_termos"], EPSILON],
    "operador_aditivo": [[T.PLUS], [T.MINUS], [T.OU]],
    "termo": [["fator", "lista_fatores"]],
    "lista_fatores": [["operador_multiplicativo", "fator", "lista_fatores"], EPSILON],
    "operador_multiplicativo": [[T.TIMES], [T.DIVIDE], [T.E]],
    "fator": [
        [T.ID, "chamada_opc"],
        [T.NUM],
        [T.VERDADEIRO],
        [T.FALSO],
        [T.LPAREN, "expressao", T.RPAREN],
        [T.NAO, "fator"],
    ],
    "chamada_opc": [[T.LPAREN, "argumentos_opc", T.RPAREN], EPSILON],
}


def is_terminal(symbol) -> bool:
    return isinstance(symbol, T)


def format_symbol(symbol) -> str:
    return symbol.name if is_terminal(symbol) else f"<{symbol}>"


def format_production(head: str, body: list) -> str:
    right = " ".join(format_symbol(s) for s in body) if body else "ε"
    return f"<{head}> → {right}"
