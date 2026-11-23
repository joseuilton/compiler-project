#Pacote do analisador léxico da Linguagem Simplificada.
from .erros import ErroLexico
from .lexer import Lexer
from .tokens import PALAVRAS_RESERVADAS, Token, TipoToken

__all__ = ["ErroLexico", "Lexer", "PALAVRAS_RESERVADAS", "Token", "TipoToken"]
