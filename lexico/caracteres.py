#Classificação de caracteres conforme a gramática (somente ASCII).


def eh_letra(c: str) -> bool:
    return "a" <= c <= "z" or "A" <= c <= "Z"


def eh_digito(c: str) -> bool:
    return "0" <= c <= "9"


def eh_espaco(c: str) -> bool:
    return c == " " or c == "\t" or c == "\r" or c == "\n"
