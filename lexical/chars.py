"""Character classification according to the grammar (ASCII only)."""


def is_letter(c: str) -> bool:
    return "a" <= c <= "z" or "A" <= c <= "Z"


def is_digit(c: str) -> bool:
    return "0" <= c <= "9"


def is_whitespace(c: str) -> bool:
    return c == " " or c == "\t" or c == "\r" or c == "\n"
