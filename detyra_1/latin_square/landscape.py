# Landscape i objective function
#
# Gjendja : çdo rresht është permutacion i 1..n (rreshti 1 fiks)
#           -> rreshtat gjithmonë OK, f numëron vetëm gabimet në kolona
# Fqinji  : këmbe dy numra brenda një rreshti
# Llogarisim për çdo gjendje f dhe shohim:
#   - sa gjendje kanë f = 0 (minimum global)
#   - sa gjendje janë minimum lokal (f > 0 dhe asnjë fqinj më i mirë)
# Vetëm për n të vogël (3 ose 4), sepse gjendjet janë (n!)^(n-1).

from itertools import permutations, product
from model import objective


# Gjeneron të gjitha gjendjet: rreshti 1 fiks, të tjerët permutacione
def all_states(n):
    first_row = list(range(1, n + 1))
    rows = [list(p) for p in permutations(range(1, n + 1))]
    for other_rows in product(rows, repeat=n - 1):
        yield [first_row] + [list(r) for r in other_rows]


# Fqinjët: këmbime në rreshtat 2..n (rreshti 1 s'preket)
def neighbours(grid):
    n = len(grid)
    result = []
    for r in range(1, n):
        for a in range(n):
            for b in range(a + 1, n):
                new = [row[:] for row in grid]
                new[r][a], new[r][b] = new[r][b], new[r][a]
                result.append(new)
    return result


# Kalojmë çdo gjendje dhe numërojmë minimumet
def landscape(n):
    total = 0
    global_min = 0
    local_min = 0
    f_count = {}

    for grid in all_states(n):
        total += 1
        f = objective(grid)
        f_count[f] = f_count.get(f, 0) + 1

        if f == 0:
            global_min += 1
        else:
            better = [nb for nb in neighbours(grid) if objective(nb) < f]
            if len(better) == 0:
                local_min += 1

    # Rezultatet
    print("Numri i gjendjeve:", total)
    print("Vlerat e f (f: sa gjendje):", dict(sorted(f_count.items())))
    print("Minimume globale (f = 0):", global_min)
    print("Minimume lokale (f > 0):", local_min)
