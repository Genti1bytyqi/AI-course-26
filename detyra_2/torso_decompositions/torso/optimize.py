"""Optimizuesi i plotë: ndërtimi i zgjidhjeve + kërkimi lokal (SA) + zgjedhja e 20 vektorëve.

Faza 1 (konstruktive, paralelisht):
    * GRASP: renditje greedy (min-degree / min-fill) me barazime të rastësishme -> pika me t = 0
    * peeling (deterministik dhe i rastësishëm) -> pika për gjithë frontin
    * lustrim: torsoja e pikave të zgjedhura rirenditet me min-fill
Faza 2 (kërkimi lokal, raunde të përsëritura deri në fund të kohës):
    * për çdo pikë (w, t) të 20 më të mirave: SA me qëllimin "zvogëlo t me gjerësi <= w"
    * për çdo boshllëk ndërmjet dy pikave fqinje: SA për një gjerësi të ndërmjetme
    * SA për gjerësinë me t = 0
Çdo permutacion i gjetur hyn në "pishinë" (pool) me të gjitha pikat e shkallëzimit të tij.
Në fund (dhe pas çdo raundi) zgjidhen 20 pikat me HV maksimal dhe shkruhet skedari i dorëzimit.
"""
from __future__ import annotations

import json
import os
import random
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from .graph import MAX_TW, Graph, elimination_degrees, fitness, staircase
from .greedy import EliminationGraph, greedy_from, greedy_order
from .local_search import TargetCost, WidthCost, simulated_annealing
from .pareto import best_subset, hypervolume, nondominated
from .peel import peel
from .bounds import width_lower_bound

PROBLEM_IDS = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}
CHALLENGE_ID = "spoc-3-torso-decompositions"

# ---------------------------------------------------------------------------- pishina e zgjidhjeve


class Pool:
    """Për çdo gjerësi w ruan t-në më të vogël të gjetur dhe permutacionin që e jep."""

    def __init__(self, g: Graph):
        self.g = g
        self.n = g.n
        self.best: dict[int, tuple[int, tuple]] = {}

    def add(self, perm, degs=None) -> int:
        """Shton të gjitha pikat e shkallëzimit të permutacionit. Kthen sa pika u përmirësuan."""
        if degs is None:
            degs = elimination_degrees(self.g, perm)
        if len(degs) < self.n or max(degs) > MAX_TW:
            return 0                                   # e pavlefshme (shkallë > 500)
        perm = tuple(perm)
        gained = 0
        for w, t in staircase(degs):
            cur = self.best.get(w)
            if cur is None or t < cur[0]:
                self.best[w] = (t, perm)
                gained += 1
        return gained

    def points(self):
        return nondominated((w, t) for w, (t, _) in self.best.items())

    def select(self, k: int = 20):
        return best_subset(self.points(), k, (self.n, self.n))

    def hv(self, k: int = 20) -> float:
        return hypervolume(self.select(k), (self.n, self.n))

    def vector(self, w: int) -> list[int]:
        t, perm = self.best[w]
        return list(perm) + [t]

    # ------------------------------------------------------------------ ruajtja
    def save(self, path: Path) -> None:
        pts = self.points()
        perms: dict[tuple, int] = {}
        items = []
        for w, t in pts:
            perm = self.best[w][1]
            if perm not in perms:
                perms[perm] = len(perms)
            items.append([w, t, perms[perm]])
        data = {"n": self.n, "points": items, "perms": [list(p) for p in perms]}
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data))
        os.replace(tmp, path)

    def load(self, path: Path) -> None:
        data = json.loads(path.read_text())
        perms = [tuple(p) for p in data["perms"]]
        for w, t, i in data["points"]:
            cur = self.best.get(w)
            if cur is None or t < cur[0]:
                self.best[w] = (t, perms[i])


def write_submission(pool: Pool, problem: str, path: Path, k: int = 20) -> list[list[int]]:
    """Skedari JSON në formatin e ESA-s (si `create_submission` i submission_helper.py)."""
    xs = [pool.vector(w) for w, t in pool.select(k)]
    d = {"decisionVector": xs, "problem": PROBLEM_IDS[problem], "challenge": CHALLENGE_ID,
         "name": f"torso {problem}", "description": "peeling + simulated annealing (local search)"}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps([d]))
    os.replace(tmp, path)
    return xs


