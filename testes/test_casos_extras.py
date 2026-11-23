import os
import unittest

from lexico import Lexer, PALAVRAS_RESERVADAS, TipoToken

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def analisar(fonte):
    return Lexer(fonte).analisar()


def tipos(fonte):
    tokens, erros = analisar(fonte)
    return [t.tipo for t in tokens], erros


def ler_exemplo(nome):
    with open(os.path.join(RAIZ, "exemplos", nome), encoding="utf-8") as f:
        return f.read()


class TestCasosExtras(unittest.TestCase):
    def test_fonte_vazia(self):
        t, e = tipos("")
        self.assertEqual(t, [TipoToken.EOF])
        self.assertEqual(e, [])

    def test_todas_as_palavras_reservadas(self):
        self.assertEqual(len(PALAVRAS_RESERVADAS), 18)
        for lexema, tipo in PALAVRAS_RESERVADAS.items():
            with self.subTest(lexema=lexema):
                t, e = tipos(lexema)
                self.assertEqual(t, [tipo, TipoToken.EOF])
                self.assertEqual(e, [])

    def test_palavra_reservada_diferencia_maiusculas(self):
        t, _ = tipos("Se SE se")
        self.assertEqual(t, [TipoToken.ID, TipoToken.ID, TipoToken.SE, TipoToken.EOF])

    def test_pontuacao_e_operadores_aritmeticos(self):
        t, e = tipos("+ - * / ( ) , ; : .")
        self.assertEqual(t, [
            TipoToken.MAIS, TipoToken.MENOS, TipoToken.VEZES, TipoToken.DIVIDE,
            TipoToken.ABRE_PAR, TipoToken.FECHA_PAR, TipoToken.VIRGULA,
            TipoToken.PONTO_VIRGULA, TipoToken.DOIS_PONTOS, TipoToken.PONTO,
            TipoToken.EOF])
        self.assertEqual(e, [])

    def test_identificador_com_digitos_e_underscore(self):
        tokens, e = analisar("a_1b2")
        self.assertEqual([t.tipo for t in tokens], [TipoToken.ID, TipoToken.EOF])
        self.assertEqual(tokens[0].lexema, "a_1b2")
        self.assertEqual(e, [])

    def test_identificador_nao_comeca_com_underscore(self):
        t, e = tipos("_x")
        self.assertEqual(t, [TipoToken.ID, TipoToken.EOF])
        self.assertEqual(len(e), 1)

    def test_numero_seguido_de_letra_vira_dois_tokens(self):
        t, e = tipos("12abc")
        self.assertEqual(t, [TipoToken.NUM, TipoToken.ID, TipoToken.EOF])
        self.assertEqual(e, [])

    def test_divisao_nao_e_comentario(self):
        t, _ = tipos("a / b")
        self.assertEqual(t, [TipoToken.ID, TipoToken.DIVIDE, TipoToken.ID, TipoToken.EOF])

    def test_comentario_de_linha_no_fim_sem_quebra(self):
        t, e = tipos("x // fim")
        self.assertEqual(t, [TipoToken.ID, TipoToken.EOF])
        self.assertEqual(e, [])

    def test_marcas_de_comentario_dentro_de_cadeia(self):
        tokens, e = analisar('"a // b /* c */"')
        self.assertEqual([t.tipo for t in tokens], [TipoToken.CADEIA, TipoToken.EOF])
        self.assertEqual(tokens[0].lexema, '"a // b /* c */"')
        self.assertEqual(e, [])

    def test_dois_pontos_igual_sao_dois_tokens(self):
        t, e = tipos(":=")
        self.assertEqual(t, [TipoToken.DOIS_PONTOS, TipoToken.IGUAL, TipoToken.EOF])
        self.assertEqual(e, [])

    def test_operadores_colados(self):
        t, _ = tipos("a=!b a!==b")
        self.assertEqual(t, [
            TipoToken.ID, TipoToken.IGUAL, TipoToken.NEGACAO, TipoToken.ID,
            TipoToken.ID, TipoToken.DIFERENTE, TipoToken.IGUAL, TipoToken.ID,
            TipoToken.EOF])

    def test_cadeia_nao_aceita_quebra_de_linha(self):
        _, erros = analisar('"abc\ndef')
        self.assertEqual(erros[0].mensagem, "cadeia não fechada")
        self.assertEqual((erros[0].linha, erros[0].coluna), (1, 1))

    def test_posicao_do_erro_e_o_inicio_do_token(self):
        _, erros = analisar('x = "abc')
        self.assertEqual((erros[0].linha, erros[0].coluna), (1, 5))

    def test_recuperacao_continua_apos_erro(self):
        t, e = tipos("a @ b")
        self.assertEqual(t, [TipoToken.ID, TipoToken.ID, TipoToken.EOF])
        self.assertEqual(len(e), 1)

    def test_quebra_de_linha_windows(self):
        tokens, _ = analisar("a\r\nb")
        self.assertEqual((tokens[1].linha, tokens[1].coluna), (2, 1))

    def test_posicao_do_eof(self):
        tokens, _ = analisar("a\n")
        self.assertEqual((tokens[-1].tipo, tokens[-1].linha, tokens[-1].coluna),
                         (TipoToken.EOF, 2, 1))

    def test_exemplo_erro_sintatico_nao_tem_erro_lexico(self):
        # modelo_erro.sa só tem erros sintáticos; o léxico deve aceitar tudo.
        _, erros = analisar(ler_exemplo("modelo_erro.sa"))
        self.assertEqual(erros, [])

    def test_exemplo_com_erros_lexicos(self):
        _, erros = analisar(ler_exemplo("erros_lexicos.sa"))
        self.assertEqual([(e.linha, e.coluna) for e in erros],
                         [(4, 11), (5, 11), (6, 9), (7, 13), (8, 5)])


if __name__ == "__main__":
    unittest.main()
