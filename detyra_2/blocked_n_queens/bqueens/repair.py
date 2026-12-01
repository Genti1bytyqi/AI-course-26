"""Formulimi B: kërkimi me gjendje të plotë (riparimi).

Gjendja : tuple me N kolona, një mbretëreshë për rresht, secila në katror të lirë. Konfliktet lejohen.
Fillimi : një vendosje e dhënë (p.sh. e rastësishme).
Veprimi : lëviz një mbretëreshë në një katror tjetër të lirë në të njëjtin rresht.
Kostoja : 1 për lëvizje.
Qëllimi : asnjë çift mbretëreshash nuk sulmohet.

A* kthen numrin MINIMAL të lëvizjeve që e kthejnë vendosjen fillestare në zgjidhje.
Këtu kostot e rrugëve ndryshojnë vërtet, kështu pranueshmëria vendos nëse përgjigjja është optimale.
"""
from __future__ import annotations

import random
from collections import Counter

from .instance import Instance


def conflict_pairs(s: tuple[int, ...]) -> list[tuple[int, int]]:
    """Çiftet e rreshtave (i, j), i < j, mbretëreshat e të cilëve ndajnë kolonë ose diagonale."""
    n = len(s)
    return [
        (i, j)
        for i in range(n)
        for j in range(i + 1, n)
        if s[i] == s[j] or abs(s[i] - s[j]) == j - i
    ]


class RepairProblem:
    def __init__(self, inst: Instance, start: tuple[int, ...]):
        self.inst = inst
        self.n = inst.n
        self.free = [inst.free_columns(r) for r in range(inst.n)]
        if len(start) != self.n or any(not inst.is_free(r, c) for r, c in enumerate(start)):
            raise ValueError("start must put one queen on a free square in every row")
        self.start = tuple(start)

    def initial(self) -> tuple[int, ...]:
        return self.start

    def is_goal(self, s: tuple[int, ...]) -> bool:
        n = self.n
        return (
            len(set(s)) == n
            and len({r - c for r, c in enumerate(s)}) == n
            and len({r + c for r, c in enumerate(s)}) == n
        )

    def successors(self, s: tuple[int, ...]):
        for r in range(self.n):
            for c in self.free[r]:
                if c != s[r]:
                    yield s[:r] + (c,) + s[r + 1:], 1


def random_start(inst: Instance, seed: int) -> tuple[int, ...] | None:
    """Mbretëreshë e rastësishme në një katror të lirë në çdo rresht; None nëse një rresht është krejt i bllokuar."""
    rng = random.Random(seed)
    start = []
    for r in range(inst.n):
        free = inst.free_columns(r)
        if not free:
            return None
        start.append(rng.choice(free))
    return tuple(start)


# ------------------------------------------------------------------ heuristikat

def h0_zero(p: RepairProblem, s) -> float:
    """h = 0: A* bëhet Uniform-Cost Search. Referenca për optimumin e vërtetë."""
    return 0


def h_pairs(p: RepairProblem, s) -> float:
    """Numri i çifteve që sulmohen. JO e pranueshme: lëvizja e një mbretëreshe që sulmon
    k të tjera heq k çifte me një lëvizje të vetme."""
    return len(conflict_pairs(s))


def h_conflicted(p: RepairProblem, s) -> float:
    """Numri i mbretëreshave në të paktën një konflikt. JO e pranueshme: dy mbretëresha që sulmojnë
    një të tretë rregullohen të dyja duke lëvizur atë të tretën (3 > 1)."""
    rows = set()
    for i, j in conflict_pairs(s):
        rows.add(i)
        rows.add(j)
    return len(rows)


def h_matching(p: RepairProblem, s) -> float:
    """HEURISTIKA E PRANUESHME E PROPOZUAR: madhësia e një çiftimi në grafin e konflikteve.

    Grafi i konflikteve: një kulm për çdo mbretëreshë, një brinjë për çdo çift që sulmohet.
    * Çdo brinjë kërkon që të paktën njëra nga dy mbretëreshat të lëvizë -> bashkësia e
      mbretëreshave të lëvizura është mbulim kulmesh, kështu  lëvizjet optimale >= mbulimi minimal.
    * Brinjët e një çiftimi nuk ndajnë kulme, kështu secila kërkon mbretëreshën e vet të lëvizur ->
      mbulimi minimal i kulmeve >= |çdo çiftim|.
    Pra |çiftimi| <= h*(s). Çiftimin e ndërtojmë në mënyrë lakmitare (greedy), duke marrë fillimisht
    brinjët me skaje me shkallë më të ulët (kjo zakonisht jep çiftim më të madh). Çiftimi lakmitar
    nuk mund të zgjerohet më (maximal), por nuk është domosdo më i madhi i mundshëm (maximum);
    meqë |çdo çiftim| <= h*, heuristika mbetet e pranueshme."""
    pairs = conflict_pairs(s)
    if not pairs:
        return 0
    deg = Counter()
    for i, j in pairs:
        deg[i] += 1
        deg[j] += 1
    pairs.sort(key=lambda e: deg[e[0]] + deg[e[1]])
    used: set[int] = set()
    size = 0
    for i, j in pairs:
        if i not in used and j not in used:
            used.add(i)
            used.add(j)
            size += 1
    return size


HEURISTICS = {
    "h0_zero": (h0_zero, True),
    "h_pairs": (h_pairs, False),
    "h_conflicted": (h_conflicted, False),
    "h_matching": (h_matching, True),
}
