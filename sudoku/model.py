"""Sudoku - model.

Variables : 81 cells, cell i = (row i//9, col i%9)
Domain    : {1..9}; given cells have a single-value domain (fixed)
Constraints: all-different in every row, column and 3x3 box
Objective : f(grid) = number of missing digits in all 27 units
            = sum over rows, cols, boxes of (9 - number of distinct digits)
            f = 0 <=> solved. Empty cells (0) are counted as missing digits.
Grid is a list of 81 ints, 0 = empty.
"""

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
         for br in range(3) for bc in range(3)]
UNITS = ROWS + COLS + BOXES

# for each cell: the 20 cells that must differ from it
PEERS = [sorted({j for u in UNITS if i in u for j in u} - {i}) for i in range(81)]

# Levels: easy = solved without guessing; medium = some guessing;
# hard = 17 givens, lots of guessing and dead ends.
PUZZLES = {
    "easy": "530070000600195000098000060800060003400803001700020006060000280000419005000080079",
    "medium": "000000907000420180000705026100904000050000040000507009920108000034059000507000000",
    "hard": "400000805030000000000700000020000060000080400000010000000603070500200000104000000",
}


def parse(text):
    digits = [0 if ch in ".0" else int(ch) for ch in text if ch in "0123456789."]
    assert len(digits) == 81, "need 81 cells"
    return digits


def candidates(grid, i):
    """Values in domain of cell i that do not clash with its peers."""
    used = {grid[j] for j in PEERS[i]}
    return [v for v in range(1, 10) if v not in used]


def objective(grid):
    return sum(9 - len({grid[i] for i in u if grid[i]}) for u in UNITS)


def is_solved(grid):
    return objective(grid) == 0 and all(grid)


def format_grid(grid):
    lines = []
    for r in range(9):
        if r and r % 3 == 0:
            lines.append("------+-------+------")
        row = grid[r * 9:(r + 1) * 9]
        lines.append(" | ".join(" ".join(str(v or ".") for v in row[k:k + 3]) for k in (0, 3, 6)))
    return "\n".join(lines).replace(" | ", " | ")
