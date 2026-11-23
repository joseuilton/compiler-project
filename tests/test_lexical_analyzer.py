import os
import unittest

from lexical import LexicalAnalyzer, TokenType as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def types(source):
    tokens, errors = LexicalAnalyzer(source).extract_tokens()
    return [t.type for t in tokens], errors


class TestLexicalAnalyzer(unittest.TestCase):
    def test_reserved_word_vs_id(self):
        t, _ = types("se seguro e eu")
        self.assertEqual(t, [T.SE, T.ID, T.E, T.ID, T.EOF])

    def test_lookahead_operators(self):
        t, e = types(":= == != >= <= : < >")
        self.assertEqual(t, [
            T.ASSIGN, T.EQUAL, T.NOT_EQUAL, T.GREATER_EQUAL, T.LESS_EQUAL,
            T.COLON, T.LESS, T.GREATER, T.EOF])
        self.assertEqual(e, [])

    def test_logical_operators_are_words(self):
        t, e = types("nao a e b ou c")
        self.assertEqual(t, [T.NAO, T.ID, T.E, T.ID, T.OU, T.ID, T.EOF])
        self.assertEqual(e, [])

    def test_comments_skipped_and_lines_counted(self):
        tokens, errors = LexicalAnalyzer("{ x }\n{ a\nb } id").extract_tokens()
        self.assertEqual(errors, [])
        self.assertEqual((tokens[0].type, tokens[0].line, tokens[0].column), (T.ID, 3, 5))

    def test_string(self):
        tokens, _ = LexicalAnalyzer('escreva("oi")').extract_tokens()
        self.assertEqual(tokens[2].type, T.CADEIA)
        self.assertEqual(tokens[2].lexeme, '"oi"')

    def test_lexical_errors(self):
        _, errors = types('a = b ! c @ "aberta')
        self.assertEqual(len(errors), 4)
        _, errors = types("{ aberto")
        self.assertEqual(len(errors), 1)

    def test_id_with_hyphen_is_three_tokens(self):
        t, e = types("MODELO-ERRADO")
        self.assertEqual(t, [T.ID, T.MINUS, T.ID, T.EOF])
        self.assertEqual(e, [])

    def test_model_example_has_no_errors(self):
        with open(os.path.join(ROOT, "examples", "modelo.sa"), encoding="utf-8") as f:
            tokens, errors = LexicalAnalyzer(f.read()).extract_tokens()
        self.assertEqual(errors, [])
        self.assertEqual(tokens[-1].type, T.EOF)


if __name__ == "__main__":
    unittest.main()
