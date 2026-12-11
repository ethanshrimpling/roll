# A small working language to start from

This folder is a complete language, small on purpose: numbers, the four arithmetic operators, parentheses, `let`, and `print`.  Your team language can start here, so the project needs nothing from any other assignment.

```bash
python3 repl.py                     # opens the REPL; type: print 1 + 2;
python3 repl.py samples/hello.lang  # runs one program
python3 -m unittest discover tests  # runs the tests
```

Each stage is one file, and each one does one job:

| File | Job |
|---|---|
| `lexer.py` | turns source text into tokens |
| `parser.py` | turns tokens into a tree, by recursive descent |
| `ast_nodes.py` | the tree's node classes |
| `interpreter.py` | walks the tree and runs it |
| `repl.py` | the REPL and the file-runner |

To add a feature, touch the stages in order.  A new token goes in `lexer.py`, a new rule in `parser.py`, a new node in `ast_nodes.py`, and a new case in `interpreter.py`.  A test in `tests/` goes first, so that you can watch it fail and then pass.

## Known failure (Sprint 2), fixed in Sprint 3

In Sprint 2 the REPL decided whether a block was finished by counting `{` and `}` characters, including ones inside strings, so `print "{";` left it waiting forever. Sprint 3 fixed it by counting brace tokens from the lexer instead. See bug 5 in `docs/bugs.md` and its regression tests in `tests/test_regressions.py`.

## Software versions

| Software | Version | Needed for |
|---|---|---|
| Roll | 0.1.0 | |
| Python | 3.10 or newer; tested on 3.11 (CS374 course container) and 3.13 | Running Roll and its tests |
| pytest | 9.1.1 (optional) | `python3 -m pytest tests` |
| tree-sitter CLI | 0.25.10 | Editor extension: `tree-sitter-roll/` tests |
| Node.js | tested on 22 | Editor extension: `vscode-roll/` tests and packaging |
| vscode-tmgrammar-test | 0.1.3 | Editor extension: VS Code grammar tests |
| @vscode/vsce | 4.1.1 | Editor extension: building `roll-0.0.1.vsix` |
| VS Code | 1.80 or newer | Installing the extension |

Python packages are pinned in `requirements.txt`. Roll itself uses only the standard library.

## Configuration

Every setting is in `config/roll.json`:

| Setting | Default | Meaning |
|---|---|---|
| `dice.max_count` | `100` | Most dice in one roll |
| `dice.min_sides`, `dice.max_sides` | `2`, `1000` | Allowed die sizes |
| `repl.prompt`, `repl.continuation_prompt` | `">>> "`, `"... "` | REPL prompts |

A config file that isn't valid JSON is reported with its line and column, never a Python traceback.

## Reproducibility

- Every sample that rolls dice starts with a fixed `seed`, so its `.expected` output never changes.
- Dice tests use fixed seeds or a fake generator with hand-picked faces.