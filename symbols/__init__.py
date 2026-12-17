"""Symbol table, filled by walking the syntax tree."""
from .builder import SymbolTableBuilder
from .errors import SymbolError
from .table import Kind, Scope, Symbol, SymbolTable

__all__ = ["Kind", "Scope", "Symbol", "SymbolError", "SymbolTable", "SymbolTableBuilder"]
