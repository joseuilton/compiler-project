"""Lexical analyzer: a hand-written finite automaton."""
from .chars import is_digit, is_letter, is_whitespace
from .errors import LexicalError
from .tokens import LOOKAHEAD_OPERATORS, RESERVED_WORDS, SINGLE_CHAR_SYMBOLS, Token, TokenType

NUL = "\0"  # end-of-input sentinel


class LexicalAnalyzer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1

    # ---------- reading helpers ----------
    def _at_end(self) -> bool:
        return self.pos >= len(self.source)

    def _current(self) -> str:
        return NUL if self._at_end() else self.source[self.pos]

    def _peek(self) -> str:
        return self.source[self.pos + 1] if self.pos + 1 < len(self.source) else NUL

    def _advance(self) -> str:
        c = self.source[self.pos]
        self.pos += 1
        if c == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return c

    # ---------- public API ----------
    def extract_tokens(self):
        """Reads the whole source. Returns (tokens, errors); does not stop at the first error."""
        tokens, errors = [], []
        while True:
            try:
                token = self.next_token()
            except LexicalError as e:
                errors.append(e)
                continue
            tokens.append(token)
            if token.type is TokenType.EOF:
                break
        return tokens, errors

    def next_token(self) -> Token:
        self._skip_whitespace_and_comments()
        line, column = self.line, self.column  # position where the token STARTS

        if self._at_end():
            return Token(TokenType.EOF, "$", line, column)

        c = self._current()
        if is_letter(c):
            return self._read_identifier(line, column)
        if is_digit(c):
            return self._read_number(line, column)
        if c == '"':
            return self._read_string(line, column)
        if c in ":=!<>":
            return self._read_operator(line, column)
        if c in SINGLE_CHAR_SYMBOLS:
            self._advance()
            return Token(SINGLE_CHAR_SYMBOLS[c], c, line, column)

        self._advance()  # consume the character so the analyzer does not get stuck
        raise LexicalError(f"caractere inválido {c!r}", line, column)

    # ---------- automaton states ----------
    def _skip_whitespace_and_comments(self) -> None:
        while not self._at_end():
            c = self._current()
            if is_whitespace(c):
                self._advance()
            elif c == "{":
                self._skip_comment()
            else:
                break

    def _skip_comment(self) -> None:
        """Comment { ... }: may span several lines and does not nest."""
        line, column = self.line, self.column
        self._advance()  # {
        while not self._at_end():
            if self._advance() == "}":
                return
        raise LexicalError("comentário não fechado (esperado '}')", line, column)

    def _read_identifier(self, line: int, column: int) -> Token:
        start = self.pos
        while is_letter(self._current()) or is_digit(self._current()) or self._current() == "_":
            self._advance()
        lexeme = self.source[start:self.pos]
        token_type = RESERVED_WORDS.get(lexeme, TokenType.ID)
        return Token(token_type, lexeme, line, column)

    def _read_number(self, line: int, column: int) -> Token:
        start = self.pos
        while is_digit(self._current()):
            self._advance()
        return Token(TokenType.NUM, self.source[start:self.pos], line, column)

    def _read_string(self, line: int, column: int) -> Token:
        start = self.pos
        self._advance()  # opening quote
        while not self._at_end() and self._current() != '"' and self._current() != "\n":
            self._advance()
        if self._current() != '"':
            raise LexicalError("cadeia não fechada", line, column)
        self._advance()  # closing quote
        return Token(TokenType.CADEIA, self.source[start:self.pos], line, column)

    def _read_operator(self, line: int, column: int) -> Token:
        """Handles : := = == ! != < <= > >= (one character of lookahead)."""
        c = self._advance()
        pair = c + self._current()
        if pair in LOOKAHEAD_OPERATORS:
            self._advance()
            return Token(LOOKAHEAD_OPERATORS[pair], pair, line, column)
        if c in LOOKAHEAD_OPERATORS:
            return Token(LOOKAHEAD_OPERATORS[c], c, line, column)
        if c == "=":
            raise LexicalError("'=' isolado (esperado '==' ou ':=')", line, column)
        raise LexicalError("'!' isolado (esperado '!='; a negação é 'nao')", line, column)
