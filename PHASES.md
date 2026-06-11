# Parser Generator Phases

This project is organized as a compiler-construction walk-through. Each phase
has theory, code, tests, and an executable example path.

## Phase 1: Specification Parser

Theory: The generator starts with a small language that has a `lexer` section and
a `parser` section. The lexer section declares named tokens and ignored patterns.
The parser section is EBNF. A recursive-descent parser is a good fit because the
specification language has a small, fixed grammar and clear delimiters.

Implementation:

- AST nodes live in `parsergen/spec/ast.py`: `Terminal`, `NonTerminal`,
  `Sequence`, `Choice`, `Optional`, `ZeroOrMore`, `OneOrMore`, and `Rule`.
- The scanner and recursive-descent parser live in `parsergen/spec/parser.py`.
- Parser string literals such as `"+"` are resolved to the matching lexer token
  name when the lexer section contains a literal token rule such as `PLUS = "+"`.

Tests:

- `parsergen/tests/test_phase01_spec.py`

Example:

```python
from parsergen.spec import parse_specification

spec = parse_specification(open("examples/calculator.pg").read())
print(spec.start_symbol)
```

## Phase 2: EBNF to BNF Transformation

Theory: LR algorithms operate on BNF productions, not EBNF operators. The
transformer lowers `?`, `*`, and `+` into helper nonterminals with epsilon and
recursive productions. Choices become alternative productions. Sequences become
right-hand-side symbol tuples.

Implementation:

- `parsergen/grammar/bnf.py`
- `EBNFTransformer.transform(...)`

Example transformation shape:

```text
Expr ::= Term ((PLUS | MINUS) Term)* ;

Expr          -> Term __ebnf_star_1
__ebnf_star_1 -> ε
__ebnf_star_1 -> PLUS Term __ebnf_star_1
__ebnf_star_1 -> MINUS Term __ebnf_star_1
```

Tests:

- `parsergen/tests/test_phase02_ebnf.py`

Example:

```python
from parsergen.grammar import EBNFTransformer
grammar = EBNFTransformer().transform(spec.parser_rules)
for production in grammar.productions:
    print(production.display())
```

## Phase 3: Grammar Analysis

Theory: `FIRST(X)` contains terminals that may begin strings derived from `X`.
`FOLLOW(A)` contains terminals that may appear immediately after nonterminal
`A`. SLR parsing uses FOLLOW sets to decide where completed LR(0) items reduce.

FIRST algorithm:

```text
FIRST(terminal) = {terminal}
FIRST(nonterminal) starts empty
repeat
  for each production A -> X1 X2 ... Xn
    add FIRST(X1 X2 ... Xn) to FIRST(A)
until no set changes
```

FOLLOW algorithm:

```text
FOLLOW(start) contains EOF
repeat
  for each production A -> α B β
    add FIRST(β) - {ε} to FOLLOW(B)
    if β can derive ε, add FOLLOW(A) to FOLLOW(B)
until no set changes
```

Implementation:

- `parsergen/grammar/analysis.py`
- `compute_first_sets`
- `compute_follow_sets`
- `first_of_sequence`

Tests:

- `parsergen/tests/test_phase03_analysis.py`

Example:

```python
first = compute_first_sets(grammar)
follow = compute_follow_sets(grammar, first)
```

## Phase 4: LR Infrastructure

Theory: LR parsing recognizes viable prefixes with item sets. An LR(0) item is a
production with a dot that marks how much of the right-hand side has been seen.
`closure` adds productions for nonterminals after the dot. `GOTO(I, X)` advances
the dot over symbol `X` and closes the result.

Implementation:

- `parsergen/lr/items.py`
- `parsergen/lr/automata.py`
- `LR0Item`
- `closure_lr0`
- `goto_lr0`
- `canonical_lr0_collection`

Tests:

- `parsergen/tests/test_phase04_lr0.py`

Example:

```python
automaton = canonical_lr0_collection(grammar.with_augmented_start())
print(len(automaton.states))
```

## Phase 5: SLR Parser Generator

Theory: SLR uses LR(0) states for recognition and FOLLOW sets for reduce
lookaheads. Shift actions come from terminal transitions. GOTO entries come from
nonterminal transitions. Completed items reduce on FOLLOW(lhs). The augmented
start production accepts on EOF.

