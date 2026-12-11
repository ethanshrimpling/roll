=== Grammar v0 Skeleton ===

(* CHANGED *)
program   ::= top_stmt* EOF 

(* NEW *)
top_stmt ::= fun_decl | statement 

(* CHANGED *)
statement ::= let_stmt
            | assign_stmt
            | print_stmt
            | if_stmt
            | while_stmt
            | repeat_stmt
            | seed_stmt
            | return_stmt
            | call_stmt
            | block

let_stmt  ::= 'let' IDENT '=' expr ';'

(* NEW *)
assign_stmt ::= IDENT '=' expr ';'

(* NEW *)
print_stmt ::= 'print' expr ';'

(* CHANGED *)
if_stmt   ::= 'if' '(' expr ')' block ( 'else' ( if_stmt | block ) )?

while_stmt ::= 'while' '(' expr ')' block

fun_decl  ::= 'fun' IDENT '(' params ')' block

params    ::= ( IDENT ( ',' IDENT )* )?

return_stmt ::= 'return' expr? ';'
  (* dice_roll: roll NdS [keep highest|lowest K | advantage | disadvantage] -> sum of the dice *)

(* NEW *)
call_stmt ::= call ';'

block     ::= '{' statement* '}'

(* NEW *)
repeat_stmt ::= 'repeat' '(' expr ')' block

(* NEW *)
seed_stmt ::= 'seed' expr ';'

======================================================================
(* Expression ladder; lower rules bind more loosely *)

expr      ::= or_expr
or_expr   ::= and_expr ( 'or' and_expr )*
and_expr  ::= not_expr ( 'and' not_expr )*
not_expr  ::= 'not' not_expr | compare
compare   ::= add_expr ( ( '<' | '<=' | '>' | '>=' | '==' | '!=' ) add_expr )?
add_expr  ::= mul_expr ( ( '+' | '-' ) mul_expr )*
mul_expr  ::= unary   ( ( '*' | '/' ) unary   ) *
unary     ::= '-' unary | primary

(* CHANGED *)
primary   ::= 'true'
            | 'false'
            | NUMBER
            | STRING
            | call
            | IDENT
            | '(' expr ')'
            | roll_expr

(* NEW *)
call ::= IDENT '(' ( expr ( ',' expr )* )? ')'

(* NEW *)
roll_expr   ::= 'roll' DICE modifier?

(* NEW *)
modifier    ::= 'keep' ( 'highest' | 'lowest' ) NUMBER               
            | 'advantage'
            | 'disadvantage'

=== Feature Summary ===
  Core features (8): variables, arithmetic, booleans, comparisons, short_circuit, selection, iteration, strings
  Optional ON  (3): functions, return, niche_feature
  Optional OFF (6): for_loop, lists, dicts, closures, classes, pattern_match

  To add a feature: set the flag to True and add its grammar rule.
  Each True flag = at minimum one new grammar rule + one new AST node.