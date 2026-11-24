"""Command line interface.

    python -m bqueens solve instances/example_4.lp
    python -m bqueens solve FILE --formulation repair --heuristic h_matching --seed 3
    python -m bqueens solve FILE --algorithm bfs
    python -m bqueens generate --n 12 --density 0.2 --seed 7 -o instances/n12.lp
    python -m bqueens heuristics
    python -m bqueens benchmark [--quick]
"""
from __future__ import annotations

import argparse
import sys

from . import benchmark, incremental, repair
from .instance import generate, load, render, solution_to_asp, to_asp, violations
from .search import astar, bfs, dfs, ucs

DEFAULT_H = {"incremental": "h5_hall", "repair": "h_matching"}


def cmd_solve(a) -> int:
    inst = load(a.file)
    table = incremental.HEURISTICS if a.formulation == "incremental" else repair.HEURISTICS
    if a.formulation == "incremental":
        problem = incremental.IncrementalProblem(inst)
    else:
        start = repair.random_start(inst, a.seed)
        if start is None:
            print("No solution: some row is completely blocked.")
            return 1
        problem = repair.RepairProblem(inst, start)
        print(f"Start placement (seed {a.seed}):\n{render(inst, start)}\n")

    if a.algorithm == "astar":
        name = a.heuristic or DEFAULT_H[a.formulation]
        if name not in table:
            print(f"Unknown heuristic {name!r}. Options: {', '.join(table)}")
            return 2
        fn = table[name][0]
        res = astar(problem, lambda s: fn(problem, s), name, a.limit)
    else:
        res = {"bfs": bfs, "dfs": dfs, "ucs": ucs}[a.algorithm](problem, a.limit)

    print(f"Instance {inst.name}: N={inst.n}, {len(inst.blocked)} blocked squares")
    print(f"{res.algorithm}: {res.status}  expanded={res.expanded:,}  generated={res.generated:,}  "
          f"pruned={res.pruned:,}  max_frontier={res.max_frontier:,}  time={res.seconds * 1000:.1f} ms")
    if not res.solved:
        if res.status == "no_solution":
            print("The search space is exhausted: this instance has no solution.")
        return 1
    if a.formulation == "repair":
        print(f"Minimum number of moves found: {res.cost}")
    print(f"\n{render(inst, res.goal)}\n")
    print(solution_to_asp(res.goal))
    errs = violations(inst, res.goal)
    print("valid" if not errs else "INVALID: " + "; ".join(errs))
    return 0


def cmd_generate(a) -> int:
    inst = generate(a.n, a.density, a.seed, planted=not a.unplanted)
    text = to_asp(inst)
    if a.output:
        with open(a.output, "w") as f:
            f.write(text)
        print(f"wrote {a.output} ({inst.name})")
    else:
        sys.stdout.write(text)
    return 0


def cmd_heuristics(_) -> int:
    for title, table in (("Formulation A (incremental)", incremental.HEURISTICS),
                         ("Formulation B (repair)", repair.HEURISTICS)):
        print(title)
        for name, (fn, adm) in table.items():
            doc = (fn.__doc__ or "").strip().splitlines()[0]
            print(f"  {name:<20} admissible={'yes' if adm else 'no ':<3}  {doc}")
        print()
    return 0


def cmd_benchmark(a) -> int:
    out = benchmark.run(quick=a.quick)
    print(out.read_text())
    print(f"(written to {out})")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bqueens", description="Blocked N-Queens with A* and uninformed search")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("solve", help="solve an ASP-format instance")
    s.add_argument("file")
    s.add_argument("--formulation", choices=["incremental", "repair"], default="incremental")
    s.add_argument("--algorithm", choices=["astar", "bfs", "dfs", "ucs"], default="astar")
    s.add_argument("--heuristic", help="heuristic name (see 'heuristics')")
    s.add_argument("--seed", type=int, default=0, help="random start for the repair formulation")
    s.add_argument("--limit", type=int, default=1_000_000, help="max expanded nodes")
    s.set_defaults(fn=cmd_solve)

    g = sub.add_parser("generate", help="generate a random instance")
    g.add_argument("--n", type=int, required=True)
    g.add_argument("--density", type=float, default=0.2)
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("--unplanted", action="store_true", help="do not guarantee a solution")
    g.add_argument("-o", "--output")
    g.set_defaults(fn=cmd_generate)

    sub.add_parser("heuristics", help="list heuristics").set_defaults(fn=cmd_heuristics)

    b = sub.add_parser("benchmark", help="run all experiments")
    b.add_argument("--quick", action="store_true")
    b.set_defaults(fn=cmd_benchmark)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
