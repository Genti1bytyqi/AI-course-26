# Killer Sudoku me Constraint Programming — Raporti

**Temat e lëndës:** problemet me kufizime (CSP), backtracking, forward checking, konsistenca e harkut
(AC-3 / MAC), heuristikat e renditjes së variablave (MRV)
**Kodi:** `killer/` (Python, vetëm libraria standarde). Çdo numër më poshtë riprodhohet me
`python3 -m killer benchmark` (të dhënat bruto në `results/benchmark.csv`, tabela në `results/summary.md`).

---

## Kërkesat dhe ku trajtohen

| Kërkesa | Ku në raport | Ku në kod |
|---|---|---|
| 1. Modelimi i Killer Sudoku si CSP (variablat, domenet, kufizimet) | §2 | `killer/csp.py` (`KillerCSP`) |
| 2. Zgjidhja me teknika të Constraint Programming (BT, FC, MAC, MRV) | §3 | `KillerCSP.solve`, `propagate`, `cage_supports` |
| 3. Eksperimentet dhe krahasimi i algoritmeve | §4, §5, §6 | `killer/benchmark.py`, `results/` |

## 1. Problemi

Burimi: [sudoku.com/killer](https://sudoku.com/killer).

- Rrjetë 9×9, e ndarë në 9 rreshta, 9 kolona dhe 9 kuti 3×3. Çdo qelizë merr një shifër 1–9.
- Çdo rresht, kolonë dhe kuti përmban secilën shifër saktësisht një herë (si te Sudoku).
- Rrjeta është e ndarë edhe në **kafaze** (grupe qelizash fqinje të shënuara me vijë të ndërprerë). Çdo kafaz ka
  një **shumë**. Shifrat në kafaz duhet të japin këtë shumë dhe **nuk përsëriten brenda kafazit**.
- Ndryshe nga Sudoku i zakonshëm, **nuk ka shifra të dhëna**. E gjithë informata vjen nga shumat.

Shembull (`puzzles/hard_1.txt`): numri në qelizën e parë të kafazit është shuma, vijat janë kufijtë e kafazeve.
Shih `python3 -m killer solve puzzles/hard_1.txt`.

## 2. Modeli CSP

| | |
|---|---|
| **Variablat** | X<sub>r,c</sub> për r, c ∈ {1..9}: 81 variabla, një për qelizë |
| **Domenet** | D(X<sub>r,c</sub>) = {1, …, 9} |
| **Kufizimet e Sudoku-së** | AllDifferent(rreshti r), AllDifferent(kolona c), AllDifferent(kutia b): 27 kufizime |
| **Kufizimet e kafazeve** | për çdo kafaz K me shumë s: AllDifferent(K) ∧ Σ<sub>(r,c)∈K</sub> X<sub>r,c</sub> = s |

**Paraqitja në kod (`killer/csp.py`):**
- Domeni ruhet si **bitmask** 10-bitësh: biti v ndezur ⟺ vlera v është ende e mundshme. Prerjet dhe
  numërimi i vlerave bëhen me veprime bitësh, dhe kopjimi i 81 domeneve në çdo nyje është i lirë.
- AllDifferent kodohet si kufizime binare **X<sub>a</sub> ≠ X<sub>b</sub>** ndërmjet "fqinjëve" (*peers*):
  qelizat në të njëjtin rresht, kolonë, kuti ose kafaz. Çdo qelizë ka 20–26 fqinj.
- Kufizimi i shumës së kafazit është n-ar (lidh 1–9 variabla) dhe trajtohet nga propaguesi i vet (§3.3).
- Kafazet me një qelizë fiksojnë vlerën që në fillim (**konsistenca e nyjës**).

## 3. Algoritmet

Të gjitha janë kërkim me thellësi (DFS). Në çdo nyje zgjidhet një variabël e pacaktuar dhe provohen vlerat
e domenit të saj nga më e vogla te më e madhja. Ndryshimi është sa punë bëhet pas çdo caktimi.

### 3.1 BT — Backtracking i thjeshtë
Pas caktimit X = v kontrollohen vetëm kufizimet ku **të gjitha** variablat janë të caktuara: asnjë fqinj
me vlerën v dhe, nëse kafazi u mbush, shuma është e saktë. Domenet nuk ndryshojnë.

### 3.2 FC — Forward Checking
Pas caktimit X = v:
- v hiqet nga domenet e fqinjëve të pacaktuar;
- nëse kafazit të X i ka mbetur **saktësisht një** qelizë e pacaktuar, domeni i saj bëhet {s − shuma e pjesshme}.

Kur ndonjë domen mbetet bosh, dega ndërpritet menjëherë, pa pritur që të arrihet ajo variabël.

### 3.3 MAC — Maintaining Arc Consistency
Pas çdo caktimi propagohet deri në **pikë fikse** (algoritëm i tipit AC-3 me radhë qelizash dhe kafazesh):

- **AC për X<sub>a</sub> ≠ X<sub>b</sub>:** kur domeni i një qelize ka vetëm një vlerë, ajo vlerë hiqet nga të gjithë
  fqinjët. (Për kufizimin ≠ ky është saktësisht kushti i konsistencës së harkut.)
- **GAC për kafazin** (`cage_supports`): vlera v mbetet te qeliza i vetëm nëse ekziston një caktim i plotë i
  kafazit me shifra të ndryshme, brenda domeneve aktuale, me shumë s dhe X<sub>i</sub> = v (*support*).
  Kërkimi i mbështetjeve bëhet mbi gjendjet (i, used), ku i është qeliza e radhës dhe used bashkësia e
  shifrave të përdoruara (bitmask). Shuma e pjesshme varet vetëm nga used, prandaj ka të shumtën
  k·2<sup>9</sup> gjendje (me memoizim), jo 9<sup>k</sup> kombinime.

  Shembull: kafaz me 2 qeliza dhe shumë 3 ⟹ domenet bëhen {1, 2}. Kafaz me 3 qeliza dhe shumë 24 ⟹ {7, 8, 9}.
  Kafaz me 2 qeliza dhe shumë 10, ku njëra qelizë ka domenin {1, 2} ⟹ tjetra bëhet {8, 9}.

Çdo ndryshim domeni rifut në radhë qelizën (për ≠) dhe kafazin e saj (për GAC), derisa asgjë të mos ndryshojë.

### 3.4 MAC+ — MAC + arsyetim më i fortë për AllDifferent
Një AllDifferent me 9 variabla dhe 9 vlera nënkupton se **çdo shifër duhet të paraqitet** në njësi. Kufizimet
binare ≠ nuk e shohin këtë: nëse shifra 7 është e mundshme vetëm në një qelizë të rreshtit, AC për ≠ nuk e
cakton. MAC+ shton këtë rregull (*hidden single*): nëse v është e mundshme vetëm në një qelizë të njësisë,
ajo qelizë merr v. Nëse v nuk është e mundshme askund, dega dështon.

### 3.5 Renditja e variablave
- **static:** qeliza e parë e pacaktuar, rresht pas rreshti.
- **MRV** (*minimum remaining values*): qeliza me domenin më të vogël. Zgjedh "variablën që ka më shumë
  gjasa të dështojë" dhe e zbulon herët një degë të pashpresë. Për BT nuk ka kuptim, sepse BT nuk i ngushton
  domenet.

## 4. Enigmat

Zgjidhja e kërkesës funksionon me çdo enigmë në formatin tekst (`README.md`), p.sh. një nga sudoku.com e
shkruar me dorë. Për eksperimentet u gjeneruan 12 enigma (`killer/generator.py`):

1. Ndërtohet një rrjetë e plotë Sudoku e rastësishme.
2. Rrjeta ndahet në kafaze të lidhura pa shifra të përsëritura. Niveli përcakton madhësinë **e synuar** të
   kafazeve: *easy* 1–3 qeliza, *medium* 2–4, *hard* 2–5 (kafazet e mëdha lejojnë më shumë kombinime).
3. **Uniciteti:** zgjidhësi MAC+ kërkon deri në 2 zgjidhje. Nëse gjen 2, kafazi i një qelize ku ato ndryshojnë
   ndahet dhe kontrolli përsëritet. Kështu çdo enigmë ka **saktësisht një zgjidhje** (si te sudoku.com).
   Testi `test_generated_puzzles_are_unique` e verifikon këtë për të 12 enigmat.

Hapat 2 dhe 3 i ndryshojnë pak madhësitë (një qelizë e mbetur vetëm bashkohet me fqinjin, ose një kafaz
ndahet). Madhësitë reale në 12 enigmat:

| Niveli | Kafaze për enigmë | 1 qelizë | 2 | 3 | 4 | 5 | 6–7 |
|---|---|---:|---:|---:|---:|---:|---:|
| easy | 38–44 | 46 | 71 | 44 | 1 | – | – |
| medium | 26–32 | 15 | 32 | 41 | 21 | 4 | 3 |
| hard | 23–32 | 19 | 24 | 30 | 18 | 14 | 4 |

Pra niveli përshkruan madhësinë e kafazeve, jo vështirësinë e matur. Vështirësinë reale e tregon më mirë
numri i nyjeve të FC (§5): p.sh. `medium_1` dhe `medium_3` dolën më të vështira se shumica e *hard*.

## 5. Rezultatet

Kufiri i kohës: 30 s për enigmë dhe konfigurim. **Nyje** = numri i caktimeve të provuara.
81 nyje = zgjidhje pa asnjë kthim mbrapa (një caktim për qelizë).

| Algoritmi | Renditja | easy: zgj. | easy: nyje | easy: koha (s) | medium: zgj. | medium: nyje | medium: koha (s) | hard: zgj. | hard: nyje | hard: koha (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| bt | static | 4/4 | 422,943 | 0.158 | 4/4 | 50,554,476 | 17.385 | 3/4 | 25,185,398 | 9.532 |
| fc | static | 4/4 | 4,354 | 0.006 | 4/4 | 620,129 | 0.881 | 3/4 | 48,762 | 0.069 |
| fc | mrv | 4/4 | 2,383 | 0.005 | 4/4 | 1,010,138 | 2.149 | 3/4 | 35,145 | 0.072 |
| mac | static | 4/4 | 89 | 0.001 | 4/4 | 7,828 | 0.698 | 3/4 | 256 | 0.023 |
| mac | mrv | 4/4 | 85 | 0.001 | 4/4 | 808 | 0.092 | 4/4 | 118 | 0.012 |
| mac+ | static | 4/4 | 81 | 0.005 | 4/4 | 1,908 | 0.328 | 4/4 | 11,170 | 3.138 |
| mac+ | mrv | 4/4 | 81 | 0.004 | 4/4 | 282 | 0.062 | 4/4 | 84 | 0.010 |

Të gjitha zgjidhjet e gjetura u kontrolluan nga validatori i pavarur: OK.

Rezultatet për secilën enigmë janë në `results/benchmark_log.txt`.

## 6. Analiza

Numri i nyjeve për secilën enigmë (`—` = kufiri 30 s u arrit):

| Enigma | kafaze | bt static | fc static | fc mrv | mac static | mac mrv | mac+ static | mac+ mrv |
|---|---|---|---|---|---|---|---|---|
| easy_1 | 40 | 820,372 | 4,461 | 3,669 | 81 | 81 | 81 | 81 |
| easy_2 | 44 | 610,654 | 6,979 | 3,624 | 87 | 87 | 81 | 81 |
| easy_3 | 38 | 217,798 | 5,575 | 1,680 | 108 | 91 | 81 | 81 |
| easy_4 | 40 | 42,948 | 403 | 558 | 81 | 81 | 81 | 81 |
| medium_1 | 26 | 82,256,625 | 1,092,214 | 531,100 | 18,954 | 1,169 | 3,299 | 308 |
| medium_2 | 32 | 1,366,054 | 12,534 | 2,612 | 95 | 89 | 83 | 83 |
| medium_3 | 28 | 76,049,962 | 1,262,389 | 3,498,606 | 12,037 | 1,853 | 4,168 | 656 |
| medium_4 | 30 | 42,545,262 | 113,378 | 8,236 | 228 | 121 | 81 | 81 |
| hard_1 | 29 | 60,683,002 | 25,439 | 2,948 | 124 | 85 | 89 | 82 |
| hard_2 | 32 | 404,609 | 2,742 | 2,061 | 91 | 88 | 83 | 81 |
| hard_3 | 25 | 14,468,583 | 118,105 | 100,427 | 554 | 139 | 270 | 87 |
| hard_4 | 23 | — | — | — | — | 162 | 44,238 | 87 |

**1. Propagimi e zvogëlon hapësirën e kërkimit me disa rende madhësie.** BT i shikon kufizimet e kafazeve
vetëm kur kafazi mbushet, prandaj gabimet zbulohen shumë vonë. FC e shkurton kërkimin rreth 100 herë (*easy*: 422 943 → 4 354 nyje), sepse
heq vlerat e fqinjëve menjëherë. MAC (me MRV) e shkurton edhe 25–1 200 herë më shumë, sepse GAC e kafazit e
redukton domenin që para se të caktohet ndonjë qelizë e kafazit. Në enigmat *easy*, MAC e zgjidh enigmën
**pa asnjë kthim mbrapa** (81 nyje): vetëm propagimi mjafton.

**2. MRV ndihmon shumë vetëm kur propagimi është i fortë.** Me FC efekti është i përzier: në `medium_4`
MRV i ul nyjet nga 113 378 në 8 236, por në `medium_3` i rrit nga 1.26 M në 3.50 M, dhe mesatarja për
*medium* del më e keqe. FC i ngushton domenet pak, kështu që "domeni më i vogël" nuk tregon shumë për
cilën qelizë është vërtet më e kufizuar. Me MAC, MRV është gjithmonë më i mirë: në `hard_4` renditja
statike nuk e zgjidh enigmën për 30 s, ndërsa MRV e zgjidh me 162 nyje. Pas propagimit të plotë shumë
qeliza kanë 1–2 vlera, dhe MRV degëzon pikërisht aty, ku një zgjedhje e gabuar zbulohet menjëherë.

**3. Kufizimet "redundante" ia vlejnë.** Rregulli *hidden single* rrjedh logjikisht nga AllDifferent, por
propagimi i kufizimeve binare ≠ nuk e gjen. Me MRV, MAC+ e zvogëlon numrin e nyjeve deri në 3–4 herë kundrejt MAC
(p.sh. `medium_1`: 1 169 → 308, `hard_4`: 162 → 87) dhe zgjidh 9 nga 12 enigmat me ≤ 87 nyje, pra pothuajse
pa kërkim. Me renditje statike MAC+ nuk është gjithmonë më i mirë në mesatare (te *hard* përfshin `hard_4`,
që MAC statik nuk e zgjidh fare), gjë që tregon se propagimi dhe renditja duhet të kombinohen.

**4. Koha vs. nyjet.** Një nyje e MAC kushton shumë më shumë se një nyje e BT (propagim i plotë dhe kopjim
i domeneve). Megjithatë numri i nyjeve bie aq shumë sa MAC+/MRV ka kohën mesatare më të vogël në çdo nivel
(maksimumi 0.15 s, te `medium_3`), ndërsa BT arrin deri në 27 s për një enigmë *medium*.

**Përfundim:** Killer Sudoku zgjidhet në mënyrë efikase si CSP me **MAC + GAC për kafazet + hidden singles
+ MRV**: nën 0.2 s për secilën enigmë, me pak ose aspak kthim mbrapa. BT i thjeshtë provon deri në
88 milion caktime dhe nuk e zgjidh `hard_4` brenda 30 s. Kjo tregon pse propagimi i kufizimeve është
ideja kryesore e Constraint Programming: sa më shumë kufizimet "punojnë" para kërkimit, aq më pak kërkim duhet.

## 7. Verifikimi (`test_killer.py`)

- Propaguesi GAC i kafazit krahasohet me numërim shterues në 400 raste të rastësishme (domene dhe shuma
  të rastësishme, përfshirë shuma të pamundshme).
- Të gjitha konfigurimet (BT, FC, MAC, MAC+, static, MRV) gjejnë të njëjtat zgjidhje, dhe FC e MAC+ gjejnë
  të njëjtën **bashkësi** zgjidhjesh në enigma me shumë zgjidhje.
- Enigmat me shuma të ndryshuara: FC dhe MAC+ pajtohen nëse ka zgjidhje apo jo.
- Të 12 enigmat kanë zgjidhje unike.
- Çdo zgjidhje kontrollohet nga një validator i pavarur (`puzzle.violations`) që nuk e përdor modelin CSP.

## 8. Kufizimet e zgjidhjes

- Enigmat për eksperimente i gjeneruam vetë (me zgjidhje unike), sepse sudoku.com nuk i jep enigmat në
  format që lexohet nga programi. Një enigmë nga faqja mund të shkruhet me dorë në formatin tekst.
- Koha matet në Python dhe varet nga kompjuteri. Prandaj krahasimin kryesor e bëjmë me numrin e nyjeve.
- AllDifferent e trajtojmë me kufizime binare ≠ plus rregullin "hidden single". Ekzistojnë propagues më
  të fortë për AllDifferent (p.sh. algoritmi i Régin me çiftim në graf), por për këto enigma nuk ishin të nevojshëm.
