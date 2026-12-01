# Ulja e mysafirëve në tavolina — Formula SAT

**Tema e lëndës:** logjika propozicionale, forma normale konjuktive (CNF), problemi SAT
**Kodi:** `seating/` (Python, vetëm libraria standarde). Formula ndërtohet në `seating/encoding.py`
dhe zgjidhet me zgjidhësin CDCL në `seating/solver.py`.

---

## Kërkesat dhe ku trajtohen

| Kërkesa | Ku në raport | Ku në kod |
|---|---|---|
| 1. Variablat propozicionale të problemit | §2 | `Encoder.x` në `seating/encoding.py` |
| 2. Formula SAT (CNF) për të gjitha kushtet: një tavolinë për mysafir, kapaciteti, çiftet që nuk ulen bashkë, çiftet që ulen bashkë, balanci i gjinisë | §3, §4, §5 | `seating/encoding.py` |
| 3. Kontrolli që formula është e saktë (zgjidhja dhe verifikimi) | §6, §7, §8 | `seating/solver.py`, `instance.violations`, `test_seating.py` |

## 1. Problemi

- **n = 100** mysafirë M1..M100, **T = 10** tavolina, **S = 10** karriga për tavolinë.
- **K** = lista e çifteve (a, b) që **nuk** mund të ulen në të njëjtën tavolinë.
- **B** = lista e çifteve (a, b) që **duhet** të ulen në të njëjtën tavolinë.
- Secili mysafir ka gjini: **M** (bashkësia e burrave) ose **F** (bashkësia e grave).
- Në çdo tavolinë, dallimi ndërmjet numrit të burrave dhe grave është **|m − f| ≤ d**, me **d = 3**.

**Interpretimi.** Kushti i gjinisë zbatohet për secilën tavolinë (jo vetëm për ahengun si tërësi),
sepse vetëm ashtu varet nga vendosja. Gjinia e secilit mysafir është e dhënë në hyrje (M ose F). Renditja e karrigave brenda tavolinës nuk ka rëndësi; prandaj
modelojmë vetëm tavolinën e secilit mysafir. Kjo e zvogëlon formulën 10 herë pa humbur asnjë zgjidhje
(çdo ndarje në tavolina mund të shtrihet në karriga në çfarëdo renditjeje).

## 2. Variablat

Për çdo mysafir g ∈ {1..n} dhe tavolinë t ∈ {1..T}:

> **x<sub>g,t</sub> = e vërtetë** ⟺ mysafiri g ulet në tavolinën t.

Gjithsej n·T = **1000** variabla kryesore. Në DIMACS: x<sub>g,t</sub> = (g − 1)·T + t.
Variablat ndihmëse s (numëruesit, §4) marrin numrat pas 1000.

## 3. Formula

Formula është konjuksioni i grupeve të klauzolave:

**F = C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5 ∧ C6 (∧ C7 ∧ C8)**

### C1 — secili mysafir ulet në të paktën një tavolinë

$$\bigwedge_{g=1}^{n} \Big( x_{g,1} \lor x_{g,2} \lor \dots \lor x_{g,T} \Big)$$

### C2 — secili mysafir ulet në të shumtën një tavolinë

$$\bigwedge_{g=1}^{n} \; \bigwedge_{1 \le t < u \le T} \big( \lnot x_{g,t} \lor \lnot x_{g,u} \big)$$

C1 ∧ C2 = "saktësisht një tavolinë" për çdo mysafir.

### C3 — kapaciteti i tavolinës

$$\bigwedge_{t=1}^{T} \Big( \sum_{g=1}^{n} x_{g,t} \le S \Big)$$

Meqë n = T·S = 100 dhe secili mysafir ka saktësisht një tavolinë, C3 nënkupton që **çdo tavolinë ka
saktësisht 10** mysafirë (nëse një tavolinë do të kishte < 10, një tjetër do të kishte > 10).

### C4 — çiftet që nuk mund të ulen bashkë: për çdo (a, b) ∈ K

$$\bigwedge_{t=1}^{T} \big( \lnot x_{a,t} \lor \lnot x_{b,t} \big)$$

### C5 — çiftet që duhet të ulen bashkë: për çdo (a, b) ∈ B

