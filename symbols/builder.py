"""Fills the symbol table by walking the syntax tree.

Rules:
- the program, each procedure and each function open a new scope;
- a subroutine's name goes into the enclosing scope *before* its body is
  visited, so it can call itself (recursion); its parameters and local
  variables go into its own scope;
- declarations come before commands in a block, so a name must be declared
  before it is used (no forward references between sibling subroutines);
- a name already declared in the *same* scope is an error (redeclaration);
  a name declared in an enclosing scope may be redeclared (shadowing);
- an ID used in a command or expression must be visible from the current
  scope; otherwise it is reported as undeclared.

The builder only runs on a tree without syntax errors.
"""
from lexical import Token, TokenType as T
from syntax import Node

from .errors import SymbolError
from .table import Kind, Symbol, SymbolTable


class SymbolTableBuilder:
    def __init__(self):
        self.table = SymbolTable()
        self.errors: list[SymbolError] = []

    def build(self, tree: Node) -> tuple[SymbolTable, list[SymbolError]]:
        self._visit(tree)
        return self.table, self.errors

    # ---------- walk ----------
    def _visit(self, node: Node) -> None:
        handler = getattr(self, f"_visit_{node.name}", None) if not node.is_terminal else None
        if handler is not None:
            handler(node)
        else:
            for child in node.children:
                self._visit(child)

    # <programa> ::= programa ID ; <bloco> .
    def _visit_programa(self, node: Node) -> None:
        name = node.children[1].token
        self.table.enter_scope(name.lexeme)
        self._declare(Symbol(name.lexeme, Kind.PROGRAM, None, name.line, name.column), name)
        self._visit(node.children[3])
        self.table.exit_scope()

    # <declaracao_variaveis> ::= ID <lista_ids> : <tipo>
    def _visit_declaracao_variaveis(self, node: Node) -> None:
        type_ = _type_name(node.children[3])
        for token in _ids(node.children[0], node.children[1]):
            self._declare(Symbol(token.lexeme, Kind.VARIABLE, type_, token.line, token.column), token)

    # <declaracao_procedimento> ::= procedimento ID <parametros_opc> ; <bloco>
    def _visit_declaracao_procedimento(self, node: Node) -> None:
        self._subroutine(node, Kind.PROCEDURE, None, node.children[2], node.children[4])

    # <declaracao_funcao> ::= funcao ID <parametros_opc> : <tipo> ; <bloco>
    def _visit_declaracao_funcao(self, node: Node) -> None:
        self._subroutine(node, Kind.FUNCTION, _type_name(node.children[4]),
                         node.children[2], node.children[6])

    def _subroutine(self, node: Node, kind: Kind, type_, params: Node, block: Node) -> None:
        name = node.children[1].token
        symbol = Symbol(name.lexeme, kind, type_, name.line, name.column)
        self._declare(symbol, name)          # in the enclosing scope
        self.table.enter_scope(name.lexeme)
        for param in _find_all(params, "parametro"):
            # <parametro> ::= ID : <tipo>
            token = param.children[0].token
            p = Symbol(token.lexeme, Kind.PARAMETER, _type_name(param.children[2]),
                       token.line, token.column)
            symbol.params.append(p)
            self._declare(p, token)
        self._visit(block)
        self.table.exit_scope()

    # <comando> ::= ID <resto_comando> | ...
    def _visit_comando(self, node: Node) -> None:
        self._use_if_id(node)

    # <fator> ::= ID <chamada_opc> | ...
    def _visit_fator(self, node: Node) -> None:
        self._use_if_id(node)

    def _use_if_id(self, node: Node) -> None:
        first = node.children[0]
        if first.is_terminal and first.symbol is T.ID:
            self._use(first.token)
        for child in node.children:
            self._visit(child)

    # ---------- table operations ----------
    def _declare(self, symbol: Symbol, token: Token) -> None:
        previous = self.table.declare(symbol)
        if previous is not None:
            self.errors.append(SymbolError(
                f"'{token.lexeme}' já foi declarado neste escopo "
                f"(como {previous.kind.value}, na linha {previous.line})", token))

    def _use(self, token: Token) -> None:
        symbol = self.table.lookup(token.lexeme)
        if symbol is None:
            self.errors.append(SymbolError(
                f"identificador '{token.lexeme}' não declarado", token))
        else:
            symbol.uses.append((token.line, token.column))


# ---------- tree helpers ----------
def _type_name(tipo: Node) -> str:
    """<tipo> ::= inteiro | booleano"""
    return tipo.children[0].token.lexeme


def _ids(first: Node, rest: Node) -> list[Token]:
    """ID <lista_ids>, where <lista_ids> ::= , ID <lista_ids> | ε"""
    tokens = [first.token]
    while rest.children:
        tokens.append(rest.children[1].token)
        rest = rest.children[2]
    return tokens


def _find_all(node: Node, name: str) -> list[Node]:
    """Nodes named `name` under `node`, left to right."""
    if node.is_terminal:
        return []
    if node.name == name:
        return [node]
    return [n for child in node.children for n in _find_all(child, name)]
