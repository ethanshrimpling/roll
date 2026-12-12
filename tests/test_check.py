import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPL = os.path.join(ROOT, "repl.py")


def check(source):
    """Run --check on source; return (exit status, printed text)."""
    with tempfile.NamedTemporaryFile("w", suffix=".lang", delete=False, encoding="utf-8") as f:
        f.write(source)
        path = f.name
    try:
        result = subprocess.run([sys.executable, REPL, path, "--check"],
                                capture_output=True, text=True, encoding="utf-8")
        return result.returncode, result.stdout.strip()
    finally:
        os.unlink(path)


class TestCheck(unittest.TestCase):
    def test_clean_file(self):
        self.assertEqual(check("let x = roll 2d6;\nprint x;\n"), (0, ""))

    def test_does_not_run(self):
        # Runtime errors and output only happen when the program runs.
        self.assertEqual(check('print "hi";\nprint 1 / 0;\n'), (0, ""))

    def test_parse_error(self):
        self.assertEqual(check("print 1;\nprint roll 0d6;\n"),
                         (1, "Parse error at line 2, col 12: dice count must be at least 1"))

    def test_lexical_error(self):
        self.assertEqual(check("print 3 ! 4;"),
                         (1, "Lexical error at line 1, col 9: unexpected character '!'"))

    def test_all_samples_are_clean(self):
        for name in sorted(os.listdir(os.path.join(ROOT, "samples"))):
            if name.endswith(".lang"):
                with self.subTest(sample=name):
                    with open(os.path.join(ROOT, "samples", name), encoding="utf-8") as f:
                        self.assertEqual(check(f.read()), (0, ""))


if __name__ == "__main__":
    unittest.main()