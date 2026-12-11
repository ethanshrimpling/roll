## Extension: Editor Support (syntax highlighting)

*Paste this section into the language reference.* Roll adopts the **Editor Support** extension from the Language Extensions menu, following the Syntax Highlighter tutorial's tree-sitter route.

### What it does

- **Colors Roll in VS Code.** Keywords, dice literals (`4d6`), dice words (`roll`, `seed`, `keep highest`, `advantage`), numbers, strings and escapes, comments, operators, and function names each get their own color.
- **Shows errors as you work.** On open and save, the extension runs `python3 repl.py FILE --check`, which lexes and parses without running. A Lexical or Parse error appears as a red squiggle at its line and column. For example, `roll 0d6` is underlined with "dice count must be at least 1".

### Parts

| Part | Location | Role |
|---|---|---|
| tree-sitter grammar | `tree-sitter-roll/grammar.js` | Roll's full grammar for tree-sitter, mirroring `docs/grammar.md` |
| Highlight queries | `tree-sitter-roll/queries/highlights.scm` | Maps tree nodes to highlight names |
| VS Code extension | `vscode-roll/` (packaged as `roll-0.0.1.vsix`) | TextMate grammar for colors, plus the squiggle diagnostic |
| `--check` mode | `repl.py FILE --check` | Lex and parse only; prints the first error or nothing |

### Highlight categories

| Roll code | tree-sitter name | TextMate scope (VS Code) |
|---|---|---|
| `if else while repeat return` | `@keyword.control` / `@keyword` | `keyword.control.roll` |
| `let fun` | `@keyword` | `storage.type.roll` |
| `roll seed` | `@function.builtin` | `support.function.builtin.roll` |
| `keep highest lowest advantage disadvantage` | `@keyword.modifier` | `keyword.other.modifier.roll` |
| `4d6`, `1d20` | `@constant.builtin` | `constant.language.dice.roll` |
| `and or not` | `@keyword.operator` | `keyword.operator.word.roll` |
| numbers, `true`/`false` | `@number`, `@boolean` | `constant.numeric.roll`, `constant.language.boolean.roll` |
| strings, `\n` escapes | `@string`, `@string.escape` | `string.quoted.double.roll`, `constant.character.escape.roll` |
| `# comments` | `@comment` | `comment.line.number-sign.roll` |
| function names | `@function`, `@function.call` | `entity.name.function.roll`, `entity.name.function.call.roll` |

### Tests

| Test | What it checks | Run with |
|---|---|---|
| `tree-sitter-roll/test/corpus/` | 16 programs parse into the exact expected trees | `tree-sitter test` |
| `tree-sitter-roll/test/highlight/` | 29 assertions about token colors | `tree-sitter test` |
| `vscode-roll/test/*.test.lang` | The VS Code grammar gives each token the right scope | `npx vscode-tmgrammar-test -g syntaxes/roll.tmLanguage.json "test/*.test.lang"` |
| `vscode-roll/test/diagnostic.test.js` | Squiggle positions are read correctly from real `--check` output | `node test/diagnostic.test.js` |
| `tests/test_check.py` | `--check` reports errors without running, and all samples check clean | `python3 -m unittest tests.test_check` |

### Demo

Install with `code --install-extension vscode-roll/roll-0.0.1.vsix`, open the project folder, then:

1. Open `vscode-roll/examples/dice.lang` to show the colors.
2. Open `vscode-roll/examples/broken.lang` to show the red squiggle under `0d6` on line 5.
3. Fix it to `1d6`, save, and the squiggle disappears.

### Limitation

The tree-sitter grammar accepts chained comparisons (`1 < 2 < 3`), which Roll's parser rejects. That's harmless for coloring, and the squiggle still reports the real error.
