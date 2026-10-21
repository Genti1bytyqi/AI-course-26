import unittest
from model import Problem, objective, is_valid
from dfs import dfs_backtracking
import landscape


class Tests(unittest.TestCase):
    def test_objective_counts_repeats(self):
        p = Problem(2, 2, 2)
        self.assertEqual(objective(p, [0, 1, 2, 3, 0, 1, 2, 3]), 2)
        self.assertEqual(objective(p, [0, 1, 2, 3, 0, 2, 1, 3]), 0)

    def test_dfs_small(self):
        p = Problem(3, 3, 4)  # 9 players, 4 weeks (affine plane, exists)
        r = dfs_backtracking(p)
        self.assertTrue(is_valid(p, r.solution))

    def test_dfs_impossible(self):
        r = dfs_backtracking(Problem(2, 2, 4))  # only 3 weeks possible
        self.assertIsNone(r.solution)
        self.assertFalse(r.timed_out)

    def test_landscape_tiny(self):
        s = landscape.exhaustive_landscape(Problem(2, 2, 2))
        self.assertEqual(s["states"], 24 ** 2)
        self.assertEqual(s["best"], 0)
        self.assertGreaterEqual(s["local_min"], s["global_min"])


if __name__ == "__main__":
    unittest.main()
