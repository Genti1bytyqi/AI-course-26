"""Formulation B: complete-state (repair) search.

State   : tuple of N columns, one queen per row, each on a free square. Conflicts allowed.
Start   : a given (e.g. random) placement.
Action  : move one queen to another free square in the same row.
Cost    : 1 per move.
Goal    : no two queens attack each other.

A* returns the MINIMUM number of moves that turns the start placement into a solution.
Here path costs really differ, so admissibility decides whether that answer is optimal.
"""
from __future__ import annotations

import random
from collections import Counter

from .instance import Instance


def conflict_pairs(s: tuple[int, ...]) -> list[tuple[int, int]]:
    """Pairs of rows (i, j), i < j, whose queens share a column or a diagonal."""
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
    """Random queen on a free square in each row; None if some row is fully blocked."""
    rng = random.Random(seed)
    start = []
    for r in range(inst.n):
        free = inst.free_columns(r)
        if not free:
            return None
        start.append(rng.choice(free))
    return tuple(start)


# ------------------------------------------------------------------ heuristics

def h0_zero(p: RepairProblem, s) -> float:
    """h = 0: A* becomes Uniform-Cost Search. Reference for the true optimum."""
    return 0


def h_pairs(p: RepairProblem, s) -> float:
    """Number of attacking pairs. NOT admissible: moving one queen that attacks
    k others removes k pairs with a single move."""
    return len(conflict_pairs(s))


def h_conflicted(p: RepairProblem, s) -> float:
    """Number of queens involved in at least one conflict. NOT admissible: two queens
    attacking one third are both fixed by moving that third queen (3 > 1)."""
    rows = set()
    for i, j in conflict_pairs(s):
        rows.add(i)
        rows.add(j)
    return len(rows)


def h_matching(p: RepairProblem, s) -> float:
    """PROPOSED ADMISSIBLE heuristic: size of a matching in the conflict graph.

    Conflict graph: one vertex per queen, one edge per attacking pair.
    * Every edge needs at least one of its two queens to move -> the set of moved queens
      is a vertex cover, so  optimal moves >= minimum vertex cover.
    * Edges of a matching share no vertex, so each needs its own moved queen ->
      minimum vertex cover >= |any matching|.
    Hence |matching| <= h*(s). We build a maximal matching greedily, taking edges whose
    end points have the lowest degree first (this tends to give a larger matching)."""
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
