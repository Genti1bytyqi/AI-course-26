"""Testet: python3 -m unittest -v

Fitnesi krahasohet me një përkthim të drejtpërdrejtë (me bashkësi Python) të `_perm2fitness`
nga UDP zyrtar i ESA-s, që nuk e përdor kodin me bitset. HV dhe zgjedhja e 20 pikave
krahasohen me numërim shterues.
"""
import itertools
import random
import unittest
from pathlib import Path

from torso.bounds import greedy_clique, mmd_plus
from torso.graph import Graph, elimination_degrees, fitness, staircase, suffix_max
from torso.greedy import greedy_order
from torso.local_search import OrderingState, TargetCost, WidthCost, simulated_annealing
from torso.pareto import best_subset, hypervolume
from torso.peel import peel, solution

DATA = Path(__file__).resolve().parent / "data"


def udp_fitness(n, edges, x, max_tw=500):
    """Përkthim rresht pas rreshti i `graph_torso_udp.fitness` / `_perm2fitness` (pa torch)."""
    perm, t = list(x[:-1]), x[-1]
    if len(set(perm)) != len(perm):
        return [max_tw + 1, n]
    torso = {v: set() for v in range(n)}
    for a, b in edges:
        torso[a].add(b)
        torso[b].add(a)
    max_degree = 0
    for step, vertex in enumerate(perm):
        nz = sorted(torso[vertex])
        degree = len(nz)
        if step >= t and degree > max_degree:
            max_degree = degree
        if degree > max_tw:
            max_degree = max_tw + 1
            break
        for a, b in itertools.combinations(nz, 2):
            torso[a].add(b)
            torso[b].add(a)
        for u in nz:
            torso[u].discard(vertex)
        torso[vertex].clear()
    return [max_degree, t]


def random_graph(n, p, rng):
    edges = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < p]
    for v in range(1, n):                      # i lidhur
        edges.append((rng.randrange(v), v))
    return Graph(n, sorted(set(edges)))


class FitnessTests(unittest.TestCase):
    def test_readme_example(self):
        # shembulli nga README i sfidës: torso me madhësi 4 dhe gjerësi 2
        edges = [(0, 1), (0, 2), (1, 6), (2, 8), (3, 8), (3, 9), (4, 5), (4, 6), (4, 7)]
        g = Graph(10, edges)
        x = [0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6]
        self.assertEqual(fitness(g, x), [2, 6])
        self.assertEqual(udp_fitness(10, edges, x), [2, 6])

    def test_matches_official_udp_on_random_graphs(self):
        rng = random.Random(1)
        for _ in range(150):
            n = rng.randint(2, 30)
            g = random_graph(n, rng.choice([0.05, 0.2, 0.5]), rng)
            perm = list(range(n))
            rng.shuffle(perm)
            x = perm + [rng.randrange(n)]
            self.assertEqual(fitness(g, x), udp_fitness(n, g.edges, x))

    def test_cap_500(self):
        # yll me 600 gjethe: qendra ka shkallë 600 > 500 -> gjerësia 501 edhe nëse t e përjashton
        n = 601
        edges = [(0, v) for v in range(1, n)]
        g = Graph(n, edges)
        x = list(range(n)) + [5]
        self.assertEqual(fitness(g, x), [501, 5])
        self.assertEqual(udp_fitness(n, edges, x), [501, 5])
        x = list(range(1, n)) + [0, 0]            # gjethet së pari: çdo shkallë <= 1
        self.assertEqual(fitness(g, x), [1, 0])

    def test_duplicate_vertex_is_penalised(self):
        g = Graph(3, [(0, 1), (1, 2)])
        self.assertEqual(fitness(g, [0, 0, 1, 0]), [501, 3])

    def test_easy_graph_matches_udp(self):
        g = Graph.load(DATA / "easy.gr")
        rng = random.Random(2)
        o, _ = greedy_order(g, "min_degree", rng)
        for t in (0, 100, 1300):
            x = o + [t]
            self.assertEqual(fitness(g, x), udp_fitness(g.n, g.edges, x))

    def test_staircase(self):
        degs = [3, 5, 2, 4, 1, 0]
        self.assertEqual(suffix_max(degs), [5, 5, 4, 4, 1, 0, 0])
        self.assertEqual(staircase(degs), [(5, 0), (4, 2), (1, 4), (0, 5)])


