"""Syntax tree (derivation tree) built by the parser.

It is ready for the 2nd stage (2ª VA): semantic analysis and code generation
walk these nodes.
"""
from dataclasses import dataclass, field
from typing import Optional

from lexical import Token

from .grammar import is_terminal


@dataclass
class Node:
    symbol: object                       # str (non-terminal) or TokenType (terminal)
    children: list["Node"] = field(default_factory=list)
    token: Optional[Token] = None        # set on matched terminals

    @property
    def is_terminal(self) -> bool:
        return is_terminal(self.symbol)

    @property
    def name(self) -> str:
        return self.symbol.name if self.is_terminal else self.symbol

    def format(self, level: int = 0) -> str:
        indent = "  " * level
        if self.is_terminal:
            lexeme = repr(self.token.lexeme) if self.token else "<ausente>"
            return f"{indent}{self.name} {lexeme}"
        if not self.children:
            return f"{indent}{self.name} → ε"
        return "\n".join([f"{indent}{self.name}"] +
                         [c.format(level + 1) for c in self.children])

    def __str__(self) -> str:
        return self.format()

    def tokens(self) -> list[Token]:
        """Leaves of the tree, from left to right."""
        if self.is_terminal:
            return [self.token] if self.token else []
        return [t for c in self.children for t in c.tokens()]
