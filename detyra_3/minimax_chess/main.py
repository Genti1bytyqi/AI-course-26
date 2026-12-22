"""Detyra 3: MiniMax vs Alpha-Beta Pruning on the assignment endgame.

Runs every combination of
    side to move : White, Black
    depth        : 1, 2, 3, 4
    algorithm    : MiniMax, Alpha-Beta
checks that both algorithms agree, prints the comparison table and saves
the results in results/ (Markdown table, CSV and an SVG chart).
"""

import csv
import os

from chart import save_chart
from position import START_FEN, load_position
from search import alphabeta, minimax, run_search

DEPTHS = [1, 2, 3, 4]
ALGORITHMS = [("MiniMax", minimax), ("Alpha-Beta", alphabeta)]
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")


def run_experiments():
    """Run all searches and return a list of result rows (dicts)."""
    rows = []
    for white_to_move in (True, False):
        side = "White" if white_to_move else "Black"
        for depth in DEPTHS:
            results = {}
            for name, algorithm in ALGORITHMS:
                board = load_position(white_to_move)
                result = run_search(board, depth, algorithm)
                result.update(side=side, depth=depth, algorithm=name)
                results[name] = result
                rows.append(result)
                print(f"  {side} to move, depth {depth}, {name:<10} "
                      f"{result['nodes']:>7} nodes {result['time_ms']:9.1f} ms")

            # Alpha-Beta must give exactly the MiniMax answer.
            mm, ab = results["MiniMax"], results["Alpha-Beta"]
            if mm["score"] != ab["score"] or mm["pv"] != ab["pv"]:
                raise AssertionError(f"Results differ: {side}, depth {depth}")
    return rows


def results_table(rows, side):
    """Markdown table for one side, in the format of the assignment."""
    lines = [
        "| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) "
        "| Best Move | Score | Principal Variation |",
        "|:---:|:---|---:|---:|:---:|---:|:---|",
    ]
    for row in rows:
        if row["side"] == side:
            lines.append(
                f"| **{row['depth']}** | {row['algorithm']} | {row['nodes']:,} "
                f"| {row['time_ms']:.1f} | {row['best_move']} | {row['score']} "
                f"| {row['pv']} |")
    return "\n".join(lines)


def improvement_table(rows):
    """How much Alpha-Beta saves compared with MiniMax."""
    lines = [
        "| Side | Depth | MiniMax nodes | Alpha-Beta nodes | Nodes saved "
        "| Speed-up (time) |",
        "|:---|:---:|---:|---:|---:|---:|",
    ]
    for side in ("White", "Black"):
        for depth in DEPTHS:
            mm = find(rows, side, depth, "MiniMax")
            ab = find(rows, side, depth, "Alpha-Beta")
            saved = 100 * (1 - ab["nodes"] / mm["nodes"])
            speedup = mm["time_ms"] / ab["time_ms"]
            lines.append(f"| {side} | {depth} | {mm['nodes']:,} | {ab['nodes']:,} "
                         f"| {saved:.1f}% | {speedup:.1f}x |")
    return "\n".join(lines)


def find(rows, side, depth, algorithm):
    for row in rows:
        if (row["side"], row["depth"], row["algorithm"]) == (side, depth, algorithm):
            return row
    raise KeyError((side, depth, algorithm))


def save_results(rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)

    with open(os.path.join(RESULTS_DIR, "results.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["side", "depth", "algorithm", "nodes", "time_ms",
                         "best_move", "score", "pv"])
        for row in rows:
            writer.writerow([row["side"], row["depth"], row["algorithm"],
                             row["nodes"], f"{row['time_ms']:.2f}",
                             row["best_move"], row["score"], row["pv"]])

    with open(os.path.join(RESULTS_DIR, "results.md"), "w") as f:
        f.write("# Results\n\n")
        f.write(f"Start position (FEN): `{START_FEN}`\n\n")
        f.write("Score in centipawns from White's point of view "
                "(+ good for White, - good for Black).\n\n")
        for side in ("White", "Black"):
            f.write(f"## {side} to move\n\n{results_table(rows, side)}\n\n")
        f.write("## Alpha-Beta vs MiniMax\n\n" + improvement_table(rows) + "\n\n")
        f.write("Both algorithms returned the same score and principal "
                "variation in every test.\n\n![chart](chart.svg)\n")

    save_chart(rows, os.path.join(RESULTS_DIR, "chart.svg"))


if __name__ == "__main__":
    print("Running experiments...")
    rows = run_experiments()
    print("\nAll tests: Alpha-Beta returned the same score and PV as MiniMax.\n")
    for side in ("White", "Black"):
        print(f"{side} to move\n{results_table(rows, side)}\n")
    print(improvement_table(rows))
    save_results(rows)
    print(f"\nSaved results.md, results.csv and chart.svg in {RESULTS_DIR}")
