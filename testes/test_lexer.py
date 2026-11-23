import os
import unittest

from lexico import Lexer, TipoToken

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tipos(fonte):
    tokens, erros = Lexer(fonte).analisar()
    return [t.tipo for t in tokens], erros


class TestLexer(unittest.TestCase):
    def test_palavra_reservada_vs_id(self):
        t, _ = tipos("se seguro")
        self.assertEqual(t, [TipoToken.SE, TipoToken.ID, TipoToken.EOF])

    def test_operadores_compostos(self):
        t, e = tipos("== != >= <= && || = ! < >")
        self.assertEqual(t, [
            TipoToken.IGUAL_IGUAL, TipoToken.DIFERENTE, TipoToken.MAIOR_IGUAL,
            TipoToken.MENOR_IGUAL, TipoToken.E_LOGICO, TipoToken.OU_LOGICO,
            TipoToken.IGUAL, TipoToken.NEGACAO, TipoToken.MENOR, TipoToken.MAIOR,
            TipoToken.EOF])
        self.assertEqual(e, [])

    def test_comentarios_descartados_e_linhas_contadas(self):
        tokens, erros = Lexer("// x\n/* a\nb */ id").analisar()
        self.assertEqual(erros, [])
        self.assertEqual((tokens[0].tipo, tokens[0].linha, tokens[0].coluna),
                         (TipoToken.ID, 3, 6))

    def test_cadeia(self):
        tokens, _ = Lexer('imprime("oi")').analisar()
        self.assertEqual(tokens[2].tipo, TipoToken.CADEIA)
        self.assertEqual(tokens[2].lexema, '"oi"')

    def test_erros_lexicos(self):
        _, erros = tipos('a & b | c @ "aberta')
        self.assertEqual(len(erros), 4)
        _, erros = tipos("/* aberto")
        self.assertEqual(len(erros), 1)

    def test_id_com_hifen_vira_tres_tokens(self):
        t, e = tipos("MODELO-ERRO")
        self.assertEqual(t, [TipoToken.ID, TipoToken.MENOS, TipoToken.ID, TipoToken.EOF])
        self.assertEqual(e, [])

    def test_exemplo_modelo_sem_erros(self):
        with open(os.path.join(RAIZ, "exemplos", "modelo.sa"), encoding="utf-8") as f:
            tokens, erros = Lexer(f.read()).analisar()
        self.assertEqual(erros, [])
        self.assertEqual(tokens[-1].tipo, TipoToken.EOF)


if __name__ == "__main__":
    unittest.main()
