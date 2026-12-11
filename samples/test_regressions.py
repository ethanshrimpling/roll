"""Regression tests for fixed bugs (Sprint 3).  docs/bugs.md tells the story of each one.

Each test here failed before its fix.  Earlier bugs are guarded by tests in the
other files; docs/bugs.md lists which test guards which bug.
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

import repl  # noqa: E402
from interpreter import run  # noqa: E402
from lexer import LangError  # noqa: E402


def lines_of(source):
    out = []
    run(source, output=out.append)
    return out


class TestReplBraces(unittest.TestCase):
    """Bug 5: the REPL counted braces inside strings, so `print "{";` never finished."""

    def test_brace_inside_string_is_complete(self):
        self.assertTrue(repl.is_complete('print "{";'))
        self.assertTrue(repl.is_complete('print "}";'))

    def test_open_block_is_incomplete(self):
        self.assertFalse(repl.is_complete("while (true) {"))
        self.assertFalse(repl.is_complete('if (true) { print "{";'))

    def test_closed_block_is_complete(self):
        self.assertTrue(repl.is_complete("if (true) {\n  print 1;\n}"))

    def test_brace_in_comment_is_ignored(self):
        self.assertTrue(repl.is_complete("print 1;  # {"))

    def test_lexical_error_is_complete(self):
        # Let the error print right away instead of waiting for more input.
        self.assertTrue(repl.is_complete('print "abc;'))


class TestOverflow(unittest.TestCase):
    """Bug 6: a number that grew past Python's float range crashed print with OverflowError."""

    def test_too_large(self):
        with self.assertRaises(LangError) as caught:
            lines_of("let x = 10;\nrepeat (400) { x = x * 10; }\nprint x;")
        self.assertIn("Runtime error at line 2, col 22: number too large", str(caught.exception))

    def test_huge_literal(self):
        with self.assertRaises(LangError) as caught:
            lines_of("print 1" + "0" * 400 + ";")
        self.assertIn("Parse error at line 1, col 7: number too large", str(caught.exception))

    def test_large_but_finite_still_works(self):
        self.assertEqual(lines_of("print 1000000 * 1000000;"), ["1000000000000"])


class TestDeepNesting(unittest.TestCase):
    """Bug 7: thousands of nested parentheses or blocks crashed with RecursionError."""

    def test_deep_parentheses(self):
        with self.assertRaises(LangError) as caught:
            lines_of("print " + "(" * 3000 + "1" + ")" * 3000 + ";")
        self.assertIn("Parse error", str(caught.exception))
        self.assertIn("nested too deeply", str(caught.exception))

    def test_deep_blocks(self):
        with self.assertRaises(LangError) as caught:
            lines_of("{" * 3000 + "}" * 3000)
        self.assertIn("nested too deeply", str(caught.exception))

    def test_normal_nesting_still_works(self):
        self.assertEqual(lines_of("print " + "(" * 50 + "1" + ")" * 50 + ";"), ["1"])


class TestFileRunner(unittest.TestCase):
    """Bug 8: running a file that doesn't exist crashed with FileNotFoundError."""

    def test_missing_file(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            status = repl.run_file(os.path.join(ROOT, "samples", "no_such_file.lang"))
        self.assertEqual(status, 1)
        self.assertIn("cannot open", buffer.getvalue())

    def test_utf8_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".lang", delete=False, encoding="utf-8") as f:
            f.write('print "café";  # comment with an em dash —\n')
            path = f.name
        try:
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                status = repl.run_file(path)
            self.assertEqual((status, buffer.getvalue()), (0, "café\n"))
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
