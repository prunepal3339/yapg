from __future__ import annotations

from parsergen.diagnostics import LexerError, SourceLocation
from parsergen.lexer.nfa import AcceptInfo
from parsergen.lexer.generator import LexerDefinition
from parsergen.runtime.token import Token


class Lexer:
    def __init__(self, definition: LexerDefinition) -> None:
        self._definition = definition

    def tokenize(self, source: str) -> tuple[Token, ...]:
        tokens: list[Token] = []
        index = 0
        line = 1
        column = 1
        while index < len(source):
            match = self._scan_one(source, index)
            if match is None:
                location = SourceLocation(line, column, index)
                raise LexerError(f"Unexpected character {source[index]!r}", location)

            end_index, accept = match
            value = source[index:end_index]
            start_line = line
            start_column = column
            line, column = _advance_location(value, line, column)
            if not accept.ignore:
                if accept.token_type is None:
                    msg = "Matched non-ignore token without a token type"
                    raise LexerError(msg, SourceLocation(start_line, start_column, index))
                tokens.append(
                    Token(
                        type=accept.token_type,
                        value=value,
                        line=start_line,
                        column=start_column,
                        end_line=line,
                        end_column=column,
                        offset=index,
                        end_offset=end_index,
                    )
                )
            index = end_index
        return tuple(tokens)

    def _scan_one(self, source: str, start: int) -> tuple[int, AcceptInfo] | None:
        dfa = self._definition.dfa
        state = dfa.start
        index = start
        last_accept = dfa.accepts.get(state)
        last_accept_index = index if last_accept is not None else -1

        while index < len(source):
            char = source[index]
            target = dfa.transitions.get(state, {}).get(char)
            if target is None:
                break
            state = target
            index += 1
            accept = dfa.accepts.get(state)
            if accept is not None:
                last_accept = accept
                last_accept_index = index

        if last_accept is None or last_accept_index < start:
            return None
        return last_accept_index, last_accept


def _advance_location(text: str, line: int, column: int) -> tuple[int, int]:
    current_line = line
    current_column = column
    for char in text:
        if char == "\n":
            current_line += 1
            current_column = 1
        else:
            current_column += 1
    return current_line, current_column
