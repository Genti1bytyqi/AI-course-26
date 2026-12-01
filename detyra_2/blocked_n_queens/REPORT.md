# Blocked N-Queens me A* — Raporti

**Temat e lëndës:** kërkimi i painformuar, kërkimi i informuar (A*), heuristikat dhe pranueshmëria (admissibility)
**Kodi:** `bqueens/` (Python, vetëm libraria standarde). Çdo numër më poshtë riprodhohet me
`python3 -m bqueens benchmark` (të dhënat bruto në `results/*.csv`, tabelat në `results/summary.md`).

---

## Kërkesat dhe ku trajtohen

| Kërkesa | Ku në raport | Ku në kod |
|---|---|---|
| 1. Zgjidhja e problemit Blocked N-Queens me algoritmin A\* | §2, §3 | `bqueens/search.py`, `incremental.py`, `repair.py` |
| 2. Të paktën tri heuristika dhe krahasimi i tyre eksperimental | §4, §5 | `incremental.py`, `repair.py`, `benchmark.py` |
| 3. Propozimi i një heuristike të pranueshme (admissible) bazuar në rezultatet | §6 | `h5_hall`, `h_matching`, `admissibility.py` |

## 1. Problemi

Burimi: [ASP Competition — Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml).

- Vendosen **N mbretëresha** në një tabelë **N×N**.
- Disa katrorë janë **të bllokuar** dhe nuk mund të mbajnë mbretëreshë.
- Asnjë çift mbretëreshash nuk mund të ndajë të njëjtin **rresht, kolonë ose diagonale**.
- Katrorët e bllokuar vetëm ndalojnë vendosjen. Ata **nuk** e ndalin vijën e sulmit të mbretëreshës
  (përshkrimi i problemit nuk jep një përjashtim të tillë).
- Hyrja: faktet `num(1). … num(N).` dhe `block(i,j).`. Dalja: një fakt `queen(i,j).` për secilën mbretëreshë.

Shembulli nga faqja e problemit (N = 4, të bllokuar (1,1), (2,2), (4,3)), i zgjidhur nga programi ynë:

```
# . Q .        queen(1,3). queen(2,1). queen(3,4). queen(4,2).
Q # . .
. . . Q
. Q # .
```

Ndryshe nga N-Queens i zakonshëm (që ka zgjidhje për çdo N ≥ 4), një instancë me katrorë të bllokuar
**mund të mos ketë zgjidhje**. Prandaj zgjidhësi duhet edhe të gjejë zgjidhje, edhe të vërtetojë që nuk ka.

## 2. Pse A* kërkon kujdes këtu

A* gjen **rrugën më të lirë** deri te qëllimi. Në modelin e zakonshëm konstruktiv çdo zgjidhje ka të
njëjtën kosto (N vendosje), kështu që "më e lira" nuk thotë asgjë dhe f = g + h shpesh është e njëjtë për
çdo nyje. Për këtë arsye problemin e modelojmë në dy mënyra:

| | **Formulimi A — inkremental** | **Formulimi B — riparim** |
|---|---|---|
| Gjendja | mbretëresha në rreshtat 1..k, asnjë e sulmuar, asnjë në katror të bllokuar | N mbretëresha, një për rresht, në katrorë të lirë; konfliktet lejohen |
| Fillimi | tabelë bosh | një vendosje e dhënë (e rastësishme) |
| Veprimi | vendos një mbretëreshë në rreshtin k+1 në një katror të lirë e të pasulmuar | lëviz një mbretëreshë në një katror tjetër të lirë në rreshtin e saj |
| Kostoja e hapit | 1 | 1 |
| Qëllimi | k = N | asnjë çift mbretëreshash nuk sulmohet |
| Kuptimi i rrugës optimale | asnjë, çdo zgjidhje kushton N | **numri më i vogël i lëvizjeve** për ta riparuar vendosjen |
| Kostoja e vërtetë e mbetur h\*(s) | N − k nëse s mund të plotësohet, ∞ nëse jo | numri real minimal i lëvizjeve |

Në A, heuristika vendos **sa shpejt** gjendet zgjidhja dhe nëse rrugët pa krye priten herët.
Në B, ajo vendos edhe nëse përgjigjja është **optimale**. Pikërisht aty pranueshmëria ka rëndësi.

