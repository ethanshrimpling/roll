# Test Results by Sprint

Run with `python3 -m unittest discover tests` (or `python3 -m pytest tests`).

## Summary

| Sprint | Tests | Passing | Failing | Notes |
|---|---|---|---|---|
| Starter | 3 | 0 | 3 | Imports couldn't find `src/` until fixed |
| 1 | 53 | 52 | 1 | The 1 failure was the committed failing dice test (evaluator not built yet) |
| 2 | 81 | 81 | 0 | Dice evaluator and functions done; Sprint 1's failing test now passes |
| 3 | 96 | 96 | 0 | Regression tests for bugs 5–8; SEMANTICS.md checked automatically |
| Final | 101 | 101 | 0 | Adds `--check` for the editor extension; settings moved to `config/roll.json` |

## Final breakdown

| File | Tests | Covers |
|---|---|---|
| `test_core.py` | 40 | Strings, booleans, arithmetic, comparisons, logic, assignment, scoping, `if`, `while`, `repeat` |
| `test_dice.py` | 20 | Dice lexing and parsing, parse-time dice errors, seeded runs, hand-checked runs with a fake generator, REPL state |
| `test_functions.py` | 18 | Declarations, calls, recursion, scoping, `return`, function errors |
| `test_regressions.py` | 13 | Fixed bugs 5–8 (see `docs/bugs.md`) |
| `test_check.py` | 5 | `repl.py --check` for the editor extension |
| `test_samples.py` | 3 | All 5 sample programs against their `.expected` files; error stage and position |
| `test_semantics.py` | 2 | Every SEMANTICS.md example against its `Output:` line (23 sections) |

Sample programs: `hello`, `combat`, `scoping`, `dice` (niche), `odds` (niche).

## Editor-extension tests

| Suite | Result | Run with |
|---|---|---|
| tree-sitter parse corpus | 16 / 16 | `tree-sitter test` in `tree-sitter-roll/` |
| tree-sitter highlight tests | 29 / 29 assertions | `tree-sitter test` in `tree-sitter-roll/` |
| VS Code grammar tests | 2 / 2 files | `npx vscode-tmgrammar-test -g syntaxes/roll.tmLanguage.json "test/*.test.lang"` in `vscode-roll/` |
| VS Code diagnostic tests | 5 / 5 | `node test/diagnostic.test.js` in `vscode-roll/` |