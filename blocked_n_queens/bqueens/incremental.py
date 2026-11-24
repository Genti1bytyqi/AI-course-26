"""Formulimi A: kërkimi inkremental (konstruktiv).

Gjendja : tuple me kolonat për rreshtat 0..k-1, çdo mbretëreshë në katror të lirë e të pasulmuar.
Fillimi : () - tabelë bosh.
Veprimi : vendos një mbretëreshë në rreshtin k në një katror të lirë që nuk sulmohet nga rreshtat 0..k-1.
Kostoja : 1 për mbretëreshë, kështu g(gjendja) = k.
Qëllimi : k = N.

Çdo qëllim ndodhet në thellësinë N, kështu kostoja e vërtetë e mbetur është
    h*(s) = N - k  nëse s mund të plotësohet,   h*(s) = inf  përndryshe.
Një heuristikë është e pranueshme këtu vetëm nëse h(s) <= N - k për çdo s që mund të plotësohet.
"""
from __future__ import annotations

from .instance import Instance
from .search import INF


class IncrementalProblem:
    def __init__(self, inst: Instance):
        self.inst = inst
        self.n = inst.n
        self.free = [inst.free_columns(r) for r in range(inst.n)]

    def initial(self) -> tuple[int, ...]:
        return ()

    def is_goal(self, s: tuple[int, ...]) -> bool:
        return len(s) == self.n

    @staticmethod
    def _attacked(s: tuple[int, ...]):
        return set(s), {r - c for r, c in enumerate(s)}, {r + c for r, c in enumerate(s)}

    def _domain(self, row: int, cols, d1, d2) -> list[int]:
        return [c for c in self.free[row] if c not in cols and row - c not in d1 and row + c not in d2]

    def successors(self, s: tuple[int, ...]):
        if len(s) == self.n:
            return
        cols, d1, d2 = self._attacked(s)
        for c in self._domain(len(s), cols, d1, d2):
            yield s + (c,), 1

    def domains(self, s: tuple[int, ...]) -> list[list[int]]:
        """Kolonat ende të disponueshme për çdo rresht që nuk ka ende mbretëreshë."""
        cols, d1, d2 = self._attacked(s)
        return [self._domain(r, cols, d1, d2) for r in range(len(s), self.n)]


# ------------------------------------------------------------------ heuristikat

def h1_remaining(p: IncrementalProblem, s) -> float:
    """Mbretëreshat që mbeten për t'u vendosur. E pranueshme dhe konsistente, por f = N kudo."""
    return p.n - len(s)


def h2_dead_end(p: IncrementalProblem, s) -> float:
    """inf nëse ndonjë rresht bosh nuk ka katror të disponueshëm (forward checking), përndryshe N - k."""
    if any(not d for d in p.domains(s)):
        return INF
    return p.n - len(s)


def h3_constrainedness(p: IncrementalProblem, s) -> float:
    """Shuma mbi rreshtat bosh e N / |domeni|. Çdo term >= 1, kështu h >= N - k: JO e pranueshme.

    Rreshtat me pak mundësi kushtojnë më shumë, kështu kërkimi preferon vendosjet që e mbajnë
    pjesën tjetër të tabelës të hapur (ideja e vlerës më pak kufizuese)."""
    total = 0.0
    for d in p.domains(s):
        if not d:
            return INF
        total += p.n / len(d)
    return total


def h4_lost_squares(p: IncrementalProblem, s) -> float:
    """(N - k) * (1 + humbur / lirë), ku 'humbur' numëron katrorët e lirë në rreshtat bosh
    që tani janë të sulmuar. Mbivlerëson sapo humbet një katror: JO e pranueshme."""
    doms = p.domains(s)
    if any(not d for d in doms):
        return INF
    free = sum(len(p.free[r]) for r in range(len(s), p.n))
    if free == 0:
        return 0.0
    lost = free - sum(len(d) for d in doms)
    return (p.n - len(s)) * (1 + lost / free)


def _perfect_row_column_matching(domains: list[list[int]]) -> bool:
    """A mund të marrë çdo rresht bosh kolonën e vet? (rrugët shtuese të Kuhn-it)."""
    owner: dict[int, int] = {}

    def augment(i: int, seen: set[int]) -> bool:
        for c in domains[i]:
            if c in seen:
                continue
            seen.add(c)
            if c not in owner or augment(owner[c], seen):
                owner[c] = i
                return True
        return False

    for i in sorted(range(len(domains)), key=lambda i: len(domains[i])):
        if not augment(i, set()):
            return False  # një rresht që nuk mund të shtohet tani nuk do të shtohet kurrë
    return True


def h5_hall(p: IncrementalProblem, s) -> float:
    """HEURISTIKA E PRANUESHME E PROPOZUAR: N - k, ose inf nëse rreshtat bosh nuk mund t'u
    çiftohen një-me-një kolonave të ndryshme të disponueshme (kushti i Hall-it dështon).

    Ky është një relaksim: mban rregullin rresht/kolonë dhe injoron diagonalet mes mbretëreshave
    që ende duhen vendosur. Nëse problemi real mund të plotësohet, edhe relaksimi mundet, kështu
    h5 nuk kthen kurrë inf për një gjendje që mund të plotësohet dhe h5 <= h*. Kap çdo rrugë pa
    krye që kap h2, plus rrugët pa krye ku "dy rreshta luftojnë për një kolonë"."""
    doms = p.domains(s)
    if any(not d for d in doms):
        return INF
    if not _perfect_row_column_matching(doms):
        return INF
    return p.n - len(s)


HEURISTICS = {
    "h1_remaining": (h1_remaining, True),
    "h2_dead_end": (h2_dead_end, True),
    "h3_constrainedness": (h3_constrainedness, False),
    "h4_lost_squares": (h4_lost_squares, False),
    "h5_hall": (h5_hall, True),
}
