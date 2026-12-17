"""Symbol table with nested (static) scopes.

Each program, procedure and function opens a scope. A name is looked up in the
current scope first and then in the enclosing ones, up to the global scope.
Closed scopes are kept, so the whole table can be shown at the end.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Kind(Enum):
    # values are shown to the user, so they are in Portuguese
    PROGRAM = "programa"
    VARIABLE = "variável"
    PARAMETER = "parâmetro"
    PROCEDURE = "procedimento"
    FUNCTION = "função"


@dataclass
class Symbol:
    name: str
    kind: Kind
    type: Optional[str]                  # "inteiro", "booleano" or None
    line: int
    column: int
    scope: Optional["Scope"] = field(default=None, repr=False)
    params: list["Symbol"] = field(default_factory=list)       # procedures and functions
    uses: list[tuple[int, int]] = field(default_factory=list)  # (line, column)

    @property
    def is_subroutine(self) -> bool:
        return self.kind in (Kind.PROCEDURE, Kind.FUNCTION)

    def signature(self) -> str:
        if not self.is_subroutine:
            return ""
        return "(" + ", ".join(p.type for p in self.params) + ")"


@dataclass
class Scope:
    name: str
    level: int
    parent: Optional["Scope"] = None
    symbols: dict[str, Symbol] = field(default_factory=dict)

    @property
    def path(self) -> str:
        """Full scope name, e.g. 'P.calcula.auxiliar'."""
        return self.name if self.parent is None else f"{self.parent.path}.{self.name}"

    def lookup_local(self, name: str) -> Optional[Symbol]:
        return self.symbols.get(name)


class SymbolTable:
    def __init__(self):
        self.scopes: list[Scope] = []     # every scope ever opened, in order
        self.current: Optional[Scope] = None

    # ---------- scopes ----------
    def enter_scope(self, name: str) -> Scope:
        level = 0 if self.current is None else self.current.level + 1
        scope = Scope(name, level, self.current)
        self.scopes.append(scope)
        self.current = scope
        return scope

    def exit_scope(self) -> None:
        self.current = self.current.parent

    # ---------- symbols ----------
    def declare(self, symbol: Symbol) -> Optional[Symbol]:
        """Insert in the current scope.

        Returns the previous symbol when the name is already declared in this
        scope (and does not insert); returns None on success.
        """
        previous = self.current.lookup_local(symbol.name)
        if previous is not None:
            return previous
        symbol.scope = self.current
        self.current.symbols[symbol.name] = symbol
        return None

    def lookup(self, name: str) -> Optional[Symbol]:
        """Search the current scope and then the enclosing ones."""
        scope = self.current
        while scope is not None:
            symbol = scope.lookup_local(name)
            if symbol is not None:
                return symbol
            scope = scope.parent
        return None

    def __iter__(self):
        for scope in self.scopes:
            yield from scope.symbols.values()

    def __len__(self) -> int:
        return sum(len(s.symbols) for s in self.scopes)

    # ---------- display ----------
    def format(self) -> str:
        header = ("ESCOPO", "NÍVEL", "NOME", "CATEGORIA", "TIPO", "PARÂMETROS",
                  "DECLARAÇÃO", "USOS (linha)")
        rows = [header]
        for symbol in self:
            lines = dict.fromkeys(line for line, _ in symbol.uses)  # unique, in order
            uses = ", ".join(map(str, lines)) or "-"
            rows.append((
                symbol.scope.path,
                str(symbol.scope.level),
                symbol.name,
                symbol.kind.value,
                symbol.type or "-",
                symbol.signature() or "-",
                f"{symbol.line}:{symbol.column}",
                uses,
            ))
        widths = [max(len(row[i]) for row in rows) for i in range(len(header))]
        lines = [" | ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip()
                 for row in rows]
        lines.insert(1, "-+-".join("-" * w for w in widths))
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.format()
