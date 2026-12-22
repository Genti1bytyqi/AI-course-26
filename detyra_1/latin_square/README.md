# Latin Square – IDDFS dhe Backtracking

```
python3 main.py          # kërkon n, printon IDDFS, Backtracking, Landscape
python3 -m unittest -v   # teste
```

> Shënim: shembulli në detyrë (n = 5) ka vetëm 4 rreshta – katrori 5×5
> duhet të ketë 5 rreshta.

## Skedarët
| Skedari | Çka bën |
|---|---|
| `model.py` | gridi, kontrolli i kufizimeve, objective function |
| `iddfs.py` | IDDFS + DLS me backtracking |
| `backtracking.py` | DFS me backtracking |
| `landscape.py` | kalkulimi i landscape |
| `main.py` | merr n nga përdoruesi dhe ekzekuton gjithçka |

## 1. Modeli
Grid n×n me numrat 1..n; çdo numër saktë një herë në çdo rresht dhe kolonë.

## 2. Reprezentimi
- **Variablat:** qelizat `grid[r][c]` (n² variabla).
- **Domain:** `{1, …, n}` (0 = bosh).
- **Kufizimet:** pa përsëritje në rresht dhe në kolonë (`is_valid`).
- **Rreshti i parë fiks** `1 2 … n` – çdo katror latin mund të riemërtohet
  kështu, pra s'humbet asnjë zgjidhje dhe kërkimi bëhet më i shpejtë.

## 3. Objective function
```
f = Σ rreshta (n − numra të ndryshëm) + Σ kolona (n − numra të ndryshëm)
```
f = 0 ⇔ katror latin i saktë. Synimi: minimizo f.

## 4. Landscape
- **Gjendja:** çdo rresht = permutacion i 1..n → (n!)^(n−1) gjendje.
- **Fqinji:** këmbe dy numra në të njëjtin rresht.
- **Minimum lokal:** f > 0 dhe asnjë fqinj s'ka f më të vogël.

| n | Gjendje | f = 0 (global) | Minimume lokale |
|---|---|---|---|
| 3 | 36 | 2 | 6 |
| 4 | 13 824 | 24 | 324 |

Shpërndarja e f (n = 4): `{0: 24, 2: 576, 3: 960, 4: 3672, 5: 3024, 6: 3696,
7: 1152, 8: 621, 9: 56, 10: 42, 12: 1}` → zgjidhjet janë të rralla (0.17%)
dhe ka shumë minimume lokale ku kërkimi lokal ngec.

## 5. Algoritmet

**Backtracking:** gjej qelizën e parë bosh → provo 1..n → nëse vlen
vazhdo më thellë → nëse asnjë s'vlen, fshije dhe kthehu mbrapa.

**IDDFS:** për `limit = 0, 1, 2, …` bëj DLS (DFS që ndalon te `limit`).
Kur DLS gjen grid të plotë → zgjidhje.

| n | IDDFS nyje | Backtracking nyje |
|---|---|---|
| 3 | 48 | 8 |
| 4 | 1 025 | 13 |
| 5 | 112 545 | 33 |
| 8 | – (shumë i ngadalshëm) | 57 |

**Pse IDDFS është më i ngadalshëm këtu?** Zgjidhja është gjithmonë në
thellësinë maksimale (n² − n). Çdo iteracion para të fundit e kërkon gjithë
pemën deri te limiti pa gjetur zgjidhje, pastaj fillon nga e para.
IDDFS ndihmon kur zgjidhja është e cekët; këtu backtracking i thjeshtë
është më i mirë. Memoria e të dyjave: O(n²).
