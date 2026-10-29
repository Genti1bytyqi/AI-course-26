# 4. Search Trees – 8-Puzzle, Missionaries and Cannibals, Rotating Workforce Scheduling

```
python3 main.py          # zgjidh problemin + thellësinë, printon pemën dhe zgjidhjen
python3 -m unittest -v   # teste
```

## Skedarët
| Skedari | Çka bën |
|---|---|
| `tree.py` | `Node`, expand, ndërtimi + printimi i pemës, BFS, DFS (e përbashkët) |
| `eight_puzzle.py` | 8-Puzzle: gjendja, veprimet, qëllimi, kontrolli i zgjidhshmërisë |
| `missionaries.py` | Missionaries and Cannibals |
| `workforce.py` | Rotating Workforce Scheduling |
| `main.py` | menu: zgjidh problemin, printo pemën dhe zgjidhjen |

## 1. Çka është Search Tree?
- **Rrënja** = gjendja fillestare.
- **Nyja** (`Node`) = gjendja + prindi + veprimi që e solli + thellësia.
- **Zgjerimi (expand)** = gjenerojmë të gjithë fëmijët me `successors(state)`.
- **Gjethe** = nyje që s'zgjerohet (qëllimi, limiti i thellësisë, ose përsëritje).
- **Rruga e zgjidhjes** = ndjekim `parent` nga nyja qëllim deri te rrënja.

Të tre problemet kanë të njëjtën "ndërfaqe": `initial`, `successors`,
`is_goal`, `show`. Kështu i njëjti kod (`tree.py`) ndërton pemën për të tre.

**Pema ≠ grafi i gjendjeve.** E njëjta gjendje mund të shfaqet në shumë
nyje (rrugë të ndryshme). Nëse një nyje përsërit gjendje nga **dega e vet**
(cikël), e shënojmë `(përsëritje)` dhe s'e zgjerojmë – përndryshe pema
do ishte e pafundme (p.sh. Lart, Poshtë, Lart, Poshtë...).

## 2. 8-Puzzle
- **Gjendja:** tuple me 9 numra, 0 = vendi bosh. Qëllimi `123/456/78_`.
- **Veprimet:** lëviz boshin Lart / Poshtë / Majtas / Djathtas.
- **Faktori i degëzimit:** 2 (qoshe), 3 (anë), 4 (mes).
- **Gjendje të arritshme:** 9!/2 = 181 440 (gjysma s'kanë zgjidhje – kontroll
  me numrin e inversioneve: çift = ka zgjidhje).

```
123/_46/758
├── [Lart] _23/146/758
│   ├── [Poshtë] 123/_46/758  (përsëritje)
│   └── [Djathtas] 2_3/146/758
├── [Poshtë] 123/746/_58
│   ├── [Lart] 123/_46/758  (përsëritje)
│   └── [Djathtas] 123/746/5_8
└── [Djathtas] 123/4_6/758
    ├── [Lart] 1_3/426/758
    ├── [Poshtë] 123/456/7_8
    ├── [Majtas] 123/_46/758  (përsëritje)
    └── [Djathtas] 123/46_/758
```
Nyje për nivel (thellësia 0–6): `1, 3, 8, 15, 22, 39, 66` → rritje eksponenciale.

| Fillimi | Hapa | BFS nyje të zgjeruara |
|---|---|---|
| `123/_46/758` | 3 | 8 |
| `867/254/3_1` (më i vështiri) | 31 | 181 347 |

Për 31 hapa BFS e viziton pothuajse gjithë hapësirën (181 440).
DFS në 8-Puzzle gjen rrugë me **833 hapa** për rastin e thjeshtë – s'është optimal.

## 3. Missionaries and Cannibals
- **Gjendja:** `(M, C, B)` = misionarë, kanibalë në bregun e majtë, B = 1 varka majtas.
- **Fillimi** `(3,3,1)`, **qëllimi** `(0,0,0)`.
- **Veprimet:** varka bart `(1,0) (2,0) (0,1) (0,2) (1,1)`.
- **Kufizimi:** në asnjë breg kanibalët > misionarët (nëse ka misionarë) → `is_safe`.

