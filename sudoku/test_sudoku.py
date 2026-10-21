import unittest
from model import PUZZLES, parse, objective, is_solved
from bfs import bfs_backtracking
import landscape
import random


class Tests(unittest.TestCase):
    def test_objective_empty_and_solved(self):
        self.assertEqual(objective([0] * 81), 27 * 9)
        r = bfs_backtracking(parse(PUZZLES["easy"]))
        self.assertEqual(objective(r.solution), 0)

    def test_levels_solved_keep_givens(self):
        for level, text in PUZZLES.items():
            p = parse(text)
            r = bfs_backtracking(p, max_seconds=120)
            self.assertIsNotNone(r.solution, level)
            self.assertTrue(is_solved(r.solution))
            self.assertTrue(all(not g or g == s for g, s in zip(p, r.solution)))

    def test_unsolvable(self):
        p = parse(PUZZLES["easy"])
        p[2] = 5  # row already has a 5 -> contradiction found by search
        p[1] = 5
        self.assertIsNone(bfs_backtracking(p).solution)

    def test_landscape_state_keeps_givens(self):
        p = parse(PUZZLES["medium"])
        g = landscape.random_state(p, random.Random(1))
        self.assertTrue(all(not a or a == b for a, b in zip(p, g)))


if __name__ == "__main__":
    unittest.main()
