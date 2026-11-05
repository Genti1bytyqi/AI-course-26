# Landscape i objective function
#
# Gjendja : çdo javë është permutacion i n lojtarëve (grupet = pjesë me
#           nga `size` lojtarë njëri pas tjetrit) -> (n!)^w gjendje
# Fqinji  : këmbe dy lojtarë brenda së njëjtës javë
# Llogarisim:
#   - shpërndarjen e f (sa gjendje kanë f = 0, 1, 2, ...)
#   - minimumet globale, minimumet lokale dhe ato strikte
# exhaustive -> të gjitha gjendjet (vetëm instanca shumë të vogla)
# sample     -> gjendje të rastit (instanca më të mëdha)

import random
from itertools import permutations, product
from model import objective


# Të gjithë fqinjët: çdo këmbim i dy lojtarëve brenda një jave
def neighbours(problem, state):
    n = problem.players
    result = []
    for w in range(problem.weeks):
        base = w * n
        for i in range(n):
            for j in range(i + 1, n):
                new = list(state)
                new[base + i], new[base + j] = new[base + j], new[base + i]
                result.append(new)
    return result


# Kalojmë të gjitha gjendjet dhe ruajmë f për secilën
def exhaustive_landscape(problem):
    weeks = list(permutations(range(problem.players)))
    value = {}
    for combo in product(weeks, repeat=problem.weeks):
        state = [p for week in combo for p in week]
        value[tuple(state)] = objective(problem, state)

    # Krahasojmë çdo gjendje me fqinjët për të gjetur minimumet
    best = min(value.values())
    stats = {"gjendje": len(value), "f": {}, "min_global": 0,
             "min_lokal": 0, "min_lokal_strikt": 0, "f_min": best}
    for state, f in value.items():
        stats["f"][f] = stats["f"].get(f, 0) + 1
        nb_f = [value[tuple(nb)] for nb in neighbours(problem, state)]
        if f == best:
            stats["min_global"] += 1
        if all(f <= x for x in nb_f):
            stats["min_lokal"] += 1
            if all(f < x for x in nb_f):
                stats["min_lokal_strikt"] += 1
    return stats


# Për instanca të mëdha: gjendje të rastit, seed fiks që rezultati të përsëritet
def sample_landscape(problem, samples=2000, seed=0):
    rnd = random.Random(seed)
    stats = {"mostra": samples, "f": {}, "min_lokal": 0}
    for _ in range(samples):
        state = []
        for _ in range(problem.weeks):
            week = list(range(problem.players))
            rnd.shuffle(week)
            state += week
        f = objective(problem, state)
        stats["f"][f] = stats["f"].get(f, 0) + 1
        if all(f <= objective(problem, nb) for nb in neighbours(problem, state)):
            stats["min_lokal"] += 1
    return stats


# Printon statistikat e landscape
def print_stats(stats):
    for key, value in stats.items():
        if key == "f":
            print("Vlerat e f (f: sa gjendje):", dict(sorted(value.items())))
        else:
            print(f"{key}: {value}")