Çdo rresht ka nevojë për saktësisht një mbretëreshë, kështu që mbushja e rreshtave me radhë nuk humb
asnjë zgjidhje. Të dy hapësirat e gjendjeve janë të fundme, prandaj të gjithë algoritmet e kërkimit në
graf më poshtë janë të plotë (complete).

## 3. Algoritmet (`bqueens/search.py`)

- **BFS:** radhë FIFO, testi i qëllimit kur nyja gjenerohet.
- **DFS:** stivë LIFO.
- **UCS:** radhë me prioritet sipas g.
- **A\*:** radhë me prioritet sipas f = g + h. Barazimet zgjidhen në favor të g më të madh (nyja më e
  thellë), pastaj FIFO. Një fëmijë me h = ∞ pritet (prune). Nëse gjendet një rrugë më e lirë drejt një
  gjendjeje të zgjeruar më parë, ajo gjendje rihapet, kështu A\* mbetet optimal me çdo h të pranueshme,
  edhe kur nuk është konsistente.

Të katër janë kërkime në graf me zbulim të dublikatave dhe me kufi opsional për numrin e nyjeve të zgjeruara.

## 4. Heuristikat (kërkesa 2)

### Formulimi A (`bqueens/incremental.py`)

Le të jetë k numri i mbretëreshave të vendosura, dhe **domeni** i një rreshti bosh katrorët e tij të lirë
që ende nuk janë të sulmuar.

| Emri | Përkufizimi | E pranueshme? | Ideja |
|---|---|---|---|
| **h1_remaining** | N − k | po | Pikë reference: f = N për çdo nyje |
| **h2_dead_end** | ∞ nëse ndonjë rresht bosh ka domen bosh, përndryshe N − k | po | Forward checking: zbulon herët rrugët pa krye |
| **h3_constrainedness** | Σ mbi rreshtat bosh e N / \|domeni\| (∞ nëse një domen është bosh) | **jo** | Prefero gjendjet ku rreshtat e mbetur kanë ende shumë mundësi |
| **h4_lost_squares** | (N − k)·(1 + humbur/lirë), ku *humbur* = katrorët e lirë në rreshtat bosh që tani janë të sulmuar | **jo** | Vlera më pak kufizuese: ndëshko vendosjet që heqin shumë katrorë |
| **h5_hall** *(e propozuar, §6)* | ∞ nëse rreshtat bosh nuk mund t'u çiftohen kolonave të ndryshme, përndryshe N − k | po | Zbulim më i fortë i rrugëve pa krye |

h3 dhe h4 e mbivlerësojnë koston. Te h3 çdo term është ≥ 1 dhe bëhet > 1 sapo humbet një katror i
rreshtit, kështu h3 > N − k = h\*. h4 është > N − k sapo humbet ndonjë katror.

### Formulimi B (`bqueens/repair.py`)

Grafi i konflikteve: një kulm për çdo mbretëreshë, një brinjë për çdo çift mbretëreshash që sulmojnë njëra-tjetrën.

| Emri | Përkufizimi | E pranueshme? | Pse |
|---|---|---|---|
| **h0_zero** | 0 | po | A\* bëhet UCS. Përdoret si e vërteta për optimumin |
| **h_pairs** | numri i çifteve që sulmohen (brinjët) | **jo** | Një lëvizje e mbretëreshës që sulmon k të tjera heq k çifte |
| **h_conflicted** | numri i mbretëreshave në të paktën një konflikt | **jo** | Dy mbretëresha që sulmojnë të njëjtën të tretë rregullohen të dyja duke lëvizur atë të tretën |
| **h_matching** *(e propozuar, §6)* | madhësia e një çiftimi (matching) në grafin e konflikteve | po | Shih §6 |

Kundërshembull i vogël (pa katrorë të bllokuar, N = 4): të katër mbretëreshat në një kolonë. Optimumi i
vërtetë është 3 lëvizje. h_pairs = 6 dhe h_conflicted = 4 e mbivlerësojnë. h_matching = 2 jo.
Ky rast është një nga testet.

## 5. Eksperimentet dhe rezultatet (rezultatet e kërkesës 2)

**Konfigurimi**
- Instanca të rastësishme: N ∈ {6, 8, 10, 12, 16, 20, 25}, dendësia e bllokimit ∈ {10%, 20%, 30%}, 3 seed për secilën.
- *planted*: një zgjidhje e fshehtë e rastësishme mbahet e lirë, kështu instanca ka zgjidhje. *unplanted*:
  katrorët e bllokuar janë uniformë, kështu instanca mund të mos ketë zgjidhje.
