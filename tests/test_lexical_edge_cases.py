import os
import unittest

from lexical import RESERVED_WORDS, LexicalAnalyzer, TokenType as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def analyze(source):
    return LexicalAnalyzer(source).extract_tokens()


def types(source):
    tokens, errors = analyze(source)
    return [t.type for t in tokens], errors


def read_example(name):
    with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as f:
        return f.read()


class TestLexicalEdgeCases(unittest.TestCase):
    def test_empty_source(self):
        t, e = types("")
        self.assertEqual(t, [T.EOF])
        self.assertEqual(e, [])

    def test_every_reserved_word(self):
        self.assertEqual(len(RESERVED_WORDS), 22)
        for lexeme, token_type in RESERVED_WORDS.items():
            with self.subTest(lexeme=lexeme):
                t, e = types(lexeme)
                self.assertEqual(t, [token_type, T.EOF])
                self.assertEqual(e, [])

    def test_reserved_words_are_case_sensitive(self):
        t, _ = types("Se SE se")
        self.assertEqual(t, [T.ID, T.ID, T.SE, T.EOF])

    def test_punctuation_and_arithmetic_operators(self):
        t, e = types("+ - * / ( ) , ; : .")
        self.assertEqual(t, [
            T.PLUS, T.MINUS, T.TIMES, T.DIVIDE, T.LPAREN, T.RPAREN, T.COMMA,
            T.SEMICOLON, T.COLON, T.DOT, T.EOF])
        self.assertEqual(e, [])

    def test_identifier_with_digits_and_underscore(self):
        tokens, e = analyze("a_1b2")
        self.assertEqual([t.type for t in tokens], [T.ID, T.EOF])
        self.assertEqual(tokens[0].lexeme, "a_1b2")
        self.assertEqual(e, [])

    def test_identifier_cannot_start_with_underscore(self):
        t, e = types("_x")
        self.assertEqual(t, [T.ID, T.EOF])
        self.assertEqual(len(e), 1)

    def test_number_followed_by_letter_is_two_tokens(self):
        t, e = types("12abc")
        self.assertEqual(t, [T.NUM, T.ID, T.EOF])
        self.assertEqual(e, [])

    def test_division_is_not_a_comment(self):
        t, _ = types("a / b // c")
        self.assertEqual(t, [T.ID, T.DIVIDE, T.ID, T.DIVIDE, T.DIVIDE, T.ID, T.EOF])

    def test_comment_at_end_without_newline(self):
        t, e = types("x { fim }")
        self.assertEqual(t, [T.ID, T.EOF])
        self.assertEqual(e, [])

    def test_comment_ends_at_first_closing_brace(self):
        # Comments do not nest: "{ a { b }" closes at the first '}'.
        t, e = types("{ a { b } c }")
        self.assertEqual(t, [T.ID, T.EOF])
        self.assertEqual(len(e), 1)  # the leftover '}' is an invalid character

    def test_braces_inside_string_are_not_a_comment(self):
        tokens, e = analyze('"a { b } c"')
        self.assertEqual([t.type for t in tokens], [T.CADEIA, T.EOF])
        self.assertEqual(tokens[0].lexeme, '"a { b } c"')
        self.assertEqual(e, [])

    def test_assignment_is_one_token(self):
        t, e = types("x:=1")
        self.assertEqual(t, [T.ID, T.ASSIGN, T.NUM, T.EOF])
        self.assertEqual(e, [])

    def test_colon_space_equal(self):
        t, e = types(": =")
        self.assertEqual(t, [T.COLON, T.EOF])
        self.assertEqual(len(e), 1)  # lone '='

    def test_adjacent_operators(self):
        t, e = types("a>=b a!==b a<=-1")
        self.assertEqual(t, [
            T.ID, T.GREATER_EQUAL, T.ID,
            T.ID, T.NOT_EQUAL, T.ID,
            T.ID, T.LESS_EQUAL, T.MINUS, T.NUM,
            T.EOF])
        self.assertEqual(len(e), 1)  # the leftover '=' in "!=="

    def test_old_language_symbols_are_errors(self):
        _, e = types("a && b || c")
        self.assertEqual(len(e), 4)

    def test_string_cannot_span_lines(self):
        _, errors = analyze('"abc\ndef')
        self.assertEqual(errors[0].message, "cadeia não fechada")
        self.assertEqual((errors[0].line, errors[0].column), (1, 1))

    def test_error_position_is_token_start(self):
        _, errors = analyze('x := "abc')
        self.assertEqual((errors[0].line, errors[0].column), (1, 6))

    def test_continues_after_error(self):
        t, e = types("a @ b")
        self.assertEqual(t, [T.ID, T.ID, T.EOF])
        self.assertEqual(len(e), 1)

    def test_windows_line_endings(self):
        tokens, _ = analyze("a\r\nb")
        self.assertEqual((tokens[1].line, tokens[1].column), (2, 1))

    def test_eof_position(self):
        tokens, _ = analyze("a\n")
        self.assertEqual((tokens[-1].type, tokens[-1].line, tokens[-1].column), (T.EOF, 2, 1))

    def test_syntax_error_example_has_no_lexical_errors(self):
        # modelo_erro.sa only has syntax errors; the lexer must accept everything.
        _, errors = analyze(read_example("modelo_erro.sa"))
        self.assertEqual(errors, [])

    def test_lexical_errors_example(self):
        _, errors = analyze(read_example("erros_lexicos.sa"))
        self.assertEqual([(e.line, e.column) for e in errors],
                         [(5, 7), (6, 12), (7, 10), (8, 13), (9, 5)])


if __name__ == "__main__":
    unittest.main()
