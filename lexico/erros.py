#Erros do analisador léxico.


class ErroLexico(Exception):
    def __init__(self, mensagem: str, linha: int, coluna: int):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna

    def __str__(self) -> str:
        return f"Erro léxico (linha {self.linha}, coluna {self.coluna}): {self.mensagem}"
