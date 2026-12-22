# Missionaries and Cannibals
#
# 3 misionarë dhe 3 kanibalë duhet të kalojnë lumin me një varkë për 1-2 persona.
# Në asnjë breg misionarët s'guxojnë të jenë më pak se kanibalët (nëse ka misionarë).
#
# Gjendja  : (M, C, B) = misionarë dhe kanibalë në bregun e majtë,
#            B = 1 varka majtas, B = 0 varka djathtas
# Fillimi  : (3, 3, 1)       Qëllimi: (0, 0, 0)
# Veprimet : varka bart (m, c) ∈ {(1,0), (2,0), (0,1), (0,2), (1,1)}

# Kombinimet e lejuara të personave në varkë
BOAT_LOADS = [(1, 0), (2, 0), (0, 1), (0, 2), (1, 1)]


# Gjendja vlen nëse numrat janë në kufij dhe të dy bregjet janë të sigurta
def is_safe(m, c, total=3):
    if m < 0 or c < 0 or m > total or c > total:
        return False
    if m > 0 and c > m:              # bregu i majtë
        return False
    if total - m > 0 and total - c > total - m:   # bregu i djathtë
        return False
    return True


class Missionaries:
    def __init__(self):
        self.initial = (3, 3, 1)

    def successors(self, state):
        m, c, boat = state
        direction = -1 if boat == 1 else 1   # majtas -> djathtas largon njerëz nga e majta
        result = []
        # Provojmë çdo ngarkesë dhe mbajmë vetëm gjendjet e sigurta
        for dm, dc in BOAT_LOADS:
            nm, nc = m + direction * dm, c + direction * dc
            if is_safe(nm, nc):
                arrow = "->" if boat == 1 else "<-"
                result.append((f"{dm}M{dc}C {arrow}", (nm, nc, 1 - boat)))
        return result

    def is_goal(self, state):
        return state == (0, 0, 0)

    # Vizatim i shkurtër i bregjeve dhe varkës
    def show(self, state):
        m, c, boat = state
        left = "M" * m + "C" * c
        right = "M" * (3 - m) + "C" * (3 - c)
        river = "|V~~~|" if boat == 1 else "|~~~V|"
        return f"{left:6}{river}{right:>6}"
