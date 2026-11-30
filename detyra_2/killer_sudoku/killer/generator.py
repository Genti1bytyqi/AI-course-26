"""Gjeneratori i enigmave Killer Sudoku me zgjidhje unike.

1. Ndërtohet një rrjetë e plotë Sudoku e rastësishme (backtracking me vlera të përziera).
2. Rrjeta ndahet në kafaze të lidhura (rritje e rastësishme nga një qelizë fillestare); brenda një
   kafazi shifrat nuk përsëriten. Shuma e kafazit merret nga rrjeta.
3. Kontrollohet me zgjidhësin MAC+ që enigma ka saktësisht një zgjidhje. Nëse ka dy, kafazi i një
   qelize ku ato ndryshojnë ndahet (make_unique) dhe kontrolli përsëritet.
"""
from __future__ import annotations

import random

from .csp import solve
from .puzzle import Cage, Puzzle, neighbours

# Shpërndarja e madhësive të kafazeve për secilin nivel.
LEVELS = {
    "easy":   {1: 1, 2: 6, 3: 4},
    "medium": {2: 4, 3: 5, 4: 3},
    "hard":   {2: 2, 3: 4, 4: 4, 5: 3},
}


def random_grid(rng: random.Random) -> list[int]:
    grid = [0] * 81

    def ok(c, v):
        r, k = divmod(c, 9)
        br, bk = 3 * (r // 3), 3 * (k // 3)
        return (all(grid[9 * r + j] != v for j in range(9))
                and all(grid[9 * i + k] != v for i in range(9))
                and all(grid[9 * (br + i) + bk + j] != v for i in range(3) for j in range(3)))

    def fill(c):
        if c == 81:
            return True
        vals = list(range(1, 10))
        rng.shuffle(vals)
        for v in vals:
            if ok(c, v):
                grid[c] = v
                if fill(c + 1):
                    return True
        grid[c] = 0
        return False

    fill(0)
    return grid


def random_cages(grid: list[int], level: str, rng: random.Random) -> Puzzle:
    sizes, weights = zip(*LEVELS[level].items())
    owner = [-1] * 81
    cages: list[list[int]] = []
    order = list(range(81))
    rng.shuffle(order)
    for start in order:
        if owner[start] >= 0:
            continue
        target = rng.choices(sizes, weights)[0]
        cage, used = [start], {grid[start]}
        owner[start] = len(cages)
        while len(cage) < target:
            frontier = [n for c in cage for n in neighbours(c) if owner[n] < 0 and grid[n] not in used]
            if not frontier:
                break
            n = rng.choice(frontier)
            cage.append(n)
            used.add(grid[n])
            owner[n] = len(cages)
        cages.append(cage)
    # Bashko kafazet me një qelizë me një fqinj, kur niveli nuk i lejon (ato japin shifrën direkt).
    if 1 not in LEVELS[level]:
        for i, cage in enumerate(cages):
            if len(cage) != 1:
                continue
            c = cage[0]
            options = [owner[n] for n in neighbours(c)
                       if owner[n] != i and grid[c] not in {grid[x] for x in cages[owner[n]]}]
            if options:
                j = rng.choice(options)
                cages[j].append(c)
                owner[c] = j
                cages[i] = []
    return Puzzle([Cage(sum(grid[c] for c in cage), sorted(cage)) for cage in cages if cage])


def _components(cells: set[int]) -> list[list[int]]:
    out, left = [], set(cells)
    while left:
        stack = [left.pop()]
        comp = []
        while stack:
            c = stack.pop()
            comp.append(c)
            for n in neighbours(c):
                if n in left:
                    left.remove(n)
                    stack.append(n)
        out.append(sorted(comp))
    return out


def make_unique(p: Puzzle, grid: list[int], rng: random.Random, max_steps: int = 40) -> Puzzle | None:
    """Riparim: kur ka dy zgjidhje, ndaje kafazin e një qelize ku ato ndryshojnë dhe provo përsëri.

    Qeliza d hiqet nga kafazi i saj dhe bashkohet me një kafaz fqinj që nuk e ka shifrën e saj
    (nëse s'ka, mbetet kafaz më vete). Çdo hap e ngushton bashkësinë e zgjidhjeve.
    """
    cages = [list(c.cells) for c in p.cages]
    for _ in range(max_steps):
        puzzle = Puzzle([Cage(sum(grid[c] for c in cg), sorted(cg)) for cg in cages])
        r = solve(puzzle, "mac+", "mrv", limit=2, time_limit=5)
        if r.stats.status == "timeout":
            return None
        if len(r.solutions) == 1:
            return puzzle
        a, b = r.solutions
        diff = [c for c in range(81) if a[c] != b[c]]
        d = rng.choice(diff)
        owner = {c: i for i, cg in enumerate(cages) for c in cg}
        i = owner[d]
        rest = set(cages[i]) - {d}
        options = [owner[n] for n in neighbours(d) if owner[n] != i
                   and grid[d] not in {grid[x] for x in cages[owner[n]]} and len(cages[owner[n]]) < 5]
        new = [cg for j, cg in enumerate(cages) if j != i]
        if options:
            j = rng.choice(options)
            target = cages[j]
            new = [cg for cg in new if cg is not target] + [target + [d]]
        else:
            new.append([d])
        new.extend(_components(rest))
        cages = [cg for cg in new if cg]
    return None


def generate(level: str = "medium", seed: int = 0, attempts: int = 200) -> tuple[Puzzle, list[int]]:
    rng = random.Random(seed)
    grid = random_grid(rng)
    for _ in range(attempts):
        p = make_unique(random_cages(grid, level, rng), grid, rng)
        if p is not None:
            return p, grid
    raise RuntimeError("no unique puzzle found, try another seed")
