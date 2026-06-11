from __future__ import annotations


CALCULATOR_SPEC = r'''
lexer {
    NUMBER = /[0-9]+/
    IDENT  = /[a-zA-Z_][a-zA-Z0-9_]*/

    PLUS   = "+"
    MINUS  = "-"
    STAR   = "*"
    SLASH  = "/"

    LPAREN = "("
    RPAREN = ")"

    ignore /[ \t\r\n]+/
}

parser {
    Expr
        ::= Term ((PLUS | MINUS) Term)* ;

    Term
        ::= Factor ((STAR | SLASH) Factor)* ;

    Factor
        ::= NUMBER
          | IDENT
          | LPAREN Expr RPAREN ;
}
'''
