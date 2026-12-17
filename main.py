"""Command-line interface (messages shown to the user are in Portuguese)."""
import argparse
import sys

from compiler import Compiler


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Compilador da Linguagem Simplificada (léxico, sintático e tabela de símbolos).")
    parser.add_argument("file", help="programa-fonte (.sa)")
    parser.add_argument("--tokens", action="store_true", help="lista os tokens")
    parser.add_argument("--tree", action="store_true", help="mostra a árvore sintática")
    parser.add_argument("--symbols", action="store_true", help="mostra a tabela de símbolos")
    parser.add_argument("--steps", action="store_true",
                        help="mostra cada passo do algoritmo preditivo (pilha | entrada | ação)")
    args = parser.parse_args(argv)

    try:
        result = Compiler(trace=args.steps).compile_file(args.file)
    except OSError as e:
        print(f"Não foi possível ler {args.file}: {e.strerror}", file=sys.stderr)
        return 2

    if args.tokens:
        for t in result.tokens:
            print(t)
        print()
    if args.steps and result.steps:
        width = max(len(s.stack) for s in result.steps)
        print(f"{'PILHA'.ljust(width)} | {'ENTRADA':10} | AÇÃO")
        for s in result.steps:
            print(f"{s.stack.ljust(width)} | {s.input:10} | {s.action}")
        print()
    if args.tree and result.tree is not None and result.success:
        print(result.tree)
        print()
    if args.symbols and result.symbol_table is not None:
        print(result.symbol_table)
        print()

    if result.success:
        print(f"{args.file}: programa válido (análise léxica, sintática e tabela de símbolos sem erros).")
        return 0

    if result.lexical_errors:
        print(f"{len(result.lexical_errors)} erro(s) léxico(s):", file=sys.stderr)
    elif result.syntax_errors:
        print(f"{len(result.syntax_errors)} erro(s) sintático(s):", file=sys.stderr)
    else:
        print(f"{len(result.symbol_errors)} erro(s) semântico(s):", file=sys.stderr)
    for e in result.errors:
        print(f"  {e}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
