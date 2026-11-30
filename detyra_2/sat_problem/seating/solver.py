"""Zgjidhës SAT i thjeshtë CDCL (Conflict-Driven Clause Learning), vetëm me librarinë standarde.

Përmban: dy literale të vëzhguara (two watched literals), mësimin e klauzolave me 1-UIP,
minimizimin e klauzolës së mësuar, heuristikën VSIDS, ruajtjen e fazës (phase saving),
rifillimet Luby dhe fshirjen periodike të klauzolave të mësuara.

Literalet janë numra të plotë si në DIMACS: v > 0 është variabla e vërtetë, -v e mohuar.
Kthen (True, modeli) / (False, None) / (None, None) kur mbaron kufiri i konflikteve.
"""
from __future__ import annotations

import heapq
import time


def luby(i: int) -> int:
    k = 1
    while (1 << k) - 1 < i:
        k += 1
    while True:
        if i == (1 << k) - 1:
            return 1 << (k - 1)
        i -= (1 << (k - 1)) - 1
        k = 1
        while (1 << k) - 1 < i:
            k += 1


class Solver:
    def __init__(self, num_vars: int, clauses: list[list[int]]):
        self.n = num_vars
        self.value = [0] * (num_vars + 1)            # 1 = e vërtetë, -1 = e rreme, 0 = e pacaktuar
        self.level = [0] * (num_vars + 1)
        self.reason: list[list[int] | None] = [None] * (num_vars + 1)
        self.activity = [0.0] * (num_vars + 1)
        self.phase = [-1] * (num_vars + 1)           # fillimisht provo vlerën false
        self.watches: dict[int, list[list[int]]] = {}
        for v in range(1, num_vars + 1):
            self.watches[v] = []
            self.watches[-v] = []
        self.trail: list[int] = []
        self.trail_lim: list[int] = []
        self.qhead = 0
        self.learnts: list[list[int]] = []
        self.var_inc = 1.0
        self.heap = [(0.0, v) for v in range(1, num_vars + 1)]
        heapq.heapify(self.heap)
        self.stats = {"decisions": 0, "propagations": 0, "conflicts": 0, "learned": 0, "restarts": 0}
        self.ok = True
        for c in clauses:
            if not self._add_clause(list(dict.fromkeys(c))):
                self.ok = False
                break

    # ---------------------------------------------------------------- bazat
    def val(self, lit: int) -> int:
        v = self.value[abs(lit)]
        return v if lit > 0 else -v

    def _add_clause(self, c: list[int]) -> bool:
        if any(-l in c for l in c):
            return True                                   # tautologji
        c = [l for l in c if self.val(l) != -1]
        if any(self.val(l) == 1 for l in c):
            return True
        if not c:
            return False
        if len(c) == 1:
            self._assign(c[0], None)
            return self._propagate() is None
        self.watches[-c[0]].append(c)
        self.watches[-c[1]].append(c)
        return True

    def _assign(self, lit: int, reason) -> None:
        v = abs(lit)
        self.value[v] = 1 if lit > 0 else -1
        self.level[v] = len(self.trail_lim)
        self.reason[v] = reason
        self.trail.append(lit)

    def _propagate(self):
        """Propagimi njësi. watches[-l] mban klauzolat ku l vëzhgohet; vizitohen kur l bëhet false."""
        value, watches, trail = self.value, self.watches, self.trail
        while self.qhead < len(trail):
            p = trail[self.qhead]          # p u bë true, pra -p u bë false
            self.qhead += 1
            self.stats["propagations"] += 1
            ws = watches[p]
            i = j = 0
            false_lit = -p
            while i < len(ws):
                c = ws[i]
                i += 1
                if c[0] == false_lit:
                    c[0], c[1] = c[1], false_lit
                first = c[0]
                fv = value[abs(first)]
                if (fv if first > 0 else -fv) == 1:
                    ws[j] = c
                    j += 1
                    continue
                for k in range(2, len(c)):
                    l = c[k]
                    lv = value[abs(l)]
                    if (lv if l > 0 else -lv) != -1:
                        c[1], c[k] = l, false_lit
                        watches[-l].append(c)
                        break
                else:
                    ws[j] = c
                    j += 1
                    if (fv if first > 0 else -fv) == -1:
                        while i < len(ws):
                            ws[j] = ws[i]
                            i += 1
                            j += 1
                        del ws[j:]
                        self.qhead = len(trail)
                        return c
                    self._assign(first, c)
            del ws[j:]
        return None

    # ---------------------------------------------------------------- VSIDS
    def _bump(self, v: int) -> None:
        self.activity[v] += self.var_inc
        if self.activity[v] > 1e100:
            for u in range(1, self.n + 1):
                self.activity[u] *= 1e-100
            self.var_inc *= 1e-100
            self.heap = [(-self.activity[u], u) for u in range(1, self.n + 1) if self.value[u] == 0]
            heapq.heapify(self.heap)
            return
        if self.value[v] == 0:
            heapq.heappush(self.heap, (-self.activity[v], v))

    def _pick(self) -> int:
        heap, value, act = self.heap, self.value, self.activity
        while heap:
            a, v = heapq.heappop(heap)
            if value[v] == 0 and -a == act[v]:
                return v
        for v in range(1, self.n + 1):                 # rezervë (s'duhet të ndodhë zakonisht)
            if value[v] == 0:
                return v
        return 0

    # ---------------------------------------------------------------- analiza
    def _analyze(self, confl: list[int]) -> tuple[list[int], int]:
        seen = set()
        learnt = [0]
        counter = 0
        p = None
        idx = len(self.trail) - 1
        cur = len(self.trail_lim)
        while True:
            for q in confl:
                if p is not None and q == p:
                    continue
                v = abs(q)
                if v not in seen and self.level[v] > 0:
                    seen.add(v)
                    self._bump(v)
                    if self.level[v] == cur:
                        counter += 1
                    else:
                        learnt.append(q)
            while abs(self.trail[idx]) not in seen:
                idx -= 1
            p = self.trail[idx]
            idx -= 1
            confl = self.reason[abs(p)]
            seen.discard(abs(p))
            counter -= 1
            if counter == 0:
                break
        learnt[0] = -p
        # Minimizim: hiq literalet që nënkuptohen nga të tjerat në klauzolë (kontroll lokal).
        in_learnt = {abs(l) for l in learnt}
        keep = [learnt[0]]
        for l in learnt[1:]:
            r = self.reason[abs(l)]
            if r is None or any(abs(q) not in in_learnt and self.level[abs(q)] > 0 for q in r if q != -l):
                keep.append(l)
        learnt = keep
        if len(learnt) == 1:
            return learnt, 0
        mi = max(range(1, len(learnt)), key=lambda i: self.level[abs(learnt[i])])
        learnt[1], learnt[mi] = learnt[mi], learnt[1]
        return learnt, self.level[abs(learnt[1])]

    def _backtrack(self, lvl: int) -> None:
        if len(self.trail_lim) <= lvl:
            return
        stop = self.trail_lim[lvl]
        for lit in self.trail[stop:]:
            v = abs(lit)
            self.phase[v] = self.value[v]
            self.value[v] = 0
            self.reason[v] = None
            heapq.heappush(self.heap, (-self.activity[v], v))
        del self.trail[stop:]
        del self.trail_lim[lvl:]
        self.qhead = len(self.trail)

    def _reduce_db(self) -> None:
        """Mbaj gjysmën e klauzolave të mësuara: ato të shkurtra dhe ato që janë arsye aktive."""
        locked = {id(self.reason[abs(c[0])]) for c in self.learnts
                  if self.value[abs(c[0])] != 0 and self.reason[abs(c[0])] is c}
        self.learnts.sort(key=len)
        half = len(self.learnts) // 2
        keep, drop = [], set()
        for i, c in enumerate(self.learnts):
            if i < half or len(c) <= 2 or id(c) in locked:
                keep.append(c)
            else:
                drop.add(id(c))
        if not drop:
            return
        for lit in self.watches:
            ws = self.watches[lit]
            if ws:
                self.watches[lit] = [c for c in ws if id(c) not in drop]
        self.learnts = keep

    # ---------------------------------------------------------------- kryesorja
    def solve(self, max_conflicts: int | None = None, time_limit: float | None = None):
        if not self.ok:
            return False, None
        if self._propagate() is not None:
            return False, None
        start = time.time()
        restart_i = 1
        budget = 100 * luby(restart_i)
        since_restart = 0
        max_learnts = max(2000, self.n // 2)
        while True:
            confl = self._propagate()
            if confl is not None:
                self.stats["conflicts"] += 1
                since_restart += 1
                if not self.trail_lim:
                    return False, None
                learnt, bt = self._analyze(confl)
                self._backtrack(bt)
                if len(learnt) == 1:
                    self._assign(learnt[0], None)
                else:
                    self.watches[-learnt[0]].append(learnt)
                    self.watches[-learnt[1]].append(learnt)
                    self.learnts.append(learnt)
                    self.stats["learned"] += 1
                    self._assign(learnt[0], learnt)
                self.var_inc /= 0.95
                if max_conflicts is not None and self.stats["conflicts"] >= max_conflicts:
                    return None, None
                if time_limit is not None and time.time() - start > time_limit:
                    return None, None
            else:
                if since_restart >= budget:
                    self.stats["restarts"] += 1
                    restart_i += 1
                    budget = 100 * luby(restart_i)
                    since_restart = 0
                    self._backtrack(0)
                    if len(self.learnts) > max_learnts:
                        self._reduce_db()
                        max_learnts = int(max_learnts * 1.1)
                    continue
                v = self._pick()
                if v == 0:
                    model = [v if self.value[v] == 1 else -v for v in range(1, self.n + 1)]
                    return True, model
                self.stats["decisions"] += 1
                self.trail_lim.append(len(self.trail))
                self._assign(v if self.phase[v] == 1 else -v, None)


def solve(num_vars: int, clauses: list[list[int]], **kw):
    s = Solver(num_vars, clauses)
    sat, model = s.solve(**kw)
    return sat, model, s.stats


def check_model(clauses: list[list[int]], model: list[int]) -> bool:
    true = set(model)
    return all(any(l in true for l in c) for c in clauses)
