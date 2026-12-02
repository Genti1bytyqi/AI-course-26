"""Eksperimentet krahasuese për raportin -> results/experiments.md

    python3 -m torso.experiments            # ~25 min në një bërthamë

E1  Vetëm metoda konstruktive: HV i 20 pikave më të mira nga
    (a) 20 vektorë të rastësishëm (si `udp.example()`), (b) një renditje min-degree,
    (c) një renditje min-fill, (d) peeling.
E2  Gjerësia me t = 0 (graf easy): Hill Climbing (pranon vetëm përmirësime/barazime) kundrejt
    Simulated Annealing, nga e njëjta renditje min-fill, e njëjta kohë, 3 seed.
E3  Pikat e frontit (graf easy): HC kundrejt SA për qëllimin "zvogëlo t me gjerësi <= w".
"""
from __future__ import annotations

import random
import statistics
import time
from pathlib import Path

from .graph import Graph, elimination_degrees, fitness, staircase
from .greedy import greedy_order
from .local_search import TargetCost, WidthCost, simulated_annealing
from .pareto import best_subset, hypervolume
from .peel import peel, solution

ROOT = Path(__file__).resolve().parent.parent


def hv20(points, n):
    return hypervolume(best_subset(points, 20, (n, n)), (n, n))


def e1(lines):
    lines += ["## E1 — Metodat konstruktive (pa kërkim lokal)", "",
              "HV i 20 pikave më të mira (më i madh = më mirë; rezultati në tabelë është −HV).", "",
              "| graf | 20 vektorë të rastësishëm | min-degree | min-fill | peeling (min-degree) |",
              "|---|---:|---:|---:|---:|"]
    for name in ("easy", "medium", "hard"):
        g = Graph.load(ROOT / "data" / f"{name}.gr")
        n = g.n
        rng = random.Random(0)
        pts = []
        for _ in range(20):
            p = list(range(n))
            rng.shuffle(p)
            pts.append(tuple(fitness(g, p + [rng.randrange(n)])))
        rnd = hypervolume(pts, (n, n))
        _, d = greedy_order(g, "min_degree")
        md = hv20(staircase(d), n)
        if name == "hard":
            mf = "—"
        else:
            _, d = greedy_order(g, "min_fill")
            mf = f"{hv20(staircase(d), n):,.0f}"
        r = peel(g, "min_degree")
        pl = hv20(r.points, n)
        lines.append(f"| {name} | {rnd:,.0f} | {md:,.0f} | {mf} | {pl:,.0f} |")
        print(lines[-1], flush=True)
    lines += ["", "min-fill në grafin hard nuk u ekzekutua (shumë i ngadaltë për 254 000 brinjë).", ""]


def e2(lines, secs=90, seeds=(1, 2, 3)):
    g = Graph.load(ROOT / "data" / "easy.gr")
    start, d = greedy_order(g, "min_fill")
    lines += ["## E2 — Gjerësia me t = 0 (easy): Hill Climbing kundrejt Simulated Annealing", "",
              f"Fillimi: renditja min-fill, gjerësia {max(d)}. Koha {secs} s për ekzekutim.", "",
              "| metoda | seed | gjerësia | Σ 4^(d−w) (barazimi) | iteracione |", "|---|---|---:|---:|---:|"]
    for method, ts in (("HC", 1e-9), ("SA", 2.0)):
        for s in seeds:
            res = simulated_annealing(g, start, WidthCost(g.n), secs, seed=s, t_start=ts,
                                      t_end=min(ts, 0.05))
            lines.append(f"| {method} | {s} | {res.cost[0]} | {res.cost[1]:.3f} | {res.iterations:,} |")
            print(lines[-1], flush=True)
    lines.append("")


def e3(lines, secs=60, seeds=(1, 2, 3)):
    g = Graph.load(ROOT / "data" / "easy.gr")
    r = peel(g, "min_degree")
    sel = best_subset(r.points, 20, (g.n, g.n))
    targets = [p for p in sel if 0 < p[1]][2::5][:3]
    lines += ["## E3 — Pikat e frontit (easy): HC kundrejt SA për \"zvogëlo t me gjerësi ≤ w\"", "",
              f"Fillimi: pika e peeling. Koha {secs} s për ekzekutim. Vlera = t mesatare (3 seed), më e vogël = më mirë.", "",
              "| pika fillestare (w, t) | HC: t | SA: t |", "|---|---:|---:|"]
    for w, t in targets:
        perm, _ = solution(g, r.prefix, t)
        row = []
        for ts in (1e-9, 1.0):
            vals = [simulated_annealing(g, perm, TargetCost(g.n, w), secs, seed=s, t_start=ts,
                                        t_end=min(ts, 0.05)).cost[0] for s in seeds]
            row.append(f"{statistics.mean(vals):.1f} ({min(vals)}–{max(vals)})")
        lines.append(f"| ({w}, {t}) | {row[0]} | {row[1]} |")
        print(lines[-1], flush=True)
    lines.append("")


def main():
    t0 = time.time()
    lines = ["# Eksperimentet krahasuese", "", "Gjeneruar nga `python3 -m torso.experiments`.", ""]
    e1(lines)
    e2(lines)
    e3(lines)
    lines.append(f"Koha totale: {time.time() - t0:.0f} s.")
    out = ROOT / "results" / "experiments.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print("written", out)


if __name__ == "__main__":
    main()
