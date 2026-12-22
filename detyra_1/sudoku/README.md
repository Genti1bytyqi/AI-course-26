# Sudoku Solver – BFS me Backtracking

Python 3, pa varësi. Tri nivele: `easy`, `medium`, `hard` (te `model.py`).

```
python3 main.py          # kërkon nivelin (ose 81 karaktere), printon BFS, pyet për landscape
python3 -m unittest -v   # teste
```

## 1. Modeli
Grid 9×9; plotësohen qelizat boshe me 1–9 ashtu që çdo rresht, kolonë
dhe kuti 3×3 të ketë çdo shifër saktë një herë.

## 2. Reprezentimi
- **Variablat:** 81 qelizat (lista e sheshtë, 0 = bosh).
- **Domain:** `{1..9}`; qelizat e dhëna kanë domain me një vlerë (fikse).
- **Kufizimet:** all-different në 9 rreshta, 9 kolona, 9 kuti (27 njësi);
  çdo qelizë ka 20 "peers".
- **Domain efektiv:** `candidates(grid, i)` = vlerat që nuk përplasen me peers.

## 3. Objective function
```
f(grid) = Σ_{27 njësi} ( 9 − numri i shifrave të ndryshme në njësi )
```
- Qelizat boshe numërohen si shifra që mungojnë.
- f ≥ 0, minimizohet; f = 0 ⇔ Sudoku i zgjidhur.
- Puzzle bosh: f = 243. Përdoret te landscape dhe te verifikimi.

## 4. Landscape
- **Gjendja:** secila kuti 3×3 mbushet me 1–9 pa përsëritje (shifrat e dhëna
  mbeten të fiksuara) → kufizimi i kutisë gjithmonë plotësohet, f numëron
  vetëm gabimet e rreshtave/kolonave.
- **Hapësira:** Π (qelizat e lira në kuti)! – p.sh. ~2·10²⁶ (medium), shumë më e
  madhe te hard → vetëm **mostrim** (200 gjendje të rastit).
- **Fqinji:** këmbimi i dy qelizave të lira në të njëjtën kuti (150 fqinjë te medium).
- **Çfarë llogarit `landscape.py`:** f fillestar (min/mes/max), sa fqinjë kanë
  të njëjtën f (plateau), dhe ku përfundon hill climbing: f=0 (minimum
  global) apo minimum lokal (f>0).
- **Rezultat (medium, 200 mostra):** hill climbing nuk e zgjidh asnjëherë
  (0/200), ngec në minimume lokale me f ≈ 4–21; ~38 nga 150 fqinjë kanë f
  të barabartë (plateau). Pra landscape është i vështirë për kërkim lokal →
  arsye për kërkim sistematik (BFS + backtracking).

## 5. BFS me Backtracking
`bfs.py`, me radhë (queue) FIFO:
1. Merr gridin e parë nga radha.
2. Zgjidh qelizën bosh me më pak kandidatë (MRV).
3. Për çdo kandidat krijo grid fëmijë, vendose në FUND të radhës.
4. Nëse qeliza nuk ka asnjë kandidat → **dead end**: dega hidhet
   (backtracking: dega e gabuar nuk zgjerohet më).
5. Kur nuk ka qeliza boshe dhe f = 0 → zgjidhje.

Niveli k i BFS = grida me k qeliza të plotësuara nga kërkimi; përpunohen
të gjitha nyjet e nivelit k para nivelit k+1.

**Rezultate:**
| Niveli | Nyje | Dead ends | Radha maks |
|---|---|---|---|
| easy | 52 | 0 | 1 |
| medium | 206 | 11 | 9 |
| hard | 3723 | 337 | 150 |

(Kohë < 0.1s të gjitha.)

**BFS vs DFS:** BFS garanton zgjidhjen më të cekët dhe gjen çdo zgjidhje,
por ruan gjithë frontierën → memorie e madhe (te hard radha arrin 150 grida;
pa MRV do të shpërthente). Prandaj `bfs()` ka limit `max_size` (2 milion grida) dhe kohe (60s). DFS përdor
memorie O(thellësia). Te Sudoku të gjitha zgjidhjet janë në të njëjtën
thellësi (numri i qelizave boshe), kështu BFS nuk jep avantazh në gjatësi.

## Struktura
| Skedari | Çka bën |
|---|---|
| `model.py` | modeli, objective function, puzzles |
| `bfs.py` | BFS me backtracking + MRV |
| `landscape.py` | kalkulimi i landscape (mostra + hill climbing) |
| `main.py` | merr nivelin nga përdoruesi dhe ekzekuton gjithçka |
| `test_sudoku.py` | teste |
