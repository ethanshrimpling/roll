"""Parser: turns tokens into a tree, one function per grammar rule.

    program -> stmt*
    stmt    -> "let" IDENT "=" expr ";" | "print" expr ";"
    expr    -> term (("+" | "-") term)*
    term    -> factor (("*" | "/") factor)*
    factor  -> NUM | IDENT | "(" expr ")"
"""
import math
from ast_nodes import (Assign, BinOp, Block, Bool, Call, CallStmt, FunDef, If, Let, Logical, Num, Print,
                       Repeat, Return, Roll, Seed, Str, UnaryOp, Var, While)
from lexer import LangError, tokenize
import config

COMPARISONS = {"EQEQ", "NEQ", "LT", "LE", "GT", "GE"}

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.in_function = False   # return is only allowed inside a fun body

    def peek(self, ahead=0):
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def advance(self):
        token = self.tokens[self.pos]
        if token.type != "EOF":
            self.pos += 1
        return token

    def expect(self, kind):
        token = self.peek()
        if token.type != kind:
            raise LangError("Parse", f"expected {kind}, found {token.type}", token.line, token.col)
        return self.advance()

    def program(self):
        stmts = []
        while self.peek().type != "EOF":
            stmts.append(self.top_stmt())
        return stmts

    def top_stmt(self):
        """top_stmt -> fun_decl | statement.  Functions are only declared here (SEMANTICS §21)."""
        if self.peek().type == "FUN":
            return self.fun_decl()
        return self.stmt()

    def fun_decl(self):
        token = self.expect("FUN")
        name = self.expect("IDENT").value
        self.expect("LPAREN")
        params = []
        if self.peek().type != "RPAREN":
            params.append(self.param(params))
            while self.peek().type == "COMMA":
                self.advance()
                params.append(self.param(params))
        self.expect("RPAREN")
        self.in_function = True
        try:
            body = self.block()
        finally:
            self.in_function = False
        return FunDef(name, params, body, token.line, token.col)

    def param(self, seen):
        token = self.expect("IDENT")
        if token.value in seen:
            raise LangError("Parse", f"duplicate parameter {token.value!r}", token.line, token.col)
        return token.value

    def stmt(self):
        token = self.peek()
        if token.type == "LET":
            self.advance()
            name = self.expect("IDENT").value
            self.expect("EQ")
            value = self.expr()
            self.expect("SEMICOLON")
            return Let(name, value, token.line, token.col)
        if token.type == "PRINT":
            self.advance()
            value = self.expr()
            self.expect("SEMICOLON")
            return Print(value, token.line, token.col)
        if token.type == "IDENT" and self.peek(1).type == "LPAREN":
            call = self.call()
            self.expect("SEMICOLON")
            return CallStmt(call, token.line, token.col)
        if token.type == "IDENT" and self.peek(1).type == "EQ":
            self.advance()
            self.advance()
            value = self.expr()
            self.expect("SEMICOLON")
            return Assign(token.value, value, token.line, token.col)
        if token.type == "IF":
            return self.if_stmt()
        if token.type == "WHILE":
            self.advance()
            cond = self.condition()
            return While(cond, self.block(), token.line, token.col)
        if token.type == "REPEAT":
            self.advance()
            count = self.condition()
            return Repeat(count, self.block(), token.line, token.col)
        if token.type == "SEED":
            self.advance()
            value = self.expr()
            self.expect("SEMICOLON")
            return Seed(value, token.line, token.col)
        if token.type == "RETURN":
            if not self.in_function:
                raise LangError("Parse", "'return' outside a function", token.line, token.col)
            self.advance()
            value = None if self.peek().type == "SEMICOLON" else self.expr()
            self.expect("SEMICOLON")
            return Return(value, token.line, token.col)
        if token.type == "FUN":
            raise LangError("Parse", "functions must be declared at the top level",
                            token.line, token.col)
        if token.type == "LBRACE":
            return self.block()
        raise LangError("Parse", f"expected a statement, found {token.type}", token.line, token.col)

    def condition(self):
        """The parenthesized expression after if, while, or repeat."""
        self.expect("LPAREN")
        cond = self.expr()
        self.expect("RPAREN")
        return cond

    def if_stmt(self):
        token = self.expect("IF")
        cond = self.condition()
        then_ = self.block()
        else_ = None
        if self.peek().type == "ELSE":
            self.advance()
            else_ = self.if_stmt() if self.peek().type == "IF" else self.block()
        return If(cond, then_, else_, token.line, token.col)

    def block(self):
        token = self.expect("LBRACE")
        stmts = []
        while self.peek().type not in ("RBRACE", "EOF"):
            stmts.append(self.stmt())
        self.expect("RBRACE")
        return Block(stmts, token.line, token.col)


    def expr(self):
        return self.or_expr()

    def or_expr(self):
        # Logical, not BinOp, because and/or short-circuit (SEMANTICS §11).
        return self.left_fold(self.and_expr, {"OR"}, Logical)

    def and_expr(self):
        return self.left_fold(self.not_expr, {"AND"}, Logical)

    def not_expr(self):
        token = self.peek()
        if token.type == "NOT":
            self.advance()
            return UnaryOp("not", self.not_expr(), token.line, token.col)
        return self.compare()

    def compare(self):
        left = self.add_expr()
        if self.peek().type in COMPARISONS:
            op = self.advance()
            left = BinOp(op.value, left, self.add_expr(), op.line, op.col)
            extra = self.peek()
            if extra.type in COMPARISONS:
                raise LangError("Parse", "comparisons cannot be chained", extra.line, extra.col)
        return left

    def add_expr(self):
        return self.left_fold(self.mul_expr, {"PLUS", "MINUS"})

    def mul_expr(self):
        return self.left_fold(self.unary, {"STAR", "SLASH", "PERCENT"})

    def left_fold(self, next_tier, operators, node=BinOp):
        """One tier of the precedence ladder.  The loop makes these operators left-associative."""
        left = next_tier()
        while self.peek().type in operators:
            op = self.advance()
            left = node(op.value, left, next_tier(), op.line, op.col)
        return left

    def unary(self):
        token = self.peek()
        if token.type == "MINUS":
            self.advance()
            return UnaryOp("-", self.unary(), token.line, token.col)
        return self.primary()

    def primary(self):
        token = self.peek()
        if token.type == "NUM":
            self.advance()
            value = float(token.value)
            if math.isinf(value):
                raise LangError("Parse", "number too large", token.line, token.col)
            return Num(value, token.line, token.col)
        if token.type == "STRING":
            self.advance()
            return Str(token.value, token.line, token.col)
        if token.type in ("TRUE", "FALSE"):
            self.advance()
            return Bool(token.type == "TRUE", token.line, token.col)
        if token.type == "IDENT" and self.peek(1).type == "LPAREN":
            return self.call()
        if token.type == "IDENT":
            self.advance()
            return Var(token.value, token.line, token.col)
        if token.type == "LPAREN":
            self.advance()
            inner = self.expr()
            self.expect("RPAREN")
            return inner
        if token.type == "ROLL":
            return self.roll_expr()
        if token.type == "DICE":
            raise LangError("Parse", f"dice need 'roll' in front (write roll {token.value})",
                            token.line, token.col)
        raise LangError("Parse", f"expected an expression, found {token.type}", token.line, token.col)

    def call(self):
        """call -> IDENT "(" ( expr ( "," expr )* )? ")" """
        name = self.expect("IDENT")
        self.expect("LPAREN")
        args = []
        if self.peek().type != "RPAREN":
            args.append(self.expr())
            while self.peek().type == "COMMA":
                self.advance()
                args.append(self.expr())
        self.expect("RPAREN")
        return Call(name.value, args, name.line, name.col)

    def roll_expr(self):
        """roll_expr -> "roll" DICE modifier?   Dice are checked here, before the program runs."""
        token = self.expect("ROLL")
        dice = self.expect("DICE")
        count, sides = (int(part) for part in dice.value.split("d"))
        limits = config.get()["dice"]              # set in config/roll.json
        if count < 1:
            raise LangError("Parse", "dice count must be at least 1", dice.line, dice.col)
        if count > limits["max_count"]:
            raise LangError("Parse", f"dice count must be at most {limits['max_count']}", dice.line, dice.col)
        if sides < limits["min_sides"]:
            raise LangError("Parse", f"dice must have at least {limits['min_sides']} sides", dice.line, dice.col)
        if sides > limits["max_sides"]:
            raise LangError("Parse", f"dice must have at most {limits['max_sides']} sides", dice.line, dice.col)
        mode, keep = None, None
        if self.peek().type == "KEEP":
            self.advance()
            which = self.peek()
            if which.type not in ("HIGHEST", "LOWEST"):
                raise LangError("Parse", f"expected HIGHEST or LOWEST, found {which.type}",
                                which.line, which.col)
            self.advance()
            mode = which.value
            number = self.expect("NUM")
            keep = float(number.value)
            if keep != int(keep) or not 1 <= keep <= count:
                raise LangError("Parse", f"keep count must be between 1 and {count}",
                                number.line, number.col)
            keep = int(keep)
        elif self.peek().type in ("ADVANTAGE", "DISADVANTAGE"):
            mode = self.advance().value
        return Roll(count, sides, mode, keep, token.line, token.col)
    

def parse(source):
    """Return the list of statement nodes for source."""
    parser = Parser(tokenize(source))
    try:
        return parser.program()
    except RecursionError:
        # Thousands of nested ( or { exhaust Python's stack (docs/bugs.md, bug 7).
        token = parser.peek()
        raise LangError("Parse", "program nested too deeply", token.line, token.col) from None