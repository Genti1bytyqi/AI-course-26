"""Ndërfaqja e komandave.

    python3 -m torso optimize easy --hours 2 --workers 3      # optimizimi i plotë (ruhet vazhdimisht)
    python3 -m torso evaluate easy results/submission_easy.json   # fitnesi dhe HV i një dorëzimi
    python3 -m torso info easy                                 # të dhëna për grafin
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .bounds import mmd_plus
from .graph import Graph, fitness
from .pareto import hypervolume

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="torso")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("optimize")
    o.add_argument("problem", choices=["easy", "medium", "hard"])
    o.add_argument("--hours", type=float, default=1.0)
    o.add_argument("--slice", type=float, default=60.0, help="sekonda për çdo detyrë SA")
    o.add_argument("--workers", type=int, default=3)
    o.add_argument("--skip-construct", action="store_true", help="vazhdo nga pishina e ruajtur")
    e = sub.add_parser("evaluate")
    e.add_argument("problem", choices=["easy", "medium", "hard"])
    e.add_argument("submission")
    i = sub.add_parser("info")
    i.add_argument("problem", choices=["easy", "medium", "hard"])
    a = ap.parse_args(argv)

    if a.cmd == "optimize":
        from .optimize import Runner
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        r = Runner(a.problem, ROOT / "data", out, a.workers, out / f"{a.problem}_log.txt")
        r.run(a.hours, a.slice, a.skip_construct)
        return 0
    g = Graph.load(ROOT / "data" / f"{a.problem}.gr")
    if a.cmd == "evaluate":
        xs = json.loads(Path(a.submission).read_text())[0]["decisionVector"]
        pts = []
        for k, x in enumerate(xs):
            f = fitness(g, x)
            pts.append(tuple(f))
            print(f"x{k + 1:<3d} width={f[0]:4d}  t={f[1]:5d}")
        hv = hypervolume(pts, (g.n, g.n))
        print(f"HV = {hv:,.0f}   score = {-hv:,.0f}")
        return 0
    if a.cmd == "info":
        print(f"{a.problem}: n = {g.n}, m = {len(g.edges)}, max degree = {max(g.degree)}, "
              f"treewidth lower bound (MMD+) = {mmd_plus(g)}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
