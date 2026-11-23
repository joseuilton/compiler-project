import os
import unittest

from lexical import LexicalAnalyzer
from syntax import SyntaxAnalyzer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse(source, trace=False):
    tokens, lexical_errors = LexicalAnalyzer(source).extract_tokens()
    assert not lexical_errors, lexical_errors
    return SyntaxAnalyzer(tokens, trace=trace).verify()


def program(body, declarations=""):
    return f"programa P;\n{declarations}\ninicio\n{body}\nfim."


def read_example(name):
    with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as f:
        return f.read()


class TestValidPrograms(unittest.TestCase):
    CASES = {
        "minimal": "programa P; inicio fim.",
        "assignment": program("x := 1;"),
        "call without parentheses": program("p;"),
        "empty call": program("p();"),
        "call with arguments": program("p(1, x + 2, f(y));"),
        "if without else": program("se x entao inicio fim;"),
        "if with else": program("se x > 1 entao inicio x := 1; fim senao inicio fim;"),
        "while": program("enquanto nao (x == 0) faca inicio pare; continue; fim;"),
        "return": program("retorna x * (y - 1);"),
        "write": program('escreva("a", x, "b", 1 + 2);'),
        "signs": program("x := -1 + 2 - 3; y := +x; z := -(1 - 2);"),
        "logical": program("x := a e b ou nao c e verdadeiro ou falso;"),
        "relational": program("x := a == b; x := a != b; x := a < b; x := a <= b;"
                              " x := a > b; x := a >= b;"),
        "several declarations": program("", "var a, b: inteiro; c: booleano; d: inteiro;"),
        "procedure without parameters": program("", "procedimento p; inicio fim;"),
        "function with parameters": program(
            "", "funcao f(a: inteiro, b: booleano): inteiro; var x: inteiro; inicio retorna a; fim;"),
        "nested subroutine": program(
            "", "procedimento p; procedimento q; inicio fim; inicio q; fim;"),
        "comments": "{ topo } programa P; { meio } inicio { dentro } fim. { fim }",
    }

    def test_accepts(self):
        for name, source in self.CASES.items():
            with self.subTest(case=name):
                r = parse(source)
                self.assertTrue(r.accepted, [str(e) for e in r.errors])

    def test_examples(self):
        for name in ("modelo.sa", "completo.sa"):
            with self.subTest(example=name):
                r = parse(read_example(name))
                self.assertTrue(r.accepted, [str(e) for e in r.errors])

    def test_tree_leaves_are_the_tokens(self):
        source = read_example("completo.sa")
        tokens, _ = LexicalAnalyzer(source).extract_tokens()
        r = SyntaxAnalyzer(tokens).verify()
        self.assertEqual(r.tree.tokens(), tokens[:-1])  # everything but $

    def test_tree_follows_the_grammar(self):
        r = parse("programa P; inicio x := 1; fim.")
        self.assertEqual([c.name for c in r.tree.children],
                         ["PROGRAMA", "ID", "SEMICOLON", "bloco", "DOT"])
        self.assertEqual(r.tree.children[1].token.lexeme, "P")

    def test_accepts_token_generator(self):
        lexer = LexicalAnalyzer("programa P; inicio fim.")

        def tokens():
            while True:
                t = lexer.next_token()
                yield t
                if t.type.name == "EOF":
                    return

        self.assertTrue(SyntaxAnalyzer(tokens()).verify().accepted)

    def test_trace(self):
        r = parse("programa P; inicio fim.", trace=True)
        self.assertEqual(r.steps[0].stack, "$ <programa>")
        self.assertEqual(r.steps[0].action, "<programa> → PROGRAMA ID SEMICOLON <bloco> DOT")
        self.assertEqual(r.steps[-1].action, "aceita")


class TestInvalidPrograms(unittest.TestCase):
    # source -> (line, column, message fragment) of the FIRST error
    CASES = {
        "missing final dot": ("programa P; inicio fim", (1, 23, "esperado '.'")),
        "missing semicolon": (program("x := 1\ny := 2;"), (5, 1, "esperado ';'")),
        "if without block": (program("se x entao y := 1;"), (4, 12, "esperado 'inicio'")),
        "missing entao": (program("se x inicio fim;"), (4, 6, "")),
        "empty expression": (program("x := ;"), (4, 6, "um de")),
        "double operator": (program("x := 1 + * 2;"), (4, 10, "")),
        "declaration without type": ("programa P; var x; inicio fim.", (1, 18, "")),
        "var without identifier": ("programa P; var : inteiro; inicio fim.",
                                   (1, 17, "identificador")),
        "empty write": (program("escreva();"), (4, 9, "")),
        "parameter without type": ("programa P; procedimento p(a); inicio fim; inicio fim.",
                                   (1, 29, "esperado ':'")),
        "function without return type": ("programa P; funcao f; inicio fim; inicio fim.",
                                         (1, 21, "esperado ':'")),
        "tokens after the end": ("programa P; inicio fim. x", (1, 25, "fim de arquivo")),
        "empty file": ("", (1, 1, "esperado 'programa', encontrado fim de arquivo")),
        "unclosed parenthesis": (program("x := (1 + 2;"), (4, 12, "esperado ')'")),
        # the sign may only appear at the start of a simple expression
        "sign in the middle": (program("x := 1 + -2;"), (4, 10, "um de")),
        "declarations out of order": (
            "programa P; procedimento p; inicio fim; var x: inteiro; inicio fim.", (1, 41, "")),
    }

    def test_rejects_with_position(self):
        for name, (source, (line, column, fragment)) in self.CASES.items():
            with self.subTest(case=name):
                r = parse(source)
                self.assertFalse(r.accepted)
                e = r.errors[0]
                self.assertEqual((e.line, e.column), (line, column), str(e))
                self.assertIn(fragment, e.message)

    def test_rejected_example_from_pdf(self):
        # The PDF lists 3 errors: line 1 ('-'), line 4/5 (missing ';'), lines 5/6 (missing inicio).
        r = parse(read_example("modelo_erro.sa"))
        self.assertEqual([(e.line, e.column, e.message) for e in r.errors], [
            (1, 16, "esperado ';', encontrado '-'"),
            (5, 3, "esperado ';', encontrado 'se'"),
            (6, 5, "esperado 'inicio', encontrado 'escreva'"),
        ])

    def test_recovery_finds_independent_errors(self):
        source = program("x := ;\ny := 1 +;\nz := 2;\nescreva(;")
        r = parse(source)
        self.assertEqual([e.line for e in r.errors], [4, 5, 7])

    def test_always_terminates(self):
        # Nonsense input must not hang the parser.
        for source in ["fim fim fim", ";;;;", "programa", "inicio ( ( ( ( fim .",
                       "programa P; inicio se se se se fim.", ") ) ) programa P;"]:
            with self.subTest(source=source):
                self.assertFalse(parse(source).accepted)


if __name__ == "__main__":
    unittest.main()
