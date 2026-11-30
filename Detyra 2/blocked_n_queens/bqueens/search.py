"""Algoritmet e përgjithshme të kërkimit: BFS, DFS (të painformuara), UCS dhe A*.

Objekti i problemit duhet të ofrojë:
    initial()            -> gjendja fillestare (hashable)
    is_goal(state)       -> bool
    successors(state)    -> iterable me (gjendja_fëmijë, kostoja_e_hapit)
Heuristika është funksion gjendje -> float (math.inf do të thotë "qëllimi është i paarritshëm").
"""
from __future__ import annotations

import heapq
import itertools
import math
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Hashable

INF = math.inf
Heuristic = Callable[[Hashable], float]


@dataclass
class SearchResult:
    algorithm: str
    status: str = "no_solution"  # solved | no_solution | limit
    goal: Hashable | None = None
    path: list = field(default_factory=list)
    cost: float | None = None
    expanded: int = 0
    generated: int = 0
    pruned: int = 0  # fëmijët e hedhur sepse h = inf
    reopened: int = 0
    max_frontier: int = 0
    seconds: float = 0.0

    @property
    def solved(self) -> bool:
        return self.status == "solved"


def _path(parent: dict, s) -> list:
    out = [s]
    while parent[s] is not None:
        s = parent[s]
        out.append(s)
    out.reverse()
    return out


def _done(res: SearchResult, t0: float, parent=None, goal=None, cost=None) -> SearchResult:
    if goal is not None:
        res.status, res.goal, res.cost = "solved", goal, cost
        res.path = _path(parent, goal)
    res.seconds = time.perf_counter() - t0
    return res


# ------------------------------------------------------------------ të painformuara

def bfs(problem, limit: int | None = None) -> SearchResult:
    """Kërkim në gjerësi në graf (testi i qëllimit kur nyja gjenerohet). Optimal për kosto njësi."""
    t0, res = time.perf_counter(), SearchResult("BFS")
    s0 = problem.initial()
    parent, depth = {s0: None}, {s0: 0}
    if problem.is_goal(s0):
        return _done(res, t0, parent, s0, 0)
    frontier = deque([s0])
    while frontier:
        if limit is not None and res.expanded >= limit:
            res.status = "limit"
            break
        s = frontier.popleft()
        res.expanded += 1
        for child, cost in problem.successors(s):
            res.generated += 1
            if child in parent:
                continue
            parent[child], depth[child] = s, depth[s] + cost
            if problem.is_goal(child):
                return _done(res, t0, parent, child, depth[child])
            frontier.append(child)
        res.max_frontier = max(res.max_frontier, len(frontier))
    return _done(res, t0)


def dfs(problem, limit: int | None = None) -> SearchResult:
    """Kërkim në thellësi në graf. I plotë në hapësira të fundme, jo optimal në përgjithësi."""
    t0, res = time.perf_counter(), SearchResult("DFS")
    s0 = problem.initial()
    parent, depth = {s0: None}, {s0: 0}
    stack, closed = [s0], set()
    while stack:
        s = stack.pop()
        if s in closed:
            continue
        if problem.is_goal(s):
            return _done(res, t0, parent, s, depth[s])
        if limit is not None and res.expanded >= limit:
            res.status = "limit"
            break
        closed.add(s)
        res.expanded += 1
        children = []
        for child, cost in problem.successors(s):
            res.generated += 1
            if child not in closed and child not in parent:
                parent[child], depth[child] = s, depth[s] + cost
                children.append(child)
        stack.extend(reversed(children))  # pasardhësi i parë eksplorohet i pari
        res.max_frontier = max(res.max_frontier, len(stack))
    return _done(res, t0)


# ------------------------------------------------------------------ të informuara

def best_first(problem, h: Heuristic, name: str, limit: int | None = None) -> SearchResult:
    """Kërkim A* në graf me f = g + h.

    * Barazimet në f zgjidhen në favor të g më të madh (nyjet më të thella), pastaj FIFO.
    * Fëmijët me h = inf priten (nuk mund të arrijnë qëllimin).
    * Një nyje rihapet kur gjendet një rrugë më e lirë drejt saj, kështu A* mbetet optimal
      me çdo heuristikë të pranueshme, edhe me një që nuk është konsistente.
    """
    t0, res = time.perf_counter(), SearchResult(name)
    s0 = problem.initial()
    hcache: dict = {}

    def hval(s):
        v = hcache.get(s)
        if v is None:
            v = hcache[s] = h(s)
        return v

    if hval(s0) == INF:
        res.pruned = 1
        return _done(res, t0)
    tie = itertools.count()
    g, parent = {s0: 0}, {s0: None}
    heap = [(hval(s0), 0, next(tie), s0)]
    closed: set = set()
    while heap:
        _, neg_g, _, s = heapq.heappop(heap)
        if -neg_g != g[s] or s in closed:  # element i vjetëruar në radhë
            continue
        if problem.is_goal(s):
            return _done(res, t0, parent, s, g[s])
        if limit is not None and res.expanded >= limit:
            res.status = "limit"
            break
        closed.add(s)
        res.expanded += 1
        for child, cost in problem.successors(s):
            res.generated += 1
            ng = g[s] + cost
            if child in g and ng >= g[child]:
                continue
            hc = hval(child)
            if hc == INF:
                res.pruned += 1
                continue
            if child in closed:
                closed.discard(child)
                res.reopened += 1
            g[child], parent[child] = ng, s
            heapq.heappush(heap, (ng + hc, -ng, next(tie), child))
        res.max_frontier = max(res.max_frontier, len(heap))
    return _done(res, t0)


def ucs(problem, limit: int | None = None) -> SearchResult:
    return best_first(problem, lambda s: 0, "UCS", limit)


def astar(problem, h: Heuristic, h_name: str = "h", limit: int | None = None) -> SearchResult:
    return best_first(problem, h, f"A*[{h_name}]", limit)
