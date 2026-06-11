from __future__ import annotations

from dataclasses import dataclass

from parsergen.runtime.token import Token


@dataclass(frozen=True, slots=True)
class ParseNode:
    symbol: str
    children: tuple[ParseNode, ...] = ()
    token: Token | None = None

    @property
    def text(self) -> str:
        if self.token is not None:
            return self.token.value
        return "".join(child.text for child in self.children)

    def pretty(self, indent: int = 0) -> str:
        prefix = "  " * indent
        if self.token is not None:
            return f"{prefix}{self.symbol} {self.token.value!r}"
        if not self.children:
            return f"{prefix}{self.symbol}"
        lines = [f"{prefix}{self.symbol}"]
        for child in self.children:
            lines.append(child.pretty(indent + 1))
        return "\n".join(lines)
