# 8-Puzzle
#
# Gjendja   : tuple me 9 numra (rreshtat 3x3 njëri pas tjetrit), 0 = vendi bosh
# Veprimet  : lëviz vendin bosh Lart / Poshtë / Majtas / Djathtas
# Qëllimi   : (1, 2, 3, 4, 5, 6, 7, 8, 0)
# Faktori i degëzimit: 2 (në qoshe), 3 (në anë), 4 (në mes)

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# Sa ndryshon indeksi i vendit bosh për çdo lëvizje
MOVES = {"Lart": -3, "Poshtë": 3, "Majtas": -1, "Djathtas": 1}


class EightPuzzle:
    def __init__(self, initial=(1, 2, 3, 0, 4, 6, 7, 5, 8)):
        self.initial = tuple(initial)

    def successors(self, state):
        # Gjejmë vendin bosh dhe rreshtin/kolonën e tij
        blank = state.index(0)
        row, col = blank // 3, blank % 3
        result = []
        for action, step in MOVES.items():
            # Lëvizjet që dalin jashtë tabelës s'lejohen
            if action == "Lart" and row == 0:
                continue
            if action == "Poshtë" and row == 2:
                continue
            if action == "Majtas" and col == 0:
                continue
            if action == "Djathtas" and col == 2:
                continue
            # Këmbejmë vendin bosh me numrin fqinj
            new = list(state)
            new[blank], new[blank + step] = new[blank + step], new[blank]
            result.append((action, tuple(new)))
        return result

    def is_goal(self, state):
        return state == GOAL

    # P.sh. 123/_46/758
    def show(self, state):
        s = "".join(str(v) if v else "_" for v in state)
        return s[0:3] + "/" + s[3:6] + "/" + s[6:9]


def is_solvable(state):
    """8-Puzzle ka zgjidhje vetëm nëse numri i inversioneve është çift."""
    tiles = [v for v in state if v != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0
