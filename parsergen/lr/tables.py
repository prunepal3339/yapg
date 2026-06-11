from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from parsergen.diagnostics import Conflict
from parsergen.grammar import Grammar

ActionKind = Literal["shift", "reduce", "accept"]


@dataclass(frozen=True, slots=True)
class Action:
    kind: ActionKind
    target: int | None = None
    production_index: int | None = None

    @staticmethod
    def shift(target: int) -> Action:
        return Action("shift", target=target)

    @staticmethod
    def reduce(production_index: int) -> Action:
        return Action("reduce", production_index=production_index)

    @staticmethod
    def accept() -> Action:
        return Action("accept")

    def display(self) -> str:
        if self.kind == "shift":
            return f"shift {self.target}"
        if self.kind == "reduce":
            return f"reduce {self.production_index}"
        return "accept"


@dataclass(frozen=True, slots=True)
class ParseTables:
    grammar: Grammar
    action: dict[tuple[int, str], Action]
    goto: dict[tuple[int, str], int]
    states: tuple[frozenset[object], ...]
    transitions: dict[tuple[int, str], int]
    conflicts: tuple[Conflict, ...]


def set_action(
    action: dict[tuple[int, str], Action],
    conflicts: list[Conflict],
    state: int,
    symbol: str,
    incoming: Action,
) -> None:
    key = (state, symbol)
    existing = action.get(key)
    if existing is None:
        action[key] = incoming
        return
    if existing == incoming:
        return
    conflicts.append(
        Conflict(
            kind=_conflict_kind(existing, incoming),
            state=state,
            symbol=symbol,
            existing=existing.display(),
            incoming=incoming.display(),
        )
    )


def _conflict_kind(left: Action, right: Action) -> str:
    kinds = {left.kind, right.kind}
    if kinds == {"shift", "reduce"}:
        return "shift/reduce"
    if left.kind == "reduce" and right.kind == "reduce":
        return "reduce/reduce"
    return "parser-table"
