; ---- names --------------------------------------------------------------------
(identifier) @variable
(function_declaration name: (identifier) @function)
(call function: (identifier) @function.call)
(parameters (identifier) @variable.parameter)
(let_statement name: (identifier) @variable.definition)

; ---- dice: the distinctive feature ---------------------------------------------
(dice) @constant.builtin
["roll" "seed"] @function.builtin
["keep" "highest" "lowest" "advantage" "disadvantage"] @keyword.modifier

; ---- keywords ------------------------------------------------------------------
["let" "print" "fun" "return"] @keyword
["if" "else" "while" "repeat"] @keyword.control
["and" "or" "not"] @keyword.operator

; ---- literals ------------------------------------------------------------------
(number) @number
(boolean) @boolean
(escape_sequence) @string.escape
(string) @string
(comment) @comment

; ---- punctuation and operators -------------------------------------------------
["+" "-" "*" "/" "%" "==" "!=" "<" "<=" ">" ">=" "="] @operator
["(" ")" "{" "}"] @punctuation.bracket
[";" ","] @punctuation.delimiter