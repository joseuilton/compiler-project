#Definição dos tipos de token, da estrutura Token e das palavras reservadas.
from dataclasses import dataclass
from enum import Enum, auto


class TipoToken(Enum):
    # categorias
    ID = auto()
    NUM = auto()
    CADEIA = auto()
    EOF = auto()  # símbolo $ da gramática

    # palavras reservadas
    ALGORITMO = auto()
    DECLARE = auto()
    INTEIRO = auto()
    LOGICO = auto()
    VAZIO = auto()
    PROC = auto()
    FUNC = auto()
    COMECA = auto()
    TERMINA = auto()
    SE = auto()
    SENAO = auto()
    ENQUANTO = auto()
    DEVOLVE = auto()
    INTERROMPE = auto()
    PROXIMO = auto()
    IMPRIME = auto()
    CERTO = auto()
    ERRADO = auto()

    # operadores relacionais e lógicos
    IGUAL = auto()          # =
    IGUAL_IGUAL = auto()    # ==
    DIFERENTE = auto()      # !=
    MAIOR = auto()          # >
    MAIOR_IGUAL = auto()    # >=
    MENOR = auto()          # <
    MENOR_IGUAL = auto()    # <=
    E_LOGICO = auto()       # &&
    OU_LOGICO = auto()      # ||
    NEGACAO = auto()        # !

    # operadores aritméticos
    MAIS = auto()
    MENOS = auto()
    VEZES = auto()
    DIVIDE = auto()

    # pontuação
    ABRE_PAR = auto()
    FECHA_PAR = auto()
    VIRGULA = auto()
    PONTO_VIRGULA = auto()
    DOIS_PONTOS = auto()
    PONTO = auto()


@dataclass(frozen=True)
class Token:
    tipo: TipoToken
    lexema: str
    linha: int
    coluna: int

    def __str__(self) -> str:
        return f"<{self.tipo.name}, {self.lexema!r}, {self.linha}:{self.coluna}>"


PALAVRAS_RESERVADAS = {
    "algoritmo": TipoToken.ALGORITMO,
    "declare": TipoToken.DECLARE,
    "inteiro": TipoToken.INTEIRO,
    "logico": TipoToken.LOGICO,
    "vazio": TipoToken.VAZIO,
    "proc": TipoToken.PROC,
    "func": TipoToken.FUNC,
    "comeca": TipoToken.COMECA,
    "termina": TipoToken.TERMINA,
    "se": TipoToken.SE,
    "senao": TipoToken.SENAO,
    "enquanto": TipoToken.ENQUANTO,
    "devolve": TipoToken.DEVOLVE,
    "interrompe": TipoToken.INTERROMPE,
    "proximo": TipoToken.PROXIMO,
    "imprime": TipoToken.IMPRIME,
    "certo": TipoToken.CERTO,
    "errado": TipoToken.ERRADO,
}

# Símbolos de um único caractere que não dependem de lookahead.
SIMBOLOS_SIMPLES = {
    "+": TipoToken.MAIS,
    "-": TipoToken.MENOS,
    "*": TipoToken.VEZES,
    "/": TipoToken.DIVIDE,
    "(": TipoToken.ABRE_PAR,
    ")": TipoToken.FECHA_PAR,
    ",": TipoToken.VIRGULA,
    ";": TipoToken.PONTO_VIRGULA,
    ":": TipoToken.DOIS_PONTOS,
    ".": TipoToken.PONTO,
}
