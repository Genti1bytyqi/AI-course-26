# Backtracking (DFS)
# Gjej qelizën bosh, provo 1..n. Nëse vlera vlen, vazhdo më thellë.
# Nëse asnjë vlerë s'vlen, kthehu mbrapa (backtrack) dhe ndrysho vlerën e kaluar.

from model import is_valid, find_empty

# Numëron thirrjet rekursive
nodes = 0


# Kthen True nëse gridi u mbush; zgjidhja mbetet në grid
def backtracking(grid):
    global nodes
    nodes += 1

    empty = find_empty(grid)
    if empty is None:
        return True          # grid i plotë -> zgjidhje

    row, col = empty
    n = len(grid)
    # Provojmë çdo vlerë që s'përplaset në rresht ose kolonë
    for value in range(1, n + 1):
        if is_valid(grid, row, col, value):
            grid[row][col] = value
            if backtracking(grid):
                return True
            grid[row][col] = 0   # backtrack
    return False
