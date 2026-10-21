"""Landscape of the Sudoku objective function.

State    : every 3x3 box holds digits 1..9 once (givens stay fixed, the
           free digits are shuffled in the free cells). So box constraint
           is always satisfied; f counts only row/column problems.
Neighbour: swap two NON-given cells inside the same box.
Landscape: f of random states, f of their neighbours, and where greedy
           descent (hill climbing) ends: global minimum (f=0) or a local
           minimum (f>0, no neighbour is better).
Search space is huge (e.g. 10^30+), so we sample.
"""
import random
from collections import Counter
from model import BOXES, objective, parse


def random_state(puzzle, rnd):
    grid = list(puzzle)
    for box in BOXES:
        present = {puzzle[i] for i in box if puzzle[i]}
        free = [i for i in box if not puzzle[i]]
        missing = [v for v in range(1, 10) if v not in present]
        rnd.shuffle(missing)
        for i, v in zip(free, missing):
            grid[i] = v
    return grid


def neighbours(puzzle, grid):
    for box in BOXES:
        free = [i for i in box if not puzzle[i]]
        for a in range(len(free)):
            for b in range(a + 1, len(free)):
                nb = list(grid)
                nb[free[a]], nb[free[b]] = nb[free[b]], nb[free[a]]
                yield nb


def hill_climb(puzzle, grid):
    f = objective(grid)
    while f > 0:
        best, best_f = None, f
        for nb in neighbours(puzzle, grid):
            nf = objective(nb)
            if nf < best_f:
                best, best_f = nb, nf
        if best is None:
            return grid, f, True     # stuck in local minimum
        grid, f = best, best_f
    return grid, f, False


def sample_landscape(puzzle, samples=200, seed=0):
    rnd = random.Random(seed)
    start_f, end_f = Counter(), Counter()
    solved = 0
    nb_count = 0
    plateau_moves = 0
    for _ in range(samples):
        g = random_state(puzzle, rnd)
        start_f[objective(g)] += 1
        f0 = objective(g)
        nb = [objective(n) for n in neighbours(puzzle, g)]
        nb_count = len(nb)
        plateau_moves += sum(1 for x in nb if x == f0)
        _, f, stuck = hill_climb(puzzle, g)
        end_f[f] += 1
        solved += (f == 0)
    return {
        "samples": samples,
        "search_space_size": space_size(puzzle),
        "neighbours_per_state": nb_count,
        "avg_equal_neighbours(plateau)": plateau_moves / samples,
        "start_f_min/avg/max": (min(start_f), sum(k * v for k, v in start_f.items()) / samples, max(start_f)),
        "hill_climb_reached_f0": solved,
        "hill_climb_stuck_local_min": samples - solved,
        "local_min_f_values": dict(sorted(end_f.items())),
    }


def space_size(puzzle):
    from math import factorial
    total = 1
    for box in BOXES:
        total *= factorial(sum(1 for i in box if not puzzle[i]))
    return total


def print_stats(stats):
    for k, v in stats.items():
        print(f"{k}: {v}")
