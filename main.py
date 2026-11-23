import sys

from lexico import Lexer


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python main.py <arquivo-fonte>")
        return 2

    with open(sys.argv[1], encoding="utf-8") as f:
        fonte = f.read()

    tokens, erros = Lexer(fonte).analisar()

    for t in tokens:
        print(t)

    if erros:
        print(f"\n{len(erros)} erro(s) léxico(s):", file=sys.stderr)
        for e in erros:
            print(f"  {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
