import contextlib
import io
import os
import unittest

from compiler import Compiler
from main import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def example(name):
    return os.path.join(ROOT, "examples", name)


class TestCompiler(unittest.TestCase):
    def test_valid_program(self):
        r = Compiler().compile_file(example("modelo.sa"))
        self.assertTrue(r.success)
        self.assertEqual(r.tree.name, "programa")

    def test_lexical_error_stops_before_parsing(self):
        r = Compiler().compile("programa P; inicio x := @; fim.")
        self.assertEqual(len(r.lexical_errors), 1)
        self.assertEqual(r.syntax_errors, [])
        self.assertIsNone(r.tree)
        self.assertFalse(r.success)

    def test_syntax_error(self):
        r = Compiler().compile("programa P; inicio x := 1 fim.")
        self.assertEqual(r.lexical_errors, [])
        self.assertEqual(len(r.syntax_errors), 1)
        self.assertFalse(r.success)

    def test_command_line_exit_codes(self):
        cases = {"modelo.sa": 0, "completo.sa": 0, "exemplo_completo.sa": 0,
                 "modelo_erro.sa": 1,
                 "erros_lexicos.sa": 1, "erros_simbolos.sa": 1,
                 "nao_existe.sa": 2}
        for name, code in cases.items():
            with self.subTest(file=name):
                with contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(main([example(name)]), code)


if __name__ == "__main__":
    unittest.main()
