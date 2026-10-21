# Social Golfers Problem – DFS me Backtracking

Python 3, pa varësi të jashtme.

```
python3 main.py                          # 32 lojtarë, 8x4, 3 javë, DFS
python3 main.py -w 5                     # 5 javë
python3 main.py -g 3 -p 3 -w 4           # instancë e vogël (9 lojtarë)
python3 main.py -g 2 -p 2 -w 2 --landscape exhaustive
python3 main.py -g 3 -p 2 -w 3 --landscape sample
python3 -m unittest -v                   # teste
```

## Struktura
| Skedari | Roli |
|---|---|
| `model.py` | modeli, reprezentimi, objective function |
| `dfs.py` | DFS me backtracking |
| `landscape.py` | kalkulimi i landscape |
| `main.py` | CLI |
| `test_golfers.py` | teste |

## 1. Modeli
n = g × p lojtarë, g grupe me p lojtarë, w javë. Asnjë çift lojtarësh
nuk guxon të jetë në të njëjtin grup më shumë se një herë.

## 2. Reprezentimi
- **Variablat:** një variabël për çdo vend (java, grupi, pozicioni):
  `x[w][g][s]`. Gjithsej w·g·p variabla (32 × javë në rastin tonë).
- **Domain:** `{0, 1, …, n-1}` – ID e lojtarit.
- **Kufizimet:**
  - C1: në një javë çdo lojtar shfaqet saktë një herë.
  - C2: çdo çift lojtarësh takohet maksimumi një herë gjatë të gjitha javëve.
- **Gjendja:** lista e sheshtë e n·w lojtarëve (java pas jave, grupi pas grupi).

## 3. Objective function
Për çdo çift {a,b}, `m(a,b)` = sa herë ndodhen në të njëjtin grup.

```
f(S) = Σ_{çifte}  max(0, m(a,b) − 1)
```

- f ≥ 0, minimizohet.
- f = 0 ⇔ planifikim i vlefshëm (zgjidhje).
- Çdo takim i përsëritur kushton 1.

## 4. Landscape
- **Hapësira e gjendjeve:** çdo javë është permutacion i n lojtarëve
  (grupet = pjesë të njëpasnjëshme me p elemente) → (n!)^w gjendje.
- **Fqinji:** këmbimi i dy lojtarëve brenda së njëjtës javë
  → w · n(n−1)/2 fqinjë për gjendje.
- **Çfarë llogarit `landscape.py`:**
  - shpërndarjen e vlerave f (sa gjendje kanë f = 0, 1, 2, …)
  - minimumet globale (f = minimumi i hapësirës)
  - minimumet lokale (asnjë fqinj më i mirë) dhe minimumet lokale strikte
  - `exhaustive` – gjitha gjendjet (vetëm instanca të vogla);
    `sample` – 2000 gjendje të rastit (instanca më të mëdha).
- **Rezultat shembull** (2 grupe × 2, 2 javë, 576 gjendje):
  384 gjendje me f=0, 192 me f=2; 384 minimume globale, asnjë minimum lokal
  strikt → landscape me **plateau** të mëdha (shumë gjendje të barabarta,
  sepse renditja brenda grupit nuk ndikon në f). Plateau e bën kërkimin lokal
  të vështirë – arsye pse përdorim DFS sistematik.

## 5. DFS me Backtracking
1. Plotësohen vendet një nga një (javë → grup → pozicion).
2. Për çdo vend provohen lojtarët 0..n-1; kontrollohen C1 dhe C2.
3. Nëse lojtari plotëson kufizimet → vazhdo te vendi tjetër (thellësi).
4. Nëse asnjë lojtar nuk përshtatet → kthehu mbrapa (backtrack),
   zhbëj çiftet e shënuara, provo lojtarin tjetër te vendi i mëparshëm.
5. Kur plotësohen të gjitha vendet → zgjidhje (f = 0).

**Prerja (pruning):** kufizimet kontrollohen *para* vendosjes, kështu
degët e këqija ndërpriten herët (nuk presim të mbushet gjithë tabela).

**Thyerja e simetrisë:** java 1 fiksohet; lojtarët brenda grupit janë në
renditje rritëse; grupet renditen sipas lojtarit të parë. Hapësira bëhet
shumë më e vogël pa humbur zgjidhje.

**Rezultate (32 lojtarë, 8×4):**
| Javë | Rezultat |
|---|---|
| 3–5 | zgjidhje menjëherë (<0.01s) |
| 7, 9, 10 | timeout 20s – DFS i painformuar nuk mjafton |

Instanca e vogël 3×3, 4 javë gjendet me 28 nyje. Instanca 2×2 me 4 javë
është e pamundur – DFS e provon duke eksploruar gjithë hapësirën.

**Kompleksiteti:** rasti më i keq eksponencial; memoria O(thellësia) =
O(w·n) (vetëm rruga aktuale + matrica `met` n×n).

## Pyetje të mundshme në mbrojtje
- *Pse DFS dhe jo BFS?* Zgjidhja është në thellësi fikse (të gjitha vendet),
  DFS përdor memorie lineare; BFS do të ruante miliona gjendje.
- *A është DFS komplet?* Po, në hapësirë të fundme gjen zgjidhje nëse ekziston
  (testuar: raste të pamundura kthejnë "pa zgjidhje").
- *Si përmirësohet?* Heuristika (MRV), forward checking, kërkim lokal
  (tabu/simulated annealing mbi f), ose ndërtime algjebrike.
