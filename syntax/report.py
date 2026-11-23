"""Generates the BNF grammar, the FIRST/FOLLOW sets and table M as Markdown.

Usage:  python -m syntax.report > docs/tabelas.md
"""
from .grammar import GRAMMAR, format_production
from .sets import EPS, build_ll1_table


def _format_set(symbols) -> str:
    names = sorted("ε" if s == EPS else ("$" if s.name == "EOF" else s.name)
                   for s in symbols)
    return ", ".join(names)


def generate() -> str:
    first, follow, table = build_ll1_table()
    lines = ["# Tabelas do analisador sintático", "",
             "Arquivo gerado por `python -m syntax.report`. Não edite à mão.", ""]

    lines += ["## Gramática em BNF", "", "```"]
    for head, alternatives in GRAMMAR.items():
        for body in alternatives:
            lines.append(format_production(head, body))
    lines += ["```", ""]

    lines += ["## Conjuntos FIRST e FOLLOW", "",
              "| Não-terminal | FIRST | FOLLOW |", "|---|---|---|"]
    for a in GRAMMAR:
        lines.append(f"| `<{a}>` | {_format_set(first[a])} | {_format_set(follow[a])} |")
    lines.append("")

    lines += ["## Tabela M", "",
              "Cada linha lista as células preenchidas de M[A, a]. "
              "Uma célula vazia é erro sintático.", "",
              "| Não-terminal | Terminal(is) | Produção |", "|---|---|---|"]
    for a in GRAMMAR:
        by_production: dict[int, list] = {}
        bodies = {}
        for (nt, t), body in table.items():
            if nt == a:
                by_production.setdefault(id(body), []).append(t)
                bodies[id(body)] = body
        for key, terminals in by_production.items():
            production = format_production(a, bodies[key]).replace("|", "\\|")
            lines.append(f"| `<{a}>` | {_format_set(terminals)} | `{production}` |")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    print(generate())
