import itertools
import random
import unittest
from budget_dual import No, Yes, solve, verify


def brute(n, budget, edges):
    costs = {}
    for i, j, w in edges:
        costs[i, j] = min(costs.get((i, j), w), w)
    return any(sum(costs.get((i, j), budget+1) for i, j in enumerate(p)) <= budget
               for p in itertools.permutations(range(n)))


class Tests(unittest.TestCase):
    def check(self, n, budget, edges):
        proof = solve(n, budget, iter(edges))
        self.assertTrue(verify(n, budget, reversed(edges), proof))
        self.assertEqual(type(proof) is Yes, brute(n, budget, edges))

    def test_random(self):
        rng = random.Random(7319)
        for n in range(1, 7):
            for _ in range(250):
                data = [(rng.randrange(n), rng.randrange(n), rng.randrange(20))
                        for _ in range(rng.randrange(3*n*n+1))]
                self.check(n, rng.randrange(12*n), data)

    def test_binary(self):
        for mask in range(512):
            self.check(3, 0, [(i//3, i%3, 0) for i in range(9) if mask >> i & 1])

    def test_degenerate(self):
        self.check(0, 0, [])
        self.check(1, 0, [])
        self.check(2, 12, [(0, 0, 1), (1, 0, 11)])

    def test_huge(self):
        m = 1 << 5000
        edges = [(0, 0, m*m), (0, 0, m), (1, 0, 0), (1, 1, m+5)]
        for b in (2*m+4, 2*m+5):
            self.check(2, b, edges)

    def test_invalid(self):
        for bad in [[(0, 1, 0)], [(0, 0, -1)], [(0, 0, False)], [(0, 0, 2.3)]]:
            with self.assertRaises(ValueError):
                solve(1, 0, bad)
        for bad in (-1, True, 2.0):
            with self.assertRaises(ValueError):
                solve(bad, 0, [])

    def test_tampering(self):
        for proof in (Yes((0, 0)), Yes((False, 1)), Yes((0, 1)), Yes([0, 1]),
                      No((0, 0), (0, 0)), No((2, 1), (0, 0)), No((1, 1), (0, 0)),
                      No((True, 0), (0, 0)), None):
            self.assertFalse(verify(2, 0, [(0, 0, 0)], proof))


if __name__ == "__main__":
    unittest.main()