- 126 instanca × 8 algoritme. Kufiri: 50 000 nyje të zgjeruara për ekzekutim.
- Çdo zgjidhje e kthyer u kontrollua nga një validator i pavarur. Të gjitha ishin të vlefshme.

### 5.1 Eksperimenti 1 — Formulimi A, të gjithë algoritmet

| algoritmi | të zgjidhura | të vërtetuara pa zgjidhje | arritën kufirin | mediana e nyjeve të zgjeruara | mesatarja ms |
|---|---|---|---|---|---|
| BFS | 54 | 1 | 71 | 50 000 | 103 |
| UCS | 54 | 1 | 71 | 50 000 | 173 |
| DFS | 102 | 1 | 23 | 585 | 30 |
| A\*[h1_remaining] | 102 | 1 | 23 | 585 | 33 |
| A\*[h2_dead_end] | 115 | 1 | 10 | 215 | 101 |
| A\*[h3_constrainedness] | 73 | 1 | 52 | 3 171 | 2 658 |
| A\*[h4_lost_squares] | 93 | 1 | 32 | 265 | 2 498 |
| **A\*[h5_hall]** | **125** | **1** | **0** | **121** | **71** |

Mesatarja e nyjeve të zgjeruara sipas madhësisë së tabelës. "kufi" numëron ekzekutimet që arritën
kufirin; ato nuk hyjnë në mesatare.

| algoritmi | N=6 | N=8 | N=10 | N=12 | N=16 | N=20 | N=25 |
|---|---|---|---|---|---|---|---|
| BFS | 66 | 628 | 9 002 | 42 283 (17 kufi) | të gjitha kufi | të gjitha kufi | të gjitha kufi |
| DFS / A\*[h1] | 34 | 93 | 260 | 479 | 5 599 | 25 805 (10 kufi) | 27 369 (13 kufi) |
| A\*[h2] | 18 | 44 | 98 | 171 | 2 226 | 18 293 (4 kufi) | 20 553 (6 kufi) |
| A\*[h3] | 17 | 81 | 549 | 3 812 | 43 957 (16 kufi) | të gjitha kufi | të gjitha kufi |
| A\*[h4] | 14 | 31 | 108 | 301 | 4 569 | 28 704 (14 kufi) | të gjitha kufi |
| **A\*[h5]** | 15 | 32 | 68 | 102 | 1 265 | 11 452 | 8 909 |

### 5.2 Eksperimenti 2 — Formulimi B, riparimi me numër minimal lëvizjesh

Instanca planted, N ∈ {5, 6, 7, 8}, dendësia 15%, 6 seed, vendosje fillestare e rastësishme, kufiri 100 000 nyje.

| heuristika | e pranueshme | të zgjidhura | **përgjigje jo-optimale** | h(fillimi) > optimumi | mesatarja e nyjeve të zgjeruara |
|---|---|---|---|---|---|
| h0_zero (UCS) | po | 19 / 24 | 0 | 0 | 8 372 |
| h_pairs | jo | 24 / 24 | **6 nga 19** (deri +2 lëvizje) | 18 nga 19 | 23 |
| h_conflicted | jo | 24 / 24 | **7 nga 19** (deri +2 lëvizje) | 19 nga 19 | 32 |
| **h_matching** | po | **24 / 24** | **0** | 0 | 112 |

Shënime:
- UCS arriti kufirin në 5 nga 6 rastet me N = 8. Në 19 instancat ku UCS përfundoi,
  A\*[h_matching] dha çdo herë saktësisht të njëjtën kosto.
- "Jo-optimale" numërohet kundrejt optimumit të UCS, kështu përfshihen vetëm ato 19 instanca.
- Nëse optimumi i h_matching përdoret si referencë (i vlefshëm sipas §6), h_pairs kthen gjithsej 14
  lëvizje të tepërta në të 24 ekzekutimet, dhe h_conflicted 14. Rasti më i keq është +3 lëvizje
  (h_pairs, një instancë me N = 8 ku UCS nuk përfundoi).

### 5.3 Eksperimenti 3 — Kontrolli i saktë kundrejt h\*

Në tabela të vogla (N ∈ {5, 6}, 5 seed) llogaritëm h\* të vërtetë për **çdo** gjendje:
- Formulimi A: DFS e plotë mbi të gjitha vendosjet e pjesshme të arritshme.
- Formulimi B: BFS me shumë burime nga të gjitha zgjidhjet. Lëvizjet mund të kthehen mbrapsht, kështu
  kjo distancë është saktësisht h\*.

