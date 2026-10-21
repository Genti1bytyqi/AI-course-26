"""Landscape of the objective function.

State space : each week is a permutation of the n players (groups = consecutive
              chunks of `size`). So there are (n!)^weeks states.
Neighbour   : swap two players inside ONE week (same week, different positions).
Landscape   : for every state we know f(state) and its neighbours' f.
We report: f distribution, global minima, local minima, plateaus.

Exhaustive only for tiny instances; for bigger ones use sample_landscape.
"""
import random
from itertools import permutations, product
from collections import Counter
from model import objective


def neighbours(problem, state):
    per_week = problem.players
    for w in range(problem.weeks):
        base = w * per_week
        for i in range(per_week):
            for j in range(i + 1, per_week):
                nb = list(state)
                nb[base + i], nb[base + j] = nb[base + j], nb[base + i]
                yield nb


def analyse_state(problem, state):
    f = objective(problem, state)
    nb_f = [objective(problem, nb) for nb in neighbours(problem, state)]
    return f, nb_f


def exhaustive_landscape(problem):
    weeks = list(permutations(range(problem.players)))
    stats = {"states": 0, "dist": Counter(), "global_min": 0,
             "local_min": 0, "strict_local_min": 0, "best": None}
    value = {}
    for combo in product(weeks, repeat=problem.weeks):
        state = [p for week in combo for p in week]
        value[tuple(state)] = objective(problem, state)
    best = min(value.values())
    for state, f in value.items():
        stats["states"] += 1
        stats["dist"][f] += 1
        nb_f = [value[tuple(nb)] for nb in neighbours(problem, state)]
        if f == best:
            stats["global_min"] += 1
        if all(f <= x for x in nb_f):
            stats["local_min"] += 1
            if all(f < x for x in nb_f):
                stats["strict_local_min"] += 1
    stats["best"] = best
    return stats


def sample_landscape(problem, samples=2000, seed=0):
    rnd = random.Random(seed)
    dist = Counter()
    local_min = 0
    for _ in range(samples):
        state = []
        for _w in range(problem.weeks):
            week = list(range(problem.players))
            rnd.shuffle(week)
            state += week
        f, nb_f = analyse_state(problem, state)
        dist[f] += 1
        if all(f <= x for x in nb_f):
            local_min += 1
    return {"samples": samples, "dist": dist, "local_min_found": local_min}


def print_stats(stats):
    for k, v in stats.items():
        if k == "dist":
            print("f value -> number of states")
            for f in sorted(v):
                print(f"  {f:>3} -> {v[f]}")
        else:
            print(f"{k}: {v}")
