import unittest

from lexical import TokenType as T
from syntax.grammar import GRAMMAR
from syntax.sets import (END, EPS, NotLL1Error, build_ll1_table, build_table,
                         compute_first, compute_follow)

EXPR_START = {T.PLUS, T.MINUS, T.ID, T.NUM, T.VERDADEIRO, T.FALSO, T.LPAREN, T.NAO}
FACTOR_START = EXPR_START - {T.PLUS, T.MINUS}
RELATIONAL = {T.EQUAL, T.NOT_EQUAL, T.GREATER, T.GREATER_EQUAL, T.LESS, T.LESS_EQUAL}
EXPR_END = {T.SEMICOLON, T.RPAREN, T.COMMA, T.ENTAO, T.FACA}
COMMAND_START = {T.ID, T.SE, T.ENQUANTO, T.RETORNA, T.ESCREVA, T.PARE, T.CONTINUE}

# "Conjuntos FIRST e FOLLOW" table from the grammar PDF (page 3).
# The PDF names were replaced by the equivalent BNF non-terminals.
PDF_TABLE = {
    "programa": ({T.PROGRAMA}, {END}),
    "bloco": ({T.VAR, T.PROCEDIMENTO, T.FUNCAO, T.INICIO}, {T.DOT, T.SEMICOLON}),
    "etapa_variaveis": ({T.VAR}, {T.PROCEDIMENTO, T.FUNCAO, T.INICIO}),
    "declaracao_variaveis": ({T.ID}, {T.SEMICOLON}),
    "tipo": ({T.INTEIRO, T.BOOLEANO}, {T.SEMICOLON, T.COMMA, T.RPAREN}),
    "etapa_subrotinas": ({T.PROCEDIMENTO, T.FUNCAO}, {T.INICIO}),
    "declaracao_procedimento": ({T.PROCEDIMENTO}, {T.SEMICOLON}),
    "declaracao_funcao": ({T.FUNCAO}, {T.SEMICOLON}),
    "parametros": ({T.ID}, {T.RPAREN}),
    "parametro": ({T.ID}, {T.COMMA, T.RPAREN}),
    "comandos": ({T.INICIO}, {T.DOT, T.SEMICOLON, T.SENAO}),
    "comando": (COMMAND_START, {T.SEMICOLON}),
    "resto_comando": ({T.ASSIGN, T.LPAREN, EPS}, {T.SEMICOLON}),
    "comando_condicional": ({T.SE}, {T.SEMICOLON}),
    "comando_enquanto": ({T.ENQUANTO}, {T.SEMICOLON}),
    "comando_retorno": ({T.RETORNA}, {T.SEMICOLON}),
    "comando_escrita": ({T.ESCREVA}, {T.SEMICOLON}),
    "item_escrita": (EXPR_START | {T.CADEIA}, {T.COMMA, T.RPAREN}),
    "argumentos": (EXPR_START, {T.RPAREN}),
    "expressao": (EXPR_START, EXPR_END),
    "operador_relacional": (RELATIONAL, EXPR_START),
    "expressao_simples": (EXPR_START, EXPR_END | RELATIONAL),
    "termo": (FACTOR_START, EXPR_END | RELATIONAL | {T.PLUS, T.MINUS, T.OU}),
    "fator": (FACTOR_START,
              EXPR_END | RELATIONAL | {T.PLUS, T.MINUS, T.OU, T.TIMES, T.DIVIDE, T.E}),
}


class TestSets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first = compute_first()
        cls.follow = compute_follow(first=cls.first)

    def test_first_and_follow_match_the_pdf(self):
        for nt, (first, follow) in PDF_TABLE.items():
            with self.subTest(non_terminal=nt):
                self.assertEqual(self.first[nt], first, "FIRST")
                self.assertEqual(self.follow[nt], follow, "FOLLOW")

    def test_grammar_is_ll1(self):
        _, conflicts = build_table()
        self.assertEqual(conflicts, [])

    def test_every_table_row_has_entries(self):
        _, _, table = build_ll1_table()
        rows = {a for a, _ in table}
        self.assertEqual(rows, set(GRAMMAR))

    def test_sample_entries(self):
        _, _, table = build_ll1_table()
        self.assertEqual(table[("resto_comando", T.SEMICOLON)], [])
        self.assertEqual(table[("resto_comando", T.ASSIGN)], [T.ASSIGN, "expressao"])
        self.assertEqual(table[("senao_opc", T.SENAO)], [T.SENAO, "comandos"])
        self.assertNotIn(("comandos", T.ESCREVA), table)

    def test_detects_conflict_in_original_pdf_grammar(self):
        # <bloco> as written in the PDF: [vars] | [subroutines] | comandos.
        # The first two alternatives derive ε, so M[bloco, follow] has a conflict.
        wrong = dict(GRAMMAR)
        wrong["bloco"] = [["etapa_variaveis_opc"], ["etapa_subrotinas_opc"], ["comandos"]]
        with self.assertRaises(NotLL1Error) as ctx:
            build_ll1_table(wrong)
        self.assertTrue(any(c.non_terminal == "bloco" for c in ctx.exception.conflicts))


if __name__ == "__main__":
    unittest.main()
