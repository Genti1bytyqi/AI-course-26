"""Enigma Killer Sudoku: leximi, shkrimi, vizatimi dhe kontrolli i zgjidhjes.

Formati tekst (një kafaz për rresht, rreshtat A..I, kolonat 1..9):

    # komentet fillojnë me '#'
    3: A1 A2
    15: A3 B3 C3
    ...

Qelizat numërohen brenda programit 0..80 (indeksi = 9 * rreshti + kolona).
"""
from __future__ import annotations

from dataclasses import dataclass

ROWS = "ABCDEFGHI"


def cell_name(c: int) -> str:
    return f"{ROWS[c // 9]}{c % 9 + 1}"


def parse_cell(s: str) -> int:
    s = s.strip().upper()
    if len(s) != 2 or s[0] not in ROWS or s[1] not in "123456789":
        raise ValueError(f"bad cell name {s!r} (expected A1..I9)")
    return 9 * ROWS.index(s[0]) + int(s[1]) - 1


@dataclass
class Cage:
    total: int
    cells: list[int]


@dataclass
class Puzzle:
    cages: list[Cage]

    def cage_of(self) -> list[int]:
        owner = [-1] * 81
        for i, cg in enumerate(self.cages):
            for c in cg.cells:
                owner[c] = i
        return owner

    def problems(self) -> list[str]:
        """Kontrollet strukturore: çdo qelizë në saktësisht një kafaz, shumat e mundshme, kafazet të lidhura."""
        errs = []
        seen = [0] * 81
        for cg in self.cages:
            for c in cg.cells:
                seen[c] += 1
            k = len(cg.cells)
            lo, hi = k * (k + 1) // 2, sum(range(10 - k, 10))
            if k > 9 or not lo <= cg.total <= hi:
                errs.append(f"cage {cg.total}: {k} distinct digits cannot sum to {cg.total}")
            if not _connected(cg.cells):
                errs.append(f"cage {cg.total} at {cell_name(cg.cells[0])} is not connected")
        for c in range(81):
            if seen[c] != 1:
                errs.append(f"cell {cell_name(c)} is in {seen[c]} cages")
        total = sum(cg.total for cg in self.cages)
        if total != 405:
            errs.append(f"cage sums add to {total}, a full grid always adds to 405")
        return errs


def _connected(cells: list[int]) -> bool:
    cells_set = set(cells)
    stack, seen = [cells[0]], {cells[0]}
    while stack:
        c = stack.pop()
        for n in neighbours(c):
            if n in cells_set and n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) == len(cells_set)


def neighbours(c: int) -> list[int]:
    r, k = divmod(c, 9)
    out = []
    if r > 0: out.append(c - 9)
    if r < 8: out.append(c + 9)
    if k > 0: out.append(c - 1)
    if k < 8: out.append(c + 1)
    return out


def parse(text: str) -> Puzzle:
    cages = []
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"line {lineno}: expected 'sum: cells'")
        total, cells = line.split(":", 1)
        cages.append(Cage(int(total), [parse_cell(x) for x in cells.replace(",", " ").split()]))
    return Puzzle(cages)


def load(path: str) -> Puzzle:
    with open(path) as f:
        return parse(f.read())


def dumps(p: Puzzle, comment: str = "") -> str:
    out = [f"# {line}" for line in comment.splitlines()] if comment else []
    for cg in sorted(p.cages, key=lambda cg: min(cg.cells)):
        out.append(f"{cg.total}: " + " ".join(cell_name(c) for c in sorted(cg.cells)))
    return "\n".join(out) + "\n"


def violations(p: Puzzle, grid: list[int]) -> list[str]:
    """Kontroll i pavarur i një zgjidhjeje (grid = 81 shifra)."""
    errs = []
    if len(grid) != 81 or any(not 1 <= v <= 9 for v in grid):
        return ["grid must contain 81 digits 1..9"]
    units = [("row", [9 * r + c for c in range(9)]) for r in range(9)]
    units += [("column", [9 * r + c for r in range(9)]) for c in range(9)]
    units += [("box", [9 * (br + r) + bc + c for r in range(3) for c in range(3)])
              for br in (0, 3, 6) for bc in (0, 3, 6)]
    for kind, cells in units:
        if len({grid[c] for c in cells}) != 9:
            errs.append(f"{kind} starting at {cell_name(cells[0])} repeats a digit")
    for cg in p.cages:
        vals = [grid[c] for c in cg.cells]
        if len(set(vals)) != len(vals):
            errs.append(f"cage {cg.total} at {cell_name(cg.cells[0])} repeats a digit")
        if sum(vals) != cg.total:
            errs.append(f"cage at {cell_name(cg.cells[0])} sums to {sum(vals)}, not {cg.total}")
    return errs


def render(p: Puzzle, grid: list[int] | None = None) -> str:
    """Vizaton rrjetën me kufijtë e kafazeve. Pa grid: shuma në qelizën e parë të kafazit, '.' te të tjerat."""
    owner = p.cage_of()
    label = {}
    for cg in p.cages:
        label[min(cg.cells)] = str(cg.total)

    def text(c):
        if grid is not None:
            return f" {grid[c]} "
        return f"{label[c]:<3}" if c in label else " . "

    lines = []
    for r in range(9):
        top = "+"
        for k in range(9):
            c = 9 * r + k
            top += ("---" if r == 0 or owner[c] != owner[c - 9] else "   ") + "+"
        lines.append(top)
        row = "|"
        for k in range(9):
            c = 9 * r + k
            right = k == 8 or owner[c] != owner[c + 1]
            row += text(c) + ("|" if right else " ")
        lines.append(row)
    lines.append("+" + "---+" * 9)
    return "\n".join(lines)