$$\bigwedge_{t=1}^{T} \big( x_{a,t} \leftrightarrow x_{b,t} \big)
\;\equiv\; \bigwedge_{t=1}^{T} \big( \lnot x_{a,t} \lor x_{b,t} \big) \land \big( x_{a,t} \lor \lnot x_{b,t} \big)$$

Kalueshmëria (M1–M2 dhe M2–M3 ⇒ M1–M3) del vetvetiu nga formula; nuk duhet shtuar veçmas.

### C6 — balanci i gjinisë

Le të jenë m<sub>t</sub> = Σ<sub>g∈M</sub> x<sub>g,t</sub> dhe f<sub>t</sub> = Σ<sub>g∈F</sub> x<sub>g,t</sub>.
Kushti është |m<sub>t</sub> − f<sub>t</sub>| ≤ 3. Meqë çdo tavolinë është plot, m<sub>t</sub> + f<sub>t</sub> = 10, pra

$$|m_t - f_t| \le 3 \iff |2m_t - 10| \le 3 \iff 3.5 \le m_t \le 6.5 \iff m_t \in \{4, 5, 6\}$$

që është e njëvlershme me dy kufizime "të shumtën":

$$\bigwedge_{t=1}^{T} \Big( \sum_{g \in M} x_{g,t} \le 6 \Big) \land \Big( \sum_{g \in F} x_{g,t} \le 6 \Big)$$

(f<sub>t</sub> ≤ 6 ⟺ m<sub>t</sub> ≥ 4). Në përgjithësi kufiri është U = ⌊(S + d) / 2⌋.
Kodi trajton edhe rastin kur tavolinat nuk janë plot (n < T·S): atëherë kodohen drejtpërdrejt
m − f ≤ d dhe f − m ≤ d si Σ<sub>M</sub> x + Σ<sub>F</sub> ¬x ≤ d + |F| (dhe anasjelltas).

### C7 — thyerja e simetrisë (opsionale, nuk e ndryshon plotësueshmërinë)

Tavolinat janë identike: çdo zgjidhje ka 10! = 3 628 800 kopje me tavolina të riemërtuara. Kur formula
nuk ka zgjidhje, zgjidhësi do t'i provonte të gjitha. Kërkojmë që tavolinat të "hapen" sipas radhës:
tavolina t mund të përdoret nga mysafiri g vetëm nëse tavolina t − 1 përdoret nga ndonjë mysafir para tij.

$$\bigwedge_{g=1}^{n} \; \bigwedge_{t=2}^{T} \Big( \lnot x_{g,t} \lor \bigvee_{h<g} x_{h,t-1} \Big)$$

Çdo ulje e vlefshme mund të riemërtohet sipas radhës së paraqitjes së parë, prandaj C7 ruan
të paktën një zgjidhje sa herë që ka zgjidhje. (Për g = 1 klauzola bëhet ¬x<sub>1,t</sub> për t ≥ 2,
pra M1 ulet gjithmonë në tavolinën 1.)

### C8 — kontrolli global i numërimit (i nënkuptuar)

Nëse |M| > T·U ose |F| > T·U (p.sh. 70 burra, por maksimumi 10·6 = 60), formula është e
pakënaqshme. Kjo rrjedh nga C1–C6, por prova me rezolucion e këtij fakti është e tipit
*pigeonhole* dhe ka madhësi eksponenciale, kështu që asnjë zgjidhës CDCL nuk e gjen shpejt.
Prandaj në këtë rast shtohet klauzola bosh □ (formula e pakënaqshme menjëherë).
C8 nuk e ndryshon kuptimin e formulës.

## 4. Kodimi i kufizimeve "Σ ≤ k" në CNF (numëruesi sekuencial)

C3 dhe C6 nuk janë klauzola, por kufizime numërimi. Kodimi naiv (për çdo nënbashkësi me k + 1 elemente,
të paktën njëri është false) do të kërkonte C(100, 11) ≈ 1.4·10<sup>14</sup> klauzola. Përdorim
**numëruesin sekuencial** (Sinz, 2005). Për Σ<sub>i=1..n</sub> x<sub>i</sub> ≤ k futen variablat
ndihmëse s<sub>i,j</sub> = "ndër x<sub>1</sub>..x<sub>i</sub> të paktën j janë të vërteta" (i < n, j ≤ k):

