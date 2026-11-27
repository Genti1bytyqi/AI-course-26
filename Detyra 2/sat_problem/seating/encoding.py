"""Kodimi i problemit të uljes në tavolina si formulë SAT në formë CNF.

Variablat kryesore:  x(g, t)  <=>  mysafiri g ulet në tavolinën t      (g = 1..n, t = 1..T)
                     numri i DIMACS: x(g, t) = (g - 1) * T + t

Grupet e klauzolave (shih REPORT.md për formulën e plotë):
  C1  secili mysafir ulet në të paktën një tavolinë        OR_t x(g,t)
  C2  secili mysafir ulet në të shumtën një tavolinë       ¬x(g,t) ∨ ¬x(g,t')
  C3  kapaciteti i tavolinës                               Σ_g x(g,t) ≤ S
  C4  çiftet e ndaluara (a, b)                             ¬x(a,t) ∨ ¬x(b,t)
  C5  çiftet që duhet të jenë bashkë (a, b)                ¬x(a,t) ∨ x(b,t),  x(a,t) ∨ ¬x(b,t)
  C6  balanci i gjinisë |#M − #F| ≤ d në secilën tavolinë  Σ_{g∈M} x(g,t) ≤ U_M,  Σ_{g∈F} x(g,t) ≤ U_F
  C7  (opsionale) thyerja e simetrisë së tavolinave         x(g,t) → OR_{h<g} x(h,t-1)
  C8  kontrolli global i numërimit (i nënkuptuar nga C1–C6): nëse n > T·S ose |M| > T·U, klauzola bosh.
      Nuk e ndryshon kuptimin e formulës, por shmang provat eksponenciale të tipit "pigeonhole".

Kufizimet "Σ ≤ k" kodohen me numëruesin sekuencial (Sinz 2005), që shton variabla ndihmëse s(i, j).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .instance import Instance


@dataclass
class CNF:
    num_vars: int = 0
    clauses: list[list[int]] = field(default_factory=list)
    groups: dict[str, int] = field(default_factory=dict)     # emri i grupit -> numri i klauzolave

    def new_var(self) -> int:
        self.num_vars += 1
        return self.num_vars

    def add(self, clause: list[int], group: str) -> None:
        self.clauses.append(clause)
        self.groups[group] = self.groups.get(group, 0) + 1

    def to_dimacs(self, comments: list[str] | None = None) -> str:
        out = [f"c {c}" for c in (comments or [])]
        out.append(f"p cnf {self.num_vars} {len(self.clauses)}")
        out.extend(" ".join(map(str, c)) + " 0" for c in self.clauses)
        return "\n".join(out) + "\n"


def at_most_k(cnf: CNF, xs: list[int], k: int, group: str) -> None:
    """Σ xs ≤ k me numëruesin sekuencial (Sinz 2005).

    s(i, j) = "ndër x1..xi janë të vërteta të paktën j"  (i = 1..n-1, j = 1..k).
    O(n·k) klauzola dhe variabla; propagimi njësi (unit propagation) ruan konsistencën e harkut.
    """
    n = len(xs)
    if k >= n:
        return
    if k == 0:
        for x in xs:
            cnf.add([-x], group)
        return
    s = [[cnf.new_var() for _ in range(k)] for _ in range(n - 1)]   # s[i][j] ~ s(i+1, j+1)
    cnf.add([-xs[0], s[0][0]], group)
    for j in range(1, k):
        cnf.add([-s[0][j]], group)
    for i in range(1, n - 1):
        cnf.add([-xs[i], s[i][0]], group)
        cnf.add([-s[i - 1][0], s[i][0]], group)
        for j in range(1, k):
            cnf.add([-xs[i], -s[i - 1][j - 1], s[i][j]], group)
            cnf.add([-s[i - 1][j], s[i][j]], group)
        cnf.add([-xs[i], -s[i - 1][k - 1]], group)
    cnf.add([-xs[n - 1], -s[n - 2][k - 1]], group)


def gender_bounds(seats_used_max: int, d: int) -> tuple[int, int]:
    """Kufiri i sipërm i burrave dhe i grave në një tavolinë.

    Me m burra dhe f gra në tavolinë, |m − f| ≤ d. Meqë m + f ≤ S, mjafton:
        m − f ≤ d  dhe  f − m ≤ d.
    Kur tavolina është plot (m + f = S, që ndodh gjithmonë kur n = T·S), këto bëhen
        m ≤ ⌊(S + d) / 2⌋   dhe   f ≤ ⌊(S + d) / 2⌋.
    Për S = 10, d = 3:  m, f ≤ 6, pra m ∈ {4, 5, 6}.
    """
    u = (seats_used_max + d) // 2
    return u, u


class Encoder:
    def __init__(self, inst: Instance, symmetry_breaking: bool = True):
        self.inst = inst
        self.symmetry_breaking = symmetry_breaking
        self.cnf = CNF()

    def x(self, g: int, t: int) -> int:
        return (g - 1) * self.inst.tables + t

    def encode(self) -> CNF:
        inst, cnf, x = self.inst, self.cnf, self.x
        n, T, S = inst.guests, inst.tables, inst.seats
        cnf.num_vars = n * T
        tables = range(1, T + 1)
        guests = range(1, n + 1)

        # C1: të paktën një tavolinë.
        for g in guests:
            cnf.add([x(g, t) for t in tables], "C1 at-least-one table")
        # C2: të shumtën një tavolinë (kodimi në çifte).
        for g in guests:
            for t in tables:
                for u in range(t + 1, T + 1):
                    cnf.add([-x(g, t), -x(g, u)], "C2 at-most-one table")
        # C3: kapaciteti.
        for t in tables:
            at_most_k(cnf, [x(g, t) for g in guests], S, "C3 capacity")
        # C4: konfliktet.
        for a, b in inst.conflicts:
            for t in tables:
                cnf.add([-x(a, t), -x(b, t)], "C4 conflicts")
        # C5: bashkë.
        for a, b in inst.together:
            for t in tables:
                cnf.add([-x(a, t), x(b, t)], "C5 together")
                cnf.add([x(a, t), -x(b, t)], "C5 together")
        # C6: balanci i gjinisë.
        self._gender(tables, guests)
        # C8: kontrolli global (redundant). Problemet e tipit pigeonhole kërkojnë prova rezolucioni
        # me madhësi eksponenciale, prandaj CDCL i zgjidh shumë ngadalë pa këtë kontroll.
        if n > T * S:
            cnf.add([], "C8 global counting")
        if n == T * S:
            um, uf = gender_bounds(S, inst.max_gender_diff)
            if inst.gender.count("M") > T * um or inst.gender.count("F") > T * uf:
                cnf.add([], "C8 global counting")
        # C7: thyerja e simetrisë (tavolinat janë identike, kështu që çdo ulje mund të riemërtohet).
        if self.symmetry_breaking:
            for g in guests:
                for t in range(2, T + 1):
                    cnf.add([-x(g, t)] + [x(h, t - 1) for h in range(1, g)], "C7 symmetry breaking")
        return cnf

    def _gender(self, tables, guests) -> None:
        inst, cnf, x = self.inst, self.cnf, self.x
        n, S, d = inst.guests, inst.seats, inst.max_gender_diff
        men = [g for g in guests if inst.gender[g - 1] == "M"]
        women = [g for g in guests if inst.gender[g - 1] == "F"]
        if n == inst.tables * S:
            # Çdo tavolinë është plot, prandaj m + f = S dhe |m − f| ≤ d  <=>  m ≤ U, f ≤ U.
            um, uf = gender_bounds(S, d)
            for t in tables:
                at_most_k(cnf, [x(g, t) for g in men], um, "C6 gender balance")
                at_most_k(cnf, [x(g, t) for g in women], uf, "C6 gender balance")
        else:
            # Rasti i përgjithshëm (tavolina jo plot): m − f ≤ d dhe f − m ≤ d.
            # m − f ≤ d  <=>  m + (|F| − f) ≤ d + |F|  <=>  Σ_{M} x + Σ_{F} ¬x ≤ d + |F|.
            for t in tables:
                xm = [x(g, t) for g in men]
                xf = [x(g, t) for g in women]
                at_most_k(cnf, xm + [-v for v in xf], d + len(xf), "C6 gender balance")
                at_most_k(cnf, xf + [-v for v in xm], d + len(xm), "C6 gender balance")

    def decode(self, model: set[int] | list[int]) -> dict[int, int]:
        true = set(v for v in model if v > 0)
        seating = {}
        for g in range(1, self.inst.guests + 1):
            for t in range(1, self.inst.tables + 1):
                if self.x(g, t) in true:
                    seating[g] = t
                    break
        return seating


def encode(inst: Instance, symmetry_breaking: bool = True) -> tuple[Encoder, CNF]:
    enc = Encoder(inst, symmetry_breaking)
    return enc, enc.encode()
