# Iterative Deepening DFS (IDDFS) me backtracking
#
# Thellësia = sa qeliza kemi mbushur.
# Për limit = 0, 1, 2, ... bëjmë DFS që nuk shkon më thellë se limit (DLS).
# Nëse DLS gjen grid të plotë -> ndalojmë. Përndryshe rrisim limitin.

from model import is_valid, find_empty, create_grid

# Numëron nyjet e të gjitha iteracioneve
nodes = 0


def dls(grid, depth, limit):
    """Depth-Limited Search me backtracking."""
    global nodes
    nodes += 1

    empty = find_empty(grid)
    if empty is None:
        return True          # grid i plotë -> zgjidhje
    if depth == limit:
        return False         # arritëm limitin, mos shko më thellë

    row, col = empty
    n = len(grid)
    # Provojmë vlerat e lejuara për qelizën bosh
    for value in range(1, n + 1):
        if is_valid(grid, row, col, value):
            grid[row][col] = value
            if dls(grid, depth + 1, limit):
                return True
            grid[row][col] = 0   # backtrack
    return False


# Rrisim limitin derisa DLS të gjejë grid të plotë
def iddfs(n):
    max_depth = n * n - n    # qelizat bosh (rreshti i parë është fiks)
    for limit in range(max_depth + 1):
        grid = create_grid(n)
        if dls(grid, 0, limit):
            return grid, limit
    return None, None
