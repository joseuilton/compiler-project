"""Errors found while filling the symbol table."""
from lexical import Token


class SymbolError(Exception):
    def __init__(self, message: str, token: Token):
        super().__init__(message)
        self.message = message
        self.line = token.line
        self.column = token.column

    def __str__(self) -> str:
        return f"Erro semântico (linha {self.line}, coluna {self.column}): {self.message}"
