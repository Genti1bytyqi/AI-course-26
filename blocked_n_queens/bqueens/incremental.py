"""Formulation A: incremental (constructive) search.

State   : tuple of columns for rows 0..k-1, every queen on a free, non-attacked square.
Start   : () - empty board.
Action  : place a queen in row k on a free square not attacked by rows 0..k-1.
Cost    : 1 per queen, so g(state) = k.
Goal    : k = N.

Every goal sits at depth N, so the true remaining cost is
    h*(s) = N - k  if s can be completed,   h*(s) = inf  otherwise.
A heuristic is admissible here iff h(s) <= N - k for every completable s.
"""
from __future__ import annotations

from .instance import Instance
from .search import INF


class IncrementalProblem:
    def __init__(self, inst: Instance):
        self.inst = inst
        self.n = inst.n
        self.free = [inst.free_columns(r) for r in range(inst.n)]

    def initial(self) -> tuple[int, ...]:
        return ()

    def is_goal(self, s: tuple[int, ...]) -> bool:
        return len(s) == self.n

    @staticmethod
    def _attacked(s: tuple[int, ...]):
        return set(s), {r - c for r, c in enumerate(s)}, {r + c for r, c in enumerate(s)}

    def _domain(self, row: int, cols, d1, d2) -> list[int]:
        return [c for c in self.free[row] if c not in cols and row - c not in d1 and row + c not in d2]

    def successors(self, s: tuple[int, ...]):
        if len(s) == self.n:
            return
        cols, d1, d2 = self._attacked(s)
        for c in self._domain(len(s), cols, d1, d2):
            yield s + (c,), 1

    def domains(self, s: tuple[int, ...]) -> list[list[int]]:
        """Still-available columns for every row that has no queen yet."""
        cols, d1, d2 = self._attacked(s)
        return [self._domain(r, cols, d1, d2) for r in range(len(s), self.n)]


# ------------------------------------------------------------------ heuristics

def h1_remaining(p: IncrementalProblem, s) -> float:
    """Queens still to place. Admissible and consistent, but f = N everywhere."""
    return p.n - len(s)


def h2_dead_end(p: IncrementalProblem, s) -> float:
    """inf if some empty row has no available square (forward checking), else N - k."""
    if any(not d for d in p.domains(s)):
        return INF
    return p.n - len(s)


def h3_constrainedness(p: IncrementalProblem, s) -> float:
    """Sum over empty rows of N / |domain|. Each term >= 1, so h >= N - k: NOT admissible.

    Rows with few options cost more, so the search prefers placements that keep
    the rest of the board open (least-constraining-value idea)."""
    total = 0.0
    for d in p.domains(s):
        if not d:
            return INF
        total += p.n / len(d)
    return total


def h4_lost_squares(p: IncrementalProblem, s) -> float:
    """(N - k) * (1 + lost / free), where 'lost' counts free squares in empty rows
    that are now attacked. Overestimates as soon as a square is lost: NOT admissible."""
    doms = p.domains(s)
    if any(not d for d in doms):
        return INF
    free = sum(len(p.free[r]) for r in range(len(s), p.n))
    if free == 0:
        return 0.0
    lost = free - sum(len(d) for d in doms)
    return (p.n - len(s)) * (1 + lost / free)


def _perfect_row_column_matching(domains: list[list[int]]) -> bool:
    """Can every empty row get its own column? (Kuhn's augmenting paths.)"""
    owner: dict[int, int] = {}

    def augment(i: int, seen: set[int]) -> bool:
        for c in domains[i]:
            if c in seen:
                continue
            seen.add(c)
            if c not in owner or augment(owner[c], seen):
                owner[c] = i
                return True
        return False

    for i in sorted(range(len(domains)), key=lambda i: len(domains[i])):
        if not augment(i, set()):
            return False  # a row that cannot be augmented now never will be
    return True


def h5_hall(p: IncrementalProblem, s) -> float:
    """PROPOSED ADMISSIBLE heuristic: N - k, or inf if the empty rows cannot be matched
    one-to-one to distinct available columns (Hall's condition fails).

    This is a relaxation: it keeps the row/column rule and ignores the diagonals between
    the queens still to place. If the real problem can be completed, the relaxation can be
    too, so h5 never returns inf for a completable state and h5 <= h*. It catches every
    dead end that h2 catches, plus "two rows fighting over one column" dead ends."""
    doms = p.domains(s)
    if any(not d for d in doms):
        return INF
    if not _perfect_row_column_matching(doms):
        return INF
    return p.n - len(s)


HEURISTICS = {
    "h1_remaining": (h1_remaining, True),
    "h2_dead_end": (h2_dead_end, True),
    "h3_constrainedness": (h3_constrainedness, False),
    "h4_lost_squares": (h4_lost_squares, False),
    "h5_hall": (h5_hall, True),
}
