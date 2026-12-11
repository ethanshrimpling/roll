"""Lexer: turns source text into a list of tokens."""
import re
from dataclasses import dataclass


class LangError(Exception):
    """An error that knows its stage and where it happened."""

    def __init__(self, stage, message, line, col):
        super().__init__(f"{stage} error at line {line}, col {col}: {message}")


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int


# The first rule that matches wins, so keywords come before IDENT.
TOKEN_SPEC = [
    ("COMMENT",    r"#[^\n]*"),
    ("WHITESPACE", r"[ \t\n]+"),
    ("STRING",     r'"(?:[^"\\\n]|\\.)*"'),
    ("DICE",       r"[0-9]+d[0-9]+(?!\w)"),
    ("NUM",        r"[0-9]+(?:\.[0-9]+)?"),
    ("LET",        r"let(?!\w)"),
    ("PRINT",      r"print(?!\w)"),
    ("IF",         r"if(?!\w)"),
    ("ELSE",       r"else(?!\w)"),
    ("WHILE",      r"while(?!\w)"),
    ("REPEAT",     r"repeat(?!\w)"),
    ("TRUE",       r"true(?!\w)"),
    ("FALSE",      r"false(?!\w)"),
    ("AND",        r"and(?!\w)"),
    ("OR",         r"or(?!\w)"),
    ("NOT",        r"not(?!\w)"),
    ("FUN",        r"fun(?!\w)"),
    ("RETURN",     r"return(?!\w)"),
    ("ROLL",       r"roll(?!\w)"),
    ("KEEP",       r"keep(?!\w)"),
    ("HIGHEST",    r"highest(?!\w)"),
    ("LOWEST",     r"lowest(?!\w)"),
    ("ADVANTAGE",  r"advantage(?!\w)"),
    ("DISADVANTAGE", r"disadvantage(?!\w)"),
    ("SEED",       r"seed(?!\w)"),
    ("IDENT",      r"[a-zA-Z_]\w*"),
    ("EQEQ",       r"=="),
    ("NEQ",        r"!="),
    ("LE",         r"<="),
    ("GE",         r">="),
    ("LT",         r"<"),
    ("GT",         r">"),
    ("PLUS",       r"\+"),
    ("MINUS",      r"-"),
    ("STAR",       r"\*"),
    ("SLASH",      r"/"),
    ("PERCENT",    r"%"),
    ("EQ",         r"="),
    ("LPAREN",     r"\("),
    ("RPAREN",     r"\)"),
    ("LBRACE",     r"\{"),
    ("RBRACE",     r"\}"),
    ("COMMA",      r","),
    ("SEMICOLON",  r";"),
]
COMPILED = [(name, re.compile(pattern)) for name, pattern in TOKEN_SPEC]
SKIPPED = {"COMMENT", "WHITESPACE"}
ESCAPES = {"n": "\n", "t": "\t", "\\": "\\", '"': '"'}

def decode_string(text, line, col):
    """Strip the quotes from a STRING token and apply its escapes."""
    out, i, body = [], 0, text[1:-1]
    while i < len(body):
        if body[i] == "\\":
            esc = body[i + 1]
            if esc not in ESCAPES:
                raise LangError("Lexical", f"unknown escape '\\{esc}'", line, col + 1 + i)
            out.append(ESCAPES[esc])
            i += 2
        else:
            out.append(body[i])
            i += 1
    return "".join(out)

def tokenize(source):
    """Return every token in source, ending with an EOF token."""
    tokens = []
    pos, line, col = 0, 1, 1
    while pos < len(source):
        for name, pattern in COMPILED:
            m = pattern.match(source, pos)
            if m:
                break
        else:
            if source[pos] == '"':
                raise LangError("Lexical", "unterminated string", line, col)
            raise LangError("Lexical", f"unexpected character {source[pos]!r}", line, col)
        text = m.group()
        if name == "STRING":
            tokens.append(Token(name, decode_string(text, line, col), line, col))
        elif name not in SKIPPED:
            tokens.append(Token(name, text, line, col))
        pos = m.end()
        newlines = text.count("\n")
        if newlines:
            line += newlines
            col = len(text) - text.rfind("\n")
        else:
            col += len(text)
    tokens.append(Token("EOF", "", line, col))
    return tokens
