import unittest
from model import Problem, objective, is_valid
import dfs
import landscape


class TestSocialGolfers(unittest.TestCase):
    def test_objective(self):
        p = Problem(2, 2, 2)
        self.assertEqual(objective(p, [0, 1, 2, 3, 0, 1, 2, 3]), 2)
        self.assertEqual(objective(p, [0, 1, 2, 3, 0, 2, 1, 3]), 0)

    def test_dfs_small(self):
        p = Problem(3, 3, 4)          # 9 lojtarë, 4 javë - ekziston
        self.assertTrue(is_valid(p, dfs.dfs(p)))

    def test_dfs_impossible(self):
        self.assertIsNone(dfs.dfs(Problem(2, 2, 4)))   # maksimum 3 javë
        self.assertFalse(dfs.timed_out)

    def test_landscape(self):
        s = landscape.exhaustive_landscape(Problem(2, 2, 2))
        self.assertEqual(s["gjendje"], 24 ** 2)
        self.assertEqual(s["f_min"], 0)
        self.assertGreaterEqual(s["min_lokal"], s["min_global"])


if __name__ == "__main__":
    unittest.main()