| Klauzola | Kuptimi |
|---|---|
| ¬x<sub>1</sub> ∨ s<sub>1,1</sub> | x<sub>1</sub> ⇒ numri ≥ 1 |
| ¬s<sub>1,j</sub> për 1 < j ≤ k | një element nuk mund të numërojë ≥ 2 |
| ¬x<sub>i</sub> ∨ s<sub>i,1</sub> | x<sub>i</sub> ⇒ numri ≥ 1 |
| ¬s<sub>i−1,j</sub> ∨ s<sub>i,j</sub> | numri nuk zvogëlohet |
| ¬x<sub>i</sub> ∨ ¬s<sub>i−1,j−1</sub> ∨ s<sub>i,j</sub> | x<sub>i</sub> e rrit numrin për 1 |
| ¬x<sub>i</sub> ∨ ¬s<sub>i−1,k</sub> | nëse tashmë ka k, x<sub>i</sub> duhet të jetë false |
| ¬x<sub>n</sub> ∨ ¬s<sub>n−1,k</sub> | njësoj për elementin e fundit |

**Shembull i vogël:** x<sub>1</sub> + x<sub>2</sub> + x<sub>3</sub> ≤ 1 (n = 3, k = 1). Variablat ndihmëse janë
s<sub>1,1</sub> dhe s<sub>2,1</sub> ("deri te x<sub>1</sub>" / "deri te x<sub>2</sub>" ka të paktën një të vërtetë). Klauzolat:

```
¬x1 ∨ s11          x1 e vërtetë  ⇒  numri ≥ 1
¬x2 ∨ s21          x2 e vërtetë  ⇒  numri ≥ 1
¬s11 ∨ s21         numri nuk zvogëlohet
¬x2 ∨ ¬s11         x1 dhe x2 nuk mund të jenë të dyja të vërteta
¬x3 ∨ ¬s21         nëse ndonjëra nga x1, x2 është e vërtetë, x3 duhet të jetë false
```

Nëse x<sub>1</sub> = x<sub>3</sub> = true: s<sub>11</sub> = true, pastaj s<sub>21</sub> = true, dhe klauzola e fundit
dështon. Pra formula e ndalon. Me një x të vetme të vërtetë të gjitha klauzolat plotësohen.

Madhësia: O(n·k) klauzola dhe variabla, dhe propagimi njësi zbulon menjëherë kur kufiri tejkalohet.
Testi `AtMostKTests` kontrollon këtë kodim për çdo vlerë të x-ve (n ≤ 6, çdo k).

## 5. Madhësia e formulës (n = 100, T = 10, S = 10)

| Grupi | Klauzola | Formula |
|---|---:|---|
| C1 të paktën një tavolinë | 100 | n |
| C2 të shumtën një tavolinë | 4 500 | n·T(T−1)/2 |
| C3 kapaciteti | 20 690 | T · (numërues n, k = 10) |
| C4 konfliktet (300 çifte) | 3 000 | \|K\|·T |
| C5 bashkë (40 çifte) | 800 | 2·\|B\|·T |
| C6 gjinia | 12 620 | 2T · (numërues \|M\| ose \|F\|, k = 6) |
| C7 simetria | 900 | n(T−1) |
| **Gjithsej** | **42 610** | 1 000 variabla kryesore + 15 780 ndihmëse = 16 780 |

## 6. Zgjidhja e formulës

Kërkesa e detyrës është formula. Për të kontrolluar që formula është e saktë, e zgjidhëm me një
zgjidhës SAT që e shkruam vetë (`seating/solver.py`), sepse në projekt nuk përdorim librari të jashtme.
Skedari DIMACS (`results/aheng_100.cnf`) mund të jepet edhe te çdo zgjidhës tjetër (p.sh. MiniSat).

Zgjidhësi është **CDCL** (*Conflict-Driven Clause Learning*), versioni modern i algoritmit DPLL:
1. **Propagimi njësi:** nëse në një klauzolë të gjitha literalet janë false përveç njërit, ai literal
   duhet të jetë true. P.sh. kur x<sub>5,3</sub> = true, nga C2 menjëherë del x<sub>5,t</sub> = false për çdo t ≠ 3.
