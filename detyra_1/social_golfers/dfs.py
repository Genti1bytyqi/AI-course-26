# DFS me backtracking
#
# Mbushim vendet një nga një (javë -> grup -> pozicion). Para se ta vendosim
# lojtarin kontrollojmë kufizimet; nëse s'vlen, provojmë lojtarin tjetër.
# Nëse asnjë lojtar s'vlen, kthehemi mbrapa (backtrack) te vendi i kaluar.
#
# Thyerja e simetrisë (heq zgjidhje të barabarta, s'humb asnjë zgjidhje):
#   - lojtarët brenda grupit në rend rritës
#   - grupet e javës renditen sipas lojtarit të parë
#   - java 1 fikse: 0, 1, ..., n-1

import time
from model import is_valid

# Statistika që i lexon main.py
nodes = 0
timed_out = False


def dfs(problem, max_seconds=None):
    """Kthen zgjidhjen (lista e lojtarëve) ose None."""
    global nodes, timed_out
    nodes = 0
    timed_out = False
    n, size = problem.players, problem.size
    assignment = [None] * problem.slots
    met = [[False] * n for _ in range(n)]   # met[a][b] = a dhe b janë takuar
    start = time.time()

    # java 1 fikse: lojtarët në të njëjtin grup janë takuar
    for a in range(n):
        assignment[a] = a
        for b in range(n):
            if a != b and a // size == b // size:
                met[a][b] = True

    # Rekursioni: mbush vendin i dhe vazhdon me i + 1
    def solve(i):
        global nodes, timed_out
        if i == problem.slots:
            return True               # të gjitha vendet plot -> zgjidhje
        nodes += 1
        # Koha kontrollohet çdo 1000 nyje, jo në çdo nyje
        if max_seconds and nodes % 1000 == 0 and time.time() - start > max_seconds:
            timed_out = True
            return False

        # Ku ndodhet vendi i dhe kush është vendosur tashmë këtë javë
        w, g, s = problem.slot_to_pos(i)
        week_start = w * n
        group_start = week_start + g * size
        used_in_week = assignment[week_start:i]

        # Provojmë çdo lojtar; kontrollet hedhin ata që s'vlejnë
        for p in range(n):
            if p in used_in_week:                          # C1
                continue
            if s > 0 and p < assignment[i - 1]:            # rend rritës në grup
                continue
            if s == 0 and g > 0 and p < assignment[i - size]:   # rendi i grupeve
                continue
            mates = assignment[group_start:i]
            if any(met[p][q] for q in mates):              # C2
                continue

            # Vendosim lojtarin, shënojmë takimet dhe shkojmë më thellë
            assignment[i] = p
            for q in mates:
                met[p][q] = met[q][p] = True
            if solve(i + 1):
                return True
            for q in mates:                                # backtrack
                met[p][q] = met[q][p] = False
            assignment[i] = None
            if timed_out:
                return False
        return False

    if solve(n):                      # fillojmë nga java 2
        assert is_valid(problem, assignment)
        return assignment
    return None
