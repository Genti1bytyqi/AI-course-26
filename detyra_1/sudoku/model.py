# Sudoku - modeli i problemit
#
# Variablat : 81 qeliza, qeliza i = (rreshti i // 9, kolona i % 9)
# Domain    : {1..9}; qelizat e dhëna kanë vetëm një vlerë (fikse)
# Kufizimet : të gjitha të ndryshme në çdo rresht, kolonë dhe kuti 3x3
# Objective : f = Σ 27 njësi (9 - numri i shifrave të ndryshme)
#             qelizat boshe numërohen si shifra që mungojnë
#             f = 0 -> Sudoku i zgjidhur
# Gridi është listë me 81 numra, 0 = bosh.

# Indekset e qelizave për 9 rreshta, 9 kolona dhe 9 kuti (27 njësi)
ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
         for br in range(3) for bc in range(3)]
UNITS = ROWS + COLS + BOXES

# për çdo qelizë: 20 qelizat që duhet të jenë të ndryshme prej saj
PEERS = [sorted({j for u in UNITS if i in u for j in u} - {i}) for i in range(81)]

# easy = zgjidhet pa hamendje; medium = pak hamendje;
# hard = 17 të dhëna, shumë hamendje dhe dead ends
PUZZLES = {
    "easy": "530070000600195000098000060800060003400803001700020006060000280000419005000080079",
    "medium": "000000907000420180000705026100904000050000040000507009920108000034059000507000000",
    "hard": "400000805030000000000700000020000060000080400000010000000603070500200000104000000",
}


# Teksti -> lista me 81 numra ('.' dhe '0' janë bosh)
def parse(text):
    digits = [0 if ch in ".0" else int(ch) for ch in text if ch in "0123456789."]
    assert len(digits) == 81, "duhen 81 qeliza"
    return digits


def candidates(grid, i):
    """Vlerat që s'përplasen me asnjë peer të qelizës i."""
    used = {grid[j] for j in PEERS[i]}
    return [v for v in range(1, 10) if v not in used]


# f: për çdo njësi sa shifra mungojnë
def objective(grid):
    return sum(9 - len({grid[i] for i in u if grid[i]}) for u in UNITS)


# E zgjidhur: f = 0 dhe asnjë qelizë bosh
def is_solved(grid):
    return objective(grid) == 0 and all(grid)


# Printon gridin me ndarje për kutitë 3x3
def print_grid(grid):
    for r in range(9):
        if r and r % 3 == 0:
            print("------+-------+------")
        row = grid[r * 9:(r + 1) * 9]
        print(" | ".join(" ".join(str(v or ".") for v in row[k:k + 3]) for k in (0, 3, 6)))
