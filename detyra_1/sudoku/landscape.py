# Landscape i objective function
#
# Gjendja : çdo kuti 3x3 ka 1..9 pa përsëritje (të dhënat mbeten fikse,
#           shifrat e lira përzihen në qelizat e lira) -> kufizimi i kutisë
#           plotësohet gjithmonë, f numëron vetëm rreshtat dhe kolonat
# Fqinji  : këmbe dy qeliza të LIRA brenda së njëjtës kuti
# Llogarisim për gjendje të rastit: f, sa fqinjë kanë të njëjtën f (plateau)
# dhe ku ndalon hill climbing: f = 0 (minimum global) apo f > 0 (minimum lokal).
# Hapësira është shumë e madhe (p.sh. 10^26+), prandaj marrim mostra.

import random
from math import factorial
from model import BOXES, objective


# Gjendje e rastit: çdo kuti mbushet me shifrat që i mungojnë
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


# Të gjithë fqinjët: këmbime të qelizave të lira brenda kutisë
def neighbours(puzzle, grid):
    result = []
    for box in BOXES:
        free = [i for i in box if not puzzle[i]]
        for a in range(len(free)):
            for b in range(a + 1, len(free)):
                new = list(grid)
                new[free[a]], new[free[b]] = new[free[b]], new[free[a]]
                result.append(new)
    return result


def hill_climb(puzzle, grid):
    """Shko gjithmonë te fqinji më i mirë; ndalo kur s'ka më të mirë."""
    f = objective(grid)
    while f > 0:
        best, best_f = None, f
        for nb in neighbours(puzzle, grid):
            nf = objective(nb)
            if nf < best_f:
                best, best_f = nb, nf
        if best is None:
            return f                  # ngeci në minimum lokal
        grid, f = best, best_f
    return f


# Madhësia e hapësirës: shumëzimi i (qeliza të lira)! për çdo kuti
def space_size(puzzle):
    total = 1
    for box in BOXES:
        total *= factorial(sum(1 for i in box if not puzzle[i]))
    return total


# Për çdo mostër matim f, plateau dhe ku ndalon hill climbing
def landscape(puzzle, samples=200, seed=0):
    rnd = random.Random(seed)
    start_f = []
    end_f = {}
    plateau = 0
    for _ in range(samples):
        grid = random_state(puzzle, rnd)
        f = objective(grid)
        start_f.append(f)
        nbs = neighbours(puzzle, grid)
        plateau += sum(1 for nb in nbs if objective(nb) == f)
        end = hill_climb(puzzle, grid)
        end_f[end] = end_f.get(end, 0) + 1

    # Përmbledhja e rezultateve
    print("Mostra:", samples)
    print("Madhësia e hapësirës:", space_size(puzzle))
    print("Fqinjë për gjendje:", len(nbs))
    print("Fqinjë me f të njëjtë (plateau), mesatarisht:", round(plateau / samples, 2))
    print("f fillestar min / mes / max:", min(start_f), round(sum(start_f) / samples, 2), max(start_f))
    print("Hill climbing arriti f = 0:", end_f.get(0, 0))
    print("Hill climbing ngeci në minimum lokal:", samples - end_f.get(0, 0))
    print("Vlerat e f ku ngeci (f: sa herë):", dict(sorted(end_f.items())))
