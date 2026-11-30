"""Instancat e Blocked N-Queens: leximi, gjenerimi, shkrimi i daljes dhe validimi.

Brenda programit koordinatat fillojnë nga 0. Formati i garës ASP fillon nga 1:
    num(1). ... num(N).   -> madhësia e tabelës N
    block(i,j).           -> katrori (rreshti i, kolona j) është i bllokuar
Zgjidhja shkruhet si fakte queen(i,j).
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from pathlib import Path

_NUM = re.compile(r"num\(\s*(\d+)\s*\)")
_BLOCK = re.compile(r"block\(\s*(\d+)\s*,\s*(\d+)\s*\)")


@dataclass(frozen=True)
class Instance:
    n: int
    blocked: frozenset[tuple[int, int]]
    name: str = "instance"

    def is_free(self, row: int, col: int) -> bool:
        return (row, col) not in self.blocked

    def free_columns(self, row: int) -> list[int]:
        return [c for c in range(self.n) if (row, c) not in self.blocked]

    @property
    def density(self) -> float:
        return len(self.blocked) / (self.n * self.n)


# ---------------------------------------------------------------- leximi / dalja

def parse_asp(text: str, name: str = "instance") -> Instance:
    nums = [int(x) for x in _NUM.findall(text)]
    if not nums:
        raise ValueError("no num(..) facts found")
    n = max(nums)
    blocked = set()
    for i, j in _BLOCK.findall(text):
        i, j = int(i), int(j)
        if not (1 <= i <= n and 1 <= j <= n):
            raise ValueError(f"block({i},{j}) outside a {n}x{n} board")
        blocked.add((i - 1, j - 1))
    return Instance(n, frozenset(blocked), name)


def load(path: str | Path) -> Instance:
    path = Path(path)
    return parse_asp(path.read_text(), path.stem)


def to_asp(inst: Instance) -> str:
    nums = " ".join(f"num({i})." for i in range(1, inst.n + 1))
    blocks = " ".join(f"block({r + 1},{c + 1})." for r, c in sorted(inst.blocked))
    return f"{nums}\n{blocks}\n"


def solution_to_asp(cols: tuple[int, ...]) -> str:
    """cols[r] = kolona e mbretëreshës në rreshtin r."""
    return " ".join(f"queen({r + 1},{c + 1})." for r, c in enumerate(cols))


def render(inst: Instance, cols: tuple[int, ...] = ()) -> str:
    """Tabela si tekst: Q = mbretëreshë, # = i bllokuar, . = i lirë. Rreshtat pa mbretëreshë mbeten bosh."""
    lines = []
    for r in range(inst.n):
        row = []
        for c in range(inst.n):
            if r < len(cols) and cols[r] == c:
                row.append("Q")
            elif (r, c) in inst.blocked:
                row.append("#")
            else:
                row.append(".")
        lines.append(" ".join(row))
    return "\n".join(lines)


# ---------------------------------------------------------------- validimi

def attacks(r1: int, c1: int, r2: int, c2: int) -> bool:
    return r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def violations(inst: Instance, cols: tuple[int, ...]) -> list[str]:
    """Lista bosh do të thotë që cols është zgjidhje e vlefshme e blocked N-queens."""
    errs = []
    if len(cols) != inst.n:
        errs.append(f"expected {inst.n} queens, got {len(cols)}")
    for r, c in enumerate(cols):
        if not 0 <= c < inst.n:
            errs.append(f"row {r + 1}: column {c + 1} outside the board")
        elif (r, c) in inst.blocked:
            errs.append(f"queen({r + 1},{c + 1}) is on a blocked square")
    for r1 in range(len(cols)):
        for r2 in range(r1 + 1, len(cols)):
            if attacks(r1, cols[r1], r2, cols[r2]):
                errs.append(f"queen({r1 + 1},{cols[r1] + 1}) attacks queen({r2 + 1},{cols[r2] + 1})")
    return errs


# ---------------------------------------------------------------- gjenerimi

def random_solution(n: int, rng: random.Random) -> tuple[int, ...]:
    """Një zgjidhje e rastësishme e N-queens të zakonshëm (backtracking i rastësishëm me rinisje)."""
    if n in (2, 3):
        raise ValueError(f"plain {n}-queens has no solution")
    while True:
        budget = [20 * n * n]
        cols: list[int] = []
        used_c, used_d1, used_d2 = set(), set(), set()

        def place(row: int) -> bool:
            if row == n:
                return True
            order = list(range(n))
            rng.shuffle(order)
            for c in order:
                budget[0] -= 1
                if budget[0] < 0:
                    return False
                if c in used_c or row - c in used_d1 or row + c in used_d2:
                    continue
                cols.append(c)
                used_c.add(c), used_d1.add(row - c), used_d2.add(row + c)
                if place(row + 1):
                    return True
                cols.pop()
                used_c.discard(c), used_d1.discard(row - c), used_d2.discard(row + c)
            return False

        if place(0):
            return tuple(cols)


def generate(n: int, density: float, seed: int, planted: bool = True) -> Instance:
    """Instancë e rastësishme me rreth density * n^2 katrorë të bllokuar.

    planted=True e mban të lirë një zgjidhje të fshehtë të rastësishme, kështu instanca ka zgjidhje.
    planted=False i bllokon katrorët në mënyrë uniforme; instanca mund të mos ketë zgjidhje.
    """
    rng = random.Random(seed)
    cells = [(r, c) for r in range(n) for c in range(n)]
    if planted:
        sol = random_solution(n, rng)
        keep = {(r, c) for r, c in enumerate(sol)}
        cells = [x for x in cells if x not in keep]
    k = min(len(cells), round(density * n * n))
    blocked = frozenset(rng.sample(cells, k))
    tag = "p" if planted else "u"
    return Instance(n, blocked, f"n{n}_d{int(density * 100)}_{tag}_s{seed}")
