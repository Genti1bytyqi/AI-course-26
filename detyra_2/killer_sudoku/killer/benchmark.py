"""Eksperimentet: krahasimi i algoritmeve dhe renditjeve në enigmat e puzzles/.

Shkruan results/benchmark.csv dhe results/summary.md.
"""
from __future__ import annotations

import csv
import glob
import os
import statistics

from .csp import solve
from .puzzle import load, violations

CONFIGS = [("bt", "static"), ("fc", "static"), ("fc", "mrv"),
           ("mac", "static"), ("mac", "mrv"), ("mac+", "static"), ("mac+", "mrv")]


def run(quick: bool = False, time_limit: float = 30) -> int:
    files = sorted(glob.glob("puzzles/*.txt"))
    if quick:
        files = [f for f in files if f.endswith("_1.txt")]
        time_limit = min(time_limit, 5)
    os.makedirs("results", exist_ok=True)
    rows = []
    for f in files:
        p = load(f)
        name = os.path.basename(f)[:-4]
        level = name.split("_")[0]
        for method, order in CONFIGS:
            r = solve(p, method, order, time_limit=time_limit)
            s = r.stats
            ok = bool(r.solutions) and not violations(p, r.solutions[0])
            rows.append({"puzzle": name, "level": level, "cages": len(p.cages), "method": method,
                         "order": order, "status": s.status, "valid": ok, "nodes": s.nodes,
                         "backtracks": s.backtracks, "time_s": round(s.time, 4)})
            print(f"{name:10s} {method:5s} {order:7s} {s.status:9s} nodes={s.nodes:>10d} "
                  f"backtracks={s.backtracks:>10d} time={s.time:7.3f}s", flush=True)
    with open("results/benchmark.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    levels = [lv for lv in ("easy", "medium", "hard") if any(r["level"] == lv for r in rows)]
    out = [f"# Rezultatet (kufiri i kohës {time_limit:g} s për enigmë)", "",
           "Mesatarja e nyjeve dhe kohës mbi enigmat e zgjidhura; `zgj.` = sa enigma u zgjidhën brenda kufirit.", ""]
    head = "| Algoritmi | Renditja | " + " | ".join(f"{lv}: zgj. | {lv}: nyje | {lv}: koha (s)" for lv in levels) + " |"
    out += [head, "|" + "---|" * (2 + 3 * len(levels))]
    for method, order in CONFIGS:
        cells = []
        for lv in levels:
            rs = [r for r in rows if r["level"] == lv and r["method"] == method and r["order"] == order]
            done = [r for r in rs if r["status"] == "solved"]
            cells.append(f"{len(done)}/{len(rs)}")
            cells.append(f"{statistics.mean(r['nodes'] for r in done):,.0f}" if done else "–")
            cells.append(f"{statistics.mean(r['time_s'] for r in done):.3f}" if done else "–")
        out.append(f"| {method} | {order} | " + " | ".join(cells) + " |")
    out += ["", "Të gjitha zgjidhjet e gjetura u kontrolluan nga validatori i pavarur: "
            + ("OK" if all(r["valid"] for r in rows if r["status"] == "solved") else "GABIM"), ""]
    with open("results/summary.md", "w") as fh:
        fh.write("\n".join(out))
    print("\n".join(out))
    return 0
