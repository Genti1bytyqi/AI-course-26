"""Run: python3 main.py --help"""
import argparse
from model import Problem, format_schedule, objective
from dfs import dfs_backtracking
import landscape


def main():
    ap = argparse.ArgumentParser(description="Social Golfers - DFS + landscape")
    ap.add_argument("-g", "--groups", type=int, default=8)
    ap.add_argument("-p", "--size", type=int, default=4)
    ap.add_argument("-w", "--weeks", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=30, help="DFS seconds limit")
    ap.add_argument("--landscape", choices=["exhaustive", "sample"],
                    help="compute landscape instead of solving")
    a = ap.parse_args()

    prob = Problem(a.groups, a.size, a.weeks)
    print(f"{prob.players} players, {a.groups} groups x {a.size}, {a.weeks} weeks")

    if a.landscape == "exhaustive":
        landscape.print_stats(landscape.exhaustive_landscape(prob))
    elif a.landscape == "sample":
        landscape.print_stats(landscape.sample_landscape(prob))
    else:
        r = dfs_backtracking(prob, max_seconds=a.timeout)
        if r.solution:
            print(format_schedule(prob, r.solution))
            print(f"f = {objective(prob, r.solution)}")
        else:
            print("TIMEOUT, no solution yet" if r.timed_out else "No solution exists")
        print(f"nodes: {r.nodes}, time: {r.seconds:.2f}s")


if __name__ == "__main__":
    main()
