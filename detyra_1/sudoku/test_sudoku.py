import unittest
import random
from model import PUZZLES, parse, objective, is_solved
import bfs
from landscape import random_state


class TestSudoku(unittest.TestCase):
    # Gridi bosh: 27 njësi x 9 shifra që mungojnë; zgjidhja ka f = 0
    def test_objective(self):
        self.assertEqual(objective([0] * 81), 27 * 9)
        self.assertEqual(objective(bfs.bfs(parse(PUZZLES["easy"]))), 0)

    # Të tre nivelet duhet të zgjidhen
    def test_levels(self):
        for level, text in PUZZLES.items():
            p = parse(text)
            solution = bfs.bfs(p)
            self.assertIsNotNone(solution, level)
            self.assertTrue(is_solved(solution))
            # të dhënat fillestare s'ndryshojnë
            self.assertTrue(all(not g or g == s for g, s in zip(p, solution)))

    # Grid me kontradiktë -> BFS kthen None
    def test_unsolvable(self):
        p = parse(PUZZLES["easy"])
        p[1] = 5            # rreshti 1 e ka 5 -> kontradiktë
        p[2] = 5
        self.assertIsNone(bfs.bfs(p))

    # Gjendja e rastit s'i prek të dhënat
    def test_landscape_keeps_givens(self):
        p = parse(PUZZLES["medium"])
        g = random_state(p, random.Random(1))
        self.assertTrue(all(not a or a == b for a, b in zip(p, g)))


if __name__ == "__main__":
    unittest.main()
