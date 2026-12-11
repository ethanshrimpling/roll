| Node     | Fields                             | Grammar rule                                                    | Evaluator         | Example                                               |
|----------|------------------------------------|-----------------------------------------------------------------|-------------------|-------------------------------------------------------|
| Num      | value: float                       | primary -> NUMBER                                               | evaluate: Num     | print 7 / 2;                                          |
| Var      | name: str                          | primary -> IDENT                                                | evaluate: Var     | print width * height;                                 |
| BinOp    | op: str, left, right               | add_expr, mul_expr, compare -> operand OP operand               | evaluate: BinOp   | print (width + 1) * 2 - 1;                            |
| Let      | name: str, value                   | let_stmt -> 'let' IDENT '=' expr ';'                            | execute: Let      | let width = 3;                                        |
| Print    | value                              | print_stmt -> 'print' expr ';'                                  | execute: Print    | print width;                                          |
| Str      | value: str                         | primary -> STRING                                               | evaluate: Str     | print "rolled " + 7;                                  |
| Bool     | value: bool                        | primary -> 'true' or 'false'                                    | evaluate: Bool    | print true == 1;                                      |
| UnaryOp  | op: str, operand                   | unary -> '-' unary; not_expr -> 'not' not_expr                  | evaluate: UnaryOp | print -2 * 3;                                         |
| Logical  | op: str, left, right               | or_expr, and_expr -> operand ('or' or 'and') operand            | evaluate: Logical | print false and (1 / 0 == 0);                         |
| Assign   | name: str, value                   | assign_stmt -> IDENT '=' expr ';'                               | execute: Assign   | hp = hp - 3;                                          |
| Block    | stmts                              | block -> '{' statement* '}'                                     | execute: Block    | { let x = 2; print x; }                               |
| If       | cond, then_, else_                 | if_stmt -> 'if' '(' expr ')' block ('else' (if_stmt or block))? | execute: If       | if (hp > 0) { print "alive"; } else { print "down"; } |
| While    | cond, body                         | while_stmt -> 'while' '(' expr ')' block                        | execute: While    | while (i < 3) { i = i + 1; }                          |
| Repeat   | count, body                        | repeat_stmt -> 'repeat' '(' expr ')' block                      | execute: Repeat   | repeat (3) { total = total + 2; }                     |
| Roll     | count: int, sides: int, mode, keep | roll_expr -> 'roll' DICE modifier?                              | evaluate: Roll    | seed 42; print roll 4d6 keep highest 3;               |
| Seed     | value                              | seed_stmt -> 'seed' expr ';'                                    | execute: Seed     | seed 42;                                              |
| FunDef   | name: str, params, body            | fun_decl -> 'fun' IDENT '(' params ')' block                    | execute: FunDef   | fun damage(bonus) { return roll 2d6 + bonus; }        |
| Call     | fn: str, args                      | call -> IDENT '(' args ')'                                      | evaluate: Call    | print fact(5);                                        |
| CallStmt | call                               | call_stmt -> call ';'                                           | execute: CallStmt | hit(2);                                               |
| Return   | value                              | return_stmt -> 'return' expr? ';'                               | execute: Return   | return hp;                                            |

  20 of 20 nodes are wired end to end.
