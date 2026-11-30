"""Killer Sudoku si problem me kufizime (CSP) dhe zgjidhësi i tij.

Modeli:
  Variablat   X_c, c = 0..80 (një për qelizë)
  Domenet     D_c = {1..9}  (ruhen si bitmask: biti v ndezur <=> v është ende i mundshëm)
  Kufizimet   AllDifferent(rreshti), AllDifferent(kolona), AllDifferent(kutia 3x3)  -> 27 kufizime
              për çdo kafaz K me shumë s:  AllDifferent(K) ∧ Σ_{c∈K} X_c = s
              AllDifferent kodohet si kufizime binare X_a ≠ X_b ndërmjet "fqinjëve" (peers).

Algoritmet:
  bt   backtracking: kontrollohen vetëm kufizimet me të gjitha variablat e caktuara
  fc   forward checking: pas çdo caktimi pastrohen domenet e variablave të pacaktuara të lidhura
  mac  maintaining arc consistency: pas çdo caktimi propagim deri në pikë fikse
       (AC për ≠ dhe konsistencë e përgjithësuar e harkut, GAC, për kafazet)
  mac+ MAC + arsyetim më i fortë për AllDifferent me 9 variabla dhe 9 vlera: çdo shifër duhet të
       paraqitet në çdo njësi ("hidden single"). Kufizimet binare ≠ nuk e shohin këtë.
Renditja e variablave: 'static' (rresht pas rreshti) ose 'mrv' (domeni më i vogël i mbetur).
"""
from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field

from .puzzle import Puzzle

FULL = 0b1111111110                                     # bitat 1..9
BIT = [1 << v for v in range(10)]
DIGIT_SUM = [sum(v for v in range(1, 10) if m >> v & 1) for m in range(1 << 10)]
POPCOUNT = [bin(m).count("1") for m in range(1 << 10)]


def digits(mask: int) -> list[int]:
    return [v for v in range(1, 10) if mask >> v & 1]


class Timeout(Exception):
    pass


@dataclass
class Stats:
    nodes: int = 0             # caktime të provuara
    backtracks: int = 0        # caktime që dështuan (vlerë e provuar dhe e hedhur)
    propagations: int = 0      # thirrje të propaguesit të kafazit
    time: float = 0.0
    status: str = ""           # solved / unsatisfiable / timeout


@dataclass
class Result:
    solutions: list[list[int]] = field(default_factory=list)
    stats: Stats = field(default_factory=Stats)


