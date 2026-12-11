# Roll for VS Code

Syntax highlighting and live error squiggles for **Roll**, a dice-game scripting language built for CS374.

- **Colors:** keywords, dice literals (`4d6`), dice words (`roll`, `keep highest`, `advantage`), numbers, strings and escapes, comments, operators, and function names.
- **Error squiggles:** on open and save, the extension runs `python3 repl.py FILE --check`, which lexes and parses without running. A Lexical or Parse error appears as a red squiggle at its line and column.

## Install

1. In a terminal: `code --install-extension roll-0.0.1.vsix`
   (or in VS Code: Extensions view → `...` menu → **Install from VSIX...** → pick `roll-0.0.1.vsix`).
2. Open the Roll project folder (the one with `repl.py`) in VS Code.
3. Open `vscode-roll/examples/dice.lang`. It should be colored.
4. Open `vscode-roll/examples/broken.lang`. `0d6` on line 5 gets a red squiggle saying "dice count must be at least 1".

Squiggles need Python 3.10+ on your PATH. If your Python command isn't `python3` (or `python` on Windows), set **Roll: Python Path** in Settings. If the `.lang` file isn't inside the Roll project, set **Roll: Repl Path** to the full path of `repl.py`.

## Try it without installing

Open the `vscode-roll` folder in VS Code and press **F5**. A second VS Code window (the Extension Development Host) opens with the extension loaded.

## Tests

From the `vscode-roll` folder:

```bash
npx vscode-tmgrammar-test -g syntaxes/roll.tmLanguage.json "test/*.test.lang"   # coloring
node test/diagnostic.test.js                                                     # squiggles
```

## Files

| File | Purpose |
|---|---|
| `package.json` | Extension manifest: the `roll` language, `.lang` files, settings |
| `syntaxes/roll.tmLanguage.json` | TextMate grammar that VS Code uses for colors |
| `language-configuration.json` | Comment toggling, bracket matching, auto-closing pairs |
| `extension.js` | The error-squiggle diagnostic |
| `examples/` | Demo programs, including `broken.lang` for the squiggle |
| `test/` | Grammar tests (`*.test.lang`) and diagnostic tests |

The tree-sitter grammar and highlight queries are in `../tree-sitter-roll/`.
