"""Heuristika konstruktive "peeling" për frontin Pareto (gjerësia kundrejt t).

Ideja: gjerësia e torsos përcaktohet nga "bërthama" e saj, pra klika përfundimtare që mbetet në
fund të renditjes greedy. Për ta zvogëluar gjerësinë, një kulm i bërthamës duhet të kalojë në
prefiks (të eliminohet para torsos). Zgjedhim kulmin që shton më pak brinjë të reja (min fill-in);
kulmet "simpliciale" (fill = 0) eliminohen pa asnjë kosto.

Algoritmi:
    prefiksi = []
    përsërit:
        rendit torson (të gjitha kulmet jashtë prefiksit) me greedy  -> pika (gjerësia, |prefiksi|)
        B = klika përfundimtare e kësaj renditjeje
        shto në prefiks kulmet e B me fill minimal (të gjitha ato me fill 0, ose një me fill > 0)
Prefiksi eliminohet sipas radhës së shtimit, kështu çdo hap i jep një zgjidhje të plotë
x = [prefiksi[:t] + renditja e torsos, t].
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass, field

from .graph import MAX_TW, Graph
from .greedy import EliminationGraph, fill_in, greedy_from


@dataclass
class PeelResult:
    prefix: list[int]
    prefix_degs: list[int]
    points: list[tuple[int, int]] = field(default_factory=list)   # (gjerësia e torsos, t)
    perms: list[list[int]] = field(default_factory=list)          # permutacioni i secilës pikë
    seconds: float = 0.0


def peel(g: Graph, rule: str = "min_degree", max_batch: int = 8, rng: random.Random | None = None,
         stop_width: int = 0, log=None, time_limit: float | None = None,
         keep_perms: bool = False) -> PeelResult:
    """`rng` e bën zgjedhjen të rastësishme: barazimet në greedy dhe, kur asnjë kulm i bërthamës
    nuk ka fill 0, zgjedhja ndër tre kulmet me fill më të vogël."""
    t0 = time.time()
    eg = EliminationGraph(g)
    prefix: list[int] = []
    pdegs: list[int] = []
    res = PeelResult(prefix, pdegs)
    while eg.remaining > 1:
        if time_limit is not None and time.time() - t0 > time_limit:
            break
        work = eg.copy()
        order, degs, cl = greedy_from(work, rule, rng)
        width = max(degs)
        feasible = max(pdegs, default=0) <= MAX_TW and width <= MAX_TW
        if feasible:
            res.points.append((width, len(prefix)))
            if keep_perms:
                res.perms.append(prefix + order)
        if log and len(res.points) % 25 == 1:
            log(f"  peel t={len(prefix):5d} width={width:4d} {time.time() - t0:6.1f}s")
        if width <= stop_width:
            break
        # bërthama: kulmet nga pozicioni i parë me shkallë = gjerësia deri në fund
        first = degs.index(width)
        core = order[first:]
        scored = sorted((fill_in(eg.adj, v), -eg.deg[v], v) for v in core)
        zero = [v for f, _, v in scored if f == 0]
        if zero:
            if rng is not None:
                rng.shuffle(zero)
            chosen = zero[:max_batch]
        elif rng is not None:
            chosen = [rng.choice(scored[:3])[2]]
        else:
            chosen = [scored[0][2]]
        for v in chosen:
            pdegs.append(eg.eliminate(v))
            prefix.append(v)
    res.seconds = time.time() - t0
    return res


def solution(g: Graph, prefix: list[int], t: int, rule: str = "min_degree") -> tuple[list[int], list[int]]:
    """Rindërton vektorin për pikën me prag t: prefiksi[:t] në radhë, pastaj torso me greedy."""
    eg = EliminationGraph(g)
    degs = [eg.eliminate(v) for v in prefix[:t]]
    order, d, _ = greedy_from(eg, rule, None)
    return list(prefix[:t]) + order, degs + d
