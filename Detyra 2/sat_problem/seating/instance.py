"""Instanca e problemit: mysafirët, gjinia, çiftet e ndaluara dhe çiftet e detyrueshme.

Formati (JSON):

    {
      "guests": 100, "tables": 10, "seats": 10, "max_gender_diff": 3,
      "gender": ["M", "F", ...],            # gjinia e mysafirit M1..Mn
      "conflicts": [[1, 5], ...],           # nuk mund të ulen në të njëjtën tavolinë
      "together":  [[2, 3], ...]            # duhet të ulen në të njëjtën tavolinë
    }

Mysafirët numërohen 1..n (M1..Mn), tavolinat 1..T.
"""
from __future__ import annotations

import itertools
import json
import random
from dataclasses import dataclass, field


@dataclass
class Instance:
    guests: int
    tables: int
    seats: int
    gender: list[str]                       # gender[g-1] in {"M", "F"}
    conflicts: list[tuple[int, int]] = field(default_factory=list)
    together: list[tuple[int, int]] = field(default_factory=list)
    max_gender_diff: int = 3

    def __post_init__(self) -> None:
        if len(self.gender) != self.guests:
            raise ValueError("gender list must have one entry per guest")
        if any(s not in ("M", "F") for s in self.gender):
            raise ValueError("gender entries must be 'M' or 'F'")
        for a, b in self.conflicts + self.together:
            if not (1 <= a <= self.guests and 1 <= b <= self.guests) or a == b:
                raise ValueError(f"bad pair ({a}, {b})")

    def to_dict(self) -> dict:
        return {
            "guests": self.guests, "tables": self.tables, "seats": self.seats,
            "max_gender_diff": self.max_gender_diff, "gender": self.gender,
            "conflicts": [list(p) for p in self.conflicts],
            "together": [list(p) for p in self.together],
        }


def load(path: str) -> Instance:
    with open(path) as f:
        d = json.load(f)
    return Instance(
        guests=d["guests"], tables=d["tables"], seats=d["seats"], gender=d["gender"],
        conflicts=[tuple(p) for p in d.get("conflicts", [])],
        together=[tuple(p) for p in d.get("together", [])],
        max_gender_diff=d.get("max_gender_diff", 3),
    )


def save(inst: Instance, path: str) -> None:
    with open(path, "w") as f:
        json.dump(inst.to_dict(), f, indent=1)


def violations(inst: Instance, seating: dict[int, int]) -> list[str]:
    """Kontroll i pavarur nga kodimi SAT: kthen listën e kushteve të shkelura (bosh = zgjidhje e saktë)."""
    errs = []
    for g in range(1, inst.guests + 1):
        t = seating.get(g)
        if t is None or not 1 <= t <= inst.tables:
            errs.append(f"M{g} has no valid table")
    by_table: dict[int, list[int]] = {t: [] for t in range(1, inst.tables + 1)}
    for g, t in seating.items():
        if t in by_table:
            by_table[t].append(g)
    for t, gs in by_table.items():
        if len(gs) > inst.seats:
            errs.append(f"table {t} has {len(gs)} guests > {inst.seats} seats")
        m = sum(inst.gender[g - 1] == "M" for g in gs)
        f = len(gs) - m
        if abs(m - f) > inst.max_gender_diff:
            errs.append(f"table {t}: {m} M vs {f} F (|diff| > {inst.max_gender_diff})")
    for a, b in inst.conflicts:
        if seating.get(a) is not None and seating.get(a) == seating.get(b):
            errs.append(f"conflict M{a}-M{b} both at table {seating[a]}")
    for a, b in inst.together:
        if seating.get(a) != seating.get(b):
            errs.append(f"M{a} and M{b} must sit together ({seating.get(a)} vs {seating.get(b)})")
    return errs


def generate(guests: int = 100, tables: int = 10, seats: int = 10, n_conflicts: int = 300,
             n_together: int = 40, max_gender_diff: int = 3, seed: int = 0,
             planted: bool = True) -> Instance:
    """Gjeneron instancë të rastësishme.

    planted=True: së pari ndërtohet fshehurazi një ulje e vlefshme, pastaj konfliktet merren vetëm nga
    mysafirë në tavolina të ndryshme dhe çiftet "bashkë" vetëm nga e njëjta tavolinë; instanca ka zgjidhje
    me siguri. planted=False: gjinia, konfliktet dhe çiftet janë krejt të rastësishme (mund të jetë UNSAT).
    """
    rng = random.Random(seed)
    people = list(range(1, guests + 1))
    if not planted:
        gender = [rng.choice("MF") for _ in people]
        all_pairs = list(itertools.combinations(people, 2))
        rng.shuffle(all_pairs)
        conflicts = set(all_pairs[:n_conflicts])
        together = set(all_pairs[n_conflicts:n_conflicts + n_together])
        return Instance(guests, tables, seats, gender, sorted(conflicts), sorted(together), max_gender_diff)

    if guests > tables * seats:
        raise ValueError("planted instance needs guests <= tables * seats")
    # Ndaj mysafirët në tavolina me madhësi sa më të barabarta, secila me gjini të balancuar.
    sizes = [guests // tables + (1 if t < guests % tables else 0) for t in range(tables)]
    rng.shuffle(people)
    gender = [""] * guests
    seating: dict[int, int] = {}
    i = 0
    for t, size in enumerate(sizes, start=1):
        lo = max(0, -(-(size - max_gender_diff) // 2))      # min burra: m - (size-m) >= -d
        hi = min(size, (size + max_gender_diff) // 2)       # max burra: m - (size-m) <= d
        if lo > hi:
            raise ValueError(f"a table of {size} cannot have |M - F| <= {max_gender_diff}")
        males = rng.randint(lo, hi)
        group = people[i:i + size]
        i += size
        for k, g in enumerate(group):
            gender[g - 1] = "M" if k < males else "F"
            seating[g] = t
    by_table: dict[int, list[int]] = {}
    for g, t in seating.items():
        by_table.setdefault(t, []).append(g)

    all_ids = list(range(1, guests + 1))
    conflicts, tries = set(), 0
    while len(conflicts) < n_conflicts and tries < 100 * n_conflicts:
        tries += 1
        a, b = sorted(rng.sample(all_ids, 2))
        if seating[a] != seating[b]:
            conflicts.add((a, b))
    together, tries = set(), 0
    while len(together) < n_together and tries < 100 * n_together:
        tries += 1
        t = rng.randint(1, tables)
        if len(by_table.get(t, [])) >= 2:
            a, b = sorted(rng.sample(by_table[t], 2))
            together.add((a, b))
    return Instance(guests, tables, seats, gender, sorted(conflicts), sorted(together), max_gender_diff)


def render(inst: Instance, seating: dict[int, int]) -> str:
    lines = []
    for t in range(1, inst.tables + 1):
        gs = sorted(g for g, tt in seating.items() if tt == t)
        m = sum(inst.gender[g - 1] == "M" for g in gs)
        names = " ".join(f"M{g}({inst.gender[g - 1]})" for g in gs)
        lines.append(f"Table {t:2d} [{len(gs):2d} guests, {m}M/{len(gs) - m}F]: {names}")
    return "\n".join(lines)
