"""Ekzekutimi:  python3 -m unittest -v"""
import unittest

from bqueens import admissibility, incremental, repair
from bqueens.instance import Instance, generate, load, parse_asp, solution_to_asp, violations
from bqueens.search import INF, astar, bfs, dfs, ucs

EXAMPLE = "num(1). num(2). num(3). num(4). block(1,1). block(2,2). block(4,3)."


class InstanceTests(unittest.TestCase):
    def test_parse_example(self):
        inst = parse_asp(EXAMPLE)
        self.assertEqual(inst.n, 4)
        self.assertEqual(inst.blocked, {(0, 0), (1, 1), (3, 2)})

    def test_example_file(self):
        self.assertEqual(load("instances/example_4.lp").n, 4)

    def test_known_solution_is_valid(self):
        inst = parse_asp(EXAMPLE)
        sol = (2, 0, 3, 1)  # queen(1,3) queen(2,1) queen(3,4) queen(4,2)
        self.assertEqual(violations(inst, sol), [])
        self.assertEqual(solution_to_asp(sol), "queen(1,3). queen(2,1). queen(3,4). queen(4,2).")

    def test_blocked_square_is_a_violation(self):
        inst = parse_asp(EXAMPLE)
        self.assertTrue(any("blocked" in e for e in violations(inst, (0, 2, 3, 1))))

    def test_planted_instances_are_solvable(self):
        for seed in range(5):
            inst = generate(10, 0.3, seed, planted=True)
            res = astar(incremental.IncrementalProblem(inst),
                        lambda s, p=incremental.IncrementalProblem(inst): incremental.h5_hall(p, s))
            self.assertTrue(res.solved)


class IncrementalTests(unittest.TestCase):
    def solvers(self, p):
        yield bfs(p)
        yield dfs(p)
        yield ucs(p)
        for fn, _ in incremental.HEURISTICS.values():
            yield astar(p, lambda s, f=fn: f(p, s))

    def test_all_algorithms_agree_on_solvability(self):
        for seed in range(6):
            for planted in (True, False):
                inst = generate(6, 0.25, seed, planted)
                p = incremental.IncrementalProblem(inst)
                statuses = set()
                for res in self.solvers(p):
                    statuses.add(res.status)
                    if res.solved:
                        self.assertEqual(violations(inst, res.goal), [])
                        self.assertEqual(res.cost, inst.n)
                self.assertEqual(len(statuses), 1, (inst.name, statuses))

    def test_fully_blocked_row_is_unsolvable(self):
        inst = Instance(5, frozenset((2, c) for c in range(5)))
        p = incremental.IncrementalProblem(inst)
        self.assertEqual(incremental.h2_dead_end(p, ()), INF)
        self.assertFalse(astar(p, lambda s: incremental.h5_hall(p, s)).solved)

    def test_hall_catches_column_dead_end(self):
        # rreshtat 1 dhe 2 mund të përdorin vetëm kolonën 0 -> h2 nuk e kap, h5 e kap
        blocked = {(r, c) for r in (1, 2) for c in range(1, 6)}
        p = incremental.IncrementalProblem(Instance(6, frozenset(blocked)))
        self.assertEqual(incremental.h2_dead_end(p, ()), 6)
        self.assertEqual(incremental.h5_hall(p, ()), INF)

    def test_admissible_heuristics_never_overestimate(self):
        for seed in range(4):
            checks = admissibility.check_incremental(generate(6, 0.2, seed, planted=seed % 2 == 0))
            for c in checks:
                if c.claimed_admissible:
                    self.assertEqual(c.overestimates, 0, c.heuristic)


class RepairTests(unittest.TestCase):
    def test_conflict_pairs(self):
        self.assertEqual(repair.conflict_pairs((0, 0, 2)), [(0, 1), (0, 2)])

    def test_heuristics_on_example(self):
        s = (0, 0, 0, 0)  # të gjitha mbretëreshat në një kolonë: 6 çifte, 4 mbretëresha, çiftimi 2
        p = repair.RepairProblem(Instance(4, frozenset()), s)
        self.assertEqual(repair.h_pairs(p, s), 6)
        self.assertEqual(repair.h_conflicted(p, s), 4)
        self.assertEqual(repair.h_matching(p, s), 2)

    def test_matching_heuristic_is_admissible_and_optimal(self):
        for seed in range(4):
            inst = generate(5, 0.15, seed, planted=True)
            checks = {c.heuristic: c for c in admissibility.check_repair(inst)}
            self.assertEqual(checks["h_matching"].overestimates, 0)
            self.assertEqual(checks["h0_zero"].overestimates, 0)
            start = repair.random_start(inst, seed)
            p = repair.RepairProblem(inst, start)
            optimum = admissibility.exact_repair_costs(inst)[start]
            res = astar(p, lambda s: repair.h_matching(p, s))
            self.assertEqual(res.cost, optimum)
            self.assertEqual(violations(inst, res.goal), [])

    def test_pairs_heuristic_overestimates(self):
        # të katër mbretëreshat në një kolonë: grafi i konflikteve K4, 6 çifte, por mjaftojnë 3 lëvizje
        inst = Instance(4, frozenset())
        s = (1, 1, 1, 1)
        p = repair.RepairProblem(inst, s)
        exact = admissibility.exact_repair_costs(inst)[s]
        self.assertEqual(exact, 3)
        self.assertGreater(repair.h_pairs(p, s), exact)
        self.assertGreater(repair.h_conflicted(p, s), exact)
        self.assertLessEqual(repair.h_matching(p, s), exact)


if __name__ == "__main__":
    unittest.main()
