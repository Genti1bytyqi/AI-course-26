"""Exact h* on small boards, used to check every heuristic against the truth.

Formulation A: h*(s) = N - k if s can be completed, inf otherwise (found by DFS).
Formulation B: moves are reversible, so h* for every state is the BFS distance
from the set of all solutions (multi-source BFS over the whole state space).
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
    states: int = 0            # states with finite h*
    overestimates: int = 0     # h > h*
    max_overestimate: float = 0
    sum_ratio: float = 0       # sum of h/h* over states with h* > 0 (informedness)
    ratio_states: int = 0
    dead_states: int = 0       # formulation A only: states with h* = inf
    dead_detected: int = 0     # ... for which h = inf as well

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
            self.sum_ratio += min(h, 10 * hstar) / hstar  # cap inf/huge values


# ------------------------------------------------------------------ formulation A

def check_incremental(inst: Instance) -> list[HeuristicCheck]:
    p = incremental.IncrementalProblem(inst)
    completable: dict[tuple, bool] = {}

    def visit(s: tuple) -> bool:  # explores the whole tree of reachable partial states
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


# ------------------------------------------------------------------ formulation B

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
