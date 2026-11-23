#Analisador léxico: autômato finito.
from .caracteres import eh_digito, eh_espaco, eh_letra
from .erros import ErroLexico
from .tokens import PALAVRAS_RESERVADAS, SIMBOLOS_SIMPLES, Token, TipoToken

NUL = "\0"  # sentinela de fim de arquivo


class Lexer:
    def __init__(self, fonte: str):
        self.fonte = fonte
        self.pos = 0
        self.linha = 1
        self.coluna = 1

    # ---------- utilitários de leitura ----------
    def _fim(self) -> bool:
        return self.pos >= len(self.fonte)

    def _atual(self) -> str:
        return NUL if self._fim() else self.fonte[self.pos]

    def _proximo(self) -> str:
        return self.fonte[self.pos + 1] if self.pos + 1 < len(self.fonte) else NUL

    def _avancar(self) -> str:
        c = self.fonte[self.pos]
        self.pos += 1
        if c == "\n":
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return c

    # ---------- API pública ----------
    def analisar(self):
        """Lê o arquivo inteiro. Retorna (tokens, erros); não para no primeiro erro."""
        tokens, erros = [], []
        while True:
            try:
                token = self.proximo_token()
            except ErroLexico as e:
                erros.append(e)
                continue
            tokens.append(token)
            if token.tipo is TipoToken.EOF:
                break
        return tokens, erros

    def proximo_token(self) -> Token:
        self._pular_espacos_e_comentarios()
        linha, coluna = self.linha, self.coluna  # posição de INÍCIO do token

        if self._fim():
            return Token(TipoToken.EOF, "$", linha, coluna)

        c = self._atual()
        if eh_letra(c):
            return self._ler_identificador(linha, coluna)
        if eh_digito(c):
            return self._ler_numero(linha, coluna)
        if c == '"':
            return self._ler_cadeia(linha, coluna)
        if c in "=!<>&|":
            return self._ler_operador(linha, coluna)
        if c in SIMBOLOS_SIMPLES:
            self._avancar()
            return Token(SIMBOLOS_SIMPLES[c], c, linha, coluna)

        self._avancar()  # consome o caractere para não travar
        raise ErroLexico(f"caractere inválido {c!r}", linha, coluna)

    # ---------- estados do autômato ----------
    def _pular_espacos_e_comentarios(self) -> None:
        while not self._fim():
            c = self._atual()
            if eh_espaco(c):
                self._avancar()
            elif c == "/" and self._proximo() == "/":
                while not self._fim() and self._atual() != "\n":
                    self._avancar()
            elif c == "/" and self._proximo() == "*":
                self._pular_comentario_bloco()
            else:
                break

    def _pular_comentario_bloco(self) -> None:
        linha, coluna = self.linha, self.coluna
        self._avancar()  # /
        self._avancar()  # *
        while not self._fim():
            if self._atual() == "*" and self._proximo() == "/":
                self._avancar()
                self._avancar()
                return
            self._avancar()
        raise ErroLexico("comentário de bloco não fechado", linha, coluna)

    def _ler_identificador(self, linha: int, coluna: int) -> Token:
        inicio = self.pos
        while eh_letra(self._atual()) or eh_digito(self._atual()) or self._atual() == "_":
            self._avancar()
        lexema = self.fonte[inicio:self.pos]
        tipo = PALAVRAS_RESERVADAS.get(lexema, TipoToken.ID)
        return Token(tipo, lexema, linha, coluna)

    def _ler_numero(self, linha: int, coluna: int) -> Token:
        inicio = self.pos
        while eh_digito(self._atual()):
            self._avancar()
        return Token(TipoToken.NUM, self.fonte[inicio:self.pos], linha, coluna)

    def _ler_cadeia(self, linha: int, coluna: int) -> Token:
        inicio = self.pos
        self._avancar()  # aspas de abertura
        while not self._fim() and self._atual() != '"' and self._atual() != "\n":
            self._avancar()
        if self._atual() != '"':
            raise ErroLexico("cadeia não fechada", linha, coluna)
        self._avancar()  # aspas de fechamento
        return Token(TipoToken.CADEIA, self.fonte[inicio:self.pos], linha, coluna)

    def _ler_operador(self, linha: int, coluna: int) -> Token:
        c = self._avancar()
        seguinte = self._atual()

        if c == "=":
            if seguinte == "=":
                self._avancar()
                return Token(TipoToken.IGUAL_IGUAL, "==", linha, coluna)
            return Token(TipoToken.IGUAL, "=", linha, coluna)
        if c == "!":
            if seguinte == "=":
                self._avancar()
                return Token(TipoToken.DIFERENTE, "!=", linha, coluna)
            return Token(TipoToken.NEGACAO, "!", linha, coluna)
        if c == "<":
            if seguinte == "=":
                self._avancar()
                return Token(TipoToken.MENOR_IGUAL, "<=", linha, coluna)
            return Token(TipoToken.MENOR, "<", linha, coluna)
        if c == ">":
            if seguinte == "=":
                self._avancar()
                return Token(TipoToken.MAIOR_IGUAL, ">=", linha, coluna)
            return Token(TipoToken.MAIOR, ">", linha, coluna)
        if c == "&":
            if seguinte == "&":
                self._avancar()
                return Token(TipoToken.E_LOGICO, "&&", linha, coluna)
            raise ErroLexico("'&' isolado (esperado '&&')", linha, coluna)
        # c == "|"
        if seguinte == "|":
            self._avancar()
            return Token(TipoToken.OU_LOGICO, "||", linha, coluna)
        raise ErroLexico("'|' isolado (esperado '||')", linha, coluna)