**Formulimi A** (318 gjendje që mund të plotësohen, 909 gjendje pa krye):

| heuristika | h > h\* | max(h − h\*) | rrugë pa krye të zbuluara |
|---|---|---|---|
| h1_remaining | 0 % | 0 | 0 / 909 |
| h2_dead_end | 0 % | 0 | 504 / 909 |
| h3_constrainedness | 81.8 % | 12.0 | 504 / 909 |
| h4_lost_squares | 75.5 % | 2.4 | 504 / 909 |
| **h5_hall** | **0 %** | **0** | **619 / 909** |

**Formulimi B** (90 790 gjendje):

| heuristika | h > h\* | max(h − h\*) | mesatarja h / h\* |
|---|---|---|---|
| h0_zero | 0 % | 0 | 0.00 |
| h_pairs | 61.3 % | 10 | 1.30 |
| h_conflicted | 66.7 % | 4 | 1.29 |
| **h_matching** | **0 %** | **0** | **0.57** |

### 5.4 Çfarë tregojnë rezultatet

1. **Kërkimi i painformuar nuk shkallëzohet.** BFS dhe UCS duhet të vizitojnë çdo vendosje të pjesshme
   në thellësinë k para thellësisë k + 1. Ato dorëzohen që nga N = 12. DFS zbret direkt në thellësinë N
   dhe del shumë më mirë.
2. **A\* me h1 sillet saktësisht si DFS** (i njëjti numër nyjesh në çdo ekzekutim). Me f = N kudo,
   vetëm zgjidhja e barazimeve (më e thella e para) vendos rendin. Një heuristikë që është e njëjtë për
   të gjitha nyjet nuk jep informacion, prandaj h1 llogaritet si pikë reference e painformuar.
3. **Zbulimi i rrugëve pa krye është ajo që ndihmon në Formulimin A.** h2 tashmë pret shumë gjendje
   që nuk mund të plotësohen dhe zgjidh 115 nga 126.
4. **h3 dhe h4 jo të pranueshme i përkeqësojnë gjërat këtu.** Ato e bëjnë f të rritet ndërsa tabela
   mbushet. A\* atëherë kthehet vazhdimisht te nyjet e cekëta e pak të kufizuara dhe sillet më shumë si
   kërkimi në gjerësi: radha (frontier) arrin mesatarisht 135 000–167 000 nyje, kundrejt 54 për h1, plus 40–60× më shumë kohë
   për nyje. Në A ato nuk mund të japin përgjigje të gabuar, sepse çdo qëllim kushton N. Por kushtojnë
   shumë punë.
5. **Në Formulimin B, mbivlerësimi kushton optimalitetin.** h_pairs dhe h_conflicted janë shumë të
   shpejta (23–32 nyje), por afërsisht një përgjigje në tre përdor më shumë lëvizje se ç'duhet. Kontrolli i
   saktë e shpjegon: ato mbivlerësojnë në 61–67 % të të gjitha gjendjeve.
6. **Çfarë e bën të mirë një heuristikë të pranueshme.** Nga h2 dhe h3/h4: sinjali i dobishëm në A
   është vërtetimi që një gjendje është pa krye, jo renditja e gjendjeve të gjalla. Nga h_pairs dhe
   h_conflicted: sinjali i dobishëm në B është numërimi i konflikteve, por pa e numëruar të njëjtën lëvizje
   dy herë. Këto dy mësime japin heuristikat e §6.

## 6. Heuristikat e pranueshme të propozuara (kërkesa 3)

### 6.1 h_matching për Formulimin B — propozimi kryesor

> **h_matching(s)** = madhësia e një çiftimi M në grafin e konflikteve të s, pra një bashkësi çiftesh
> që sulmohen ku asnjë mbretëreshë nuk shfaqet dy herë. M ndërtohet në mënyrë lakmitare (greedy), duke
> marrë fillimisht çiftet e mbretëreshave me shkallë të ulët.

**Vërtetimi i pranueshmërisë.**
1. Le të jetë X bashkësia e mbretëreshave që lëviz një riparim optimal. Çdo çift që sulmohet në s duhet
   ta humbasë konfliktin. Një çift ku të dyja mbretëreshat qëndrojnë në vend e ruan konfliktin, kështu çdo
   brinjë ka të paktën një skaj në X. Kjo e bën X një mbulim kulmesh (vertex cover), dhe
   h\*(s) ≥ |X| ≥ mbulimi minimal i kulmeve.
