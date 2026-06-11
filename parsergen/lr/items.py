from __future__ import annotations

from dataclasses import dataclass

from parsergen.grammar import Grammar, Production


@dataclass(frozen=True, slots=True)
class LR0Item:
    production_index: int
    dot: int

    def production(self, grammar: Grammar) -> Production:
        return grammar.productions[self.production_index]

    def next_symbol(self, grammar: Grammar) -> str | None:
        production = self.production(grammar)
        if self.dot >= len(production.rhs):
            return None
        return production.rhs[self.dot]

    def at_end(self, grammar: Grammar) -> bool:
        return self.next_symbol(grammar) is None

    def advance(self) -> LR0Item:
        return LR0Item(self.production_index, self.dot + 1)

    def display(self, grammar: Grammar) -> str:
        production = self.production(grammar)
        rhs = list(production.rhs)
        rhs.insert(self.dot, "•")
        body = " ".join(rhs) if rhs else "•"
        return f"{production.lhs} -> {body}"


@dataclass(frozen=True, slots=True)
class LR1Item:
    production_index: int
    dot: int
    lookahead: str

    def production(self, grammar: Grammar) -> Production:
        return grammar.productions[self.production_index]

    def next_symbol(self, grammar: Grammar) -> str | None:
        production = self.production(grammar)
        if self.dot >= len(production.rhs):
            return None
        return production.rhs[self.dot]

    def at_end(self, grammar: Grammar) -> bool:
        return self.next_symbol(grammar) is None

    def advance(self) -> LR1Item:
        return LR1Item(self.production_index, self.dot + 1, self.lookahead)

    def core(self) -> tuple[int, int]:
        return (self.production_index, self.dot)

    def display(self, grammar: Grammar) -> str:
        production = self.production(grammar)
        rhs = list(production.rhs)
        rhs.insert(self.dot, "•")
        body = " ".join(rhs) if rhs else "•"
        return f"{production.lhs} -> {body}, {self.lookahead}"
