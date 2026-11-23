"""Lexical analyzer of the Linguagem Simplificada."""
from .analyzer import LexicalAnalyzer
from .errors import LexicalError
from .tokens import RESERVED_WORDS, Token, TokenType

__all__ = ["LexicalAnalyzer", "LexicalError", "RESERVED_WORDS", "Token", "TokenType"]
