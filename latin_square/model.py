# Latin Square - modeli i problemit
#
# Variablat : qelizat e gridit n x n -> grid[r][c]
# Domain    : numrat 1..n  (0 = qelizë bosh)
# Kufizimet : çdo numër një herë në çdo rresht dhe në çdo kolonë
# Objective : f = sa numra mungojnë në rreshta + sa mungojnë në kolona
#             f = 0 -> katror latin i saktë


# Krijon gridin bosh me rreshtin e parë të mbushur
def create_grid(n):
    grid = [[0] * n for _ in range(n)]
    grid[0] = list(range(1, n + 1))   # rreshti i parë fiks: 1 2 ... n
    return grid


def is_valid(grid, row, col, value):
    """A mund ta vendosim value në (row, col)?"""
    n = len(grid)
    for c in range(n):
        if grid[row][c] == value:
            return False
    for r in range(n):
        if grid[r][col] == value:
            return False
    return True


def find_empty(grid):
    """Kthen qelizën e parë bosh (row, col), ose None nëse s'ka."""
    n = len(grid)
    for r in range(n):
        for c in range(n):
            if grid[r][c] == 0:
                return r, c
    return None


# f: numrat që mungojnë në çdo rresht dhe në çdo kolonë
def objective(grid):
    n = len(grid)
    f = 0
    for r in range(n):
        row_values = set(v for v in grid[r] if v != 0)
        f += n - len(row_values)
    for c in range(n):
        col_values = set(grid[r][c] for r in range(n) if grid[r][c] != 0)
        f += n - len(col_values)
    return f


# Printon gridin rresht pas rreshti
def print_grid(grid):
    for row in grid:
        print(" ".join(str(v) for v in row))
