# Roll Semantics

One section per rule, each with a small example and its expected output. `tests/test_semantics.py` runs every example and checks its output, so this document always matches the implementation.

## Grammar rules and their sections

Every rule in `docs/grammar.md` is covered below.

| Grammar rule | Section |
|---|---|
| `program`, `top_stmt`, comments | §1 |
| `NUMBER` | §2 |
| `STRING` | §3 |
| `'true'`, `'false'` | §4 |
| `let_stmt` | §5 |
| `assign_stmt` | §6 |
| `block`, `IDENT` (variable lookup) | §7 |
| `add_expr`, `mul_expr`, `'(' expr ')'` | §8 |
| `unary` | §9 |
| `compare` | §10 |
| `or_expr`, `and_expr`, `not_expr` | §11 |
| `print_stmt` | §12 |
| `if_stmt` | §13 |
| `while_stmt` | §14 |
| `repeat_stmt` | §15 |
| `seed_stmt` | §16 |
| `roll_expr`, `DICE` | §17 |
| `modifier` (`keep`) | §18 |
| `modifier` (`advantage`, `disadvantage`) | §19 |
| errors from every stage | §20 |
| `fun_decl`, `params` | §21 |
| `call`, `call_stmt` | §22 |
| `return_stmt` | §23 |

## §1 Programs
Statements run top to bottom. `#` starts a comment.
```
print 1;   # first
print 2;
```
Output: `1` then `2`

## §2 Numbers
All numbers are floats. Whole numbers print without `.0`.
```
print 7 / 2;
```
Output: `3.5`

## §3 Strings
Double-quoted, with escapes `\n \t \\ \"`. `+` joins when either side is a string.
```
print "rolled " + 7;
```
Output: `rolled 7`

## §4 Booleans and truthiness
`true` and `false` are their own type, not numbers. There is no truthiness: only booleans can be conditions.
```
print true == 1;
```
Output: `false`

## §5 `let`
`let x = e;` creates `x` in the current scope. Re-declaring in the same scope replaces it.
```
let hp = 20;
print hp;
```
Output: `20`

## §6 Assignment
`x = e;` updates the nearest existing `x`. Assigning an undeclared name is a Runtime error.
```
let hp = 10;
hp = hp - 3;
print hp;
```
Output: `7`

## §7 Scoping
Lexical block scoping. `{ }` opens a new scope, and an inner `let` shadows an outer one until the block ends.
```
let x = 1;
{ let x = 2; print x; }
print x;
```
Output: `2` then `1`

## §8 Arithmetic and division
`+ - * / %` on numbers. `* / %` bind tighter than `+ -`, and all are left-associative. Parentheses group first: `(2 + 3) * 4` is 20. Division or `%` by zero is a Runtime error, and so is a result too large to represent (`number too large`).
```
print 10 - 4 - 3 * 1;
```
Output: `3`

## §9 Unary minus
`-x` negates a number and binds tightest.
```
print -2 * 3;
```
Output: `-6`

## §10 Comparisons
`== !=` work on any values (different types are never equal). `< <= > >=` need numbers. Comparisons don't chain.
```
print 3 < 5;
```
Output: `true`

## §11 Logical operators
`and`, `or`, `not` need booleans. `and` and `or` short-circuit, so the right side may never run.
```
print false and (1 / 0 == 0);
```
Output: `false`

## §12 `print`
Prints a number (§2), `true`/`false`, or a string without quotes.
```
print 5 > 4;
```
Output: `true`

## §13 `if` / `else`
Runs the first block whose condition is `true`. `else if` chains are allowed.
```
let attack = 15;
if (attack >= 18) { print "crit"; } else if (attack >= 12) { print "hit"; } else { print "miss"; }
```
Output: `hit`

## §14 `while`
Re-checks the condition before each pass.
```
let i = 0;
while (i < 3) { print i; i = i + 1; }
```
Output: `0` then `1` then `2`

## §15 `repeat`
`repeat (n) { }` evaluates `n` once (a non-negative whole number) and runs the block `n` times.
```
let total = 0;
repeat (3) { total = total + 2; }
print total;
```
Output: `6`

## §16 `seed`
`seed n;` restarts the random generator, so the rolls after it are always the same. `n` must be a non-negative whole number. Without a `seed`, rolls are unpredictable. The REPL keeps one generator for the whole session.
```
seed 42; print roll 3d6;
seed 42; print roll 3d6;
```
Output: `8` then `8`

## §17 `roll`
`roll NdS` is the sum of N dice with S sides, drawn left to right with one `randint(1, S)` per die. The parser rejects N outside 1–100 and S outside 2–1000. Those limits are `dice.max_count`, `dice.min_sides`, and `dice.max_sides` in `config/roll.json`.
```
seed 42;
print roll 2d6;   # faces 6, 1
```
Output: `7`

## §18 `keep highest` / `keep lowest`
Sums the K largest (or smallest) faces. K must be 1 to N.
```
seed 42;
print roll 4d6 keep highest 3;   # faces 6, 1, 1, 6
```
Output: `13`

## §19 `advantage` / `disadvantage`
Rolls the group twice and keeps the higher (or lower) total.
```
seed 42;
print roll 1d20 advantage;   # totals 4 and 1
```
Output: `4`

## §20 Errors
Every error prints `<Stage> error at line L, col C: <message>`, where Stage is `Lexical`, `Parse`, or `Runtime`. Python errors never reach the user: code nested thousands of levels deep is a Parse error (`program nested too deeply`).
```
print 1 / 0;
```
Output: `Runtime error at line 1, col 9: division by zero`

## §21 `fun`
Declares a function at the top level only. Functions aren't values, so using a name without `( )` is a Runtime error. Duplicate parameter names are a Parse error. The REPL keeps functions between lines.
```
fun double(x) { return x * 2; }
print double(4);
```
Output: `8`

## §22 Calls
Arguments are evaluated left to right. The body runs in a new scope whose parent is the global scope, so it never sees the caller's locals. Argument count must match. Recursion is allowed, and recursion too deep for Python is a Runtime error.
```
let hp = 20;
fun hit(n) { hp = hp - n; return hp; }
print hit(5);
```
Output: `15`

## §23 `return`
Ends the function with a value, even from inside a loop. A bare `return;` or reaching the end of the body ends it with no value. Using the value of a call that returned none is a Runtime error. `return` outside a function is a Parse error.
```
fun fact(n) { if (n <= 1) { return 1; } return n * fact(n - 1); }
print fact(5);
```
Output: `120`