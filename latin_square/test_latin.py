import unittest
from model import create_grid, objective
from iddfs import iddfs
import backtracking


class TestLatinSquare(unittest.TestCase):
    def test_objective(self):
        self.assertEqual(objective([[1, 2], [2, 1]]), 0)
        self.assertEqual(objective([[1, 2], [1, 2]]), 2)

    def test_iddfs(self):
        for n in range(1, 6):
            grid, limit = iddfs(n)
            self.assertEqual(objective(grid), 0)

    def test_backtracking(self):
        for n in range(1, 10):
            grid = create_grid(n)
            self.assertTrue(backtracking.backtracking(grid))
            self.assertEqual(objective(grid), 0)


if __name__ == "__main__":
    unittest.main()
