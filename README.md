# Budget dual

Decide whether an assignment can fit a nonnegative integer budget. Return a
short, independently verifiable proof either way. No external dependencies;
use Python 3.9 or newer.

Each edge is a zero-based `(row, column, cost)` triple. Both sides have size
`n`. The solver must pick one edge per row without repeating a column.
Duplicate quotes are allowed, a missing quote is forbidden, and costs may be
arbitrarily large nonnegative Python integers. Booleans are rejected.

```pycon
>>> from budget_dual import solve, verify, Yes, No
>>> quotes = [(0, 0, 3), (0, 1, 9), (1, 0, 2), (0, 1, 6)]
>>> ok = solve(2, 8, iter(quotes))
>>> ok
Yes(columns=(1, 0))
>>> verify(2, 8, reversed(quotes), ok)
True
>>> bad = solve(2, 7, quotes)
>>> isinstance(bad, No) and verify(2, 7, quotes, bad)
True
>>> verify(2, 7, quotes, ok)
False

```

## Why it works

For a positive answer the verifier checks a permutation, retaining only the
cheapest quote per selected pair. For a negative answer it checks one credit
per row and one price per column. On every available edge, the credit cannot
exceed the cost plus the price. Adding across a permutation shows that total
credit minus total price is a lower bound. The verifier requires this bound
to exceed the budget. It never trusts the solver's traversal or runs a second
optimizer. Both verifications take at most one pass over the *complete*
original quote stream; supply a fresh iterator if needed.

The solver fills missing or unaffordable cells with budget plus one. It
extends a matching along tight edges, raising alternating-tree credits and
prices together by the smallest remaining slack. Each such update raises
the lower bound because the tree has one more row than column. It stops
as soon as the budget is ruled out; it does **not** report the optimum
or distinguish an impossible graph from an unaffordable graph. No dual
coordinate exceeds budget plus one.

For n rows and m quotes, solving takes O(m + n³) integer operations and
O(n²) storage. Verification takes O(m + n) operations and O(n) storage.
Integer bit costs depend on input sizes. The solver materializes a dense
matrix, even for a sparse stream.

## Checks

Run `python -m unittest -v` and `python -m doctest README.md`. Tests include
all 512 three-by-three zero-cost edge masks, 1,500 seeded multigraphs against
permutation enumeration, huge costs, and damaged certificates.

MIT license.
