/**
 * @file PARSER_DESCRIPTION
 * @author PARSER_AUTHOR_NAME PARSER_AUTHOR_EMAIL
 * @license PARSER_LICENSE
 */

const PREC = {
  or: 1,
  and: 2,
  not: 3,
  compare: 4,
  add: 5,
  multiply: 6,
  unary: 7,
};

const commaSep1 = (rule) => seq(rule, repeat(seq(',', rule)));


module.exports = grammar({
  name: 'roll',

  extras: ($) => [/\s/, $.comment],

  // Keywords are extracted from identifiers, so `rolled` stays a name.
  word: ($) => $.identifier,

  rules: {
    source_file: ($) => repeat(choice($.function_declaration, $._statement)),

    // ---- statements ---------------------------------------------------------
    _statement: ($) =>
      choice(
        $.let_statement,
        $.assignment,
        $.print_statement,
        $.if_statement,
        $.while_statement,
        $.repeat_statement,
        $.seed_statement,
        $.return_statement,
        $.call_statement,
        $.block,
      ),

    let_statement: ($) =>
      seq('let', field('name', $.identifier), '=', field('value', $._expression), ';'),

    assignment: ($) =>
      seq(field('name', $.identifier), '=', field('value', $._expression), ';'),

    print_statement: ($) => seq('print', field('value', $._expression), ';'),

    if_statement: ($) =>
      seq(
        'if', '(', field('condition', $._expression), ')',
        field('consequence', $.block),
        optional(seq('else', field('alternative', choice($.if_statement, $.block)))),
      ),

    while_statement: ($) =>
      seq('while', '(', field('condition', $._expression), ')', field('body', $.block)),

    repeat_statement: ($) =>
      seq('repeat', '(', field('count', $._expression), ')', field('body', $.block)),

    seed_statement: ($) => seq('seed', field('value', $._expression), ';'),

    function_declaration: ($) =>
      seq('fun', field('name', $.identifier), field('parameters', $.parameters), field('body', $.block)),

    parameters: ($) => seq('(', optional(commaSep1($.identifier)), ')'),

    return_statement: ($) => seq('return', optional(field('value', $._expression)), ';'),

    call_statement: ($) => seq($.call, ';'),

    block: ($) => seq('{', repeat($._statement), '}'),

    // ---- expressions --------------------------------------------------------
    _expression: ($) =>
      choice(
        $.binary_expression,
        $.unary_expression,
        $.parenthesized_expression,
        $.call,
        $.roll_expression,
        $.identifier,
        $.number,
        $.string,
        $.boolean,
      ),

    binary_expression: ($) => {
      const table = [
        [PREC.or, 'or'],
        [PREC.and, 'and'],
        [PREC.compare, choice('==', '!=', '<', '<=', '>', '>=')],
        [PREC.add, choice('+', '-')],
        [PREC.multiply, choice('*', '/', '%')],
      ];
      return choice(
        ...table.map(([precedence, operator]) =>
          prec.left(precedence, seq(
            field('left', $._expression),
            field('operator', operator),
            field('right', $._expression),
          )),
        ),
      );
    },

    unary_expression: ($) =>
      choice(
        prec(PREC.unary, seq(field('operator', '-'), field('operand', $._expression))),
        prec(PREC.not, seq(field('operator', 'not'), field('operand', $._expression))),
      ),

    parenthesized_expression: ($) => seq('(', $._expression, ')'),

    call: ($) => seq(field('function', $.identifier), field('arguments', $.arguments)),

    arguments: ($) => seq('(', optional(commaSep1($._expression)), ')'),

    // ---- dice (the distinctive feature) -------------------------------------
    roll_expression: ($) =>
      seq('roll', field('dice', $.dice), optional(field('modifier', $.modifier))),

    modifier: ($) =>
      choice(
        seq('keep', choice('highest', 'lowest'), field('count', $.number)),
        'advantage',
        'disadvantage',
      ),

    dice: (_) => /\d+d\d+/,

    // ---- literals -----------------------------------------------------------
    number: (_) => /\d+(\.\d+)?/,

    string: ($) =>
      seq(
        '"',
        repeat(choice(alias(token.immediate(prec(1, /[^"\\\n]+/)), $.string_content), $.escape_sequence)),
        token.immediate('"'),
      ),

    escape_sequence: (_) => token.immediate(/\\[nt\\"]/),

    boolean: (_) => choice('true', 'false'),

    identifier: (_) => /[a-zA-Z_]\w*/,

    comment: (_) => token(seq('#', /.*/)),
  },
});
