"""Ndërfaqja e komandave.

    python3 -m killer solve puzzles/hard_1.txt                       # MAC+ me MRV (parazgjedhur)
    python3 -m killer solve puzzles/hard_1.txt --method fc --order static
    python3 -m killer solve puzzles/hard_1.txt --count               # sa zgjidhje ka (ndalon te 2)
    python3 -m killer generate --level hard --seed 3 -o puzzles/my.txt
    python3 -m killer benchmark [--quick]
"""
from __future__ import annotations

import argparse
import sys

from . import benchmark
from .csp import solve
from .generator import LEVELS, generate
from .puzzle import dumps, load, render, violations


def cmd_solve(a) -> int:
    p = load(a.file)
    errs = p.problems()
    if errs:
        print("Invalid puzzle:\n  " + "\n  ".join(errs))
        return 2
    print(render(p) + "\n")
    r = solve(p, a.method, a.order, limit=2 if a.count else 1, time_limit=a.time_limit)
    s = r.stats
    print(f"method={a.method} order={a.order}  status={s.status}  nodes={s.nodes}  "
          f"backtracks={s.backtracks}  cage-propagations={s.propagations}  time={s.time:.3f}s")
    if not r.solutions:
        print("No solution." if s.status == "unsatisfiable" else "Time limit reached.")
        return 1
    grid = r.solutions[0]
    print(render(p, grid))
    errs = violations(p, grid)
    print("Independent check: " + ("OK, all rows/columns/boxes/cages valid" if not errs else "FAILED " + str(errs)))
    if a.count:
        print("Unique solution." if len(r.solutions) == 1 and s.status == "solved"
              else "More than one solution." if len(r.solutions) > 1 else "")
    return 0 if not errs else 4


def cmd_generate(a) -> int:
    p, grid = generate(a.level, a.seed)
    sizes = sorted(len(c.cells) for c in p.cages)
    comment = (f"Killer Sudoku, level={a.level}, seed={a.seed}, {len(p.cages)} cages, unique solution\n"
               f"format: <sum>: <cells>   (rows A-I, columns 1-9)")
    with open(a.output, "w") as f:
        f.write(dumps(p, comment))
    print(f"Wrote {a.output}: {len(p.cages)} cages, sizes {min(sizes)}..{max(sizes)}\n{render(p)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="killer", description="Killer Sudoku as a CSP")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("solve")
    s.add_argument("file")
    s.add_argument("--method", choices=["bt", "fc", "mac", "mac+"], default="mac+")
    s.add_argument("--order", choices=["static", "mrv"], default="mrv")
    s.add_argument("--count", action="store_true", help="also check that the solution is unique")
    s.add_argument("--time-limit", type=float, default=120)
    s.set_defaults(fn=cmd_solve)

    g = sub.add_parser("generate")
    g.add_argument("--level", choices=list(LEVELS), default="medium")
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("-o", "--output", required=True)
    g.set_defaults(fn=cmd_generate)

    b = sub.add_parser("benchmark")
    b.add_argument("--quick", action="store_true")
    b.add_argument("--time-limit", type=float, default=30)
    b.set_defaults(fn=lambda a: benchmark.run(a.quick, a.time_limit))

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
