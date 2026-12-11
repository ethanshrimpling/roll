"""Core-language tests (Sprint 1).  Each class is one feature, written before the
feature was implemented.  Examples come from SEMANTICS.md, cited by section."""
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


class TestStrings(LangTest):  # SEMANTICS §3
    def test_literal(self):
        self.assertPrints('print "hit!";', "hit!")

    def test_concat_with_number(self):
        self.assertPrints('print "rolled " + 7;', "rolled 7")

    def test_escapes(self):
        self.assertPrints(r'print "say \"hi\"";', 'say "hi"')
        self.assertPrints(r'print "a\tb";', "a\tb")

    def test_unterminated(self):
        self.assertError('print "abc;', "Lexical error at line 1, col 7: unterminated string")


class TestBooleans(LangTest):  # SEMANTICS §4, §12
    def test_print(self):
        self.assertPrints("print true; print false;", "true", "false")

    def test_not_numbers(self):
        self.assertPrints("print true == 1;", "false")

    def test_concat(self):
        self.assertPrints('print "crit: " + true;', "crit: true")

    def test_no_arithmetic(self):
        self.assertError("print 1 + true;", "Runtime error at line 1, col 9")


class TestArithmetic(LangTest):  # SEMANTICS §8, §9
    def test_precedence(self):
        self.assertPrints("print 2 + 3 * 4;", "14")

    def test_left_associative(self):
        self.assertPrints("print 10 - 4 - 3;", "3")

    def test_modulo(self):
        self.assertPrints("print 7 % 3; print -7 % 3;", "1", "2")

    def test_unary_minus(self):
        self.assertPrints("print -2 * 3; print --4;", "-6", "4")

    def test_modulo_by_zero(self):
        self.assertError("print 1 % 0;", "Runtime error at line 1, col 9")

    def test_type_error(self):
        self.assertError('print "a" - 1;',
                         "Runtime error at line 1, col 11: '-' needs numbers, got string and number")


class TestComparisons(LangTest):  # SEMANTICS §10
    def test_numbers(self):
        self.assertPrints("print 3 < 5; print 3 >= 5; print 2 != 2; print 4 <= 4;",
                          "true", "false", "false", "true")

    def test_strings_equal(self):
        self.assertPrints('print "a" == "a";', "true")

    def test_binds_looser_than_arithmetic(self):
        self.assertPrints("print 1 + 1 == 2;", "true")

    def test_no_chaining(self):
        self.assertError("print 1 < 2 < 3;",
                         "Parse error at line 1, col 13: comparisons cannot be chained")

    def test_ordering_needs_numbers(self):
        self.assertError('print "a" < "b";', "Runtime error at line 1, col 11")


class TestLogic(LangTest):  # SEMANTICS §11
    def test_and_or_not(self):
        self.assertPrints("print true and false; print true or false; print not true;",
                          "false", "true", "false")

    def test_short_circuit(self):
        self.assertPrints("print false and (1 / 0 == 0);", "false")
        self.assertPrints("print true or missing;", "true")

    def test_precedence(self):
        self.assertPrints("print not 3 == 4;", "true")
        self.assertPrints("print true or false and false;", "true")

    def test_needs_booleans(self):
        self.assertError("print 1 and true;",
                         "Runtime error at line 1, col 9: 'and' needs booleans, got number")


class TestAssignment(LangTest):  # SEMANTICS §5, §6
    def test_assign(self):
        self.assertPrints("let hp = 10; hp = hp - 3; print hp;", "7")

    def test_redeclare_same_scope(self):
        self.assertPrints("let hp = 20; let hp = 25; print hp;", "25")

    def test_undeclared(self):
        self.assertError("dmg = 4;",
                         "Runtime error at line 1, col 1: assignment to undeclared variable 'dmg'")


class TestScoping(LangTest):  # SEMANTICS §7
    def test_shadowing(self):
        self.assertPrints("let x = 1;\n{\n  let x = 2;\n  print x;\n}\nprint x;", "2", "1")

    def test_assign_outer(self):
        self.assertPrints("let total = 0; { total = total + 5; } print total;", "5")

    def test_inner_disappears(self):
        self.assertError("{\n  let temp = 3;\n}\nprint temp;",
                         "Runtime error at line 4, col 7: undefined variable 'temp'")


class TestIf(LangTest):  # SEMANTICS §13
    def test_else_if_chain(self):
        src = ('let attack = 15;\n'
               'if (attack >= 18) { print "crit"; }\n'
               'else if (attack >= 12) { print "hit"; }\n'
               'else { print "miss"; }')
        self.assertPrints(src, "hit")

    def test_no_else(self):
        self.assertPrints('if (false) { print "x"; } print "done";', "done")

    def test_condition_must_be_boolean(self):
        self.assertError('if (1) { print "x"; }',
                         "Runtime error at line 1, col 5: condition must be a boolean, got number")

    def test_branch_has_own_scope(self):
        self.assertError("if (true) { let a = 1; } print a;", "undefined variable 'a'")


class TestWhile(LangTest):  # SEMANTICS §14
    def test_counts(self):
        self.assertPrints("let i = 0; while (i < 3) { print i; i = i + 1; }", "0", "1", "2")

    def test_never_runs(self):
        self.assertPrints('while (false) { print "x"; } print "done";', "done")

    def test_condition_must_be_boolean(self):
        self.assertError("while (0) { }", "condition must be a boolean, got number")


class TestRepeat(LangTest):  # SEMANTICS §15
    def test_repeat(self):
        self.assertPrints("let total = 0; repeat (3) { total = total + 2; } print total;", "6")

    def test_zero(self):
        self.assertPrints('repeat (0) { print "x"; } print "done";', "done")

    def test_count_evaluated_once(self):
        self.assertPrints("let n = 2; repeat (n) { n = n + 1; } print n;", "4")

    def test_bad_count(self):
        self.assertError('repeat (2.5) { print "x"; }',
                         "Runtime error at line 1, col 9: repeat count must be a non-negative whole number, got 2.5")


if __name__ == "__main__":
    unittest.main()
