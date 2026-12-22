import unittest
from model import create_grid, objective
from iddfs import iddfs
import backtracking


class TestLatinSquare(unittest.TestCase):
    # Katror i saktë f = 0; dy kolona me përsëritje f = 2
    def test_objective(self):
        self.assertEqual(objective([[1, 2], [2, 1]]), 0)
        self.assertEqual(objective([[1, 2], [1, 2]]), 2)

    # IDDFS për n = 1..5 duhet të japë katror të saktë
    def test_iddfs(self):
        for n in range(1, 6):
            grid, limit = iddfs(n)
            self.assertEqual(objective(grid), 0)

    # Backtracking për n = 1..9
    def test_backtracking(self):
        for n in range(1, 10):
            grid = create_grid(n)
            self.assertTrue(backtracking.backtracking(grid))
            self.assertEqual(objective(grid), 0)


if __name__ == "__main__":
    unittest.main()
