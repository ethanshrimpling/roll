"""Interpreter: walks the tree.  One case per node class."""
import math
import random

from .ast_nodes import (Assign, BinOp, Block, Bool, Call, CallStmt, FunDef, If, Let, Logical, Num, Print,
                       Repeat, Return, Roll, Seed, Str, UnaryOp, Var, While)
from .environment import Environment
from .lexer import LangError
from .parser import parse


class Runtime:
    """Everything a program run keeps: global variables, functions, and the dice generator.
    The REPL reuses one Runtime so all three last between lines.  Tests can pass a fake rng."""

    def __init__(self, rng=None):
        self.globals = Environment()
        self.functions = {}
        self.rng = rng if rng is not None else random.Random()
        self.output = print


class ReturnSignal(Exception):
    """Raised by return; caught by the call that is running (SEMANTICS §23)."""

    def __init__(self, value):
        self.value = value


NO_VALUE = object()   # what a call gives back when it ends without returning a value


def is_number(value):
    # bool is a subclass of int in Python, so rule it out explicitly (SEMANTICS §4).
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def type_name(value):
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    return "number"


def runtime_error(message, node):
    return LangError("Runtime", message, node.line, node.col)


def evaluate(node, env, rt):
    """Return the value of an expression node."""
    if isinstance(node, (Num, Str, Bool)):
        return node.value
    if isinstance(node, Var):
        try:
            return env.lookup(node.name)
        except KeyError:
            if node.name in rt.functions:
                raise runtime_error(f"{node.name!r} is a function; call it with {node.name}(...)",
                                    node) from None
            raise runtime_error(f"undefined variable {node.name!r}", node) from None
    if isinstance(node, UnaryOp):
        value = evaluate(node.operand, env, rt)
        if node.op == "-":
            if not is_number(value):
                raise runtime_error(f"'-' needs a number, got {type_name(value)}", node)
            return -value
        if not isinstance(value, bool):
            raise runtime_error(f"'not' needs a boolean, got {type_name(value)}", node)
        return not value
    if isinstance(node, Logical):
        left = check_boolean(evaluate(node.left, env, rt), node)
        if node.op == "and" and not left:
            return False          # short-circuit: the right side never runs
        if node.op == "or" and left:
            return True
        return check_boolean(evaluate(node.right, env, rt), node)
    if isinstance(node, BinOp):
        return binary(node, evaluate(node.left, env, rt), evaluate(node.right, env, rt))
    if isinstance(node, Roll):
        return roll(node, rt.rng)
    if isinstance(node, Call):
        value = call(node, env, rt)
        if value is NO_VALUE:
            raise runtime_error(f"{node.fn!r} did not return a value", node)
        return value
    raise TypeError(f"no evaluate case for {type(node).__name__}")


def check_boolean(value, node):
    if not isinstance(value, bool):
        raise runtime_error(f"'{node.op}' needs booleans, got {type_name(value)}", node)
    return value


def binary(node, left, right):
    op = node.op
    if op in ("==", "!="):
        same = type_name(left) == type_name(right) and left == right
        return same if op == "==" else not same
    if op == "+" and (isinstance(left, str) or isinstance(right, str)):
        return show(left) + show(right)
    if not (is_number(left) and is_number(right)):
        if op == "+":
            raise runtime_error("'+' needs two numbers or at least one string, "
                                f"got {type_name(left)} and {type_name(right)}", node)
        raise runtime_error(f"'{op}' needs numbers, got {type_name(left)} and {type_name(right)}", node)
    if op == "+":
        return finite(left + right, node)
    if op == "-":
        return finite(left - right, node)
    if op == "*":
        return finite(left * right, node)
    if op in ("/", "%") and right == 0:
        raise runtime_error("division by zero" if op == "/" else "modulo by zero", node)
    if op == "/":
        return finite(left / right, node)
    if op == "%":
        return finite(left % right, node)
    if op == "<":
        return left < right
    if op == "<=":
        return left <= right
    if op == ">":
        return left > right
    return left >= right


def finite(value, node):
    """Floats overflow to infinity, which print can't show (docs/bugs.md, bug 6)."""
    if not math.isfinite(value):
        raise runtime_error("number too large", node)
    return value


