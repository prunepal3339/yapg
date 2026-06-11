from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from parsergen.spec.ast import (
    Choice,
    Expression,
    NonTerminal,
    OneOrMore,
    Optional as EBNFOptional,
    Rule,
    Sequence,
    Terminal,
    ZeroOrMore,
)

EPSILON = "ε"
EOF = "$"


@dataclass(frozen=True, slots=True)
class Production:
    lhs: str
    rhs: tuple[str, ...]

    def display(self) -> str:
        body = " ".join(self.rhs) if self.rhs else EPSILON
        return f"{self.lhs} -> {body}"


@dataclass(frozen=True, slots=True)
class Grammar:
    start_symbol: str
    productions: tuple[Production, ...]
    terminals: frozenset[str]
    nonterminals: frozenset[str]
    eof: str = EOF

    def production_indices_for(self, lhs: str) -> tuple[int, ...]:
        return tuple(
            index
            for index, production in enumerate(self.productions)
            if production.lhs == lhs
        )

    def symbols(self) -> frozenset[str]:
        return self.terminals | self.nonterminals

    def with_augmented_start(self) -> Grammar:
        augmented = f"{self.start_symbol}'"
        while augmented in self.nonterminals or augmented in self.terminals:
            augmented += "'"
        production = Production(augmented, (self.start_symbol,))
        return Grammar(
            start_symbol=augmented,
            productions=(production, *self.productions),
            terminals=self.terminals,
            nonterminals=frozenset((*self.nonterminals, augmented)),
            eof=self.eof,
        )


class EBNFTransformer:
    """Lower parser-section EBNF ASTs into pure BNF productions."""

    def __init__(self, helper_prefix: str = "__ebnf") -> None:
        self._helper_prefix = helper_prefix
        self._counter = 0
        self._productions: list[Production] = []

    def transform(
        self, rules: Iterable[Rule], start_symbol: str | None = None
    ) -> Grammar:
        rule_list = tuple(rules)
        if not rule_list:
            msg = "Cannot transform an empty grammar"
            raise ValueError(msg)
        self._counter = 0
        self._productions = []
        for rule in rule_list:
            for alternative in self._lower(rule.expr):
                self._productions.append(Production(rule.name, alternative))

        nonterminals = frozenset(production.lhs for production in self._productions)
        terminals = frozenset(
            symbol
            for production in self._productions
            for symbol in production.rhs
            if symbol not in nonterminals
        )
        return Grammar(
            start_symbol=start_symbol or rule_list[0].name,
            productions=tuple(self._productions),
            terminals=terminals,
            nonterminals=nonterminals,
        )

    def _lower(self, expr: Expression) -> tuple[tuple[str, ...], ...]:
        if isinstance(expr, Terminal | NonTerminal):
            return ((expr.name,),)
        if isinstance(expr, Sequence):
            alternatives: tuple[tuple[str, ...], ...] = ((),)
            for element in expr.elements:
                element_alternatives = self._lower(element)
                alternatives = tuple(
                    prefix + suffix
                    for prefix in alternatives
                    for suffix in element_alternatives
                )
            return alternatives
        if isinstance(expr, Choice):
            return tuple(
                alternative
                for option in expr.options
                for alternative in self._lower(option)
            )
        if isinstance(expr, EBNFOptional):
            helper = self._new_helper("opt")
            for alternative in self._lower(expr.expr):
                self._productions.append(Production(helper, alternative))
            self._productions.append(Production(helper, ()))
            return ((helper,),)
        if isinstance(expr, ZeroOrMore):
            helper = self._new_helper("star")
            alternatives = self._lower(expr.expr)
            self._productions.append(Production(helper, ()))
            for alternative in alternatives:
                self._productions.append(Production(helper, alternative + (helper,)))
            return ((helper,),)
        if isinstance(expr, OneOrMore):
            helper = self._new_helper("plus")
            for alternative in self._lower(expr.expr):
                self._productions.append(Production(helper, alternative))
                self._productions.append(Production(helper, alternative + (helper,)))
            return ((helper,),)
        msg = f"Unsupported EBNF expression: {expr!r}"
        raise TypeError(msg)

    def _new_helper(self, kind: str) -> str:
        self._counter += 1
        return f"{self._helper_prefix}_{kind}_{self._counter}"
