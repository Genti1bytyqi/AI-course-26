"""Run: python3 main.py --help"""
import argparse
from model import PUZZLES, parse, format_grid, objective
from bfs import bfs_backtracking
import landscape


def main():
    ap = argparse.ArgumentParser(description="Sudoku - BFS + landscape")
    ap.add_argument("-l", "--level", choices=list(PUZZLES), default="easy")
    ap.add_argument("--puzzle", help="81 chars, 0 or . for empty (overrides level)")
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--max-frontier", type=int, default=2_000_000,
                    help="stop if BFS queue gets bigger (memory limit)")
    ap.add_argument("--landscape", action="store_true", help="compute landscape instead of solving")
    a = ap.parse_args()

    puzzle = parse(a.puzzle or PUZZLES[a.level])
    print(f"givens: {sum(1 for v in puzzle if v)}, f(start) = {objective(puzzle)}")
    print(format_grid(puzzle))
    if a.landscape:
        landscape.print_stats(landscape.sample_landscape(puzzle))
        return
    r = bfs_backtracking(puzzle, a.timeout, a.max_frontier)
    print()
    if r.solution:
        print(format_grid(r.solution))
        print(f"f = {objective(r.solution)}")
    else:
        print("LIMIT reached, no solution" if r.timed_out else "No solution exists")
    print(f"nodes: {r.nodes}, dead ends: {r.dead_ends}, "
          f"max queue: {r.max_frontier}, time: {r.seconds:.2f}s")


if __name__ == "__main__":
    main()
