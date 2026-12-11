"""Dice tests: the distinctive feature (SEMANTICS.md §16-19).

Sprint 1 built the lexer token and parser rule and committed a failing
end-to-end test (TestDiceRuns.test_keep_highest_end_to_end).  Sprint 2 adds the
evaluator, so the seeded and hand-checked runs below should all pass.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from ast_nodes import Print, Roll, Seed  # noqa: E402
from interpreter import Runtime, run  # noqa: E402
from lexer import LangError, tokenize  # noqa: E402
from parser import parse  # noqa: E402


def kinds(source):
    return [t.type for t in tokenize(source)][:-1]  # drop EOF


def roll_node(source):
    """The Roll node inside `print <roll>;`."""
    stmt = parse(f"print {source};")[0]
    assert isinstance(stmt, Print)
    return stmt.value


def lines_of(source):
    out = []
    run(source, output=out.append)
    return out


class TestDiceLexer(unittest.TestCase):
    def test_dice_token(self):
        self.assertEqual(kinds("roll 2d6"), ["ROLL", "DICE"])
        self.assertEqual(kinds("1d20"), ["DICE"])

    def test_not_dice(self):
        self.assertEqual(kinds("d6"), ["IDENT"])            # a name, not dice
        self.assertEqual(kinds("2 d6"), ["NUM", "IDENT"])    # a space breaks it
        self.assertEqual(kinds("2d6x"), ["NUM", "IDENT"])    # letters after it break it

    def test_keywords_not_prefixes(self):
        self.assertEqual(kinds("rolled keeper"), ["IDENT", "IDENT"])


class TestDiceParser(unittest.TestCase):
    def test_plain(self):
        node = roll_node("roll 2d6")
        self.assertIsInstance(node, Roll)
        self.assertEqual((node.count, node.sides, node.mode, node.keep), (2, 6, None, None))

    def test_keep(self):
        node = roll_node("roll 4d6 keep highest 3")
        self.assertEqual((node.count, node.sides, node.mode, node.keep), (4, 6, "highest", 3))
        self.assertEqual(roll_node("roll 4d6 keep lowest 1").mode, "lowest")

    def test_advantage(self):
        self.assertEqual(roll_node("roll 1d20 advantage").mode, "advantage")
        self.assertEqual(roll_node("roll 1d20 disadvantage").mode, "disadvantage")

    def test_binds_tightest(self):
        node = roll_node("roll 2d6 + 3")
        self.assertEqual(node.op, "+")
        self.assertIsInstance(node.left, Roll)

    def test_seed(self):
        self.assertIsInstance(parse("seed 42;")[0], Seed)

    def test_static_errors(self):
        cases = [
            ("print roll 0d6;", "Parse error at line 1, col 12: dice count must be at least 1"),
            ("print roll 101d6;", "Parse error at line 1, col 12: dice count must be at most 100"),
            ("print roll 2d1;", "Parse error at line 1, col 12: dice must have at least 2 sides"),
            ("print roll 2d1001;", "Parse error at line 1, col 12: dice must have at most 1000 sides"),
            ("print roll 2d6 keep highest 3;",
             "Parse error at line 1, col 29: keep count must be between 1 and 2"),
            ("print roll 2d6 keep highest 1.5;",
             "Parse error at line 1, col 29: keep count must be between 1 and 2"),
            ("print 2d6;", "Parse error at line 1, col 7: dice need 'roll' in front (write roll 2d6)"),
        ]
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaises(LangError) as caught:
                    parse(source)
                self.assertIn(message, str(caught.exception))


class FakeRng:
    """Hands out the faces a test chooses, so expected results can be worked out by hand."""

    def __init__(self, faces):
        self.faces = list(faces)

    def randint(self, low, high):
        return self.faces.pop(0)


def lines_with(faces, source):
    out = []
    run(source, Runtime(rng=FakeRng(faces)), output=out.append)
    return out


class TestDiceRuns(unittest.TestCase):
    """Sprint 1's committed failing test, plus Sprint 2's seeded runs (SEMANTICS §16-19)."""

    def test_keep_highest_end_to_end(self):
        # faces 6, 1, 1, 6 with seed 42 -> keep 6, 6, 1 -> 13 (SEMANTICS §18)
        self.assertEqual(lines_of("seed 42; print roll 4d6 keep highest 3;"), ["13"])

    def test_sequence_continues(self):
        # faces 6,1 then 1,6 then a d20 of 9 (SEMANTICS §17)
        self.assertEqual(lines_of("seed 42; print roll 2d6; print roll 2d6; print roll 1d20 + 5;"),
                         ["7", "7", "14"])

    def test_reseed_repeats(self):
        self.assertEqual(lines_of("seed 42; print roll 3d6; seed 42; print roll 3d6;"), ["8", "8"])

    def test_keep_lowest(self):
        self.assertEqual(lines_of("seed 42; print roll 4d6 keep lowest 1;"), ["1"])

    def test_advantage_and_disadvantage(self):
        # two d20 groups: 4 then 1
        self.assertEqual(lines_of("seed 42; print roll 1d20 advantage;"), ["4"])
        self.assertEqual(lines_of("seed 42; print roll 1d20 disadvantage;"), ["1"])

    def test_roll_in_loop(self):
        src = 'seed 42; let total = 0; repeat (3) { total = total + roll 1d6; } print "total: " + total;'
        self.assertEqual(lines_of(src), ["total: 8"])

    def test_bad_seed(self):
        with self.assertRaises(LangError) as caught:
            lines_of("seed 1.5;")
        self.assertIn("Runtime error at line 1, col 6: seed must be a non-negative whole number, got 1.5",
                      str(caught.exception))


class TestDiceByHand(unittest.TestCase):
    """A fake generator supplies the faces, so these results are checked by hand."""

    def test_keep_highest(self):
        self.assertEqual(lines_with([2, 5, 1, 6], "print roll 4d6 keep highest 3;"), ["13"])

    def test_advantage_draws_whole_groups(self):
        # first group 3 + 4 = 7, second group 6 + 5 = 11 -> 11
        self.assertEqual(lines_with([3, 4, 6, 5], "print roll 2d6 advantage;"), ["11"])

    def test_disadvantage(self):
        self.assertEqual(lines_with([7, 15], "print roll 1d20 disadvantage;"), ["7"])


class TestRuntimeCarriesOver(unittest.TestCase):
    """The REPL reuses one Runtime, so seeds and functions last between lines."""

    def test_seed_then_roll_in_later_line(self):
        out, rt = [], Runtime()
        run("seed 42;", rt, output=out.append)
        run("print roll 2d6;", rt, output=out.append)
        run("fun d(n) { return n * 2; }", rt, output=out.append)
        run("print d(3);", rt, output=out.append)
        self.assertEqual(out, ["7", "6"])


if __name__ == "__main__":
    unittest.main()
