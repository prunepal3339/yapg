from __future__ import annotations

import string

from parsergen.diagnostics import SourceLocation, SpecSyntaxError
from parsergen.lexer.regex_ast import (
    RegexAlt,
    RegexCharClass,
    RegexConcat,
    RegexEmpty,
    RegexLiteral,
    RegexNode,
    RegexOptional,
    RegexPlus,
    RegexStar,
)

DEFAULT_ALPHABET = frozenset(chr(codepoint) for codepoint in range(128))
PRINTABLE_NO_NEWLINE = frozenset(string.printable) - {"\n", "\r"}


class RegexParser:
    """A compact recursive-descent regex parser for lexer specifications."""

    def __init__(self, pattern: str) -> None:
        self._pattern = pattern
        self._index = 0

    def parse(self) -> RegexNode:
        expr = self._parse_alt()
        if not self._at_end():
            self._error(f"Unexpected regex character {self._peek()!r}")
        return expr

    def _parse_alt(self) -> RegexNode:
        options = [self._parse_concat()]
        while self._match("|"):
            options.append(self._parse_concat())
        if len(options) == 1:
            return options[0]
        return RegexAlt(tuple(options))

    def _parse_concat(self) -> RegexNode:
        parts: list[RegexNode] = []
        while not self._at_end() and self._peek() not in "|)":
            parts.append(self._parse_repeat())
        if not parts:
            return RegexEmpty()
        if len(parts) == 1:
            return parts[0]
        return RegexConcat(tuple(parts))

    def _parse_repeat(self) -> RegexNode:
        expr = self._parse_atom()
        while not self._at_end() and self._peek() in "*+?":
            quantifier = self._advance()
            if quantifier == "*":
                expr = RegexStar(expr)
            elif quantifier == "+":
                expr = RegexPlus(expr)
            else:
                expr = RegexOptional(expr)
        return expr

    def _parse_atom(self) -> RegexNode:
        if self._match("("):
            expr = self._parse_alt()
            if not self._match(")"):
                self._error("Expected ')' in regex")
            return expr
        if self._match("["):
            return self._parse_class()
        if self._match("."):
            return RegexCharClass(PRINTABLE_NO_NEWLINE)
        if self._match("\\"):
            return self._parse_escape(as_class=False)
        char = self._advance_required("regex atom")
        if char in "*+?|)":
            self._error(f"Unexpected regex metacharacter {char!r}")
        return RegexLiteral(char)

    def _parse_class(self) -> RegexNode:
        negate = self._match("^")
        chars: set[str] = set()
        first = True
        while not self._at_end():
            if self._peek() == "]" and not first:
                self._advance()
                class_chars = DEFAULT_ALPHABET - frozenset(chars) if negate else frozenset(chars)
                return RegexCharClass(class_chars)
            first = False
            start = self._parse_class_atom()
            if (
                len(start) == 1
                and not self._at_end()
                and self._peek() == "-"
                and self._peek_next() not in {"]", ""}
            ):
                self._advance()
                end = self._parse_class_atom()
                if len(end) != 1:
                    self._error("Regex ranges must end with one character")
                chars.update(_char_range(next(iter(start)), next(iter(end))))
            else:
                chars.update(start)
        self._error("Unterminated regex character class")

    def _parse_class_atom(self) -> frozenset[str]:
        if self._match("\\"):
            node = self._parse_escape(as_class=True)
            if isinstance(node, RegexCharClass):
                return node.chars
            if isinstance(node, RegexLiteral):
                return frozenset({node.char})
            self._error("Unsupported class escape")
        return frozenset({self._advance_required("regex character class")})

    def _parse_escape(self, as_class: bool) -> RegexNode:
        char = self._advance_required("regex escape")
        if char == "d":
            return RegexCharClass(frozenset(string.digits))
        if char == "w":
            return RegexCharClass(frozenset(string.ascii_letters + string.digits + "_"))
        if char == "s":
            return RegexCharClass(frozenset({" ", "\t", "\r", "\n", "\f", "\v"}))
        escapes = {
            "n": "\n",
            "r": "\r",
            "t": "\t",
            "f": "\f",
            "v": "\v",
            "\\": "\\",
            "/": "/",
            "[": "[",
            "]": "]",
            "(": "(",
            ")": ")",
            "|": "|",
            "*": "*",
            "+": "+",
            "?": "?",
            ".": ".",
            "-": "-",
            "^": "^",
        }
        literal = escapes.get(char, char)
        if as_class:
            return RegexLiteral(literal)
        return RegexLiteral(literal)

    def _match(self, char: str) -> bool:
        if not self._at_end() and self._peek() == char:
            self._advance()
            return True
        return False

    def _at_end(self) -> bool:
        return self._index >= len(self._pattern)

    def _peek(self) -> str:
        return self._pattern[self._index]

    def _peek_next(self) -> str:
        next_index = self._index + 1
        if next_index >= len(self._pattern):
            return ""
        return self._pattern[next_index]

    def _advance(self) -> str:
        char = self._pattern[self._index]
        self._index += 1
        return char

    def _advance_required(self, context: str) -> str:
        if self._at_end():
            self._error(f"Unterminated {context}")
        return self._advance()

    def _error(self, message: str) -> None:
        raise SpecSyntaxError(message, SourceLocation(1, self._index + 1, self._index))


def parse_regex(pattern: str) -> RegexNode:
    return RegexParser(pattern).parse()


def literal_to_regex(text: str) -> RegexNode:
    if not text:
        return RegexEmpty()
    if len(text) == 1:
        return RegexLiteral(text)
    return RegexConcat(tuple(RegexLiteral(char) for char in text))


def _char_range(start: str, end: str) -> frozenset[str]:
    start_ord = ord(start)
    end_ord = ord(end)
    if start_ord > end_ord:
        start_ord, end_ord = end_ord, start_ord
    return frozenset(chr(codepoint) for codepoint in range(start_ord, end_ord + 1))
