"""Syntax analyzer errors."""
from lexical import Token
from lexical.tokens import describe


class SyntacticError(Exception):
    def __init__(self, expected, found: Token):
        self.expected = sorted(expected, key=lambda t: t.value)
        self.found = found
        self.line = found.line
        self.column = found.column
        super().__init__(self.message)

    @property
    def message(self) -> str:
        names = [describe(t) for t in self.expected]
        expected = names[0] if len(names) == 1 else "um de " + ", ".join(names)
        if self.found.type.name == "EOF":
            found = "fim de arquivo"
        else:
            found = repr(self.found.lexeme)
        return f"esperado {expected}, encontrado {found}"

    def __str__(self) -> str:
        return f"Erro sintático (linha {self.line}, coluna {self.column}): {self.message}"
