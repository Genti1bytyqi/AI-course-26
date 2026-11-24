"""h* e saktë në tabela të vogla, për të kontrolluar secilën heuristikë kundrejt së vërtetës.

Formulimi A: h*(s) = N - k nëse s mund të plotësohet, inf përndryshe (gjendet me DFS).
Formulimi B: lëvizjet janë të kthyeshme, kështu h* për çdo gjendje është distanca BFS
nga bashkësia e të gjitha zgjidhjeve (BFS me shumë burime mbi gjithë hapësirën e gjendjeve).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from math import prod

from . import incremental, repair
from .instance import Instance
from .search import INF


@dataclass
class HeuristicCheck:
    heuristic: str
    claimed_admissible: bool
    states: int = 0            # gjendjet me h* të fundme
    overestimates: int = 0     # h > h*
    max_overestimate: float = 0
    sum_ratio: float = 0       # shuma e h/h* mbi gjendjet me h* > 0 (sa e informuar është)
    ratio_states: int = 0
    dead_states: int = 0       # vetëm formulimi A: gjendjet me h* = inf
    dead_detected: int = 0     # ... për të cilat edhe h = inf

    @property
    def mean_ratio(self) -> float:
        return self.sum_ratio / self.ratio_states if self.ratio_states else 0.0

    def add(self, h: float, hstar: float) -> None:
        if hstar == INF:
            self.dead_states += 1
            self.dead_detected += h == INF
            return
        self.states += 1
        if h > hstar:
            self.overestimates += 1
            self.max_overestimate = max(self.max_overestimate, h - hstar)
        if hstar > 0:
            self.ratio_states += 1
            self.sum_ratio += min(h, 10 * hstar) / hstar  # kufizo vlerat inf/shumë të mëdha


# ------------------------------------------------------------------ formulimi A

def check_incremental(inst: Instance) -> list[HeuristicCheck]:
    p = incremental.IncrementalProblem(inst)
    completable: dict[tuple, bool] = {}

    def visit(s: tuple) -> bool:  # eksploron gjithë pemën e gjendjeve të pjesshme të arritshme
        ok = p.is_goal(s)
        for child, _ in p.successors(s):
            ok = visit(child) or ok
        completable[s] = ok
        return ok

    visit(())
    checks = [HeuristicCheck(name, adm) for name, (_, adm) in incremental.HEURISTICS.items()]
    fns = [fn for fn, _ in incremental.HEURISTICS.values()]
    for s, ok in completable.items():
        hstar = p.n - len(s) if ok else INF
        for chk, fn in zip(checks, fns):
            chk.add(fn(p, s), hstar)
    return checks


# ------------------------------------------------------------------ formulimi B

def exact_repair_costs(inst: Instance, max_states: int = 2_000_000) -> dict[tuple, int]:
    free = [inst.free_columns(r) for r in range(inst.n)]
    if prod(len(f) for f in free) > max_states:
        raise ValueError("state space too large for an exact check")
    goals: list[tuple] = []

    def solve(s: tuple):
        p = incremental.IncrementalProblem(inst)
        if p.is_goal(s):
            goals.append(s)
            return
        for child, _ in p.successors(s):
            solve(child)

    solve(())
    dist = {g: 0 for g in goals}
    queue = deque(goals)
    while queue:
        s = queue.popleft()
        for r in range(inst.n):
            for c in free[r]:
                if c != s[r]:
                    t = s[:r] + (c,) + s[r + 1:]
                    if t not in dist:
                        dist[t] = dist[s] + 1
                        queue.append(t)
    return dist


def check_repair(inst: Instance) -> list[HeuristicCheck]:
    dist = exact_repair_costs(inst)
    if not dist:
        return []
    some_state = next(iter(dist))
    p = repair.RepairProblem(inst, some_state)
    checks = [HeuristicCheck(name, adm) for name, (_, adm) in repair.HEURISTICS.items()]
    fns = [fn for fn, _ in repair.HEURISTICS.values()]
    for s, hstar in dist.items():
        for chk, fn in zip(checks, fns):
            chk.add(fn(p, s), hstar)
    return checks


def merge(groups: list[list[HeuristicCheck]]) -> list[HeuristicCheck]:
    out: dict[str, HeuristicCheck] = {}
    for group in groups:
        for c in group:
            m = out.setdefault(c.heuristic, HeuristicCheck(c.heuristic, c.claimed_admissible))
            m.states += c.states
            m.overestimates += c.overestimates
            m.max_overestimate = max(m.max_overestimate, c.max_overestimate)
            m.sum_ratio += c.sum_ratio
            m.ratio_states += c.ratio_states
            m.dead_states += c.dead_states
            m.dead_detected += c.dead_detected
    return list(out.values())
