from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from parsergen import build_from_spec  # noqa: E402


def main() -> None:
    spec_path = Path(__file__).with_suffix(".pg")
    generated = build_from_spec(spec_path.read_text(encoding="utf-8"))
    source = "12 + value * (7 - 3)"
    tokens = generated.lexer.tokenize(source)
    tree = generated.parser.parse(tokens)

    print("TOKENS")
    for token in tokens:
        print(f"{token.type:<8} {token.value!r} @ {token.line}:{token.column}")
    print()
    print("PARSE TREE")
    print(tree.pretty())


if __name__ == "__main__":
    main()