2. **Vendimi:** kur propagimi nuk jep më asgjë, zgjidhet një variabël (ajo që ka marrë pjesë në më shumë
   konflikte, heuristika VSIDS) dhe i jepet një vlerë.
3. **Konflikti:** kur një klauzolë bëhet krejt false, zgjidhësi gjen shkakun (cilat vendime e sollën) dhe
   **mëson një klauzolë të re** që e ndalon këtë kombinim në të ardhmen. Pastaj kthehet mbrapa
   (backjumping) direkt te vendimi që e shkaktoi, jo vetëm një hap.
4. Nëse arrihet konflikt pa asnjë vendim, formula është e pakënaqshme (UNSAT).

Modeli i kthyer përkthehet në ulje (mysafiri g në tavolinën t ku x<sub>g,t</sub> = true).

## 7. Rezultatet

Instancat gjenerohen me `python3 -m seating generate`. Te instancat "planted" së pari ndërtohet fshehurazi
një ulje e vlefshme dhe konfliktet merren vetëm nga mysafirë në tavolina të ndryshme, ndaj kanë zgjidhje.
Instanca "random" ka çifte krejt të rastësishme.

| Instanca | Konflikte | Bashkë | Rezultati | Koha | Konflikte CDCL |
|---|---:|---:|---|---:|---:|
| `aheng_100.json` | 300 | 40 | SAT, verifikuar | 0.54 s | 409 |
| `aheng_100_hard.json` | 600 | 60 | SAT, verifikuar | 0.09 s | 3 |
| `aheng_100_random.json` | 300 | 40 | UNSAT | 0.05 s | 0 |

Çdo zgjidhje SAT dekodohet (g ulet në t ku x<sub>g,t</sub> = true) dhe kontrollohet nga një validator
i pavarur (`instance.violations`) që nuk e përdor formulën.

Instanca e rastësishme nuk ka zgjidhje dhe zgjidhësi e vërteton këtë **pa asnjë vendim**, vetëm me
propagim njësi. Arsyeja duket edhe me dorë: çiftet "bashkë" lidhen në zinxhirë (M1–M2 dhe M2–M3 ⇒ M1, M2, M3
në të njëjtën tavolinë). Në këtë instancë një grup i tillë ka **14 persona**, por tavolina ka 10 karriga.
Gjithashtu 4 çifte konfliktesh (p.sh. M2–M43) janë brenda të njëjtit grup "bashkë".

Shembull zgjidhjeje (`aheng_100.json`, tavolina 1):
`M1(M) M5(F) M7(F) M11(F) M14(F) M22(M) M50(M) M69(M) M78(M) M93(M)` — 6M/4F, dallimi 2 ≤ 3.

## 8. Verifikimi i saktësisë (`test_seating.py`)

- Zgjidhësi CDCL krahasohet me kërkim shterues në 300 formula 3-SAT të rastësishme dhe vërteton
  UNSAT për pigeonhole 6→5.
- Numëruesi sekuencial testohet për çdo kombinim vlerash.
- Në 60 instanca të vogla (2–3 tavolina, deri në 9 mysafirë), përgjigjja SAT/UNSAT e formulës
  (me dhe pa C7) përputhet me kërkimin shterues mbi të gjitha uljet.
- Raste UNSAT të njohura: konflikt brenda një zinxhiri "bashkë", 11 persona që duhet të jenë bashkë,
  70 burra. Rasti kufitar 60M/40F (vetëm 6M/4F në çdo tavolinë) është SAT.

## 9. Kufizimet e zgjidhjes

- Supozojmë se gjinia e çdo mysafiri është M ose F dhe se kushti ±3 vlen për çdo tavolinë.
- Instancat janë të gjeneruara nga ne, sepse detyra nuk jep listat konkrete të çifteve.
- Zgjidhësi ynë CDCL është i thjeshtë dhe shumë më i ngadaltë se zgjidhësit profesionalë. Për këto
  instanca mjafton (< 1 s), por për probleme shumë më të mëdha do të përdornim një zgjidhës si MiniSat.
