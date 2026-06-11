from __future__ import annotations

from dataclasses import dataclass

from parsergen.diagnostics import SourceLocation, SpecSyntaxError
from parsergen.spec.ast import (
    Choice,
    Expression,
    LexerRule,
    NonTerminal,
    OneOrMore,
    Optional as EBNFOptional,
    Rule,
    Sequence,
    Specification,
    Terminal,
    ZeroOrMore,
)


@dataclass(frozen=True, slots=True)
class _SpecToken:
    kind: str
    value: str
    line: int
    column: int
    offset: int

    @property
    def location(self) -> SourceLocation:
        return SourceLocation(self.line, self.column, self.offset)


class _SpecScanner:
    _SYMBOLS: dict[str, str] = {
        "{": "{",
        "}": "}",
        "=": "=",
        "|": "|",
        "(": "(",
        ")": ")",
        "*": "*",
        "+": "+",
        "?": "?",
        ";": ";",
    }

    def __init__(self, text: str) -> None:
        self._text = text
        self._index = 0
        self._line = 1
        self._column = 1

    def scan(self) -> tuple[_SpecToken, ...]:
        tokens: list[_SpecToken] = []
        while not self._at_end():
            char = self._peek()
            if char.isspace():
                self._advance()
                continue
            if char == "#":
                self._skip_line_comment()
                continue
            if self._starts_with("::="):
                tokens.append(self._make_token("::=", "::="))
                self._advance_n(3)
                continue
            if char.isalpha() or char == "_":
                tokens.append(self._scan_identifier())
                continue
            if char == '"':
                tokens.append(self._scan_string())
                continue
            if char == "/":
                tokens.append(self._scan_regex())
                continue
            if char in self._SYMBOLS:
                tokens.append(self._make_token(self._SYMBOLS[char], char))
                self._advance()
                continue
            location = SourceLocation(self._line, self._column, self._index)
            raise SpecSyntaxError(f"Unexpected character {char!r}", location)
        tokens.append(self._make_token("EOF", ""))
        return tuple(tokens)

    def _at_end(self) -> bool:
        return self._index >= len(self._text)

    def _peek(self) -> str:
        return self._text[self._index]

    def _peek_next(self) -> str:
        next_index = self._index + 1
        if next_index >= len(self._text):
            return ""
        return self._text[next_index]

    def _starts_with(self, text: str) -> bool:
        return self._text.startswith(text, self._index)

    def _advance(self) -> str:
        char = self._text[self._index]
        self._index += 1
        if char == "\n":
            self._line += 1
            self._column = 1
        else:
            self._column += 1
        return char

    def _advance_n(self, count: int) -> None:
        for _ in range(count):
            self._advance()

    def _make_token(self, kind: str, value: str) -> _SpecToken:
        return _SpecToken(kind, value, self._line, self._column, self._index)

    def _skip_line_comment(self) -> None:
        while not self._at_end() and self._peek() != "\n":
            self._advance()

    def _scan_identifier(self) -> _SpecToken:
        line = self._line
        column = self._column
        offset = self._index
        value_chars: list[str] = []
        while not self._at_end() and (self._peek().isalnum() or self._peek() == "_"):
            value_chars.append(self._advance())
        return _SpecToken("IDENT", "".join(value_chars), line, column, offset)

    def _scan_string(self) -> _SpecToken:
        line = self._line
        column = self._column
        offset = self._index
        self._advance()
        chars: list[str] = []
        while not self._at_end() and self._peek() != '"':
            char = self._advance()
            if char == "\\":
                chars.append(self._decode_escape(self._advance_required("string literal")))
            else:
                chars.append(char)
        if self._at_end():
            raise SpecSyntaxError(
                "Unterminated string literal", SourceLocation(line, column, offset)
            )
        self._advance()
        return _SpecToken("STRING", "".join(chars), line, column, offset)

    def _scan_regex(self) -> _SpecToken:
        line = self._line
        column = self._column
        offset = self._index
        self._advance()
        chars: list[str] = []
        escaped = False
        in_class = False
        while not self._at_end():
            char = self._advance()
            if escaped:
                chars.append("\\" + char)
                escaped = False
                continue
            if char == "\\":
                escaped = True
                continue
            if char == "[":
                in_class = True
                chars.append(char)
                continue
            if char == "]":
                in_class = False
                chars.append(char)
                continue
            if char == "/" and not in_class:
                return _SpecToken("REGEX", "".join(chars), line, column, offset)
            chars.append(char)
        raise SpecSyntaxError(
            "Unterminated regex literal", SourceLocation(line, column, offset)
        )

    def _advance_required(self, context: str) -> str:
        if self._at_end():
            location = SourceLocation(self._line, self._column, self._index)
            raise SpecSyntaxError(f"Unterminated {context}", location)
        return self._advance()

    @staticmethod
    def _decode_escape(char: str) -> str:
        escapes = {
            "n": "\n",
            "r": "\r",
            "t": "\t",
            "\\": "\\",
            '"': '"',
            "/": "/",
        }
        return escapes.get(char, char)