class KillerCSP:
    def __init__(self, puzzle: Puzzle):
        self.puzzle = puzzle
        self.cages = [(list(cg.cells), cg.total) for cg in puzzle.cages]
        self.cage_of = puzzle.cage_of()
        units = [[9 * r + c for c in range(9)] for r in range(9)]
        units += [[9 * r + c for r in range(9)] for c in range(9)]
        units += [[9 * (br + r) + bc + c for r in range(3) for c in range(3)]
                  for br in (0, 3, 6) for bc in (0, 3, 6)]
        self.units = units
        self.peers: list[list[int]] = []
        for c in range(81):
            ps = set()
            for u in units:
                if c in u:
                    ps.update(u)
            ps.update(self.cages[self.cage_of[c]][0])
            ps.discard(c)
            self.peers.append(sorted(ps))

    # ------------------------------------------------------------------ domenet fillestare
    def initial_domains(self) -> list[int]:
        """Konsistenca e nyjës (node consistency): kafazet me 1 qelizë fiksojnë vlerën."""
        dom = [FULL] * 81
        for cells, s in self.cages:
            if len(cells) == 1:
                dom[cells[0]] = BIT[s] if 1 <= s <= 9 else 0
        return dom

    # ------------------------------------------------------------------ propaguesi i kafazit (GAC)
    def cage_supports(self, cage: int, dom: list[int]) -> list[int] | None:
        """GAC për AllDifferent(K) ∧ Σ K = s.

        Kthen domenet e reja të qelizave të kafazit: vlera v mbetet te qeliza i vetëm nëse ekziston
        një caktim i plotë i kafazit me shifra të ndryshme, brenda domeneve, me shumë s, ku X_i = v.
        Gjendja e kërkimit është (i, used): i qeliza e radhës, used bashkësia e shifrave të përdorura.
        Shuma e pjesshme përcaktohet nga used, kështu që ka të shumtën k·2^9 gjendje.
        """
        self.stats.propagations += 1
        cells, s = self.cages[cage]
        doms = [dom[c] for c in cells]
        k = len(cells)
        memo: dict[tuple[int, int], bool] = {}

        def feasible(i: int, used: int) -> bool:
            key = (i, used)
            r = memo.get(key)
            if r is not None:
                return r
            partial = DIGIT_SUM[used]
            if i == k:
                r = partial == s
            elif partial >= s:
                r = False
            else:
                r = False
                avail = doms[i] & ~used
                while avail:
                    b = avail & -avail
                    avail ^= b
                    if feasible(i + 1, used | b):
                        r = True
                        break
            memo[key] = r
            return r

        supports = [0] * k
        layer = {0}
        for i in range(k):
            nxt = set()
            for used in layer:
                avail = doms[i] & ~used
                while avail:
                    b = avail & -avail
                    avail ^= b
                    if feasible(i + 1, used | b):
                        supports[i] |= b
                        nxt.add(used | b)
            if not supports[i]:
                return None
            layer = nxt
        return supports

    # ------------------------------------------------------------------ MAC: propagimi deri në pikë fikse
    def propagate(self, dom: list[int], changed: list[int], cages: set[int] | None = None) -> bool:
        queue = deque(changed)
        in_q = [False] * 81
        for c in changed:
            in_q[c] = True
        pending = set(cages or ()) | {self.cage_of[c] for c in changed}
        while queue or pending:
            if queue:
                c = queue.popleft()
                in_q[c] = False
                d = dom[c]
                if d == 0:
                    return False
                if POPCOUNT[d] == 1:                          # AC për X_c ≠ X_p
                    for p in self.peers[c]:
                        if dom[p] & d:
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            pending.add(self.cage_of[p])
                            if not in_q[p]:
                                in_q[p] = True
                                queue.append(p)
                continue
            cage = pending.pop()
            sup = self.cage_supports(cage, dom)
            if sup is None:
                return False
            for c, new in zip(self.cages[cage][0], sup):
                if new != dom[c]:
                    dom[c] = new
                    if not in_q[c]:
                        in_q[c] = True
                        queue.append(c)
            if not queue and not pending and self.hidden:
                forced = self._hidden_singles(dom)
                if forced is None:
                    return False
                for c in forced:
                    in_q[c] = True
                    queue.append(c)
                    pending.add(self.cage_of[c])
        return True

    def _hidden_singles(self, dom: list[int]) -> list[int] | None:
        """Në çdo njësi (9 qeliza, 9 shifra) çdo shifër paraqitet saktësisht një herë."""
        forced = []
        for unit in self.units:
            for v in range(1, 10):
                b = BIT[v]
                where = [c for c in unit if dom[c] & b]
                if not where:
                    return None
                if len(where) == 1 and dom[where[0]] != b:
                    dom[where[0]] = b
                    forced.append(where[0])
        return forced

    # ------------------------------------------------------------------ kërkimi
    def solve(self, method: str = "mac", order: str = "mrv", limit: int = 1,
              time_limit: float | None = None) -> Result:
        if method not in ("bt", "fc", "mac", "mac+") or order not in ("static", "mrv"):
            raise ValueError("method in bt/fc/mac, order in static/mrv")
        self.stats = Stats()
        self.hidden = method == "mac+"
        method = "mac" if method == "mac+" else method
        self.method, self.order, self.limit = method, order, limit
        self.deadline = None if time_limit is None else time.time() + time_limit
        self.result = Result(stats=self.stats)
        t0 = time.time()
        dom = self.initial_domains()
        assign = [0] * 81
        ok = all(dom)
        if ok and method == "mac":
            ok = self.propagate(dom, list(range(81)), set(range(len(self.cages))))
        elif ok and method == "fc":
            for c in range(81):                       # FC nga vlerat e fiksuara nga kafazet 1-qelizësh
                if POPCOUNT[dom[c]] == 1:
                    for p in self.peers[c]:
                        dom[p] &= ~dom[c]
            ok = all(dom)
        try:
            if ok:
                self._search(dom, assign)
            self.stats.status = "solved" if self.result.solutions else "unsatisfiable"
        except Timeout:
            self.stats.status = "timeout"
        except _Enough:
            self.stats.status = "solved"
        self.stats.time = time.time() - t0
        return self.result

    def _select(self, dom: list[int], assign: list[int]) -> int:
        if self.order == "static":
            for c in range(81):
                if not assign[c]:
                    return c
            return -1
        best, best_size = -1, 10
        for c in range(81):
            if not assign[c]:
                n = POPCOUNT[dom[c]]
                if n < best_size:
                    best, best_size = c, n
                    if n <= 1:
                        break
        return best

    def _search(self, dom: list[int], assign: list[int]) -> None:
        c = self._select(dom, assign)
        if c < 0:
            self.result.solutions.append(assign[:])
            if len(self.result.solutions) >= self.limit:
                raise _Enough
            return
        for v in digits(dom[c]):
            self.stats.nodes += 1
            if self.deadline is not None and self.stats.nodes % 512 == 0 and time.time() > self.deadline:
                raise Timeout
            new = self._assign(dom, assign, c, v)
            if new is not None:
                assign[c] = v
                self._search(new, assign)
                assign[c] = 0
            else:
                self.stats.backtracks += 1

    def _assign(self, dom: list[int], assign: list[int], c: int, v: int) -> list[int] | None:
        """Kthen domenet pas caktimit X_c = v, ose None nëse caktimi shkel ndonjë kufizim."""
        if self.method == "bt":
            # Vetëm kufizimet ku të gjitha variablat janë të caktuara.
            for p in self.peers[c]:
                if assign[p] == v:
                    return None
            cells, s = self.cages[self.cage_of[c]]
            if all(assign[x] or x == c for x in cells):
                if sum(assign[x] for x in cells if x != c) + v != s:
                    return None
            return dom

        new = dom[:]
        new[c] = BIT[v]
        if self.method == "fc":
            for p in self.peers[c]:
                if not assign[p] and new[p] & BIT[v]:
                    new[p] &= ~BIT[v]
                    if not new[p]:
                        return None
            cells, s = self.cages[self.cage_of[c]]
            free = [x for x in cells if not assign[x] and x != c]
            partial = sum(assign[x] for x in cells if x != c) + v
            if len(free) == 1:                    # kufizimi i shumës ka mbetur me një variabël
                need = s - partial
                new[free[0]] &= BIT[need] if 1 <= need <= 9 else 0
                if not new[free[0]]:
                    return None
            elif not free and partial != s:
                return None
            return new

        return new if self.propagate(new, [c]) else None


class _Enough(Exception):
    pass


def solve(puzzle: Puzzle, method: str = "mac", order: str = "mrv", limit: int = 1,
          time_limit: float | None = None) -> Result:
    return KillerCSP(puzzle).solve(method, order, limit, time_limit)


def count_solutions(puzzle: Puzzle, limit: int = 2, time_limit: float | None = None) -> int:
    r = solve(puzzle, "mac+", "mrv", limit, time_limit)
    if r.stats.status == "timeout":
        raise TimeoutError("solution count timed out")
    return len(r.solutions)
