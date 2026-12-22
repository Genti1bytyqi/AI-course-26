# BFS me backtracking për Sudoku
#
# BFS punon nivel pas niveli: niveli k = gridat me k qeliza të mbushura nga kërkimi.
#   1. merr gridin e parë nga radha (queue)
#   2. zgjidh qelizën bosh me më pak kandidatë (MRV)
#   3. për çdo vlerë të lejuar krijo grid fëmijë dhe vendose në FUND të radhës
#   4. nëse qeliza s'ka asnjë vlerë -> dead end, gridi hidhet
#      (backtracking: dega e gabuar s'zgjerohet më)
# Gridi i parë i plotë është zgjidhja.

import time
from collections import deque
from model import candidates, is_solved

# Statistika që i lexon main.py
nodes = 0          # grida të marra nga radha
dead_ends = 0      # degë të prera
max_queue = 0      # madhësia maksimale e radhës (memoria e BFS)
timed_out = False


def best_cell(grid):
    """MRV: qeliza bosh me më pak kandidatë -> (qeliza, kandidatët)."""
    cell, values = None, None
    for i in range(81):
        if grid[i] == 0:
            vals = candidates(grid, i)
            if values is None or len(vals) < len(values):
                cell, values = i, vals
                if len(vals) <= 1:
                    break
    return cell, values


def bfs(grid, max_seconds=60, max_size=2_000_000):
    """Kthen gridin e zgjidhur ose None."""
    global nodes, dead_ends, max_queue, timed_out
    nodes = dead_ends = max_queue = 0
    timed_out = False
    start = time.time()
    queue = deque([tuple(grid)])

    # Cikli kryesor: gridi më i vjetër del i pari nga radha
    while queue:
        max_queue = max(max_queue, len(queue))
        if time.time() - start > max_seconds or len(queue) > max_size:
            timed_out = True              # limit kohe ose memorie
            return None

        current = queue.popleft()
        nodes += 1
        cell, values = best_cell(current)

        if cell is None:                  # s'ka qeliza boshe
            if is_solved(current):
                return list(current)
            continue
        if not values:                    # dead end -> backtrack
            dead_ends += 1
            continue
        # Çdo vlerë e lejuar krijon një grid fëmijë në fund të radhës
        for v in values:
            child = list(current)
            child[cell] = v
            queue.append(tuple(child))
    return None