# ---------------------------------------------------------------------------- detyrat e punëtorëve

_G: Graph | None = None


def _init_worker(graph_path: str) -> None:
    global _G
    _G = Graph.load(graph_path)


def _task(kind: str, args: dict):
    """Ekzekutohet në një proces punëtor. Kthen listë permutacionesh (me shkallët)."""
    g = _G
    seed = args.get("seed", 0)
    rng = random.Random(seed)
    out = []
    t0 = time.time()
    if kind == "grasp":
        for _ in range(args["runs"]):
            o, d = greedy_order(g, args["rule"], rng)
            out.append((o, d))
        out.sort(key=lambda od: max(od[1]))
        out = out[:3]
        info = f"grasp {args['rule']} best width {max(out[0][1])}"
    elif kind == "peel":
        r = peel(g, args["rule"], rng=rng if args.get("random") else None,
                 max_batch=args.get("batch", 8), keep_perms=True,
                 time_limit=args.get("time_limit"))
        best: dict[int, tuple[int, list]] = {}
        for (w, t), p in zip(r.points, r.perms):
            if w not in best or t < best[w][0]:
                best[w] = (t, p)
        out = [(p, None) for _, p in best.values()]
        info = f"peel {args['rule']} random={args.get('random', False)} points={len(r.points)}"
    elif kind == "polish":
        # rirendit torson (pozicionet t..n-1) me min-fill
        perm, t = args["perm"], args["t"]
        eg = EliminationGraph(g)
        degs = [eg.eliminate(v) for v in perm[:t]]
        o, d, _ = greedy_from(eg, "min_fill", rng)
        out = [(list(perm[:t]) + o, degs + d)]
        info = f"polish t={t} width {max(d)}"
    elif kind == "sa_width":
        res = simulated_annealing(g, args["perm"], WidthCost(g.n), args["seconds"], seed,
                                  t_start=args.get("t_start", 1.0), t_end=0.05)
        out = [(res.perm, res.degs)]
        info = f"sa_width {res.cost} it={res.iterations}"
    elif kind == "sa_target":
        res = simulated_annealing(g, args["perm"], TargetCost(g.n, args["w"]), args["seconds"], seed,
                                  t_start=args.get("t_start", 1.0), t_end=0.05)
        out = [(res.perm, res.degs)]
        info = f"sa_target w={args['w']} -> t={res.cost[0]} it={res.iterations}"
    else:
        raise ValueError(kind)
    return out, info, time.time() - t0


# ---------------------------------------------------------------------------- drejtuesi

