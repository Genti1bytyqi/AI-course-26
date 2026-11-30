"""Eksperimentet e raportit. Shkruan skedarë CSV dhe results/summary.md.

Eksperimenti 1 - Formulimi A: BFS, DFS, UCS dhe A* me secilën heuristikë.
Eksperimenti 2 - Formulimi B: riparimi me A* me numër minimal lëvizjesh, kostoja optimale sipas heuristikës.
Eksperimenti 3 - Kontrolli i saktë i pranueshmërisë së secilës heuristikë në tabela të vogla.
"""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

from . import admissibility, incremental, repair
from .instance import generate, violations
from .search import astar, bfs, dfs, ucs

RESULTS = Path("results")


def _incremental_algorithms():
    yield "BFS", lambda p, lim: bfs(p, lim)
    yield "DFS", lambda p, lim: dfs(p, lim)
    yield "UCS", lambda p, lim: ucs(p, lim)
    for name, (fn, _) in incremental.HEURISTICS.items():
        yield f"A*[{name}]", (lambda f, nm: lambda p, lim: astar(p, lambda s: f(p, s), nm, lim))(fn, name)


def _check(inst, res):
    if res.solved:
        cols = res.goal
        assert not violations(inst, cols), (inst.name, res.algorithm, violations(inst, cols))


def experiment_incremental(sizes, densities, seeds, limit) -> list[dict]:
    rows = []
    for n in sizes:
        for d in densities:
            for planted in (True, False):
                for seed in seeds:
                    inst = generate(n, d, seed, planted)
                    for alg, run in _incremental_algorithms():
                        res = run(incremental.IncrementalProblem(inst), limit)
                        _check(inst, res)
                        rows.append(dict(
                            n=n, density=d, planted=planted, seed=seed, instance=inst.name,
                            algorithm=alg, status=res.status, expanded=res.expanded,
                            generated=res.generated, pruned=res.pruned,
                            max_frontier=res.max_frontier, seconds=round(res.seconds, 5),
                        ))
    return rows


def experiment_repair(sizes, density, seeds, limit) -> list[dict]:
    rows = []
    for n in sizes:
        for seed in seeds:
            inst = generate(n, density, seed, planted=True)
            start = repair.random_start(inst, seed + 1000)
            for name, (fn, adm) in repair.HEURISTICS.items():
                p = repair.RepairProblem(inst, start)
                res = astar(p, lambda s, f=fn, q=p: f(q, s), name, limit)
                _check(inst, res)
                rows.append(dict(
                    n=n, density=density, seed=seed, instance=inst.name, heuristic=name,
                    admissible=adm, h_start=fn(p, start), status=res.status, cost=res.cost,
                    expanded=res.expanded, generated=res.generated, reopened=res.reopened,
                    max_frontier=res.max_frontier, seconds=round(res.seconds, 5),
                ))
    return rows


def experiment_exact(sizes, density, seeds):
    inc, rep = [], []
    for n in sizes:
        for seed in seeds:
            for planted in (True, False):
                inst = generate(n, density, seed, planted)
                inc.append(admissibility.check_incremental(inst))
                if planted:
                    rep.append(admissibility.check_repair(inst))
    return admissibility.merge(inc), admissibility.merge(rep)


# ------------------------------------------------------------------ raportimi

def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _mean(xs):
    return statistics.fmean(xs) if xs else float("nan")


def _table(header: list[str], body: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(x) for x in row) + " |" for row in body]
    return "\n".join(out)


