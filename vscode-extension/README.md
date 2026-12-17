# Linguagem Simplificada para VS Code

Destaque de sintaxe e snippets para os arquivos `.sa` do compilador.

- Palavras reservadas, tipos, constantes `verdadeiro`/`falso`, operadores
  (`:=`, relacionais, aritméticos e `e`/`ou`/`nao`), números e cadeias.
- Comentários `{ ... }`, inclusive em várias linhas (`Ctrl+Shift+A` comenta a seleção).
- Nome do programa, de procedimentos, de funções e chamadas em destaque.
- Marca em vermelho o que o léxico rejeita: cadeia não fechada na linha,
  `=` e `!` isolados, `}` solto, identificador começando com `_`, `@` etc.
- Dobra de blocos `inicio ... fim` e snippets: `programa`, `procedimento`,
  `funcao`, `se`, `sesenao`, `enquanto`, `escreva`.

## Instalar

```bash
python vscode-extension/build_vsix.py          # gera vscode-extension/linguagem-simplificada.vsix
code --install-extension vscode-extension/linguagem-simplificada.vsix
```

Depois, no VS Code: `Developer: Reload Window`.