def roll(node, rng):
    """SEMANTICS §17-19.  Dice are drawn left to right, one randint per die; the
    parser has already checked the count, sides, and keep count."""
    def group():
        return [rng.randint(1, node.sides) for _ in range(node.count)]

    faces = group()
    if node.mode == "highest":
        return float(sum(sorted(faces)[-node.keep:]))
    if node.mode == "lowest":
        return float(sum(sorted(faces)[:node.keep]))
    if node.mode in ("advantage", "disadvantage"):
        first, second = sum(faces), sum(group())   # the whole first group is drawn first
        return float(max(first, second) if node.mode == "advantage" else min(first, second))
    return float(sum(faces))


def call(node, env, rt):
    """SEMANTICS §22.  Arguments run left to right in the caller's scope; the body runs
    in a new scope under the globals, so a function never sees the caller's locals."""
    fun = rt.functions.get(node.fn)
    if fun is None:
        raise runtime_error(f"undefined function {node.fn!r}", node)
    args = [evaluate(arg, env, rt) for arg in node.args]
    if len(args) != len(fun.params):
        noun = "argument" if len(fun.params) == 1 else "arguments"
        raise runtime_error(f"{node.fn!r} expects {len(fun.params)} {noun}, got {len(args)}", node)
    scope = rt.globals.child()
    for name, value in zip(fun.params, args):
        scope.define(name, value)
    try:
        execute(fun.body, scope, rt)
    except ReturnSignal as signal:
        return signal.value
    except RecursionError:
        raise runtime_error("recursion too deep", node) from None
    return NO_VALUE


def condition(node, env, rt):
    value = evaluate(node, env, rt)
    if not isinstance(value, bool):
        raise runtime_error(f"condition must be a boolean, got {type_name(value)}", node)
    return value


def whole_number(value):
    return is_number(value) and value >= 0 and value == int(value)


def execute(node, env, rt):
    """Run one statement node."""
    if isinstance(node, Let):
        env.define(node.name, evaluate(node.value, env, rt))
    elif isinstance(node, Assign):
        value = evaluate(node.value, env, rt)
        try:
            env.assign(node.name, value)
        except KeyError:
            raise runtime_error(f"assignment to undeclared variable {node.name!r}", node) from None
    elif isinstance(node, Print):
        rt.output(show(evaluate(node.value, env, rt)))
    elif isinstance(node, Block):
        scope = env.child()
        for stmt in node.stmts:
            execute(stmt, scope, rt)
    elif isinstance(node, If):
        if condition(node.cond, env, rt):
            execute(node.then_, env, rt)
        elif node.else_ is not None:
            execute(node.else_, env, rt)
    elif isinstance(node, While):
        while condition(node.cond, env, rt):
            execute(node.body, env, rt)
    elif isinstance(node, Repeat):
        count = evaluate(node.count, env, rt)
        if not whole_number(count):
            raise runtime_error("repeat count must be a non-negative whole number, "
                                f"got {show(count)}", node.count)
        for _ in range(int(count)):
            execute(node.body, env, rt)
    elif isinstance(node, Seed):
        value = evaluate(node.value, env, rt)
        if not whole_number(value):
            raise runtime_error("seed must be a non-negative whole number, "
                                f"got {show(value)}", node.value)
        rt.rng.seed(int(value))
    elif isinstance(node, FunDef):
        rt.functions[node.name] = node
    elif isinstance(node, CallStmt):
        call(node.call, env, rt)              # any value is discarded
    elif isinstance(node, Return):
        value = NO_VALUE if node.value is None else evaluate(node.value, env, rt)
        raise ReturnSignal(value)
    else:
        raise TypeError(f"no execute case for {type(node).__name__}")


def show(value):
    """Print whole numbers without a trailing .0."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    return str(int(value)) if value == int(value) else str(value)


def run(source, runtime=None, output=print):
    """Parse source and run it.  Pass an env to keep variables between calls, as the REPL does."""
    rt = Runtime() if runtime is None else runtime
    rt.output = output
    for stmt in parse(source):
        try:
            execute(stmt, rt.globals, rt)
        except RecursionError:
            # Calls report their own recursion errors; this catches deep nesting
            # outside any call (docs/bugs.md, bug 7).
            raise runtime_error("program nested too deeply", stmt) from None