class SpecificationParser:
    """Recursive-descent parser for the two-section parsergen language."""

    def __init__(self, text: str) -> None:
        self._tokens = _SpecScanner(text).scan()
        self._index = 0
        self._lexer_token_names: set[str] = set()
        self._literal_tokens: dict[str, str] = {}

    def parse(self) -> Specification:
        self._expect_keyword("lexer")
        self._expect("{")
        lexer_rules = self._parse_lexer_section()
        self._expect("}")
        self._expect_keyword("parser")
        self._expect("{")
        parser_rules = self._parse_parser_section()
        self._expect("}")
        self._expect("EOF")
        return Specification(tuple(lexer_rules), tuple(parser_rules))

    def _parse_lexer_section(self) -> list[LexerRule]:
        rules: list[LexerRule] = []
        priority = 0
        while not self._check("}"):
            token = self._expect("IDENT")
            if token.value == "ignore":
                pattern_token = self._expect_one_of("REGEX", "STRING")
                rules.append(
                    LexerRule(
                        name=None,
                        pattern=pattern_token.value,
                        is_regex=pattern_token.kind == "REGEX",
                        ignore=True,
                        priority=priority,
                    )
                )
                priority += 1
                continue
            self._expect("=")
            pattern_token = self._expect_one_of("REGEX", "STRING")
            rule = LexerRule(
                name=token.value,
                pattern=pattern_token.value,
                is_regex=pattern_token.kind == "REGEX",
                ignore=False,
                priority=priority,
            )
            rules.append(rule)
            self._lexer_token_names.add(rule.name)
            if not rule.is_regex:
                self._literal_tokens.setdefault(rule.pattern, rule.name)
            priority += 1
        return rules

    def _parse_parser_section(self) -> list[Rule]:
        rules: list[Rule] = []
        while not self._check("}"):
            name = self._expect("IDENT").value
            self._expect("::=")
            expr = self._parse_choice()
            self._expect(";")
            rules.append(Rule(name, expr))
        if not rules:
            raise SpecSyntaxError("Parser section must contain at least one rule", self._current().location)
        return rules

    def _parse_choice(self) -> Expression:
        options = [self._parse_sequence()]
        while self._match("|"):
            options.append(self._parse_sequence())
        if len(options) == 1:
            return options[0]
        return Choice(tuple(options))

    def _parse_sequence(self) -> Expression:
        elements: list[Expression] = []
        while not self._check("|", ")", ";", "EOF"):
            elements.append(self._parse_repeat())
        if not elements:
            return Sequence(())
        if len(elements) == 1:
            return elements[0]
        return Sequence(tuple(elements))

    def _parse_repeat(self) -> Expression:
        expr = self._parse_atom()
        while self._check("*", "+", "?"):
            if self._match("*"):
                expr = ZeroOrMore(expr)
            elif self._match("+"):
                expr = OneOrMore(expr)
            else:
                self._expect("?")
                expr = EBNFOptional(expr)
        return expr

    def _parse_atom(self) -> Expression:
        if self._match("("):
            expr = self._parse_choice()
            self._expect(")")
            return expr
        if self._check("IDENT"):
            name = self._advance().value
            if name in self._lexer_token_names:
                return Terminal(name)
            return NonTerminal(name)
        if self._check("STRING"):
            literal = self._advance().value
            return Terminal(self._literal_tokens.get(literal, literal))
        token = self._current()
        raise SpecSyntaxError(f"Expected grammar atom, found {token.kind!r}", token.location)

    def _expect_keyword(self, keyword: str) -> _SpecToken:
        token = self._expect("IDENT")
        if token.value != keyword:
            raise SpecSyntaxError(f"Expected keyword {keyword!r}", token.location)
        return token

    def _expect_one_of(self, *kinds: str) -> _SpecToken:
        if self._check(*kinds):
            return self._advance()
        expected = " or ".join(kinds)
        current = self._current()
        raise SpecSyntaxError(f"Expected {expected}, found {current.kind!r}", current.location)

    def _expect(self, kind: str) -> _SpecToken:
        if self._check(kind):
            return self._advance()
        current = self._current()
        raise SpecSyntaxError(f"Expected {kind!r}, found {current.kind!r}", current.location)

    def _match(self, kind: str) -> bool:
        if self._check(kind):
            self._advance()
            return True
        return False

    def _check(self, *kinds: str) -> bool:
        return self._current().kind in kinds

    def _advance(self) -> _SpecToken:
        token = self._current()
        if token.kind != "EOF":
            self._index += 1
        return token

    def _current(self) -> _SpecToken:
        return self._tokens[self._index]


def parse_specification(text: str) -> Specification:
    return SpecificationParser(text).parse()
