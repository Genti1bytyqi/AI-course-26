# Social Golfers - modeli i problemit
#
# n = grupe * madhësia lojtarë, w javë. Çdo javë lojtarët ndahen në grupe.
# Asnjë çift lojtarësh s'guxon të jetë bashkë në grup më shumë se një herë.
#
# Variablat : një vend për çdo (javë, grup, pozicion) -> w * g * p vende
# Domain    : ID e lojtarit 0..n-1
# Kufizimet : C1 - çdo lojtar saktë një herë në javë
#             C2 - çdo çift lojtarësh takohet maksimum një herë
# Gjendja   : lista e sheshtë e lojtarëve, javë pas jave, grup pas grupi
# Objective : f = Σ çifte max(0, takime - 1)
#             f = 0 -> planifikim i saktë. Synimi: minimizo f.

from itertools import combinations


class Problem:
    def __init__(self, groups, size, weeks):
        self.groups = groups
        self.size = size
        self.weeks = weeks
        self.players = groups * size          # = vende në një javë
        self.slots = weeks * self.players     # = vende gjithsej

    def slot_to_pos(self, i):
        """Indeksi i vendit -> (java, grupi, pozicioni)."""
        w, r = divmod(i, self.players)
        g, s = divmod(r, self.size)
        return w, g, s


def groups_of(problem, assignment):
    """Kthen listën e të gjitha grupeve (për çdo javë)."""
    size = problem.size
    return [assignment[i:i + size] for i in range(0, problem.slots, size)]


def objective(problem, assignment):
    meetings = {}
    for group in groups_of(problem, assignment):
        for pair in combinations(sorted(group), 2):
            meetings[pair] = meetings.get(pair, 0) + 1
    return sum(c - 1 for c in meetings.values() if c > 1)


def is_valid(problem, assignment):
    n = problem.players
    for w in range(problem.weeks):
        if sorted(assignment[w * n:(w + 1) * n]) != list(range(n)):
            return False                      # C1 e shkelur
    return objective(problem, assignment) == 0   # C2


def print_schedule(problem, assignment):
    groups = groups_of(problem, assignment)
    for w in range(problem.weeks):
        week = groups[w * problem.groups:(w + 1) * problem.groups]
        print(f"Java {w + 1}: " + " | ".join(",".join(map(str, g)) for g in week))
