"""Grafi, procesi i eliminimit dhe funksioni i fitnesit (njësoj si UDP zyrtar i ESA-s).

Grafi ruhet si listë bitset-esh: adj[v] është një numër i plotë Python ku biti u është 1
nëse ekziston brinja {v, u}. Kështu bashkimi i fqinjësive (krijimi i klikës) bëhet me një
veprim OR mbi numra të mëdhenj, që Python e kryen në C.

Procesi i eliminimit (shih README e sfidës SpOC-3 dhe `_perm2fitness` në UDP):
    për çdo kulm v sipas radhës në permutacion:
        shkalla(v) = numri i fqinjëve që ende nuk janë eliminuar
        fqinjët e v lidhen të gjithë me njëri-tjetrin (fill-in)
        v hiqet nga grafi
Fitnesi i x = [p_1..p_n, t]:
    gjerësia = max shkalla(p_i) për i >= t (pozicionet nga 0), ose 501 nëse ndonjë shkallë
               (edhe para t) kalon 500
    fitnesi  = [gjerësia, t]       (të dy minimizohen)
"""
from __future__ import annotations

from pathlib import Path

MAX_TW = 500                 # kufiri i gjerësisë së të gjithë permutacionit (kërkesa e sfidës)
PENALTY = MAX_TW + 1          # gjerësia që merr një zgjidhje që e shkel kufirin


class Graph:
    def __init__(self, n: int, edges: list[tuple[int, int]], name: str = ""):
        self.n = n
        self.name = name
        self.edges = edges
        adj = [0] * n
        for a, b in edges:
            if a == b:
                raise ValueError("self-loops are not allowed")
            adj[a] |= 1 << b
            adj[b] |= 1 << a
        self.adj = adj
        self.degree = [x.bit_count() for x in adj]

    @classmethod
    def load(cls, path: str | Path) -> "Graph":
        path = Path(path)
        edges = []
        n = 0
        with open(path) as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                a, b = int(parts[0]), int(parts[1])
                edges.append((a, b))
                n = max(n, a + 1, b + 1)
        return cls(n, edges, path.stem)

    def neighbours(self, v: int) -> list[int]:
        return bits(self.adj[v])


def bits(x: int) -> list[int]:
    """Indekset e bitave të ndezur të x."""
    out = []
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def eliminate(adj: list[int], v: int) -> int:
    """Eliminon v nga grafi `adj` (ndryshohet në vend). Kthen shkallën e v para eliminimit."""
    nb = adj[v]
    vbit = 1 << v
    x = nb
    while x:
        low = x & -x
        u = low.bit_length() - 1
        adj[u] = (adj[u] | nb) & ~(low | vbit)
        x ^= low
    adj[v] = 0
    return nb.bit_count()


def elimination_degrees(g: Graph, perm, cap: int = MAX_TW) -> list[int]:
    """Shkallët e eliminimit sipas radhës së `perm`.

    Ndalet sapo një shkallë kalon `cap` (lista atëherë është më e shkurtër se n dhe elementi
    i fundit është > cap), si UDP zyrtar.
    """
    adj = list(g.adj)
    out = []
    for v in perm:
        d = eliminate(adj, v)
        out.append(d)
        if d > cap:
            break
    return out


def width_from_degrees(degs: list[int], t: int, n: int, cap: int = MAX_TW) -> int:
    """Gjerësia e torsos (pozicionet t..n-1) nga shkallët e eliminimit."""
    if len(degs) < n or (degs and degs[-1] > cap):
        return cap + 1
    return max(degs[t:], default=0)


def fitness(g: Graph, x) -> list[int]:
    """Fitnesi [gjerësia, t] i vektorit x = [p_1..p_n, t], njësoj si `graph_torso_udp.fitness`."""
    perm, t = list(x[:-1]), int(x[-1])
    if len(set(perm)) != len(perm):
        return [PENALTY, g.n]
    degs = elimination_degrees(g, perm)
    return [width_from_degrees(degs, t, g.n), t]


def suffix_max(degs: list[int]) -> list[int]:
    """sm[t] = max(degs[t:]); sm[n] = 0. Kurba e plotë gjerësi(t) e një permutacioni."""
    n = len(degs)
    sm = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        sm[i] = max(degs[i], sm[i + 1])
    return sm


def staircase(degs: list[int]) -> list[tuple[int, int]]:
    """Pikat jo-të-dominuara (gjerësia, t) që jep një permutacion për të gjitha vlerat e t.

    Për çdo gjerësi w, t-ja më e vogël është pozicioni pas shkallës së fundit > w.
    """
    n = len(degs)
    sm = suffix_max(degs)
    pts = []
    for t in range(n):
        if t == 0 or sm[t] < sm[t - 1]:
            pts.append((sm[t], t))
    return pts
