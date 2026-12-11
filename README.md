# Roll Language

*description* 

## Installation

Needs:
Python 3.10 or newer
git
```bash
pip install git+https://github.com/ethanshrimpling/roll
```

## First program

```
seed 42;

fun attack(bonus) {
  return roll 1d20 + bonus;
}

let strength = roll 4d6 keep highest 3;
print "strength: " + strength;
print "attack roll: " + attack(5);
print "saving throw with advantage: " + roll 1d20 advantage;
```

Run it with `python3 repl.py samples/first.lang`:

```
strength: 13
attack roll: 14
saving throw with advantage: 8
```

Or start the REPL with `python3 repl.py` and type `print roll 2d6;`.

---

## Tests

![Tests](https://github.com/ethanshrimpling/roll/actions/workflows/test.yml/badge.svg)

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