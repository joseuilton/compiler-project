"""FIRST, FOLLOW and the predictive parsing table M (Dragon Book algorithms, §4.4).

Everything is computed from syntax/grammar.py when the parser module is
imported. If the grammar is not LL(1), building the table reports the conflicts.
"""
from dataclasses import dataclass

from lexical import TokenType

from .grammar import GRAMMAR, START_SYMBOL, format_production, is_terminal

END = TokenType.EOF  # the $ symbol
EPS = "ε"            # ε marker inside FIRST sets


def compute_first(grammar=GRAMMAR) -> dict[str, set]:
    """FIRST of each non-terminal, by fixed point. Contains EPS if it derives ε."""
    first = {a: set() for a in grammar}
    changed = True
    while changed:
        changed = False
        for head, alternatives in grammar.items():
            for body in alternatives:
                new = first_of_sequence(body, first)
                if not new <= first[head]:
                    first[head] |= new
                    changed = True
    return first


def first_of_sequence(sequence, first) -> set:
    """FIRST(X1 X2 ... Xn). Contains EPS if every Xi derives ε (or n = 0)."""
    result = set()
    for symbol in sequence:
        if is_terminal(symbol):
            result.add(symbol)
            return result
        result |= first[symbol] - {EPS}
        if EPS not in first[symbol]:
            return result
    result.add(EPS)
    return result


def compute_follow(grammar=GRAMMAR, first=None) -> dict[str, set]:
    """FOLLOW of each non-terminal, by fixed point."""
    first = first or compute_first(grammar)
    follow = {a: set() for a in grammar}
    follow[START_SYMBOL].add(END)
    changed = True
    while changed:
        changed = False
        for head, alternatives in grammar.items():
            for body in alternatives:
                for i, symbol in enumerate(body):
                    if is_terminal(symbol):
                        continue
                    rest = first_of_sequence(body[i + 1:], first)
                    new = rest - {EPS}
                    if EPS in rest:
                        new |= follow[head]
                    if not new <= follow[symbol]:
                        follow[symbol] |= new
                        changed = True
    return follow


@dataclass(frozen=True)
class Conflict:
    non_terminal: str
    terminal: TokenType
    productions: tuple

    def __str__(self) -> str:
        alts = " | ".join(format_production(self.non_terminal, p) for p in self.productions)
        return f"M[{self.non_terminal}, {self.terminal.name}]: {alts}"


class NotLL1Error(Exception):
    def __init__(self, conflicts):
        self.conflicts = conflicts
        super().__init__("a gramática não é LL(1):\n" + "\n".join(map(str, conflicts)))


def build_table(grammar=GRAMMAR, first=None, follow=None):
    """Table M[A, a] -> production body. Returns (table, conflicts)."""
    first = first or compute_first(grammar)
    follow = follow or compute_follow(grammar, first)
    table: dict[tuple, list] = {}
    conflicts = []

    def insert(a, t, body):
        previous = table.get((a, t))
        if previous is not None and previous is not body:
            conflicts.append(Conflict(a, t, (previous, body)))
        else:
            table[(a, t)] = body

    for head, alternatives in grammar.items():
        for body in alternatives:
            f = first_of_sequence(body, first)
            for t in f - {EPS}:
                insert(head, t, body)
            if EPS in f:
                for t in follow[head]:
                    insert(head, t, body)
    return table, conflicts


def build_ll1_table(grammar=GRAMMAR):
    """Same as build_table, but raises NotLL1Error if there is any conflict."""
    first = compute_first(grammar)
    follow = compute_follow(grammar, first)
    table, conflicts = build_table(grammar, first, follow)
    if conflicts:
        raise NotLL1Error(conflicts)
    return first, follow, table
