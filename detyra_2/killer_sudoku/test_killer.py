"""Testet: python3 -m unittest -v"""
import itertools
import random
import unittest

from killer.csp import FULL, BIT, KillerCSP, count_solutions, digits, solve
from killer.generator import random_cages, random_grid
from killer.puzzle import Cage, Puzzle, dumps, parse, violations


def grid_puzzle(seed=0, level="easy"):
    rng = random.Random(seed)
    g = random_grid(rng)
    return random_cages(g, level, rng), g


class PuzzleTests(unittest.TestCase):
    def test_roundtrip_and_structure(self):
        p, g = grid_puzzle(1)
        q = parse(dumps(p, "comment"))
        self.assertEqual(sorted((c.total, c.cells) for c in p.cages), sorted((c.total, c.cells) for c in q.cages))
        self.assertEqual(q.problems(), [])
        self.assertEqual(violations(q, g), [])

    def test_validator_catches_errors(self):
        p, g = grid_puzzle(2)
        bad = g[:]
        bad[0], bad[1] = bad[1], bad[0]
        self.assertTrue(violations(p, bad))

    def test_problems_detects_bad_input(self):
        p, _ = grid_puzzle(3)
        p.cages[0].total += 1
        self.assertTrue(p.problems())


class CageGACTests(unittest.TestCase):
    def test_supports_match_brute_force(self):
        """Propaguesi i kafazit mban saktësisht vlerat që kanë mbështetje (krahasim shterues)."""
        rng = random.Random(0)
        for _ in range(400):
            k = rng.randint(1, 4)
            cells = list(range(k))
            lo, hi = k * (k + 1) // 2, sum(range(10 - k, 10))
            s = rng.randint(lo - 1, hi + 1)
            p = Puzzle([Cage(s, cells)] + [Cage(1, [c]) for c in range(k, 81)])   # vetëm kafazi 0 na intereson
            csp = KillerCSP(p)
            from killer.csp import Stats
            csp.stats = Stats()
            dom = [FULL] * 81
            for c in cells:
                dom[c] = rng.randint(1, 511) << 1
            expected = [0] * k
            for vals in itertools.product(*[digits(dom[c]) for c in cells]):
                if len(set(vals)) == k and sum(vals) == s:
                    for i, v in enumerate(vals):
                        expected[i] |= BIT[v]
            got = csp.cage_supports(0, dom)
            if any(e == 0 for e in expected):
                self.assertIsNone(got)
            else:
                self.assertEqual(got, expected)


class SolverTests(unittest.TestCase):
    def test_all_methods_agree(self):
        for seed in range(3):
            p, g = grid_puzzle(seed, "easy")
            for method in ("bt", "fc", "mac", "mac+"):
                for order in ("static", "mrv"):
                    if method == "bt" and order == "mrv":
                        continue
                    r = solve(p, method, order, limit=50, time_limit=60)
                    self.assertEqual(r.stats.status, "solved")
                    self.assertIn(g, r.solutions)
                    for sol in r.solutions:
                        self.assertEqual(violations(p, sol), [])

    def test_solution_counts_agree_between_fc_and_mac(self):
        for seed in range(3):
            p, _ = grid_puzzle(10 + seed, "easy")
            a = solve(p, "fc", "mrv", limit=10 ** 6, time_limit=60).solutions
            b = solve(p, "mac+", "static", limit=10 ** 6, time_limit=60).solutions
            self.assertEqual(sorted(a), sorted(b))

    def test_generated_puzzles_are_unique(self):
        import glob
        from killer.puzzle import load
        for f in sorted(glob.glob("puzzles/*.txt")):
            self.assertEqual(count_solutions(load(f), limit=2, time_limit=60), 1, f)

    def test_modified_puzzles_methods_agree(self):
        """Kafaze me shuma të ndryshuara (+1/-1): FC dhe MAC+ japin të njëjtën përgjigje SAT/UNSAT."""
        unsat = 0
        for seed in range(6):
            p, g = grid_puzzle(20 + seed)
            two = [c for c in p.cages if len(c.cells) >= 2]
            two[0].total += 1
            two[1].total -= 1
            a = solve(p, "fc", "mrv", limit=1, time_limit=60)
            b = solve(p, "mac+", "mrv", limit=1, time_limit=60)
            self.assertEqual(bool(a.solutions), bool(b.solutions))
            for r in (a, b):
                if r.solutions:
                    self.assertEqual(violations(p, r.solutions[0]), [])
                else:
                    self.assertEqual(r.stats.status, "unsatisfiable")
                    unsat += 1
        self.assertGreater(unsat, 0)

if __name__ == "__main__":
    unittest.main()
