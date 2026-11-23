"""Token types, the Token structure, reserved words and symbols.

Names that come from the grammar (reserved words, ID, NUM, CADEIA) are kept in
Portuguese; operators and punctuation have no name in the grammar, so they are
named in English.
"""
from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # token categories defined by the grammar
    ID = auto()
    NUM = auto()
    CADEIA = auto()
    EOF = auto()  # the grammar's $ symbol

    # reserved words
    PROGRAMA = auto()
    VAR = auto()
    INTEIRO = auto()
    BOOLEANO = auto()
    PROCEDIMENTO = auto()
    FUNCAO = auto()
    INICIO = auto()
    FIM = auto()
    SE = auto()
    ENTAO = auto()
    SENAO = auto()
    ENQUANTO = auto()
    FACA = auto()
    RETORNA = auto()
    ESCREVA = auto()
    PARE = auto()
    CONTINUE = auto()
    VERDADEIRO = auto()
    FALSO = auto()
    E = auto()              # logical and
    OU = auto()             # logical or
    NAO = auto()            # logical not

    # assignment and relational operators
    ASSIGN = auto()         # :=
    EQUAL = auto()          # ==
    NOT_EQUAL = auto()      # !=
    GREATER = auto()        # >
    GREATER_EQUAL = auto()  # >=
    LESS = auto()           # <
    LESS_EQUAL = auto()     # <=

    # arithmetic operators
    PLUS = auto()
    MINUS = auto()
    TIMES = auto()
    DIVIDE = auto()

    # punctuation
    LPAREN = auto()
    RPAREN = auto()
    COMMA = auto()
    SEMICOLON = auto()
    COLON = auto()
    DOT = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int

    def __str__(self) -> str:
        return f"<{self.type.name}, {self.lexeme!r}, {self.line}:{self.column}>"


RESERVED_WORDS = {
    "programa": TokenType.PROGRAMA,
    "var": TokenType.VAR,
    "inteiro": TokenType.INTEIRO,
    "booleano": TokenType.BOOLEANO,
    "procedimento": TokenType.PROCEDIMENTO,
    "funcao": TokenType.FUNCAO,
    "inicio": TokenType.INICIO,
    "fim": TokenType.FIM,
    "se": TokenType.SE,
    "entao": TokenType.ENTAO,
    "senao": TokenType.SENAO,
    "enquanto": TokenType.ENQUANTO,
    "faca": TokenType.FACA,
    "retorna": TokenType.RETORNA,
    "escreva": TokenType.ESCREVA,
    "pare": TokenType.PARE,
    "continue": TokenType.CONTINUE,
    "verdadeiro": TokenType.VERDADEIRO,
    "falso": TokenType.FALSO,
    "e": TokenType.E,
    "ou": TokenType.OU,
    "nao": TokenType.NAO,
}

# Single-character symbols that need no lookahead.
# ':' is not here because it may start ':='.
SINGLE_CHAR_SYMBOLS = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.TIMES,
    "/": TokenType.DIVIDE,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    ",": TokenType.COMMA,
    ";": TokenType.SEMICOLON,
    ".": TokenType.DOT,
}

# Operators that need one character of lookahead.
LOOKAHEAD_OPERATORS = {
    ":=": TokenType.ASSIGN,
    "==": TokenType.EQUAL,
    "!=": TokenType.NOT_EQUAL,
    ">=": TokenType.GREATER_EQUAL,
    "<=": TokenType.LESS_EQUAL,
    ":": TokenType.COLON,
    ">": TokenType.GREATER,
    "<": TokenType.LESS,
}


def describe(token_type: TokenType) -> str:
    """Human-readable form of a token type, used in error messages (in Portuguese)."""
    for table in (RESERVED_WORDS, SINGLE_CHAR_SYMBOLS, LOOKAHEAD_OPERATORS):
        for lexeme, t in table.items():
            if t is token_type:
                return f"'{lexeme}'"
    return {
        TokenType.ID: "identificador",
        TokenType.NUM: "número",
        TokenType.CADEIA: "cadeia",
        TokenType.EOF: "fim de arquivo",
    }[token_type]
