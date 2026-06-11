from __future__ import annotations

from parsergen.diagnostics import ParseError
from parsergen.lr import ParseTables
from parsergen.runtime.token import Token, eof_token_after
from parsergen.runtime.tree import ParseNode


class Parser:
    def __init__(self, tables: ParseTables) -> None:
        self._tables = tables

    @property
    def tables(self) -> ParseTables:
        return self._tables

    def parse(self, tokens: tuple[Token, ...] | list[Token]) -> ParseNode:
        token_stream = tuple(tokens)
        with_eof = (*token_stream, eof_token_after(token_stream))
        state_stack: list[int] = [0]
        node_stack: list[ParseNode] = []
        cursor = 0

        while True:
            state = state_stack[-1]
            token = with_eof[cursor]
            action = self._tables.action.get((state, token.type))
            if action is None:
                expected = {
                    symbol
                    for (candidate_state, symbol), _action in self._tables.action.items()
                    if candidate_state == state
                }
                raise ParseError(token.type, token.value, token.line, token.column, expected)

            if action.kind == "shift":
                if action.target is None:
                    msg = "Shift action has no target"
                    raise RuntimeError(msg)
                state_stack.append(action.target)
                node_stack.append(ParseNode(token.type, token=token))
                cursor += 1
                continue

            if action.kind == "reduce":
                if action.production_index is None:
                    msg = "Reduce action has no production"
                    raise RuntimeError(msg)
                production = self._tables.grammar.productions[action.production_index]
                child_count = len(production.rhs)
                if child_count:
                    children = tuple(node_stack[-child_count:])
                    del node_stack[-child_count:]
                    del state_stack[-child_count:]
                else:
                    children = ()
                node = ParseNode(production.lhs, children)
                goto_state = self._tables.goto.get((state_stack[-1], production.lhs))
                if goto_state is None:
                    msg = f"Missing GOTO after reducing {production.display()}"
                    raise RuntimeError(msg)
                node_stack.append(node)
                state_stack.append(goto_state)
                continue

            if action.kind == "accept":
                if not node_stack:
                    return ParseNode(self._tables.grammar.start_symbol)
                return node_stack[-1]

            msg = f"Unknown parser action {action.kind!r}"
            raise RuntimeError(msg)
