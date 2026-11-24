"""Blocked N-Queens demo.

    python3 main.py              # solve the example instance with every method
    python3 main.py <args...>    # same as: python3 -m bqueens <args...>
"""
import sys

from bqueens.__main__ import main


def demo() -> None:
    example = "instances/example_4.lp"
    print("=" * 70 + "\nFormulation A - A* with the proposed admissible heuristic h5_hall\n" + "=" * 70)
    main(["solve", example])
    print("\n" + "=" * 70 + "\nFormulation A - uninformed BFS for comparison\n" + "=" * 70)
    main(["solve", example, "--algorithm", "bfs"])
    print("\n" + "=" * 70 + "\nFormulation B - minimum-move repair with h_matching\n" + "=" * 70)
    main(["solve", example, "--formulation", "repair", "--seed", "2"])
    print("\n" + "=" * 70 + "\nHeuristics\n" + "=" * 70)
    main(["heuristics"])
    print("Full experiments: python3 main.py benchmark  (see REPORT.md)")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(main(sys.argv[1:]))
    demo()
