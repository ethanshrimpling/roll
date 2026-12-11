"""Checks SEMANTICS.md against the implementation.

Every section's example is run, and its output must match the section's
`Output:` line exactly.  Editing SEMANTICS.md changes this test, so the
document can't drift away from what the language really does.
"""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from interpreter import run  # noqa: E402
from lexer import LangError  # noqa: E402

ERROR_STAGES = ("Lexical error", "Parse error", "Runtime error")


def sections():
    """Yield (heading, example source, expected lines) for each § section."""
    with open(os.path.join(ROOT, "SEMANTICS.md"), encoding="utf-8") as f:
        text = f.read()
    for chunk in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        heading = chunk.splitlines()[0].strip()
        if not heading.startswith("§"):
            continue                      # e.g. the grammar-rule index at the top
        code = re.search(r"```\n(.*?)```", chunk, re.DOTALL)
        output = re.search(r"^Output: (.*)$", chunk, re.MULTILINE)
        yield (heading,
               code.group(1) if code else None,
               re.findall(r"`([^`]*)`", output.group(1)) if output else None)


class TestSemanticsDocument(unittest.TestCase):
    def test_every_section_has_an_example(self):
        found = list(sections())
        self.assertEqual(len(found), 23)
        for heading, code, expected in found:
            with self.subTest(section=heading):
                self.assertIsNotNone(code, "no example program")
                self.assertTrue(expected, "no Output: line")

    def test_examples_match_implementation(self):
        for heading, code, expected in sections():
            with self.subTest(section=heading):
                if len(expected) == 1 and expected[0].startswith(ERROR_STAGES):
                    with self.assertRaises(LangError) as caught:
                        run(code, output=lambda line: None)
                    self.assertEqual(str(caught.exception), expected[0])
                else:
                    out = []
                    run(code, output=out.append)
                    self.assertEqual(out, expected)


if __name__ == "__main__":
    unittest.main()