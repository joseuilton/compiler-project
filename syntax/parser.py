"""Non-recursive predictive top-down parser (stack + table M).

Algorithm (Dragon Book, §4.4.4):
    stack = [$, <programa>]
    repeat
        X = top of stack, a = current token
        if X is a terminal: if X == a, pop and advance; otherwise, error
        if X is a non-terminal: if M[X, a] = X → Y1..Yn, pop X and push Yn..Y1;
                                otherwise, error
    until X == $ and a == $

Error recovery (panic mode, §4.4.5):
- Non-terminal X that derives ε and has no entry M[X, a]: apply X → ε.
  The error is then detected at the next terminal, with a more precise message.
- Expected terminal X different from a: skip tokens until X or a
  synchronizing token (';', 'fim', start of a command...). If X was found,
  match it; otherwise assume X was missing and pop it.
- Non-terminal X with no entry M[X, a]: skip tokens until a ∈ FIRST(X)
  (retry X) or a ∈ FOLLOW(X) (pop X).
- After an error, new errors are only reported once some token has been
  matched. This avoids cascading errors.
"""
from dataclasses import dataclass, field
from typing import Iterable, Optional

from lexical import Token, TokenType

from .errors import SyntacticError
from .grammar import GRAMMAR, START_SYMBOL, format_production, format_symbol, is_terminal
from .sets import END, build_ll1_table
from .tree import Node

FIRST, FOLLOW, TABLE = build_ll1_table()

# Tokens that usually mark the start or end of a construct.
SYNC_TOKENS = frozenset({
    TokenType.SEMICOLON, TokenType.INICIO, TokenType.FIM, TokenType.VAR,
    TokenType.PROCEDIMENTO, TokenType.FUNCAO, TokenType.SE, TokenType.ENQUANTO,
    TokenType.RETORNA, TokenType.ESCREVA, TokenType.PARE, TokenType.CONTINUE,
    TokenType.ENTAO, TokenType.FACA, TokenType.SENAO,
})


@dataclass
class Step:
    """One line of the algorithm trace (stack | input | action)."""
    stack: str
    input: str
    action: str


@dataclass
class SyntaxResult:
    tree: Node
    errors: list[SyntacticError] = field(default_factory=list)
    steps: list[Step] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return not self.errors


class SyntaxAnalyzer:
    def __init__(self, tokens: Iterable[Token], trace: bool = False):
        self._tokens = iter(tokens)
        self._current: Optional[Token] = None
        self._trace = trace
        self._recovering = False
        self._advance()

    # ---------- input ----------
    def _advance(self) -> None:
        previous = self._current
        try:
            self._current = next(self._tokens)
        except StopIteration:
            # Input ended without an explicit EOF: create one at the end.
            if previous is not None and previous.type is END:
                return
            line, column = (previous.line, previous.column) if previous else (1, 1)
            self._current = Token(END, "$", line, column)

    # ---------- errors ----------
    def _error(self, expected) -> None:
        if not self._recovering:
            self.errors.append(SyntacticError(expected, self._current))
        self._recovering = True

    def _match(self, node: Node) -> None:
        node.token = self._current
        self._advance()
        self._recovering = False

    # ---------- algorithm ----------
    def verify(self) -> SyntaxResult:
        self.errors: list[SyntacticError] = []
        self.steps: list[Step] = []
        root = Node(START_SYMBOL)
        stack: list[tuple[object, Optional[Node]]] = [(END, None), (START_SYMBOL, root)]

        while True:
            top, node = stack[-1]
            a = self._current

            if top is END:
                if a.type is END:
                    self._record(stack, "aceita" if not self.errors else "fim (com erros)")
                    break
                self._record(stack, "erro: tokens após o fim do programa")
                self._error({END})
                break

            if is_terminal(top):
                if top is a.type:
                    self._record(stack, f"casa {a.lexeme!r}")
                    stack.pop()
                    self._match(node)
                    continue
                self._record(stack, f"erro: esperado {top.name}")
                self._error({top})
                while (self._current.type is not top
                       and self._current.type not in SYNC_TOKENS
                       and self._current.type is not END):
                    self._advance()
                stack.pop()
                if self._current.type is top:
                    self._match(node)
                # otherwise assume the terminal was missing
                continue

            body = TABLE.get((top, a.type))
            if body is None and [] in GRAMMAR[top]:
                body = []  # X → ε by default; the error shows up at the next terminal
            if body is not None:
                self._record(stack, format_production(top, body))
                stack.pop()
                node.children = [Node(s) for s in body]
                for child in reversed(node.children):
                    stack.append((child.symbol, child))
                continue

            self._record(stack, f"erro: M[{top}, {a.type.name}] vazia")
            self._error({t for (nt, t) in TABLE if nt == top})
            while (self._current.type not in FIRST[top]
                   and self._current.type not in FOLLOW[top]
                   and self._current.type is not END):
                self._advance()
            if self._current.type not in FIRST[top]:
                stack.pop()  # give up on X and continue with what follows it

        return SyntaxResult(root, self.errors, self.steps)

    def _record(self, stack, action: str) -> None:
        if self._trace:
            content = " ".join("$" if s is END else format_symbol(s) for s, _ in stack)
            self.steps.append(Step(content, self._current.lexeme, action))