class Runner:
    def __init__(self, problem: str, data_dir: Path, out_dir: Path, workers: int, log_path: Path | None):
        self.problem = problem
        self.graph_path = str(data_dir / f"{problem}.gr")
        self.g = Graph.load(self.graph_path)
        self.pool = Pool(self.g)
        self.out_dir = out_dir
        self.workers = workers
        self.pool_path = out_dir / f"{problem}_pool.json"
        self.sub_path = out_dir / f"submission_{problem}.json"
        self.log_file = open(log_path, "a") if log_path else None
        self.history: list[tuple[float, float]] = []
        self.t0 = time.time()
        if self.pool_path.exists():
            self.pool.load(self.pool_path)
        self.lower_bound = width_lower_bound(self.g)

    def log(self, msg: str) -> None:
        line = f"[{self.problem} {time.time() - self.t0:8.1f}s] {msg}"
        print(line, flush=True)
        if self.log_file:
            self.log_file.write(line + "\n")
            self.log_file.flush()

    def checkpoint(self, tag: str) -> None:
        hv = self.pool.hv()
        self.history.append((round(time.time() - self.t0, 1), hv))
        self.pool.save(self.pool_path)
        write_submission(self.pool, self.problem, self.sub_path)
        sel = self.pool.select()
        if tag == "after construction":
            self.log(f"lower bound for the width at t = 0: {self.lower_bound}")
        self.log(f"{tag}: HV20 = {hv:,.0f}  score = {-hv:,.0f}  t=0 width = "
                 f"{self.pool.best and min((w for w, (t, _) in self.pool.best.items() if t == 0), default=None)}"
                 f"  points = {sel}")

    def run_batch(self, ex, tasks) -> None:
        futs = {ex.submit(_task, kind, args): (kind, args) for kind, args in tasks}
        for f in as_completed(futs):
            try:
                out, info, secs = f.result()
            except Exception as e:                      # një detyrë e dështuar nuk e ndal punën
                self.log(f"task failed: {futs[f][0]}: {e!r}")
                continue
            gained = sum(self.pool.add(p, d) for p, d in out)
            self.log(f"{info} ({secs:.0f}s) new points: {gained}")

    def construct(self, ex) -> None:
        heavy = self.g.n > 2000 or len(self.g.edges) > 100000      # vetëm hard
        rules = ["min_degree"] if heavy else ["min_degree", "min_fill"]
        tasks = []
        for r in rules:
            runs = 20 if r == "min_fill" and len(self.g.edges) > 5000 else 60
            for s in range(self.workers):
                tasks.append(("grasp", {"rule": r, "runs": max(2, runs // self.workers), "seed": 100 + s}))
        tasks.append(("peel", {"rule": "min_degree", "time_limit": 900}))
        if len(self.g.edges) <= 5000:          # peeling me min-fill është shumë i ngadaltë në grafe më të dendur
            tasks.append(("peel", {"rule": "min_fill", "time_limit": 900}))
        for s in range(max(2, self.workers)):
            tasks.append(("peel", {"rule": "min_degree", "random": True, "seed": 200 + s,
                                   "batch": 1 + s % 8, "time_limit": 900}))
        self.run_batch(ex, tasks)
        self.checkpoint("after construction")
        # lustrimi i torsos me min-fill për pikat e zgjedhura
        tasks = [("polish", {"perm": self.pool.best[w][1], "t": t, "seed": i})
                 for i, (w, t) in enumerate(self.pool.select())]
        self.run_batch(ex, tasks)
        self.checkpoint("after polish")

    def improve_round(self, ex, slice_s: float, rnd: int) -> None:
        sel = self.pool.select()
        tasks = []
        rng = random.Random(rnd)
        for i, (w, t) in enumerate(sel):
            if t > 0:
                tasks.append(("sa_target", {"perm": self.pool.best[w][1], "w": w, "seconds": slice_s,
                                            "seed": rnd * 1000 + i}))
        # boshllëqet: gjerësi e ndërmjetme, nisur nga pika me gjerësi më të vogël
        for (w1, t1), (w2, t2) in zip(sel, sel[1:]):
            if w2 - w1 >= 2:
                wm = rng.randint(w1 + 1, w2 - 1)
                tasks.append(("sa_target", {"perm": self.pool.best[w1][1], "w": wm, "seconds": slice_s,
                                            "seed": rnd * 1000 + 500 + w1}))
        w0 = min((w for w, (t, _) in self.pool.best.items() if t == 0), default=None)
        # gjerësia me t = 0 vlen ~n pikë HV për njësi; nuk ka kuptim nëse është arritur kufiri i poshtëm
        if w0 is not None and w0 > self.lower_bound:
            for s in range(max(2, self.workers)):
                tasks.append(("sa_width", {"perm": self.pool.best[w0][1], "seconds": 2 * slice_s,
                                           "seed": rnd * 1000 + 900 + s}))
        self.run_batch(ex, tasks)
        self.checkpoint(f"round {rnd}")

    def run(self, hours: float, slice_s: float, skip_construct: bool = False) -> None:
        deadline = self.t0 + hours * 3600
        with ProcessPoolExecutor(self.workers, initializer=_init_worker,
                                 initargs=(self.graph_path,)) as ex:
            if not skip_construct:
                self.construct(ex)
            rnd = 1
            while time.time() + slice_s < deadline:
                self.improve_round(ex, slice_s, rnd)
                rnd += 1
        self.final_check()

    def final_check(self) -> None:
        """Kontroll i pavarur i 20 vektorëve: fitnesi rillogaritet nga e para."""
        xs = json.loads(self.sub_path.read_text())[0]["decisionVector"]
        pts = [tuple(fitness(self.g, x)) for x in xs]
        hv = hypervolume(pts, (self.g.n, self.g.n))
        self.log(f"FINAL: {len(xs)} vectors, recomputed points {sorted(pts)}")
        self.log(f"FINAL: HV = {hv:,.0f}   leaderboard score = {-hv:,.0f}")