def summarize_incremental(rows: list[dict]) -> str:
    parts = []
    algs = list(dict.fromkeys(r["algorithm"] for r in rows))
    by = defaultdict(list)
    for r in rows:
        by[r["algorithm"]].append(r)
    body = []
    for a in algs:
        rs = by[a]
        solved = sum(r["status"] == "solved" for r in rs)
        proved = sum(r["status"] == "no_solution" for r in rs)
        limit = sum(r["status"] == "limit" for r in rs)
        body.append([
            a, len(rs), solved, proved, limit,
            f"{_mean([r['expanded'] for r in rs]):,.0f}",
            f"{statistics.median([r['expanded'] for r in rs]):,.0f}",
            f"{_mean([r['seconds'] for r in rs]) * 1000:,.1f}",
        ])
    parts.append(_table(
        ["algorithm", "runs", "solved", "proved unsolvable", "hit limit",
         "mean expanded", "median expanded", "mean ms"], body))

    # nyjet e zgjeruara sipas madhësisë së tabelës, vetëm ekzekutimet që përfunduan
    sizes = sorted({r["n"] for r in rows})
    body = []
    for a in algs:
        line = [a]
        for n in sizes:
            rs = [r for r in by[a] if r["n"] == n]
            done = [r for r in rs if r["status"] != "limit"]
            cell = f"{_mean([r['expanded'] for r in done]):,.0f}" if done else "-"
            if len(done) < len(rs):
                cell += f" ({len(rs) - len(done)} lim)"
            line.append(cell)
        body.append(line)
    parts.append("Mean expanded nodes per board size (runs that finished; `lim` = runs stopped at the node limit):\n\n"
                 + _table(["algorithm"] + [f"N={n}" for n in sizes], body))
    return "\n\n".join(parts)


def summarize_repair(rows: list[dict]) -> str:
    optimum = {}
    for r in rows:
        if r["heuristic"] == "h0_zero" and r["status"] == "solved":
            optimum[r["instance"]] = r["cost"]
    by = defaultdict(list)
    for r in rows:
        by[r["heuristic"]].append(r)
    body = []
    for h, rs in by.items():
        known = [r for r in rs if r["instance"] in optimum and r["status"] == "solved"]
        subopt = [r for r in known if r["cost"] > optimum[r["instance"]]]
        over = [r for r in rs if r["instance"] in optimum and r["h_start"] > optimum[r["instance"]]]
        body.append([
            h, "yes" if rs[0]["admissible"] else "no", len(rs),
            sum(r["status"] == "solved" for r in rs), len(known), len(subopt),
            len(over),
            f"{_mean([r['expanded'] for r in rs if r['status'] == 'solved']):,.0f}",
            f"{_mean([r['seconds'] for r in rs]) * 1000:,.1f}",
        ])
    return _table(
        ["heuristic", "admissible", "runs", "solved", "optimum known", "suboptimal cost",
         "h(start) > optimum", "mean expanded (solved)", "mean ms"], body)


def summarize_exact(checks) -> str:
    body = []
    for c in checks:
        dead = f"{c.dead_detected}/{c.dead_states}" if c.dead_states else "-"
        body.append([
            c.heuristic, "yes" if c.claimed_admissible else "no", c.states,
            c.overestimates, f"{100 * c.overestimates / c.states:.1f}%" if c.states else "-",
            f"{c.max_overestimate:.2f}" if c.overestimates else 0, f"{c.mean_ratio:.2f}", dead,
        ])
    return _table(
        ["heuristic", "claimed admissible", "states (finite h*)", "h > h*", "% over",
         "max(h - h*)", "mean h/h*", "dead ends detected"], body)


def run(quick: bool = False) -> Path:
    RESULTS.mkdir(exist_ok=True)
    if quick:
        a = experiment_incremental([6, 8], [0.15], [1], 5_000)
        b = experiment_repair([5, 6], 0.15, [1], 5_000)
        c_inc, c_rep = experiment_exact([5], 0.15, [1])
    else:
        a = experiment_incremental([6, 8, 10, 12, 16, 20, 25], [0.1, 0.2, 0.3], [1, 2, 3], 50_000)
        b = experiment_repair([5, 6, 7, 8], 0.15, [1, 2, 3, 4, 5, 6], 100_000)
        c_inc, c_rep = experiment_exact([5, 6], 0.15, [1, 2, 3, 4, 5])
    _write_csv(RESULTS / "exp1_incremental.csv", a)
    _write_csv(RESULTS / "exp2_repair.csv", b)
    md = [
        "# Benchmark summary",
        "## Experiment 1 - Formulation A (incremental), all algorithms",
        summarize_incremental(a),
        "## Experiment 2 - Formulation B (repair), A* minimum number of moves",
        summarize_repair(b),
        "## Experiment 3a - Exact check, Formulation A (all reachable states)",
        summarize_exact(c_inc),
        "## Experiment 3b - Exact check, Formulation B (whole state space)",
        summarize_exact(c_rep),
    ]
    out = RESULTS / "summary.md"
    out.write_text("\n\n".join(md) + "\n")
    return out