2. Brinjët e një çiftimi nuk ndajnë asnjë kulm. Një mbulim kulmesh ka nevojë për një kulm të ndryshëm për
   secilën prej tyre, kështu mbulimi minimal i kulmeve ≥ |M|.
3. Bashkë: **h_matching(s) = |M| ≤ h\*(s)**. Gjithashtu h = 0 saktësisht në gjendjet qëllim.

Ndërtohet mbi numërimin e konflikteve te h_pairs dhe h_conflicted, por heq numërimin e dyfishtë të tyre.
Një mbretëreshë në shumë konflikte mund të numërohet vetëm një herë, sepse mund të jetë në më së shumti
një çift të çiftuar. Kushton O(N²) për gjendje.

**Dëshmia.**
- Nuk mbivlerësoi asnjëherë në 90 790 gjendjet e kontrolluara saktësisht.
- Ktheu optimumin e vërtetë në çdo rast ku optimumi dihet.
- Zgjeron rreth **75× më pak nyje se UCS** (112 kundrejt 8 372 mesatarisht, dhe UCS dështon te N = 8).
- Është më pak e informuar se heuristikat jo të pranueshme (mesatarja h/h\* = 0.57). Ky është çmimi i
  garancisë së optimalitetit.

Shënim: një çiftim maksimal do të ishte kufiri më i fortë i këtij lloji. Një çiftim lakmitar (maximal)
është më i vogël ose i barabartë, kështu mbetet i pranueshëm dhe llogaritet më lirë.

### 6.2 h5_hall për Formulimin A

> **h5_hall(s)** = ∞ nëse rreshtave bosh nuk mund t'u caktohet secilit një kolonë **e ndryshme** nga
> domenet e tyre (nuk ka çiftim të përsosur bipartit rreshta → kolona, pra kushti i Hall-it dështon);
> përndryshe N − k.

**Vërtetimi i pranueshmërisë.** Duke injoruar rregullin e diagonaleve mes mbretëreshave që ende duhen
vendosur, marrim një problem të relaksuar. Çdo plotësim real i s është gjithashtu plotësim i problemit të
relaksuar, dhe plotësimi i relaksuar i jep çdo rreshti bosh kolonën e vet. Kështu nëse s mund të
plotësohet, çiftimi ekziston dhe h5 = N − k = h\*(s). h5 kthen ∞ vetëm për gjendje që me të vërtetë nuk
mund të plotësohen, ku h\* = ∞. Pra h5 ≤ h\* gjithmonë.

E zgjeron h2: një domen bosh është rasti i veçantë i kushtit të Hall-it me një rresht. Kap gjithashtu raste
si *dy rreshta, kolona e vetme e lirë e të cilëve është e njëjta*, të cilat h2 i humbet. Në kontrollin e
saktë zbuloi **619 / 909** rrugë pa krye kundrejt **504** për h2. Ishte i vetmi algoritëm që zgjidhi
**të 125 instancat me zgjidhje** dhe vërtetoi atë pa zgjidhje. Zgjeroi 2.7× më pak nyje se h2 dhe 4× më
pak se DFS mesatarisht.

## 7. Përfundimi

- **Kërkimi i painformuar** (BFS, UCS) dështon shpejt. DFS funksionon vetëm sepse zgjidhjet janë të thella.
- **A\* me h konstante** është thjesht DFS. Një heuristikë duhet t'i dallojë gjendjet që të ndihmojë.
- **Heuristikat jo të pranueshme** ishin ose të ngadalta (h3, h4 në Formulimin A) ose të shpejta por
  të gabuara për optimalitetin (h_pairs, h_conflicted në Formulimin B).
- **Dy heuristikat e pranueshme të propozuara** e mbajnë A\* korrekt dhe optimal dhe japin rezultatet më të mira:
  - h5_hall: prerje e rrugëve pa krye me relaksimin e çiftimit rreshta/kolona.
  - h_matching: kufi i poshtëm me çiftim për mbulimin e kulmeve të grafit të konflikteve.

## 8. Riprodhimi

```bash
python3 -m unittest -v                      # 13 teste
python3 -m bqueens solve instances/example_4.lp
python3 -m bqueens solve instances/example_4.lp --formulation repair --seed 2
python3 -m bqueens benchmark                # ~80 min në laptop; --quick për provë të shpejtë
```
