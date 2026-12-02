"""Kufiri i poshtëm për gjerësinë (treewidth), për të ditur sa larg optimumit jemi.

MMD+ (minor-min-width, Gogate & Dechter 2004): kontraktohet vazhdimisht kulmi me shkallë minimale
me fqinjin me të cilin ka më pak fqinj të përbashkët; maksimumi i shkallëve minimale të parë
gjatë procesit është kufi i poshtëm i treewidth. Gjerësia e çdo renditjeje eliminimi (pra
edhe gjerësia e torsos me t = 0) është >= treewidth >= ky kufi.
"""
from __future__ import annotations

from .graph import Graph, bits


def mmd_plus(g: Graph) -> int:
    adj = list(g.adj)
    alive = set(range(g.n))
    lb = 0
    while len(alive) > 1:
        v = min(alive, key=lambda u: adj[u].bit_count())
        d = adj[v].bit_count()
        lb = max(lb, d)
        if d == 0:
            alive.discard(v)
            continue
        # fqinji me më pak fqinj të përbashkët (strategjia "least-c")
        u = min(bits(adj[v]), key=lambda x: (adj[x] & adj[v]).bit_count())
        # kontrakto v në u
        merged = (adj[u] | adj[v]) & ~((1 << u) | (1 << v))
        for x in bits(adj[v]):
            adj[x] &= ~(1 << v)
            if x != u:
                adj[x] |= 1 << u
        adj[u] = merged
        adj[v] = 0
        alive.discard(v)
    return lb


def greedy_clique(g: Graph, starts: int = 300) -> list[int]:
    """Një klikë e madhe e gjetur në mënyrë lakmitare. Gjerësia e çdo renditjeje >= |klika| − 1,
    sepse kulmi i parë i klikës që eliminohet ka të gjithë të tjerët si fqinj."""
    best: list[int] = []
    for v in sorted(range(g.n), key=lambda u: -g.degree[u])[:starts]:
        cand, clique = g.adj[v], [v]
        while cand:
            u = max(bits(cand), key=lambda x: (g.adj[x] & cand).bit_count())
            clique.append(u)
            cand &= g.adj[u]
        if len(clique) > len(best):
            best = clique
    return best


def width_lower_bound(g: Graph) -> int:
    return max(mmd_plus(g), len(greedy_clique(g)) - 1)
