import unittest
from tree import Node, build_tree, tree_stats, bfs, dfs
from eight_puzzle import EightPuzzle, is_solvable, GOAL
from missionaries import Missionaries, is_safe
from workforce import Workforce, sequence_ok


class TestEightPuzzle(unittest.TestCase):
    # Faktori i degëzimit varet nga pozicioni i vendit bosh
    def test_branching(self):
        p = EightPuzzle()
        self.assertEqual(len(p.successors((0, 1, 2, 3, 4, 5, 6, 7, 8))), 2)  # qoshe
        self.assertEqual(len(p.successors((1, 0, 2, 3, 4, 5, 6, 7, 8))), 3)  # anë
        self.assertEqual(len(p.successors((1, 2, 3, 4, 0, 5, 6, 7, 8))), 4)  # mes

    # Pariteti i inversioneve tregon nëse ka zgjidhje
    def test_solvable(self):
        self.assertTrue(is_solvable(GOAL))
        self.assertFalse(is_solvable((2, 1, 3, 4, 5, 6, 7, 8, 0)))

    # Gjendja default zgjidhet me 3 lëvizje
    def test_bfs(self):
        goal, _ = bfs(EightPuzzle())
        self.assertEqual(goal.state, GOAL)
        self.assertEqual(goal.depth, 3)


class TestMissionaries(unittest.TestCase):
    # Breg me më shumë kanibalë se misionarë s'lejohet
    def test_safe(self):
        self.assertTrue(is_safe(3, 3))
        self.assertFalse(is_safe(1, 2))     # majtas 1M 2C
        self.assertFalse(is_safe(2, 1))     # djathtas 1M 2C

    # Numri i nyjeve në nivelet e para
    def test_tree(self):
        levels = tree_stats(build_tree(Missionaries(), 20))
        self.assertEqual(levels[:3], [1, 3, 5])

    # Zgjidhja më e shkurtër ka 11 kalime
    def test_bfs(self):
        goal, _ = bfs(Missionaries())
        self.assertEqual(goal.depth, 11)


class TestWorkforce(unittest.TestCase):
    # Kontrolli i vargut të paplotë
    def test_sequence(self):
        self.assertFalse(sequence_ok("ND"))          # N -> D ndalohet
        self.assertFalse(sequence_ok("DDDDDD"))      # 6 ditë pune
        self.assertFalse(sequence_ok("-D-"))         # bllok pune me 1 ditë
        self.assertTrue(sequence_ok("D"))            # blloku ende i hapur

    # Kontrolli i vargut si cikël (fund -> fillim)
    def test_cyclic(self):
        self.assertTrue(sequence_ok("DD--", cyclic=True))
        self.assertFalse(sequence_ok("DN--------", cyclic=True))  # 8 ditë pushim rresht
        self.assertFalse(sequence_ok("D-NN", cyclic=True))        # N -> D në kalimin fund -> fillim
        self.assertTrue(sequence_ok("D-DDD", cyclic=True))        # D në fillim + DDD në fund = bllok 4

    # Zgjidhja e DFS duhet ta plotësojë kërkesën e çdo dite
    def test_dfs(self):
        p = Workforce()
        goal, _ = dfs(p)
        self.assertTrue(p.is_goal(goal.state))
        for day in range(7):
            d, n = p.demand[day]
            self.assertEqual(p.count(goal.state, day, "D"), d)
            self.assertEqual(p.count(goal.state, day, "N"), n)


class TestNode(unittest.TestCase):
    # Rruga, thellësia dhe zbulimi i ciklit
    def test_path(self):
        a = Node("A")
        b = Node("B", a, "x")
        c = Node("A", b, "y")
        self.assertEqual([n.state for n in c.path()], ["A", "B", "A"])
        self.assertTrue(c.in_ancestors())
        self.assertEqual(c.depth, 2)


if __name__ == "__main__":
    unittest.main()
