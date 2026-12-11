# Fixed Bugs and Their Regression Tests

Each bug below was found, fixed, and is now guarded by a test that fails if the bug comes back. Bugs 1–4 happened while code was being copied and edited between two working copies of the project. Bugs 5–9 were found by testing edge cases in Sprint 3.

| # | Bug | Stage | Found | Guarded by |
|---|---|---|---|---|
| 1 | `and`/`or` lost short-circuiting | Parser | Sprint 2 | `test_core.TestLogic.test_short_circuit` |
| 2 | Every string became two tokens | Lexer | Sprint 2 | `test_core.TestStrings.test_literal` |
| 3 | Function calls inside expressions didn't parse | Parser | Sprint 2 | `test_functions.TestCalls.test_recursion` |
| 4 | Every program crashed with `AttributeError` | Interpreter | Sprint 2 | `test_samples.TestSamples.test_samples` |
| 5 | REPL hung on `print "{";` | REPL | Sprint 2 (known failure) | `test_regressions.TestReplBraces` |
| 6 | Huge numbers crashed `print` | Interpreter, parser | Sprint 3 | `test_regressions.TestOverflow` |
| 7 | Deep nesting crashed with `RecursionError` | Parser, interpreter | Sprint 3 | `test_regressions.TestDeepNesting` |
| 8 | Missing or non-ASCII files crashed the file-runner | File-runner | Sprint 3 | `test_regressions.TestFileRunner` |
| 9 | Ctrl-C ended in a Python traceback | REPL, file-runner | Sprint 3 | `test_config.TestInterrupts` |

## Bug 1: `and`/`or` lost short-circuiting

- **Symptom:** `print true and false;` failed with `'and' needs numbers, got boolean and boolean`, and `print false and (1 / 0 == 0);` crashed with division by zero instead of printing `false`.
- **Cause:** `left_fold` took a `node` parameter (`Logical` for `and`/`or`) but still built `BinOp(...)` on every pass. The evaluator treats a `BinOp` as arithmetic and evaluates both sides first.
- **Fix:** build `node(...)` instead of `BinOp(...)` in `left_fold`.
- **Lesson:** a parameter that is accepted but never used is invisible until a test exercises the path.

## Bug 2: Every string became two tokens

- **Symptom:** any program with a string failed, e.g. `print "hit!";` gave `Parse error ... expected SEMICOLON, found STRING`.
- **Cause:** in `tokenize`, a STRING token was appended in an `if` branch, then appended again by the following `if name not in SKIPPED:`, once decoded and once raw with its quotes. The second check needed to be `elif`.
- **Fix:** `if` → `elif`.

## Bug 3: Function calls inside expressions didn't parse

- **Symptom:** `print double(4);` gave `Parse error ... expected SEMICOLON, found LPAREN`. Call *statements* like `hit(2);` still worked, which hid the bug.
- **Cause:** `primary()` lost its `IDENT` followed by `(` case, so `double` was parsed as a variable and the `(` was left over.
- **Fix:** restore the call case in `primary()`, placed **before** the plain `IDENT` case.

## Bug 4: Every program crashed with `AttributeError`

- **Symptom:** 65 of 86 tests failed with `'builtin_function_or_method' object has no attribute ...`. Only tests that never ran a program passed.
- **Cause:** a Sprint 1 `run()` was left in place after Sprint 2 changed `execute(node, env, output)` to `execute(node, env, rt)`. `run()` still passed the output function (`print`, or a test's `list.append`) where the `Runtime` object was expected.
- **Fix:** use the Sprint 2 `run()`, which builds a `Runtime` and passes it.

## Bug 5: REPL hung on `print "{";`

- **Symptom:** the REPL waited forever for a closing `}`, and the next line typed was joined onto the unfinished one.
- **Cause:** the REPL decided whether input was complete by counting `{` and `}` *characters*, including ones inside strings and comments.
- **Fix:** `repl.is_complete()` counts brace *tokens* from the lexer, so string and comment contents don't count. Input that doesn't lex at all counts as complete, so its Lexical error prints immediately.

## Bug 6: Huge numbers crashed `print`

- **Symptom:** `let x = 10; repeat (400) { x = x * 10; } print x;` crashed with Python's `OverflowError: cannot convert float infinity to integer`. A literal hundreds of digits long did the same.
- **Cause:** Python floats silently overflow to infinity, and `show()` can't convert infinity to an integer for printing.
- **Fix:** arithmetic results pass through `finite()`, which raises `Runtime error ...: number too large` at the operator. The parser rejects literals that overflow.

## Bug 7: Deep nesting crashed with `RecursionError`

- **Symptom:** 3,000 nested parentheses or blocks crashed with Python's `RecursionError` instead of a Roll error.
- **Cause:** the recursive-descent parser and the tree-walking evaluator each use one Python stack frame per level, and Python stops at about 1,000 frames.
- **Fix:** `parse()` and `run()` catch `RecursionError` and report `program nested too deeply` with a stage and position. (Runaway *function* recursion was already handled in `call()`.)

## Bug 8: Missing or non-ASCII files crashed the file-runner

- **Symptom:** `python3 repl.py samples/nope.lang` crashed with `FileNotFoundError`. On Windows, a file containing `é` or an em dash could fail to decode, because Python's default file encoding there is not UTF-8.
- **Fix:** `run_file()` opens files as UTF-8 explicitly and turns an unreadable file into `error: cannot open ...` with exit status 1.
