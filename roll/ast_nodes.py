"""The tree's node classes.  Each one remembers its line and column for error messages."""
from dataclasses import dataclass


@dataclass
class Num:
    value: float
    line: int
    col: int


@dataclass
class Var:
    name: str
    line: int
    col: int


@dataclass
class BinOp:
    op: str
    left: object
    right: object
    line: int
    col: int


@dataclass
class Str:
    value: str
    line: int
    col: int


@dataclass
class Bool:
    value: bool
    line: int
    col: int


@dataclass
class UnaryOp:
    op: str          # "-" or "not"
    operand: object
    line: int
    col: int


@dataclass
class Logical:
    op: str          # "and" or "or"; kept apart from BinOp because it short-circuits
    left: object
    right: object
    line: int
    col: int


@dataclass
class Roll:
    count: int
    sides: int
    mode: object     # None, "highest", "lowest", "advantage", or "disadvantage"
    keep: object     # an int for "highest"/"lowest", otherwise None
    line: int
    col: int


@dataclass
class Let:
    name: str
    value: object
    line: int
    col: int


@dataclass
class Print:
    value: object
    line: int
    col: int


@dataclass
class Assign:
    name: str
    value: object
    line: int
    col: int


@dataclass
class Block:
    stmts: list
    line: int
    col: int


@dataclass
class If:
    cond: object
    then_: object    # a Block
    else_: object    # a Block, an If (for "else if"), or None
    line: int
    col: int


@dataclass
class While:
    cond: object
    body: object     # a Block
    line: int
    col: int


@dataclass
class Repeat:
    count: object
    body: object     # a Block
    line: int
    col: int


@dataclass
class Seed:
    value: object
    line: int
    col: int

@dataclass
class Call:
    fn: str          # functions are called by name; they are not values (SEMANTICS §21)
    args: list
    line: int
    col: int


@dataclass
class FunDef:
    name: str
    params: list     # parameter names
    body: object     # a Block
    line: int
    col: int


@dataclass
class CallStmt:
    call: object     # a Call whose value, if any, is discarded
    line: int
    col: int


@dataclass
class Return:
    value: object    # an expression, or None for a bare "return;"
    line: int
    col: int