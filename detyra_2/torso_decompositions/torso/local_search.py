"""Kërkimi lokal (Simulated Annealing) mbi renditjen e eliminimit.

Gjendja   : një permutacion i kulmeve (renditja e eliminimit).
Fqinjësia : lëvizja "insert": një kulm hiqet nga pozicioni i dhe futet në pozicionin j.
            Lëvizjet zgjidhen kryesisht rreth kulmeve "kritike" (ato që e japin gjerësinë)
            dhe nga klika përfundimtare drejt pjesës para saj.
Kostoja   : varet nga qëllimi (shih `WidthCost` dhe `TargetCost`).

Dy përshpejtime, të dyja të sakta (nuk e ndryshojnë rezultatin):
1. Fotografi (snapshot) të grafit çdo K hapa. Kur permutacioni ndryshon nga pozicioni a e tutje,
   eliminimi para a mbetet i njëjtë, kështu rillogaritim vetëm nga fotografia e fundit para a.
   Numrat e plotë në Python janë të pandryshueshëm, prandaj fotografia është kopje e listës
   së referencave (e lirë).
2. Klika përfundimtare: sapo kulmet e mbetura formojnë klikë (Σ shkallëve = r(r − 1)), shkallët
   e mbetura janë r − 1, r − 2, ..., 0 në çdo renditje, pa i eliminuar. Kjo është pjesa më e
   shtrenjtë e eliminimit në grafet e dendur. Lëvizjet brenda klikës nuk ndryshojnë asgjë.
Gjithashtu vlerësimi ndërpritet herët (early abort) sapo dihet që kandidati do të refuzohet.
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field

from .graph import MAX_TW, Graph


class Abort(Exception):
    pass


# ---------------------------------------------------------------------------- kostot

class WidthCost:
    """Minimizon gjerësinë e të gjithë permutacionit (t = 0).

    kostoja = (gjerësia, Σ_i 4^(d_i − gjerësia))
    Pjesa e dytë numëron pozicionet që e arrijnë gjerësinë (peshë 1) dhe ato që janë afër saj
    (peshë 1/4, 1/16, ...). Kjo i jep kërkimit "drejtim" brenda pllajave me gjerësi të njëjtë:
    kur pozicionet me gjerësinë maksimale zhduken, gjerësia zvogëlohet.
    """
    name = "width"

    def __init__(self, n: int):
        self.n = n

    def value(self, degs: list[int]) -> tuple:
        w = max(degs)
        s = 0.0
        for d in degs:
            if d >= w - 6:
                s += 0.25 ** (w - d)
        return (w, round(s, 6))

    def scalar(self, c: tuple) -> float:
        return c[0] * 1e9 + c[1]           # gjerësia peshon më shumë se çdo numërues

    def bound(self, cur: tuple) -> tuple:
        """(cap, w, tmax): kandidati refuzohet sapo një shkallë > cap, ose > w në pozicion >= tmax."""
        return (cur[0], None, None)

    def critical(self, degs: list[int], cur: tuple) -> list[int]:
        return [i for i, d in enumerate(degs) if d == cur[0]]


class TargetCost:
    """Për një gjerësi të synuar w: minimizon pragun t, pra t = 1 + pozicioni i fundit me shkallë > w.

    kostoja = (t, numri i pozicioneve me shkallë > w)
    Të gjitha shkallët duhet të jenë <= 500 (kufiri i sfidës).
    """
    name = "target"

    def __init__(self, n: int, w: int):
        self.n = n
        self.w = w

    def value(self, degs: list[int]) -> tuple:
        last = -1
        cnt = 0
        for i, d in enumerate(degs):
            if d > self.w:
                last = i
                cnt += 1
        return (last + 1, cnt)

    def scalar(self, c: tuple) -> float:
        return c[0] * 1e6 + c[1]

    def bound(self, cur: tuple) -> tuple:
        # një shkallë > w në pozicionin >= t aktual do ta rriste t: refuzohet menjëherë
        return (MAX_TW, self.w, cur[0])

    def critical(self, degs: list[int], cur: tuple) -> list[int]:
        t = cur[0]
        return [t - 1] if t > 0 else []


# ---------------------------------------------------------------------------- eliminimi me fotografi

def replay(g: Graph, perm: list[int], start: int, snap, K: int, bound: tuple | None):
    """Eliminon perm[start:] duke filluar nga fotografia `snap` = (adj, deg, shuma e shkallëve).

    `bound` = (cap, w, tmax) ose None: ndërpritet (Abort) sapo një shkallë > cap, ose një shkallë
    > w në një pozicion >= tmax. `start` duhet të jetë shumëfish i K. Kthen (shkallët e perm[start:], fotografitë e reja për
    blloqet start/K, start/K + 1, ..., pozicioni ku fillon klika përfundimtare).
    """
    n = g.n
    if snap is None:
        adj, deg, total = list(g.adj), list(g.degree), sum(g.degree)
    else:
        adj, deg, total = list(snap[0]), list(snap[1]), snap[2]
    cap, w, tmax = bound if bound is not None else (None, None, None)
    if cap is None:
        cap = 1 << 30
    if w is None:
        w, tmax = 1 << 30, n
    degs: list[int] = []
    snaps = []
    for i in range(start, n):
        r = n - i                                   # kulmet e mbetura para këtij hapi
        if total == r * (r - 1):                    # të mbeturat janë klikë
            degs.extend(range(r - 1, -1, -1))
            # shkalla w + 1 (e fundit që e shkel w) bie në pozicionin n − 2 − w
            if r - 1 > cap or (r - 1 > w and n - 2 - w >= tmax):
                raise Abort
            return degs, snaps, i
        if i % K == 0:
            snaps.append((list(adj), list(deg), total))
        v = perm[i]
        nb = adj[v]
        d = deg[v]
        if d > cap or (d > w and i >= tmax):
            raise Abort
        vbit = 1 << v
        x = nb
        while x:
            low = x & -x
            u = low.bit_length() - 1
            new = (adj[u] | nb) & ~(low | vbit)
            adj[u] = new
            nd = new.bit_count()
            total += nd - deg[u]
            deg[u] = nd
            x ^= low
        adj[v] = 0
        total -= d
        deg[v] = 0
        degs.append(d)
    return degs, snaps, n


class OrderingState:
    """Permutacioni aktual me shkallët e eliminimit dhe fotografitë e grafit."""

    def __init__(self, g: Graph, perm: list[int], K: int = 32):
        self.g = g
        self.n = g.n
        self.K = K
        self.perm = list(perm)
        self.degs, self.snaps, self.clique = replay(g, self.perm, 0, None, K, None)

    def try_move(self, i: int, j: int, bound: tuple | None):
        """Kandidati: kulmi në pozicionin i futet në pozicionin j."""
        perm = self.perm[:]
        v = perm.pop(i)
        perm.insert(j, v)
        a = min(i, j)
        if a >= self.clique:                        # brenda klikës: asgjë nuk ndryshon
            return perm, self.degs, None, None, self.clique
        block = a // self.K
        snap = self.snaps[block] if block else None
        tail, snaps, clique = replay(self.g, perm, block * self.K, snap, self.K, bound)
        degs = self.degs[: block * self.K] + tail
        return perm, degs, block, snaps, clique

    def accept(self, perm, degs, block, snaps, clique):
        self.perm = perm
        self.degs = degs
        if block is not None:
            self.snaps = self.snaps[:block] + snaps
            self.clique = clique


# ---------------------------------------------------------------------------- SA

@dataclass
class SAResult:
    perm: list[int]
    degs: list[int]
    cost: tuple
    iterations: int = 0
    accepted: int = 0
    improved: int = 0
    seconds: float = 0.0
    history: list = field(default_factory=list)   # (koha, iteracioni, kostoja) sa herë përmirësohet


def _near(i: int, n: int, scale: float, rng: random.Random) -> int:
    span = max(1, int(abs(rng.gauss(0, scale))))
    return min(n - 1, max(0, i + rng.choice((-1, 1)) * rng.randint(1, span)))


def propose(state: OrderingState, crit: list[int], rng: random.Random) -> tuple[int, int]:
    """Zgjedh një lëvizje insert (i -> j)."""
    n = state.n
    c = state.clique
    r = rng.random()
    if crit and r < 0.45:
        i = rng.choice(crit)
        if rng.random() < 0.5:
            return i, _near(i, n, n / 30, rng)       # lëviz kulmin kritik pak para/pas
        return _near(i, n, n / 30, rng), i           # sill një kulm afër në vend të tij
    if c < n and r < 0.75:
        # nxirr një kulm nga klika përfundimtare dhe vendose para saj
        i = rng.randrange(c, n)
        j = rng.randrange(max(0, c - int(abs(rng.gauss(0, n / 10))) - 1), c)
        return i, j
    i = rng.randrange(n)
    if r < 0.95:
        return i, _near(i, n, n / 50, rng)
    return i, rng.randrange(n)


def simulated_annealing(g: Graph, perm: list[int], cost, seconds: float, seed: int = 0,
                        t_start: float = 2.0, t_end: float = 0.05, max_iters: int | None = None,
                        log=None, on_improve=None) -> SAResult:
    """Simulated Annealing me ftohje gjeometrike sipas kohës.

    Temperatura matet në njësitë e komponentit të dytë të kostos: një përkeqësim me δ pranohet
    me probabilitet exp(−δ / T). Një përkeqësim i komponentit të parë (gjerësia, ose t) nuk
    pranohet kurrë, kështu gjerësia e zgjidhjes aktuale nuk rritet asnjëherë.
    """
    rng = random.Random(seed)
    state = OrderingState(g, perm)
    cur = cost.value(state.degs)
    best = (cur, state.perm[:], state.degs[:])
    res = SAResult(perm=state.perm[:], degs=state.degs[:], cost=cur)
    t0 = time.time()
    it = 0
    crit = cost.critical(state.degs, cur)
    while True:
        el = time.time() - t0
        if el >= seconds or (max_iters is not None and it >= max_iters):
            break
        frac = el / seconds if seconds > 0 else 1.0
        T = t_start * (t_end / t_start) ** frac
        it += 1
        i, j = propose(state, crit, rng)
        if i == j:
            continue
        try:
            cand = state.try_move(i, j, cost.bound(cur))
        except Abort:
            continue
        new = cost.value(cand[1])
        if new[0] > cur[0]:
            continue
        delta = -1.0 if new[0] < cur[0] else new[1] - cur[1]
        if delta <= 0 or rng.random() < math.exp(-delta / T):
            state.accept(*cand)
            res.accepted += 1
            cur = new
            crit = cost.critical(state.degs, cur)
            if cost.scalar(cur) < cost.scalar(best[0]):
                best = (cur, state.perm[:], state.degs[:])
                res.improved += 1
                res.history.append((round(time.time() - t0, 2), it, cur))
                if log:
                    log(f"  [{cost.name}] {time.time() - t0:7.1f}s it={it:7d} cost={cur}")
                if on_improve and (not res.history[:-1] or res.history[-2][2][0] != cur[0]):
                    on_improve(best[1], best[2], cur)
    res.cost, res.perm, res.degs = best
    res.iterations = it
    res.seconds = time.time() - t0
    return res