Implementation:

- `parsergen/lr/slr.py`
- `parsergen/runtime/parser.py`

Tests:

- `parsergen/tests/test_phase05_slr.py`

Example:

```python
from parsergen.lr import build_slr_tables
tables = build_slr_tables(grammar)
```

## Phase 6: Canonical LR(1)

Theory: LR(1) items add one terminal lookahead to an LR(0) core. LR(1) closure
propagates lookaheads through `FIRST(βa)` for items of the form
`A -> α . B β, a`. Reductions are therefore placed on exact item lookaheads, not
entire FOLLOW sets.

Implementation:

- `parsergen/lr/items.py`
- `parsergen/lr/lr1.py`
- `LR1Item`
- `closure_lr1`
- `goto_lr1`
- `canonical_lr1_collection`

Tests:

- `parsergen/tests/test_phase06_lr1.py`

Example:

```python
from parsergen.lr import build_lr1_tables
tables = build_lr1_tables(grammar)
```

## Phase 7: LALR(1)

Theory: LALR starts with canonical LR(1), then merges states that have identical
LR(0) cores. The merged states keep the union of lookaheads. This usually gives
SLR-sized tables with much of LR(1)'s precision. Conflicts are reported when two
different actions are required for the same `(state, terminal)` table cell.

Implementation:

- `parsergen/lalr/generator.py`
- `merge_lr1_states`
- `build_lalr_tables`
- Conflict records live in `parsergen/diagnostics/errors.py`.

Tests:

- `parsergen/tests/test_phase07_lalr.py`

Example:

```python
from parsergen.lalr import build_lalr_tables
tables = build_lalr_tables(grammar)
for conflict in tables.conflicts:
    print(conflict.display())
```

## Phase 8: Lexer Generator

Theory: Regexes are parsed into a regex AST, compiled to Thompson NFAs, and then
converted to a DFA with subset construction. At runtime the lexer walks the DFA
as far as possible, remembers the last accepting state, and emits the longest
match. If multiple token rules accept the same longest text, the earlier rule has
priority.

Implementation:

- `parsergen/lexer/regex_ast.py`
- `parsergen/lexer/regex_parser.py`
- `parsergen/lexer/nfa.py`
- `parsergen/lexer/dfa.py`
- `parsergen/lexer/generator.py`
- `parsergen/runtime/lexer.py`

Tests:

- `parsergen/tests/test_phase08_lexer.py`

Example:

```python
lexer = generated.lexer
tokens = lexer.tokenize("a + 42")
```

## Phase 9: Runtime

Theory: The runtime is a table-driven shift-reduce parser. It stores a stack of
states and a parallel stack of parse nodes. Shifts push terminal nodes. Reductions
pop the production right-hand side, create a nonterminal node, and consult GOTO.

Implementation:

- `parsergen/runtime/token.py`
- `parsergen/runtime/tree.py`
- `parsergen/runtime/lexer.py`
- `parsergen/runtime/parser.py`
- `parsergen/runtime/build.py`

Tests:

- `parsergen/tests/test_phase09_runtime.py`

Example:

```python
from parsergen import build_from_spec

generated = build_from_spec(open("examples/calculator.pg").read())
tokens = generated.lexer.tokenize("12 + abc * 3")
tree = generated.parser.parse(tokens)
print(tree.pretty())
```

## Phase 10: Diagnostics

Theory: Useful parsers must explain failures. The lexer reports unexpected
characters with line and column positions. The parser reports the actual token,
its value, and the set of expected terminals. Table builders record shift/reduce
and reduce/reduce conflicts with the state and terminal that caused them.

Implementation:

- `parsergen/diagnostics/errors.py`
- Conflict detection is centralized in `parsergen/lr/tables.py`.
- Runtime line/column tracking is in `parsergen/runtime/lexer.py`.

Tests:

- `parsergen/tests/test_phase10_diagnostics.py`

Example:

```python
try:
    generated.parser.parse(generated.lexer.tokenize("1 + * 2"))
except Exception as exc:
    print(exc)
```

## End-to-End Example

Run:

```powershell
python examples/calculator.py
```

Run all tests:

```powershell
python -m unittest discover parsergen/tests
```
