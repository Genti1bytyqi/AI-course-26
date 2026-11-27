"""Ndërfaqja e komandave.

    python3 -m seating generate --seed 1 -o instances/aheng_100.json
    python3 -m seating encode instances/aheng_100.json -o results/aheng_100.cnf
    python3 -m seating solve instances/aheng_100.json
    python3 -m seating verify instances/aheng_100.json results/seating.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time

from .encoding import encode
from .instance import generate, load, render, save, violations
from .solver import check_model, solve


def cmd_generate(a) -> int:
    inst = generate(a.guests, a.tables, a.seats, a.conflicts, a.together, a.max_diff, a.seed,
                    planted=not a.unplanted)
    save(inst, a.output)
    m = inst.gender.count("M")
    print(f"Wrote {a.output}: {inst.guests} guests ({m}M/{inst.guests - m}F), {inst.tables}x{inst.seats} seats, "
          f"{len(inst.conflicts)} conflicts, {len(inst.together)} together pairs")
    return 0


def summary(cnf) -> str:
    lines = [f"Variables: {cnf.num_vars}   Clauses: {len(cnf.clauses)}"]
    for g, k in cnf.groups.items():
        lines.append(f"  {g:28s} {k:7d}")
    return "\n".join(lines)


def cmd_encode(a) -> int:
    inst = load(a.file)
    enc, cnf = encode(inst, symmetry_breaking=not a.no_symmetry)
    comments = [f"seating SAT encoding of {a.file}",
                f"x(g,t) = (g-1)*{inst.tables} + t  means guest g sits at table t",
                "variables above %d are auxiliary (sequential counters)" % (inst.guests * inst.tables)]
    with open(a.output, "w") as f:
        f.write(cnf.to_dimacs(comments))
    print(f"Wrote {a.output}\n{summary(cnf)}")
    return 0


def cmd_solve(a) -> int:
    inst = load(a.file)
    t0 = time.time()
    enc, cnf = encode(inst, symmetry_breaking=not a.no_symmetry)
    t1 = time.time()
    print(summary(cnf))
    print(f"Encoding time: {t1 - t0:.2f}s")
    sat, model, stats = solve(cnf.num_vars, cnf.clauses, time_limit=a.time_limit)
    t2 = time.time()
    print(f"Solve time: {t2 - t1:.2f}s   " + "  ".join(f"{k}={v}" for k, v in stats.items()))
    if sat is None:
        print("UNKNOWN (time limit reached)")
        return 3
    if not sat:
        print("UNSATISFIABLE: no seating satisfies all conditions.")
        return 1
    assert check_model(cnf.clauses, model), "model does not satisfy the CNF"
    seating = enc.decode(model)
    errs = violations(inst, seating)
    print("SATISFIABLE\n" + render(inst, seating))
    print("Independent check: " + ("OK, all conditions hold" if not errs else "FAILED\n" + "\n".join(errs)))
    if a.output:
        with open(a.output, "w") as f:
            json.dump({str(g): t for g, t in sorted(seating.items())}, f, indent=1)
        print(f"Seating written to {a.output}")
    return 0 if not errs else 4


def cmd_verify(a) -> int:
    inst = load(a.file)
    with open(a.seating) as f:
        seating = {int(g): t for g, t in json.load(f).items()}
    errs = violations(inst, seating)
    print("OK" if not errs else "\n".join(errs))
    return 0 if not errs else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="seating", description="Guest seating as SAT")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate a random instance")
    g.add_argument("--guests", type=int, default=100)
    g.add_argument("--tables", type=int, default=10)
    g.add_argument("--seats", type=int, default=10)
    g.add_argument("--conflicts", type=int, default=300)
    g.add_argument("--together", type=int, default=40)
    g.add_argument("--max-diff", type=int, default=3)
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("--unplanted", action="store_true", help="fully random (may be unsatisfiable)")
    g.add_argument("-o", "--output", required=True)
    g.set_defaults(fn=cmd_generate)

    e = sub.add_parser("encode", help="write the CNF formula in DIMACS format")
    e.add_argument("file")
    e.add_argument("-o", "--output", required=True)
    e.add_argument("--no-symmetry", action="store_true", help="omit symmetry-breaking clauses C7")
    e.set_defaults(fn=cmd_encode)

    s = sub.add_parser("solve", help="encode and solve with the built-in CDCL solver")
    s.add_argument("file")
    s.add_argument("-o", "--output", help="write seating as JSON {guest: table}")
    s.add_argument("--no-symmetry", action="store_true")
    s.add_argument("--time-limit", type=float, default=600)
    s.set_defaults(fn=cmd_solve)

    v = sub.add_parser("verify", help="check a seating JSON against an instance")
    v.add_argument("file")
    v.add_argument("seating")
    v.set_defaults(fn=cmd_verify)

    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