```
MMMCCC|V~~~|
├── [0M1C ->] MMMCC |~~~V|     C
│   └── [0M1C <-] MMMCCC|V~~~|        (përsëritje)
├── [0M2C ->] MMMC  |~~~V|    CC
│   ├── [0M1C <-] MMMCC |V~~~|     C
│   └── [0M2C <-] MMMCCC|V~~~|        (përsëritje)
└── [1M1C ->] MMCC  |~~~V|    MC
    ├── [1M0C <-] MMMCC |V~~~|     C
    └── [1M1C <-] MMMCCC|V~~~|        (përsëritje)
```
Pema e plotë (pa cikle) ka vetëm **57 nyje**, nivelet:
`1, 3, 5, 6, 8, 4, 4, 4, 4, 4, 6, 8`. Në të ka **4 zgjidhje**, të gjitha me
**11 kalime**. BFS e gjen pas 13 nyjeve të zgjeruara.

## 4. Rotating Workforce Scheduling
3 punëtorë, një orar 3-javor që rrotullohet (punëtori 1 java 1, punëtori 2
java 2, ...; pas javës 3 → java 1). Pra orari = varg **ciklik** me 21 ditë.

- **Ndërrimet:** `D` ditë, `N` natë, `-` pushim.
- **Kërkesa:** H–P: 1 D + 1 N; Sh–Di: 1 D (pjesa tjetër pushim).
- **Kufizimet:** pas `N` s'vjen `D`; blloku i punës 2–5 ditë; blloku i pushimit 1–3 ditë.
  Kontrollohen edhe në kalim nga java e fundit te e para (ciklik).
- **Gjendja:** vargu i caktuar deri tani (p.sh. `"DN-"`), **veprimi:** cakto ditën e radhës.
- **Thellësia** = 21, çdo nivel = një ditë. Degët që shkelin kufizim prehen menjëherë.

```
(bosh)
├── [J1Hë=D] D
│   ├── [J1Ma=D] DD
│   └── [J1Ma=N] DN
├── [J1Hë=N] N
│   └── [J1Ma=N] NN
└── [J1Hë=-] -
    ├── [J1Ma=D] -D
    ├── [J1Ma=N] -N
    └── [J1Ma=-] --
```
Shembull prerjeje: `D-` mungon (bllok pune 1 ditë < 2), `ND` mungon (N → D),
`N-` mungon (bllok pune 1 ditë).
Pema e plotë: **13 750 nyje**, **309 orare valide** – të gjitha në thellësinë 21.

| Algoritmi | Nyje të zgjeruara |
|---|---|
| BFS | 12 993 |
| DFS | 86 |

Zgjidhja e DFS:
```
Java  Hë Ma Më En Pr Sh Di
   1  D  D  D  D  D  -  -
   2  N  N  N  -  -  D  D
   3  -  -  -  N  N  -  -
```

## 5. Pse BFS te dy të parat e DFS te i treti?
- **8-Puzzle, M&C:** duam **rrugën më të shkurtër** (sa më pak lëvizje) → BFS
  është optimal (çdo veprim kushton 1). Përdorim `visited` (graph search)
  që të mos e vizitojmë dy herë të njëjtën gjendje.
- **RWS:** s'ka "rrugë më të shkurtër" – çdo zgjidhje është në thellësinë 21.
  BFS duhet të kalojë të gjitha nivelet para se të arrijë te 21 (12 993 nyje);
  DFS shkon direkt poshtë dhe kthehet mbrapa vetëm kur pritet dega (86 nyje).

## Pyetje të mundshme në mbrojtje
- **Ç'dallim ka pema nga grafi?** Pema mund ta ketë të njëjtën gjendje në shumë
  nyje; grafi e ka çdo gjendje një herë.
- **Si e shmang pemën e pafundme?** Nuk e zgjeroj nyjen nëse gjendja e saj
  është te një paraardhës (`in_ancestors`), dhe/ose me limit thellësie.
- **Kompleksiteti?** BFS: kohë dhe memorie O(b^d). DFS: kohë O(b^m), memorie O(b·m)
  (b = degëzimi, d = thellësia e zgjidhjes, m = thellësia maksimale).
- **Pse disa 8-Puzzle s'kanë zgjidhje?** Çdo lëvizje e ruan paritetin e
  inversioneve, prandaj nga tek s'arrihet në çift (qëllimi ka 0).
