"""Hypervolume (HV) dhe zgjedhja e 20 pikave që e maksimizojnë atë.

Të dy objektivat minimizohen: pika është (gjerësia, t). Pika referuese është (n, n), si te
`combine_scores` i ESA-s, dhe rezultati në tabelën e renditjes është −HV.
"""
from __future__ import annotations


def nondominated(points):
    """Pikat jo-të-dominuara, të renditura sipas gjerësisë rritëse (dhe t zbritëse)."""
    out = []
    best_t = None
    for w, t in sorted(set(points)):
        if best_t is None or t < best_t:
            out.append((w, t))
            best_t = t
    return out


def hypervolume(points, ref) -> float:
    """HV i pikave (minimizim) kundrejt pikës referuese ref = (rw, rt)."""
    rw, rt = ref
    hv = 0
    prev_t = rt
    for w, t in nondominated(p for p in points if p[0] < rw and p[1] < rt):
        if t < prev_t:
            hv += (rw - w) * (prev_t - t)
            prev_t = t
    return hv


def best_subset(points, k: int, ref):
    """Zgjedh të shumtën k pika që japin HV maksimal (programim dinamik, i saktë).

    Pikat jo-të-dominuara renditen sipas w rritëse (t zbritëse). Për një nënbashkësi të renditur,
    HV = Σ_j (rw − w_j)(t_{j−1} − t_j), me t_0 = rt. Kjo jep rekurrencën
        f[c][j] = max_i f[c−1][i] + (rw − w_j)(t_i − t_j).
    """
    rw, rt = ref
    pts = [p for p in nondominated(points) if p[0] < rw and p[1] < rt]
    m = len(pts)
    if m <= k:
        return pts
    NEG = float("-inf")
    # f[j] për c pika; fillimi: vetëm pika j  -> (rw − w_j)(rt − t_j)
    f = [(rw - w) * (rt - t) for w, t in pts]
    parents = [[-1] * m]
    for _ in range(2, k + 1):
        g = [NEG] * m
        par = [-1] * m
        for j in range(m):
            wj, tj = pts[j]
            a = rw - wj
            best, arg = NEG, -1
            for i in range(j):
                if f[i] == NEG:
                    continue
                v = f[i] + a * (pts[i][1] - tj)
                if v > best:
                    best, arg = v, i
            g[j], par[j] = best, arg
        f = g
        parents.append(par)
    j = max(range(m), key=lambda x: f[x])
    chosen = []
    for c in range(k - 1, -1, -1):
        chosen.append(pts[j])
        j = parents[c][j]
        if j < 0:
            break
    return sorted(chosen)
