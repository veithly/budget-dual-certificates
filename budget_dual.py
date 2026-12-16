"""A budget decision for assignment streams, with independently checkable proofs."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Yes:
    """A permutation of column numbers, indexed by row."""
    columns: tuple


@dataclass(frozen=True)
class No:
    """Bounded nonnegative row credits and column prices."""
    credits: tuple
    prices: tuple


def _check_size(n, budget):
    if any(type(v) is not int or v < 0 for v in (n, budget)):
        raise ValueError("n and budget must be nonnegative integers")


def _edges(n, edges):
    for i, j, w in edges:
        if any(type(v) is not int for v in (i, j, w)):
            raise ValueError("edge fields must be integers")
        if not (0 <= i < n and 0 <= j < n and w >= 0):
            raise ValueError("invalid endpoints or negative cost")
        yield i, j, w


def solve(n, budget, edges):
    """Decide if a full assignment of cost <= budget exists.

    Edges are (row, column, cost), can repeat and need not be sorted.
    A No result contains an exact, bounded obstruction; no huge costs are stored.
    """
    _check_size(n, budget)
    cap = budget + 1
    cost = [[cap] * n for _ in range(n)]
    for i, j, w in _edges(n, edges):
        if w < cost[i][j]:
            cost[i][j] = w
    # Start with a feasible dual; cap fills missing cells.
    u, d = [min(row) for row in cost], [0] * n
    matched = [-1] * n
    owner = [-1] * n
    lower = sum(u)
    if lower > budget:
        return No(tuple(u), tuple(d))

    for root in range(n):
        # Alternating tree: a row has a tight edge to each newly reached
        # column where the slack vanishes. Only add reached matched owners.
        in_tree = [False] * n
        reached = [False] * n
        slack = [cap + 1] * n
        via = [-1] * n
        r = root
        while True:
            in_tree[r] = True
            best = None
            for j in range(n):
                if reached[j]:
                    continue
                gap = cost[r][j] + d[j] - u[r]
                if via[j] == -1 or gap < slack[j]:
                    via[j], slack[j] = r, gap
                if best is None or slack[j] < slack[best]:
                    best = j
            delta = slack[best]
            # The tree has one more row than column. A uniform bump improves
            # the lower bound by delta, while retaining its tight edges.
            if delta:
                for k in range(n):
                    if in_tree[k]:
                        u[k] += delta
                    if reached[k]:
                        d[k] += delta
                    else:
                        slack[k] -= delta
                lower += delta
                if lower > budget:
                    # An unreached free column still has zero price; thus
                    # every credit is <= cap. Each positive price is matched
                    # tightly to a row of at least that credit.
                    return No(tuple(u), tuple(d))
            reached[best] = True
            if owner[best] == -1:
                col = best
                while col != -1:
                    i = via[col]
                    owner[col] = i
                    col, matched[i] = matched[i], col
                break
            r = owner[best]
    return Yes(tuple(matched))


def verify(n, budget, edges, proof):
    """Check a proof against one pass through the original edges, O(n) space.

    Malformed input data may raise ValueError. Malformed proofs return False.
    """
    _check_size(n, budget)
    cap = budget + 1

    def vector(xs, hi):
        return (type(xs) is tuple and len(xs) == n and
                all(type(x) is int and 0 <= x <= hi for x in xs))

    if type(proof) is Yes:
        cols = proof.columns
        if not vector(cols, n - 1) or len(set(cols)) != n:
            return False
        chosen = [cap] * n
        for i, j, w in _edges(n, edges):
            if j == cols[i]:
                chosen[i] = min(chosen[i], w)
        return sum(chosen) <= budget
    if type(proof) is No:
        u, d = proof.credits, proof.prices
        if not (vector(u, cap) and vector(d, cap)):
            return False
        if sum(u) <= budget + sum(d):
            return False
        return all(u[i] <= w + d[j] for i, j, w in _edges(n, edges))
    return False
