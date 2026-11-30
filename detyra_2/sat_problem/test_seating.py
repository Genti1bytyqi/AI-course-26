"""Testet: python3 -m unittest -v"""
import itertools
import random
import unittest

from seating.encoding import CNF, at_most_k, encode
from seating.instance import Instance, generate, violations
from seating.solver import check_model, solve


def brute_force(inst: Instance) -> bool:
    """Provon çdo ulje të mundshme (vetëm për instanca të vogla)."""
    for combo in itertools.product(range(1, inst.tables + 1), repeat=inst.guests):
        if not violations(inst, dict(enumerate(combo, start=1))):
            return True
    return False


def sat_answer(inst: Instance, sym=True):
    enc, cnf = encode(inst, symmetry_breaking=sym)
    sat, model, _ = solve(cnf.num_vars, cnf.clauses)
    if sat:
        assert check_model(cnf.clauses, model)
        seating = enc.decode(model)
        assert violations(inst, seating) == [], violations(inst, seating)
    return sat


class SolverTests(unittest.TestCase):
    def test_random_3sat_matches_brute_force(self):
        rng = random.Random(0)
        for _ in range(300):
            n = rng.randint(3, 10)
            clauses = [[rng.choice([-1, 1]) * rng.randint(1, n) for _ in range(3)]
                       for _ in range(rng.randint(1, 5 * n))]
            expected = any(all(any((l > 0) == bits[abs(l) - 1] for l in c) for c in clauses)
                           for bits in itertools.product([False, True], repeat=n))
            sat, model, _ = solve(n, clauses)
            self.assertEqual(sat, expected)
            if sat:
                self.assertTrue(check_model(clauses, model))

    def test_pigeonhole_unsat(self):
        # 6 pëllumba, 5 vrima
        p, h = 6, 5
        v = lambda i, j: i * h + j + 1
        cl = [[v(i, j) for j in range(h)] for i in range(p)]
        cl += [[-v(i, j), -v(k, j)] for j in range(h) for i in range(p) for k in range(i + 1, p)]
        self.assertFalse(solve(p * h, cl)[0])


class AtMostKTests(unittest.TestCase):
    def test_sequential_counter_exact(self):
        for n in range(1, 7):
            for k in range(0, n + 1):
                cnf = CNF(num_vars=n)
                at_most_k(cnf, list(range(1, n + 1)), k, "t")
                for bits in itertools.product([0, 1], repeat=n):
                    units = [[i + 1] if b else [-(i + 1)] for i, b in enumerate(bits)]
                    sat = solve(cnf.num_vars, cnf.clauses + units)[0]
                    self.assertEqual(sat, sum(bits) <= k, (n, k, bits))


class SeatingTests(unittest.TestCase):
    def test_small_random_instances_match_brute_force(self):
        rng = random.Random(1)
        for i in range(60):
            tables, seats = rng.choice([(2, 3), (3, 2), (2, 4), (3, 3)])
            guests = rng.randint(tables * seats - 2, tables * seats)
            inst = generate(guests, tables, seats, rng.randint(0, 6), rng.randint(0, 3),
                            max_gender_diff=rng.choice([1, 2]), seed=i, planted=rng.random() < 0.5)
            expected = brute_force(inst)
            self.assertEqual(sat_answer(inst, sym=True), expected, inst)
            self.assertEqual(sat_answer(inst, sym=False), expected, inst)

    def test_planted_100_guests(self):
        for seed in range(3):
            self.assertTrue(sat_answer(generate(seed=seed)))

    def test_conflict_inside_together_chain_is_unsat(self):
        inst = generate(seed=5, n_conflicts=50)
        inst.together += [(1, 2), (2, 3)]
        inst.conflicts += [(1, 3)]
        self.assertFalse(sat_answer(inst))

    def test_too_many_men_is_unsat(self):
        # 70 burra: 10 tavolina × 6 burra = 60 < 70
        inst = Instance(100, 10, 10, ["M"] * 70 + ["F"] * 30)
        self.assertFalse(sat_answer(inst))

    def test_gender_limit_boundary(self):
        # 60 burra / 40 gra: e mundur vetëm me saktësisht 6M/4F në çdo tavolinë
        inst = Instance(100, 10, 10, ["M"] * 60 + ["F"] * 40)
        self.assertTrue(sat_answer(inst))

    def test_together_group_larger_than_table_is_unsat(self):
        g = ["M", "F"] * 50
        inst = Instance(100, 10, 10, g, together=[(i, i + 1) for i in range(1, 11)])   # 11 persona
        self.assertFalse(sat_answer(inst))


if __name__ == "__main__":
    unittest.main()
