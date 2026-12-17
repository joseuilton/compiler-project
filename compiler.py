"""Compiler orchestrator: chains the analysis phases.

1st stage (1ª VA): lexical -> syntactic -> symbol table.
2nd stage (2ª VA): the next phases (semantic analysis, code generation...) go
into `compile`, consuming `result.tree` and `result.symbol_table`.
"""
from dataclasses import dataclass, field
from typing import Optional

from lexical import LexicalAnalyzer, LexicalError, Token
from symbols import SymbolError, SymbolTable, SymbolTableBuilder
from syntax import Node, Step, SyntacticError, SyntaxAnalyzer


@dataclass
class CompilationResult:
    tokens: list[Token] = field(default_factory=list)
    lexical_errors: list[LexicalError] = field(default_factory=list)
    syntax_errors: list[SyntacticError] = field(default_factory=list)
    symbol_errors: list[SymbolError] = field(default_factory=list)
    tree: Optional[Node] = None
    symbol_table: Optional[SymbolTable] = None
    steps: list[Step] = field(default_factory=list)

    @property
    def errors(self) -> list:
        return [*self.lexical_errors, *self.syntax_errors, *self.symbol_errors]

    @property
    def success(self) -> bool:
        return not self.errors


class Compiler:
    def __init__(self, trace: bool = False):
        self.trace = trace

    def compile(self, source: str) -> CompilationResult:
        result = CompilationResult()

        # Phase 1: lexical analysis
        result.tokens, result.lexical_errors = LexicalAnalyzer(source).extract_tokens()
        if result.lexical_errors:
            # Without reliable tokens the parser would only report cascading errors.
            return result

        # Phase 2: syntax analysis
        syntax = SyntaxAnalyzer(result.tokens, trace=self.trace).verify()
        result.syntax_errors = syntax.errors
        result.tree = syntax.tree
        result.steps = syntax.steps
        if result.syntax_errors:
            # The tree is incomplete; the table would only report false errors.
            return result

        # Phase 3: symbol table
        result.symbol_table, result.symbol_errors = SymbolTableBuilder().build(result.tree)

        # 2nd-stage phases go here.
        return result

    def compile_file(self, path: str) -> CompilationResult:
        with open(path, encoding="utf-8") as f:
            return self.compile(f.read())
