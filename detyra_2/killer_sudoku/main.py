"""Demo: Killer Sudoku me Constraint Programming.

    python3 main.py              # zgjidh një enigmë "hard" me secilin algoritëm
    python3 main.py <args...>    # njësoj si: python3 -m killer <args...>
"""
import sys

from killer.__main__ import main
from killer.csp import solve
from killer.puzzle import load


def demo() -> None:
    f = "puzzles/hard_1.txt"
    print("=" * 70 + f"\n{f}: MAC+ with MRV (default), with uniqueness check\n" + "=" * 70)
    main(["solve", f, "--count"])
    print("\n" + "=" * 70 + "\nSame puzzle, every algorithm (time limit 10 s)\n" + "=" * 70)
    p = load(f)
    for method, order in [("bt", "static"), ("fc", "static"), ("fc", "mrv"), ("mac", "static"),
                          ("mac", "mrv"), ("mac+", "static"), ("mac+", "mrv")]:
        s = solve(p, method, order, time_limit=10).stats
        print(f"{method:5s} {order:7s} {s.status:9s} nodes={s.nodes:>9d} backtracks={s.backtracks:>9d} "
              f"time={s.time:6.2f}s")
    print("\nFull experiments: python3 main.py benchmark  (see REPORT.md)")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(main(sys.argv[1:]))
    demo()
