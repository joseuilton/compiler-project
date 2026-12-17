import unittest

from compiler import Compiler
from symbols import Kind, Symbol, SymbolTable


def build(source):
    r = Compiler().compile(source)
    assert not r.lexical_errors and not r.syntax_errors, r.errors
    return r.symbol_table, r.symbol_errors


def find(table, scope_path, name):
    for symbol in table:
        if symbol.scope.path == scope_path and symbol.name == name:
            return symbol
    raise AssertionError(f"{name} não está em {scope_path}")


class TestSymbolTableStructure(unittest.TestCase):
    def test_declare_and_lookup_through_scopes(self):
        t = SymbolTable()
        t.enter_scope("P")
        self.assertIsNone(t.declare(Symbol("x", Kind.VARIABLE, "inteiro", 1, 1)))
        t.enter_scope("f")
        self.assertIsNone(t.declare(Symbol("x", Kind.VARIABLE, "booleano", 2, 1)))
        self.assertEqual(t.lookup("x").type, "booleano")   # shadowing
        t.exit_scope()
        self.assertEqual(t.lookup("x").type, "inteiro")
        self.assertIsNone(t.lookup("y"))

    def test_redeclaration_returns_previous(self):
        t = SymbolTable()
        t.enter_scope("P")
        first = Symbol("x", Kind.VARIABLE, "inteiro", 1, 1)
        t.declare(first)
        self.assertIs(t.declare(Symbol("x", Kind.VARIABLE, "booleano", 2, 1)), first)
        self.assertEqual(len(t), 1)

    def test_closed_scopes_are_kept(self):
        t = SymbolTable()
        t.enter_scope("P")
        t.enter_scope("f")
        t.exit_scope()
        t.exit_scope()
        self.assertEqual([s.path for s in t.scopes], ["P", "P.f"])
        self.assertIsNone(t.current)


class TestSymbolTableBuilder(unittest.TestCase):
    SOURCE = """programa P;
var x, y: inteiro;
    ok: booleano;
procedimento proc(a: inteiro, b: booleano);
var x: booleano;
inicio
  x := b;
  y := a;
fim;
funcao fat(n: inteiro): inteiro;
inicio
  retorna n * fat(n - 1);
fim;
inicio
  x := fat(3);
  proc(x, ok);
fim."""

    def setUp(self):
        self.table, self.errors = build(self.SOURCE)

    def test_no_errors(self):
        self.assertEqual(self.errors, [])

    def test_scopes_and_levels(self):
        levels = {s.path: s.level for s in self.table.scopes}
        self.assertEqual(levels, {"P": 0, "P.proc": 1, "P.fat": 1})

    def test_kinds_and_types(self):
        expected = {
            ("P", "P"): (Kind.PROGRAM, None),
            ("P", "x"): (Kind.VARIABLE, "inteiro"),
            ("P", "ok"): (Kind.VARIABLE, "booleano"),
            ("P", "proc"): (Kind.PROCEDURE, None),
            ("P", "fat"): (Kind.FUNCTION, "inteiro"),
            ("P.proc", "a"): (Kind.PARAMETER, "inteiro"),
            ("P.proc", "x"): (Kind.VARIABLE, "booleano"),
            ("P.fat", "n"): (Kind.PARAMETER, "inteiro"),
        }
        for (scope, name), (kind, type_) in expected.items():
            with self.subTest(name=name, scope=scope):
                s = find(self.table, scope, name)
                self.assertEqual((s.kind, s.type), (kind, type_))

    def test_subroutine_parameters(self):
        self.assertEqual(find(self.table, "P", "proc").signature(), "(inteiro, booleano)")
        self.assertEqual(find(self.table, "P", "fat").signature(), "(inteiro)")

    def test_declaration_position(self):
        s = find(self.table, "P", "ok")
        self.assertEqual((s.line, s.column), (3, 5))

    def test_uses_resolve_to_innermost_scope(self):
        self.assertEqual([l for l, _ in find(self.table, "P.proc", "x").uses], [7])
        self.assertEqual([l for l, _ in find(self.table, "P", "x").uses], [15, 16])
        self.assertEqual([l for l, _ in find(self.table, "P", "y").uses], [8])

    def test_recursion_is_allowed(self):
        self.assertEqual([l for l, _ in find(self.table, "P", "fat").uses], [12, 15])

    def test_format_has_one_row_per_symbol(self):
        lines = self.table.format().splitlines()
        self.assertEqual(len(lines), 2 + len(self.table))
        self.assertIn("CATEGORIA", lines[0])


class TestSymbolErrors(unittest.TestCase):
    def messages(self, source):
        _, errors = build(source)
        return [(e.line, e.column, e.message) for e in errors]

    def test_redeclared_variable(self):
        errors = self.messages("programa P;\nvar x: inteiro;\n    x: booleano;\ninicio fim.")
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][:2], (3, 5))
        self.assertIn("já foi declarado", errors[0][2])

    def test_repeated_parameter(self):
        errors = self.messages(
            "programa P;\nprocedimento p(a: inteiro, a: inteiro);\ninicio fim;\ninicio fim.")
        self.assertEqual(len(errors), 1)
        self.assertIn("'a' já foi declarado", errors[0][2])

    def test_local_conflicting_with_parameter(self):
        errors = self.messages(
            "programa P;\nprocedimento p(a: inteiro);\nvar a: inteiro;\ninicio fim;\ninicio fim.")
        self.assertEqual(len(errors), 1)

    def test_subroutine_named_like_global(self):
        errors = self.messages(
            "programa P;\nvar p: inteiro;\nprocedimento p;\ninicio fim;\ninicio fim.")
        self.assertEqual(len(errors), 1)

    def test_shadowing_is_not_an_error(self):
        self.assertEqual(self.messages(
            "programa P;\nvar x: inteiro;\nprocedimento p(x: booleano);\ninicio fim;\n"
            "inicio fim."), [])

    def test_undeclared_in_command_and_expression(self):
        errors = self.messages("programa P;\nvar x: inteiro;\ninicio\n  y := x + z;\n  q;\nfim.")
        self.assertEqual([(l, c) for l, c, _ in errors], [(4, 3), (4, 12), (5, 3)])
        self.assertTrue(all("não declarado" in m for _, _, m in errors))

    def test_local_not_visible_outside(self):
        errors = self.messages(
            "programa P;\nprocedimento p;\nvar t: inteiro;\ninicio fim;\ninicio t := 1; fim.")
        self.assertEqual(len(errors), 1)
        self.assertIn("'t' não declarado", errors[0][2])

    def test_no_forward_reference(self):
        errors = self.messages(
            "programa P;\nprocedimento a;\ninicio b; fim;\nprocedimento b;\ninicio a; fim;\n"
            "inicio fim.")
        self.assertEqual(len(errors), 1)
        self.assertIn("'b' não declarado", errors[0][2])

    def test_not_built_when_syntax_fails(self):
        r = Compiler().compile("programa P; inicio y := 1 fim.")
        self.assertIsNone(r.symbol_table)
        self.assertEqual(r.symbol_errors, [])

    def test_errors_fail_compilation(self):
        r = Compiler().compile("programa P; inicio y := 1; fim.")
        self.assertFalse(r.success)
        self.assertEqual(len(r.errors), 1)


if __name__ == "__main__":
    unittest.main()