class SearchTests(unittest.TestCase):
    def test_incremental_replay_is_exact(self):
        rng = random.Random(3)
        g = random_graph(60, 0.1, rng)
        o, _ = greedy_order(g, "min_fill", rng)
        s = OrderingState(g, o, K=8)
        for _ in range(200):
            i, j = rng.randrange(g.n), rng.randrange(g.n)
            cand = s.try_move(i, j, None)
            self.assertEqual(cand[1], elimination_degrees(g, cand[0], cap=10 ** 9))
            s.accept(*cand)

    def test_sa_never_worse_than_start(self):
        rng = random.Random(4)
        g = random_graph(40, 0.15, rng)
        o, d = greedy_order(g, "min_degree", rng)
        res = simulated_annealing(g, o, WidthCost(g.n), seconds=60, max_iters=300, seed=1)
        self.assertLessEqual(res.cost[0], max(d))
        self.assertEqual(res.degs, elimination_degrees(g, res.perm))
        self.assertEqual(sorted(res.perm), list(range(g.n)))
        w = max(d) - 2
        res = simulated_annealing(g, o, TargetCost(g.n, w), seconds=60, max_iters=300, seed=1)
        self.assertEqual(fitness(g, res.perm + [res.cost[0]])[0] <= w, True)

    def test_peel_points_are_exact(self):
        g = Graph.load(DATA / "easy.gr")
        r = peel(g, "min_degree", time_limit=20)
        for w, t in r.points[:: max(1, len(r.points) // 10)]:
            perm, _ = solution(g, r.prefix, t)
            self.assertEqual(fitness(g, perm + [t]), [w, t])


class ParetoTests(unittest.TestCase):
    def brute_hv(self, pts, ref):
        rw, rt = ref
        return sum(1 for w in range(rw) for t in range(rt) if any(a <= w and b <= t for a, b in pts))

    def test_hypervolume(self):
        rng = random.Random(5)
        for _ in range(100):
            ref = (12, 12)
            pts = [(rng.randrange(12), rng.randrange(12)) for _ in range(rng.randint(1, 6))]
            self.assertEqual(hypervolume(pts, ref), self.brute_hv(pts, ref))

    def test_best_subset_is_optimal(self):
        rng = random.Random(6)
        for _ in range(60):
            ref = (30, 30)
            pts = [(rng.randrange(30), rng.randrange(30)) for _ in range(rng.randint(3, 9))]
            for k in (1, 2, 3):
                best = max(hypervolume(c, ref) for c in itertools.combinations(pts, min(k, len(pts))))
                self.assertEqual(hypervolume(best_subset(pts, k, ref), ref), best)


class BoundTests(unittest.TestCase):
    def test_lower_bounds_below_exact_treewidth(self):
        rng = random.Random(7)
        for _ in range(25):
            n = rng.randint(3, 7)
            g = random_graph(n, 0.5, rng)
            exact = min(max(elimination_degrees(g, p)) for p in itertools.permutations(range(n)))
            self.assertLessEqual(mmd_plus(g), exact)
            self.assertLessEqual(len(greedy_clique(g)) - 1, exact)

    def test_clique_is_clique(self):
        g = Graph.load(DATA / "medium.gr")
        k = greedy_clique(g, starts=20)
        for a, b in itertools.combinations(k, 2):
            self.assertTrue(g.adj[a] >> b & 1)


if __name__ == "__main__":
    unittest.main()
