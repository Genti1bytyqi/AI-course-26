"""Heuristika konstruktive (greedy) për renditjen e eliminimit.

* min_degree: elimino gjithmonë kulmin me shkallën më të vogël aktuale.
* min_fill:   elimino kulmin që shton më pak brinjë të reja (fill-in); barazimet sipas shkallës.

Të dyja janë heuristikat klasike për kufij të sipërm të treewidth (gjerësisë së pemës).
Me `rng` barazimet zgjidhen rastësisht, kështu çdo ekzekutim jep një renditje tjetër (GRASP).

`prefix` (opsionale) është një listë kulmesh që eliminohen të parat, pikërisht në atë radhë.
Pastaj rregulli greedy rendit pjesën tjetër (torson). Kështu ndërtohet një zgjidhje me prag
t = len(prefix).
"""
from __future__ import annotations

import heapq
import random

from .graph import Graph, bits


def fill_in(adj: list[int], v: int) -> int:
    """Numri i brinjëve që do të shtoheshin nëse v eliminohet tani."""
    nb = adj[v]
    d = nb.bit_count()
    inside = 0
    x = nb
    while x:
        low = x & -x
        inside += (adj[low.bit_length() - 1] & nb).bit_count()
        x ^= low
    return d * (d - 1) // 2 - inside // 2


class EliminationGraph:
    """Grafi gjatë eliminimit: fqinjësitë (bitset), shkallët dhe shuma e shkallëve."""

    def __init__(self, g: Graph):
        self.n = g.n
        self.adj = list(g.adj)
        self.deg = list(g.degree)
        self.total = sum(self.deg)
        self.alive = (1 << g.n) - 1
        self.remaining = g.n

    def copy(self) -> "EliminationGraph":
        c = EliminationGraph.__new__(EliminationGraph)
        c.n, c.adj, c.deg = self.n, list(self.adj), list(self.deg)
        c.total, c.alive, c.remaining = self.total, self.alive, self.remaining
        return c

    def is_clique(self) -> bool:
        r = self.remaining
        return self.total == r * (r - 1)

    def eliminate(self, v: int, touched: list[int] | None = None) -> int:
        adj, deg = self.adj, self.deg
        nb = adj[v]
        d = deg[v]
        vbit = 1 << v
        x = nb
        while x:
            low = x & -x
            u = low.bit_length() - 1
            new = (adj[u] | nb) & ~(low | vbit)
            adj[u] = new
            nd = new.bit_count()
            self.total += nd - deg[u]
            deg[u] = nd
            if touched is not None:
                touched.append(u)
            x ^= low
        adj[v] = 0
        self.total -= d
        deg[v] = 0
        self.alive &= ~vbit
        self.remaining -= 1
        return d


def greedy_from(eg: EliminationGraph, rule: str = "min_degree",
                rng: random.Random | None = None) -> tuple[list[int], list[int], int]:
    """Rendit (dhe eliminon) të gjitha kulmet e mbetura të `eg` me rregullin greedy.

    Kthen (renditja, shkallët, indeksi ku fillon klika përfundimtare në këtë renditje).
    Kur të mbeturat formojnë klikë, renditja e tyre nuk ka rëndësi: shkallët janë r−1, ..., 0.
    """
    adj, deg = eg.adj, eg.deg
    rnd = rng.random if rng is not None else (lambda: 0.0)
    n = eg.n
    stamp = [0] * n
    alive = [False] * n
    live = bits(eg.alive)
    for v in live:
        alive[v] = True
    if rule == "min_degree":
        def key(v):
            return (deg[v], 0)
    else:
        def key(v):
            return (fill_in(adj, v), deg[v])
    heap = [(*key(v), rnd(), 0, v) for v in live]
    heapq.heapify(heap)
    order: list[int] = []
    degs: list[int] = []
    clique_at = None
    while eg.remaining:
        if eg.is_clique():
            clique_at = len(order)
            rest = bits(eg.alive)
            if rng is not None:
                rng.shuffle(rest)
            r = len(rest)
            for i, v in enumerate(rest):
                order.append(v)
                degs.append(r - 1 - i)
                alive[v] = False
            eg.alive = 0
            eg.remaining = 0
            break
        *_, st, v = heapq.heappop(heap)
        if not alive[v] or st != stamp[v]:
            continue
        nb = adj[v]
        touched: list[int] = []
        d = eg.eliminate(v, touched)
        alive[v] = False
        order.append(v)
        degs.append(d)
        if rule == "min_fill":
            tm = nb
            for u in touched:
                tm |= adj[u]
            touched = bits(tm & eg.alive)
        for u in touched:
            if alive[u]:
                stamp[u] += 1
                heapq.heappush(heap, (*key(u), rnd(), stamp[u], u))
    return order, degs, (clique_at if clique_at is not None else len(order))


def greedy_order(g: Graph, rule: str = "min_degree", rng: random.Random | None = None,
                 prefix=None) -> tuple[list[int], list[int]]:
    """Kthen (permutacioni, shkallët e eliminimit): `prefix` në radhën e dhënë, pastaj greedy."""
    eg = EliminationGraph(g)
    order: list[int] = []
    degs: list[int] = []
    for v in prefix or ():
        degs.append(eg.eliminate(v))
        order.append(v)
    o, d, _ = greedy_from(eg, rule, rng)
    return order + o, degs + d
