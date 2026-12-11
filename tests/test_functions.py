"""Function tests (Sprint 2): fun, calls, return.  SEMANTICS.md §21-23."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from interpreter import run  # noqa: E402
from lexer import LangError  # noqa: E402


def lines_of(source):
    out = []
    run(source, output=out.append)
    return out


class LangTest(unittest.TestCase):
    def assertPrints(self, source, *expected):
        self.assertEqual(lines_of(source), list(expected))

    def assertError(self, source, message):
        with self.assertRaises(LangError) as caught:
            lines_of(source)
        self.assertIn(message, str(caught.exception))


class TestFunDecl(LangTest):  # SEMANTICS §21
    def test_declare_and_call(self):
        self.assertPrints("fun double(x) { return x * 2; }\nprint double(4);", "8")

    def test_no_params(self):
        self.assertPrints('fun greet() { return "hi"; }\nprint greet();', "hi")

    def test_top_level_only(self):
        self.assertError("{\n  fun f() { return 1; }\n}",
                         "Parse error at line 2, col 3: functions must be declared at the top level")

    def test_not_a_value(self):
        self.assertError("fun f() { return 1; }\nprint f;",
                         "Runtime error at line 2, col 7: 'f' is a function; call it with f(...)")

    def test_duplicate_params(self):
        self.assertError("fun f(a, a) { return a; }",
                         "Parse error at line 1, col 10: duplicate parameter 'a'")


class TestCalls(LangTest):  # SEMANTICS §22
    def test_assigns_global(self):
        src = ("let hp = 20;\n"
               "fun hit(amount) {\n  hp = hp - amount;\n  return hp;\n}\n"
               "print hit(5);\nhit(2);\nprint hp;")
        self.assertPrints(src, "15", "13")

    def test_recursion(self):
        self.assertPrints("fun fact(n) {\n  if (n <= 1) { return 1; }\n  return n * fact(n - 1);\n}\n"
                          "print fact(5);", "120")

    def test_lexical_not_dynamic(self):
        self.assertError("fun peek() { return secret; }\n{\n  let secret = 1;\n  print peek();\n}",
                         "Runtime error at line 1, col 21: undefined variable 'secret'")

    def test_params_are_local(self):
        self.assertError("fun f(a) { return a; }\nprint f(1);\nprint a;", "undefined variable 'a'")

    def test_arity(self):
        self.assertError("fun f(a) { return a; }\nprint f(1, 2);",
                         "Runtime error at line 2, col 7: 'f' expects 1 argument, got 2")

    def test_undefined(self):
        self.assertError("print missing(1);",
                         "Runtime error at line 1, col 7: undefined function 'missing'")

    def test_args_left_to_right(self):
        src = ('fun say(x) { print x; return x; }\n'
               'fun pair(a, b) { return a + b; }\n'
               'print pair(say(1), say(2));')
        self.assertPrints(src, "1", "2", "3")

    def test_runaway_recursion(self):
        self.assertError("fun f(n) { return f(n + 1); }\nprint f(0);", "recursion too deep")


class TestReturn(LangTest):  # SEMANTICS §23
    def test_return_from_loop(self):
        src = ("fun first_at_least(target) {\n  let i = 0;\n  while (true) {\n"
               "    i = i + 1;\n    if (i >= target) { return i; }\n  }\n}\n"
               "print first_at_least(3);")
        self.assertPrints(src, "3")

    def test_no_value_as_statement_is_fine(self):
        self.assertPrints('fun shout() { print "hey"; }\nshout();', "hey")

    def test_no_value_used(self):
        self.assertError('fun shout() { print "hey"; }\nprint shout();',
                         "Runtime error at line 2, col 7: 'shout' did not return a value")

    def test_bare_return(self):
        self.assertPrints('fun stop() { print "a"; return; print "b"; }\nstop();', "a")

    def test_outside_function(self):
        self.assertError("return 1;", "Parse error at line 1, col 1: 'return' outside a function")


if __name__ == "__main__":
    unittest.main()
