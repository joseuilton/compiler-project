"""Lexical analyzer errors."""


class LexicalError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self) -> str:
        return f"Erro léxico (linha {self.line}, coluna {self.column}): {self.message}"
