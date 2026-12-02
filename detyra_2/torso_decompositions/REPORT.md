# Torso Decompositions me metaheuristika (kërkim lokal) — Raporti

**Tema e lëndës:** metaheuristikat, kërkimi lokal (Hill Climbing, Simulated Annealing), GRASP, optimizimi
me shumë objektiva (fronti Pareto, hypervolume)
**Kodi:** `torso/` (Python, vetëm libraria standarde). Rezultatet në `results/`.

---

## Kërkesat dhe ku trajtohen

| Kërkesa | Ku në raport | Ku në kod |
|---|---|---|
| 1. Modelimi i problemit Torso Decompositions (SpOC-3) dhe vlerësimi i zgjidhjeve si te ESA | §1, §3 | `torso/graph.py`, `torso/pareto.py` |
| 2. Zgjidhja me algoritme metaheuristike (kërkim lokal) | §4 | `torso/local_search.py`, `torso/optimize.py` |
| 3. Eksperimentet dhe rezultatet (dorëzimet për 3 grafet) | §5, §6 | `torso/experiments.py`, `results/` |

## 1. Problemi

Burimi: [SpOC-3 Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About)
(ESA Advanced Concepts Team, GECCO 2024), me të dhënat dhe përshkrimin në
[github.com/esa/SpOC3](https://github.com/esa/SpOC3).

- **Hyrja:** një graf i padrejtuar i lidhur G me kulmet {0, …, n − 1}.
- **Zgjidhja:** vektori x = [p<sub>1</sub>, …, p<sub>n</sub>, t], ku p është një permutacion i kulmeve dhe t ∈ {0, …, n − 1}.
- **Procesi i eliminimit:** kulmet merren sipas radhës në p. Për kulmin v, të gjithë fqinjët e tij që ende
  nuk janë marrë lidhen dy nga dy (brinjë të reja, *fill-in*), pastaj v hiqet. **Shkalla e eliminimit** e v
  është numri i këtyre fqinjëve (*outdegree* në grafin e orientuar sipas p).
- **Torsoja:** n − t kulmet e fundit të p. **Gjerësia** e torsos është shkalla më e madhe e eliminimit
  ndër to.
- **Objektivat:** maksimizo madhësinë e torsos (pra minimizo t) dhe minimizo gjerësinë. Fitnesi zyrtar
  është **[gjerësia, t]**, të dyja minimizohen.
- **Kufizimi:** nëse ndonjë shkallë eliminimi në të gjithë permutacionin (edhe para t) kalon 500,
  gjerësia llogaritet 501.
- **Dorëzimi:** deri në **20 vektorë**. Rezultati është **−HV** (hypervolume i pikave [gjerësia, t]) me
  pikën referuese **(n, n)**, pra sa më negativ aq më mirë.

Këto detaje i morëm nga kodi zyrtar i vlerësimit (UDP i ESA-s për pygmo, `_perm2fitness` dhe
`combine_scores`). Testi `test_matches_official_udp_on_random_graphs` krahason fitnesin tonë me një
përkthim rresht pas rreshti të atij kodi.

| Grafi | ID në ESA | n | m (brinjë) | shkalla max |
|---|---|---:|---:|---:|
| easy | `small-graph` | 1 357 | 2 280 | 7 |
| medium | `medium-graph` | 1 399 | 13 799 | 92 |
| hard | `large-graph` | 2 426 | 253 895 | 538 |

## 2. Analiza e problemit (çfarë e bën të vështirë dhe ku janë pikët)

**2.1 Gjerësia me t = 0 është treewidth.** Eliminimi sipas p ndërton një triangulim të G. Gjerësia e
gjithë permutacionit është kufi i sipërm i *treewidth* (gjerësisë së pemës) të G dhe minimumi i saj mbi
të gjitha p është saktësisht treewidth. Gjetja e saj është NP-e vështirë. Prandaj përdorim heuristika
dhe kërkim lokal.

**2.2 Kufij të poshtëm.** Nëse G ka një klikë me k kulme, kulmi i parë i klikës që eliminohet ka të paktën
k − 1 fqinj, kështu gjerësia ≥ k − 1. Në grafin **hard** gjetëm një klikë me **500 kulme**, kështu
gjerësia me t = 0 është ≥ 499. Heuristika min-degree jep 499, pra pika **(499, 0) është optimale**.
Për easy dhe medium kufiri i poshtëm (MMD+ ose klika) është shumë larg (4 dhe 25), kështu atje nuk e
dimë optimumin.

**2.3 Torsoja nuk varet nga renditja e prefiksit.** Pasi eliminohen kulmet e një bashkësie S (në çfarëdo
radhe), dy kulme të mbetura janë fqinjë nëse lidhen me një rrugë që kalon vetëm nëpër S. Kështu çdo
t i përgjigjet zgjedhjes së një **bashkësie S me t kulme**, që eliminohen para torsos.

**2.4 Ku janë pikët e HV.** Me pikën referuese (n, n), pika (w, t) mbulon drejtkëndëshin [w, n] × [t, n].
- Pika me t = 0 jep n · (n − w): **çdo njësi gjerësie më pak me t = 0 vlen n pikë** (1 357 te easy).
- Pjesa tjetër vjen nga pikat me gjerësi më të vogël se w<sub>0</sub>. Me një renditje greedy të zakonshme
  këto janë "të parëndësishme": gjerësia bie vetëm në klikën përfundimtare, pra t = n − w − 1 dhe
  kontributi është afërsisht w + 1 për çdo nivel gjerësie.
- Por kur grafi ka një **bërthamë të dendur** (si klika me 500 kulme te hard), mund ta eliminojmë
  bërthamën në prefiks dhe torsoja e madhe mbetet e hollë. Te hard kjo vlen rreth **+700 000** HV
  (§5, E1): 375 nga 500 kulmet e klikës nuk kanë asnjë fqinj jashtë saj, kështu eliminohen pa shtuar
  asnjë brinjë dhe gjerësia e torsos bie 1 me çdo kulm të eliminuar.

**2.5 Një permutacion jep një shkallëzim të tërë.** Për një permutacion me shkallë d<sub>1</sub>, …, d<sub>n</sub>,
çdo t jep pikën (max<sub>i≥t</sub> d<sub>i</sub>, t). Për gjerësinë w, t-ja më e mirë është pozicioni pas shkallës
së fundit > w. Prandaj çdo permutacion i gjetur jep shumë pika njëherësh.

## 3. Paraqitja dhe vlerësimi i shpejtë (`torso/graph.py`, `torso/local_search.py`)

- **Bitset:** fqinjësia e çdo kulmi është një numër i plotë Python (biti u = 1 nëse ka brinjë).
  Eliminimi i v është `adj[u] |= adj[v]` për çdo fqinj u, që Python e bën në C. Një vlerësim i plotë
  zgjat ~4 ms (easy), ~20 ms (medium) dhe ~100 ms (hard).
- **Vlerësim inkremental:** ruajmë një "fotografi" të grafit çdo 32 pozicione. Një lëvizje që ndryshon
  permutacionin nga pozicioni a rillogaritet vetëm nga fotografia para a.
- **Klika përfundimtare:** kur kulmet e mbetura janë klikë (shuma e shkallëve = r(r − 1)), shkallët e
  mbetura janë r − 1, …, 0 pa i eliminuar. Kjo heq pjesën më të shtrenjtë në grafet e dendur.
- **Ndërprerje e hershme:** vlerësimi i një kandidati ndalet sapo dihet se do të refuzohet (p.sh. një
  shkallë > w në një pozicion ≥ t-ja aktuale).

Të gjitha përshpejtimet janë të sakta. Testi `test_incremental_replay_is_exact` e krahason çdo lëvizje
me një rivlerësim të plotë.

## 4. Algoritmet

### 4.1 Heuristikat konstruktive (zgjidhjet fillestare)
- **min-degree:** elimino gjithmonë kulmin me shkallën më të vogël aktuale.
- **min-fill:** elimino kulmin që shton më pak brinjë të reja.
- **GRASP:** të dyja me barazime të rastësishme, shumë herë. Ruajmë më të mirat.
- **Peeling** (`torso/peel.py`), heuristika jonë për frontin: renditet torsoja me greedy, merret
  **bërthama** (klika përfundimtare, që e përcakton gjerësinë) dhe kulmi i saj me fill më të vogël kalon
  në prefiks. Përsëritet deri në fund. Çdo hap jep një pikë (gjerësia e torsos, t). Kulmet simpliciale
  (fill = 0) kalojnë disa njëherësh.

### 4.2 Kërkimi lokal: Simulated Annealing (`torso/local_search.py`)

| | |
|---|---|
| **Gjendja** | një permutacion (renditja e eliminimit) |
| **Fqinjësia** | *insert*: një kulm hiqet nga pozicioni i dhe futet në j. 45 % e lëvizjeve rreth kulmeve kritike (ato që e japin objektivin), 30 % nxjerrin një kulm nga klika përfundimtare para saj, pjesa tjetër të rastësishme (kryesisht afër) |
| **Kostoja A** (gjerësia me t = 0) | (w, Σ<sub>i</sub> 4<sup>d<sub>i</sub> − w</sup>): gjerësia, pastaj sa pozicione e arrijnë ose i afrohen asaj |
| **Kostoja B** (pika e frontit, gjerësia e synuar w) | (t, numri i pozicioneve me shkallë > w), ku t = 1 + pozicioni i fundit me shkallë > w |
| **Pranimi** | komponenti i parë (w ose t) nuk lejohet të përkeqësohet. Për të dytin, përkeqësimi δ pranohet me probabilitet e<sup>−δ/T</sup> |
| **Ftohja** | gjeometrike sipas kohës, T: 1 → 0.05 |
| **Hill Climbing** | i njëjti algoritëm me T ≈ 0 (pranon vetëm përmirësime dhe barazime) |

Kufizimi 500 respektohet gjithmonë: një kandidat me një shkallë > 500 refuzohet menjëherë.

### 4.3 Skema e plotë (`torso/optimize.py`)
1. **Ndërtimi** (paralelisht): GRASP me min-degree dhe min-fill, peeling deterministik dhe i
   rastësishëm, pastaj "lustrim": torsoja e secilës pikë të zgjedhur rirenditet me min-fill.
2. **Raunde kërkimi lokal**, deri në fund të kohës:
   - për secilën nga 20 pikat aktuale (w, t): SA me koston B, që ta zvogëlojë t;
   - për çdo boshllëk ndërmjet dy pikave fqinje: SA për një gjerësi të ndërmjetme, nisur nga pika me
     gjerësi më të vogël (pika të reja për frontin);
   - SA me koston A për pikën me t = 0 (përveç kur është arritur kufiri i poshtëm, si te hard).
3. Çdo permutacion i gjetur hyn në një **pishinë** me të gjitha pikat e shkallëzimit të tij (§2.5).
4. **Zgjedhja e 20 vektorëve:** nga pishina zgjidhen 20 pikat me HV maksimal me programim dinamik
   (i saktë, `pareto.best_subset`). Për pikat e renditura sipas w,
   HV = Σ<sub>j</sub> (n − w<sub>j</sub>)(t<sub>j−1</sub> − t<sub>j</sub>), kështu f[c][j] = max<sub>i</sub> f[c−1][i] + (n − w<sub>j</sub>)(t<sub>i</sub> − t<sub>j</sub>).

Pas çdo raundi ruhen pishina dhe skedari i dorëzimit, kështu optimizimi mund të ndalet në çdo kohë.

## 5. Eksperimentet

Numrat e plotë janë në `results/experiments.md` (`python3 -m torso.experiments`).

### E1 — Metodat konstruktive (HV i 20 pikave, më i madh = më mirë)

| graf | 20 vektorë të rastësishëm | min-degree | min-fill | peeling |
|---|---:|---:|---:|---:|
| easy | 1 417 067 | 1 813 181 | 1 813 181 | 1 823 990 |
| medium | 1 206 014 | 1 595 084 | 1 624 714 | 1 622 604 |
| hard | 4 217 675 | 4 793 652 | — | **5 497 636** |

- Vektorët e rastësishëm (si `udp.example()`) janë shumë larg. Çdo renditje greedy e ul gjerësinë shumë.
- **Peeling** e rrit HV te hard me **+704 000** (+15 %) kundrejt min-degree, sepse e shfrytëzon klikën
  e madhe (§2.4). Te easy fiton pak. Te medium min-fill është më i mirë, sepse atje fitimi vjen nga
  gjerësia me t = 0 (261 kundrejt 287 për min-degree).

### E2 — Gjerësia me t = 0 (easy), HC kundrejt SA, 90 s, nga min-fill (gjerësia 21)

| metoda | seed 1 | seed 2 | seed 3 |
|---|---:|---:|---:|
| Hill Climbing | 21 | 21 | 21 |
| Simulated Annealing | 21 | **20** | 21 |

HC ngec menjëherë në pllajë (asnjë lëvizje nuk e ul gjerësinë). SA, që pranon edhe përkeqësime të vogla
të komponentit të dytë, e gjeti një herë 20. Por gjerësia me t = 0 është e vështirë për kërkimin lokal:
fitimet e mëdha vijnë nga GRASP (min-fill me barazime të rastësishme jep deri në 19).

### E3 — Pikat e frontit (easy), HC kundrejt SA, 60 s, t mesatare nga 3 seed (më e vogël = më mirë)

| pika fillestare (w, t) | HC | SA |
|---|---:|---:|
| (3, 1088) | 1068.3 | 1068.7 |
| (9, 1038) | 992.7 | **956.0** |
| (14, 688) | **641.7** | 651.0 |

Kërkimi lokal e përmirëson çdo pikë të peeling-ut me 20–80 pozicione. SA dhe HC janë afër. SA është
më i mirë kur pllaja është e madhe (w = 9), HC kur përmirësimet janë të shumta dhe afër (w = 14).
Prandaj në optimizuesin e plotë SA ekzekutohet në raunde të shkurtra që rinisin nga zgjidhja më e mirë
(një formë *iterated local search*).

## 6. Rezultatet përfundimtare

Optimizuesi u ekzekutua në një laptop: easy dhe hard 5 orë (3 dhe 4 procese), medium ~3 orë
(4 procese). Rezultatet janë rillogaritur nga e para me `python3 -m torso evaluate` (score = −HV, më i
vogël = më mirë).

| graf | n | pas konstruktimit | rezultati përfundimtar | gjerësia me t = 0 | vektorë | HV maksimal i mundshëm (n²) |
|---|---:|---:|---:|---:|---:|---:|
| easy (`small-graph`) | 1357 | −1 824 930 | **−1 826 900** | 19 → **17** | 18 | 1 841 449 (99.2 %) |
| medium (`medium-graph`) | 1399 | −1 639 972 | **−1 641 957** | **261** | 20 | 1 957 201 (83.9 %) |
| hard (`large-graph`) | 2426 | −5 500 634 | **−5 501 817** | **499** (optimale) | 20 | 5 885 476 (93.5 %) |

- **easy:** kërkimi lokal (SA mbi gjerësinë) e uli gjerësinë me t = 0 nga 19 në 18 (raundi 18) dhe në 17
  (raundi 25), secili hap vlen ~1357 pikë HV. Gjerësitë e mundshme janë vetëm 0…17, prandaj 18 vektorë
  janë maksimumi i dobishëm (një vektor i 19-të do të ishte i dominuar nga (17, 0)).
- **medium:** gjerësia 261 me t = 0 erdhi nga GRASP min-fill. Raundet e SA-së përmirësuan pikat e
  ndërmjetme të frontit (+2 000 HV).
- **hard:** klika me 500 kulme e bën 499 kufi të poshtëm, pra pika (499, 0) është optimale. Pjesa tjetër
  e frontit vjen nga peeling dhe SA.

Pikat përfundimtare (gjerësia, t):

- **easy:** (0, 1356), (1, 1085), (2, 1071), (3, 1057), (4, 1047), (5, 1037), (6, 1029), (7, 1017),
  (8, 1011), (9, 934), (10, 905), (11, 777), (12, 713), (13, 671), (14, 428), (15, 207), (16, 204), (17, 0)
- **medium:** (7, 1375), (19, 1355), (31, 1337), (45, 1315), (57, 1295), (70, 1282), (84, 1268),
  (98, 1254), (112, 1240), (126, 1226), (140, 1212), (154, 1198), (168, 1180), (181, 1165), (196, 1089),
  (204, 1064), (219, 1030), (230, 1011), (245, 991), (261, 0)
- **hard:** (19, 2286), (39, 2112), (54, 1967), (67, 1723), (85, 1491), (99, 1320), (113, 1203),
  (127, 1016), (145, 912), (168, 802), (193, 697), (215, 609), (238, 515), (267, 405), (299, 300),
  (332, 234), (365, 168), (399, 100), (449, 50), (499, 0)

Dorëzimet janë në `results/submission_easy.json`, `submission_medium.json`, `submission_hard.json`
(formati i ESA-s) dhe ngarkohen në <https://optimize.esa.int/submit>.

## 7. Verifikimi (`test_torso.py`)

- Fitnesi krahasohet me një përkthim rresht pas rreshti të kodit zyrtar të ESA-s në 150 grafe të
  rastësishëm, në grafin easy dhe në shembullin e README (torso me madhësi 4 dhe gjerësi 2).
- Rasti i kufirit 500 (shkallë 600 para t → gjerësia 501) dhe vektori me kulm të përsëritur.
- Vlerësimi inkremental krahasohet me rivlerësimin e plotë pas 200 lëvizjeve të rastësishme.
- Hypervolume dhe zgjedhja e 20 pikave krahasohen me numërim shterues.
- Kufijtë e poshtëm krahasohen me treewidth e saktë (të gjitha permutacionet) në grafe të vegjël.
- Çdo dorëzim rivlerësohet nga e para në fund të optimizimit (`python3 -m torso evaluate`).

## 8. Kufizimet

- Gjerësia me t = 0 për easy dhe medium nuk dihet nëse është optimale. Kufijtë e poshtëm që kemi janë
  shumë të dobët.
- Kodi është në Python të pastër. Një implementim në C++ do të bënte 50–100× më shumë iteracione në të
  njëjtën kohë.
- Rezultati varet nga koha e dhënë. Optimizuesi mund të vazhdojë nga pishina e ruajtur
  (`--skip-construct`).
