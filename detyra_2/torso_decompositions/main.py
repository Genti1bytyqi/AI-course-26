"""Demo: Torso Decompositions (SpOC-3, ESA) me metaheuristika të kërkimit lokal.

    python3 main.py              # demo i shpejtë (~1 min) + kontrolli i dorëzimeve në results/
    python3 main.py <args...>    # njësoj si: python3 -m torso <args...>
"""
import json
import sys
from pathlib import Path

from torso.__main__ import main
from torso.graph import Graph, fitness
from torso.greedy import greedy_order
from torso.local_search import TargetCost, simulated_annealing
from torso.pareto import best_subset, hypervolume
from torso.peel import peel, solution

ROOT = Path(__file__).resolve().parent


def demo() -> None:
    g = Graph.load(ROOT / "data" / "easy.gr")
    n = g.n
    print("=" * 70 + f"\nGrafi easy: n = {n}, m = {len(g.edges)}\n" + "=" * 70)

    order, degs = greedy_order(g, "min_fill")
    print(f"min-fill, t = 0: fitness = {fitness(g, order + [0])}")

    r = peel(g, "min_degree", time_limit=30)
    sel = best_subset(r.points, 20, (n, n))
    print(f"peeling: {len(r.points)} pika, HV i 20 më të mirave = {hypervolume(sel, (n, n)):,.0f}")

    w, t = sel[len(sel) // 2]
    perm, _ = solution(g, r.prefix, t)
    res = simulated_annealing(g, perm, TargetCost(n, w), seconds=15, seed=1)
    print(f"SA për pikën (w={w}, t={t}): t -> {res.cost[0]}  "
          f"(kontroll: fitness = {fitness(g, res.perm + [res.cost[0]])})")

    print("\n" + "=" * 70 + "\nDorëzimet në results/ (fitnesi rillogaritet nga e para)\n" + "=" * 70)
    for name in ("easy", "medium", "hard"):
        path = ROOT / "results" / f"submission_{name}.json"
        if not path.exists():
            print(f"{name}: nuk ka ende dorëzim (python3 -m torso optimize {name})")
            continue
        gg = Graph.load(ROOT / "data" / f"{name}.gr")
        xs = json.loads(path.read_text())[0]["decisionVector"]
        pts = [tuple(fitness(gg, x)) for x in xs]
        hv = hypervolume(pts, (gg.n, gg.n))
        print(f"{name:6s}: {len(xs)} vektorë, score = {-hv:,.0f}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(main(sys.argv[1:]))
    demo()
