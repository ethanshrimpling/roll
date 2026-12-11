"""The REPL and the file-runner.

    python3 repl.py                  opens the REPL
    python3 repl.py samples/a.lang   runs one program
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from interpreter import run, Runtime
from lexer import LangError, tokenize
import config


def run_file(path):
    try:
        with open(path, encoding="utf-8") as f:   # explicit, so Windows doesn't guess
            source = f.read()
    except OSError as e:
        print(f"error: cannot open {path!r}: {e.strerror}")
        return 1
    try:
        run(source)
    except LangError as e:
        print(e)
        return 1
    return 0


def is_complete(source):
    """True when every { has its }.  Counts brace *tokens*, so braces inside strings
    and comments don't count (docs/bugs.md, bug 5).  Source that doesn't even lex is
    'complete', so its Lexical error prints right away."""
    try:
        tokens = tokenize(source)
    except LangError:
        return True
    depth = sum(1 for t in tokens if t.type == "LBRACE") - sum(1 for t in tokens if t.type == "RBRACE")
    return depth <= 0


def repl():
    prompts = config.get()["repl"]
    runtime = Runtime()   # keeps variables, functions, and the dice generator between lines
    while True:
        try:
            source = input(prompts["prompt"])
            # Keep reading while a block is still open, so if/while can span lines.
            while not is_complete(source):
                source += "\n" + input(prompts["continuation_prompt"])
        except EOFError:
            print()
            return 0
        try:
            run(source, runtime)
        except LangError as e:
            print(e)

def main(args):
    try:
        if not args:
            return repl()
        check_only = "--check" in args
        files = [a for a in args if a != "--check"]
        if len(files) != 1:
            print("usage: python3 repl.py [FILE [--check]]")
            return 2
        return run_file(files[0], check_only)
    except config.ConfigError as e:    # a broken config/roll.json, reported with its line and column
        print(e)
        return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))