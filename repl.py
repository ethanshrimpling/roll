"""The REPL and the file-runner.

    python3 repl.py                  opens the REPL
    python3 repl.py samples/a.lang   runs one program
    python3 repl.py samples/a.lang --check   only lexes and parses; used by the VS Code extension

After `pip install .`, the `roll` command does the same thing.
"""
import sys

from roll.__main__ import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))