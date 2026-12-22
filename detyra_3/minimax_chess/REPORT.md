# MiniMax me Alpha-Beta Pruning në shah — Raporti

**Temat e lëndës:** teoria e lojërave, pemët e lojës, MiniMax, Alpha-Beta Pruning, funksionet e vlerësimit
**Kodi:** Python 3 + `python-chess` (vetëm për rregullat e shahut). Çdo numër më poshtë riprodhohet me
`python main.py` (të dhënat bruto në `results/results.csv`, tabelat në `results/results.md`).

---

## Kërkesat dhe ku trajtohen

| Kërkesa | Ku në raport | Ku në kod |
|---|---|---|
| 1. Pozicioni fillestar (FEN), të dy skenarët (White / Black to move) | §1, §6.1 | `position.py` (`START_FEN`, `load_position`) |
| 2. Algoritmi MiniMax | §3 | `search.py` (`minimax`) |
| 2. Alpha-Beta Pruning | §4 | `search.py` (`alphabeta`) |
| 3. Funksioni i vlerësimit (materiali, pozicioni, siguria e mbretit, avantazhi pozicional) | §5 | `evaluation.py` |
| 4. Analiza e performancës: nyjet, koha, Best Move, PV, vlerësimi | §7 | `main.py`, `results/` |
| Krahasimi MiniMax vs Alpha-Beta, ndikimi i thellësisë, tabela dhe grafiku | §8, §9 | `main.py`, `chart.py` |

## 1. Hyrje

Qëllimi i detyrës është gjetja e lëvizjes optimale në një pozicion fundloje (*endgame*) të shahut me algoritmin
**MiniMax** dhe me versionin e optimizuar **Alpha-Beta Pruning**, si dhe krahasimi i dy algoritmeve në
thellësi të ndryshme kërkimi.

Pozicioni fillestar:

```text
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1

    a b c d e f g h
8   . . . . . . . .
7   . . . . . p k .      E bardha: Mbreti g2, Mbretëresha f3, ushtarët d4, f2
6   . . . . . . p .      E zeza:   Mbreti g7, Mbretëresha d5, ushtarët f7, g6
5   . . . q . . . .
4   . . . P . . . .
3   . . . . . Q . .
2   . . . . . P K .
1   . . . . . . . .
```

Materiali është i barabartë (D + 2U për secilën anë), por pozicioni nuk është simetrik: mbretëreshat
sulmojnë njëra-tjetrën në diagonalen d5–e4–f3. Mbretëresha e bardhë mbrohet nga mbreti g2, ndërsa ajo e
zezë nuk mbrohet nga asgjë. Prandaj rezultati varet shumë nga ana që është në radhë.

## 2. Sfondi teorik

**Pema e lojës.** Çdo nyje është një pozicion dhe çdo degë një lëvizje legale. Rrënja është pozicioni aktual.
Thellësia matet në **ply** (gjysmë-lëvizje): thellësia 4 = e bardha, e zeza, e bardha, e zeza.

**MAX dhe MIN.** Shahu është lojë me dy lojtarë, me shumë zero dhe me informacion të plotë: fitimi i njërit
është humbja e tjetrit. Prandaj mjafton **një** vlerë numerike për pozicionin, nga këndvështrimi i të
bardhës:
- **E bardha = MAX:** zgjedh lëvizjen me vlerën më të madhe.
- **E zeza = MIN:** zgjedh lëvizjen me vlerën më të vogël.

Vlerë pozitive do të thotë avantazh për të bardhën, negative avantazh për të zezën.

**Funksioni i vlerësimit.** Pema e plotë e shahut është shumë e madhe për t'u kërkuar deri në fund të lojës.
Kërkimi ndalet në një thellësi të caktuar dhe pozicionet në gjethe vlerësohen me një funksion heuristik
(§5).

**Variacioni kryesor (PV).** Vargu i lëvizjeve kur të dy lojtarët luajnë optimalisht sipas kërkimit. Lëvizja e
parë e PV-së është **Best Move**.

**Kompleksiteti.** Me faktor degëzimi b (lëvizje për pozicion) dhe thellësi d:

| Algoritmi | Nyjet e vizituara |
|---|---|
| MiniMax | O(b<sup>d</sup>): pema e plotë |
| Alpha-Beta, renditja më e mirë | ≈ b<sup>⌈d/2⌉</sup> + b<sup>⌊d/2⌋</sup> − 1 (Knuth & Moore), pra O(b<sup>d/2</sup>) |
| Alpha-Beta, renditja më e keqe | O(b<sup>d</sup>): asnjë prerje |

Me b ≈ 25 dhe d = 4: MiniMax ≈ 390 000 nyje, Alpha-Beta në rastin më të mirë ≈ 1 250 nyje.

## 3. Algoritmi MiniMax

```
minimax(pozicioni, thellësia):
    numëro nyjen
    nëse loja ka mbaruar (mat / pat):  kthe rezultatin përfundimtar
    nëse thellësia == 0:               kthe evaluate(pozicioni)
    për çdo lëvizje legale:
        luaj lëvizjen
        vlera = minimax(pozicioni, thellësia - 1)
        zhbëj lëvizjen
    MAX (e bardha) kthen maksimumin, MIN (e zeza) minimumin
```

**Shembull** (pema klasike me 9 gjethe):

```
                MAX
         /       |       \
       MIN      MIN      MIN
     3 12 8   2  4  6  14  5  2
```

Nyjet MIN marrin 3, 2 dhe 2, kështu që MAX merr max(3, 2, 2) = **3**. MiniMax i shikon të 9 gjethet.

**Implementimi (`search.py`, `minimax`):**
- Kthen çiftin **(vlera, PV)**. PV ndërtohet nga poshtë lart: `best_pv = [lëvizja] + child_pv`.
- Lëvizjet legale vijnë nga `board.legal_moves`, ku `python-chess` ka hequr tashmë lëvizjet që e lënë mbretin në shah
  (p.sh. lëvizjet e figurës së lidhur, *pin*). Lëvizjet luhen dhe zhbëhen me `push`/`pop` në të njëjtën tabelë.
- **Rezultatet përfundimtare** kontrollohen *para* thellësisë:
  - Mat: ±(MATE − ply), me MATE = 100 000. Zbritja e `ply` e bën matin më të shpejtë më të vlefshëm, kështu që
    MAX mat sa më shpejt dhe MIN e shtyn matin sa më shumë.
  - Pat ose material i pamjaftueshëm: 0.
- Krahasimet janë strikte (`>` / `<`): nëse dy lëvizje kanë vlerë të njëjtë, mbetet e para. Alpha-Beta përdor të
  njëjtin rregull, prandaj të dy algoritmet kthejnë edhe të njëjtin PV.

## 4. Alpha-Beta Pruning

Alpha-Beta llogarit **saktësisht të njëjtën vlerë** si MiniMax, por pa i vizituar degët që nuk mund ta ndryshojnë
rezultatin. Përdor dy kufij:

- **α (alpha):** vlera më e mirë që MAX e ka tashmë të garantuar në rrugën deri te nyja. Fillon me −∞.
- **β (beta):** vlera më e mirë që MIN e ka tashmë të garantuar. Fillon me +∞.

Nyja MAX rrit α (`alpha = max(alpha, best)`), nyja MIN ul β (`beta = min(beta, best)`). Kur **α ≥ β**, lëvizjet e
mbetura nuk shikohen fare (`break`): lojtari tjetër ka diku më lart një alternativë më të mirë dhe nuk do ta lejojë
lojën të arrijë në këtë pozicion.

**I njëjti shembull:**
- MIN-i i majtë jep 3, kështu që α = 3.
- MIN-i i mesit: gjethja e parë është 2, pra kjo nyje vlen ≤ 2 < 3. Gjethet 4 dhe 6 **priten**.
- MIN-i i djathtë: 14, 5, 2, pa prerje.

Rezultati është **3**, i njëjtë, me 7 gjethe në vend të 9.

**Pse rezultati nuk ndryshon:** pritet vetëm një degë për të cilën është *vërtetuar* se nuk e ndryshon vlerën
në rrënjë. Alpha-Beta është optimizim i saktë, jo përafrim. Kjo vërtetohet në të 8 krahasimet e §7 dhe në testet.

**Renditja e lëvizjeve:** sa më herët të shikohet lëvizja më e mirë, aq më shpejt ngushtohen α dhe β dhe aq më
shumë prerje ka. Në këtë implementim nuk renditim lëvizjet: përdoret radha e gjenerimit nga `python-chess`, njësoj
për të dy algoritmet. Efekti i kësaj radhe duket qartë te rezultatet (§9).

## 5. Funksioni i vlerësimit

`evaluate(board)` kthen një vlerë në **centipawn** (100 = një ushtar), gjithmonë nga këndvështrimi i të bardhës.
Çdo pjesë llogaritet si *(vlera e të bardhës − vlera e të zezës)*. Kështu pozicioni simetrik ka vlerë 0 dhe
funksioni nuk ka nevojë të dijë kush është në radhë.

| # | Pjesa | Rregulli | Vlerat |
|:-:|---|---|---|
| 1 | Materiali | shuma e vlerave të figurave | U = 100, K = 320, F = 330, T = 500, D = 900 (vlerat klasike: figura e lehtë ≈ 3 ushtarë, topi ≈ 5, mbretëresha ≈ 9) |
| 2 | Pozicioni i figurave | ushtari: bonus për çdo rresht të avancuar (synon promovimin); kali, fili, mbretëresha: bonus për afërsinë me qendrën d4/e4/d5/e5 | ushtari +10 për rresht; K +10, F +5, D +5 për çdo hap më afër qendrës |
| 3 | Siguria e mbretit | kur kundërshtari ka mbretëreshë: bonus për ushtarët pranë mbretit (mburojë), penallti për katrorët pranë mbretit që sulmohen; pa mbretëreshë kundërshtare mbreti duhet të shkojë në qendër | +15 për ushtar, −10 për katror të sulmuar; pa mbretëreshë: +10 për hap drejt qendrës |
| 4 | Avantazhi pozicional (mobiliteti) | numri i katrorëve që sulmojnë K, F, T, D, pa katrorët me figura të veta | +2 për katror |

Peshat pozicionale janë qëllimisht të vogla krahasuar me materialin: ato zgjedhin ndërmjet lëvizjeve me material të
njëjtë, por nuk duhet ta kalojnë vlerën e një ushtari pa arsye të fortë.

**Vlerësimi i pozicionit fillestar** (i kontrolluar me dorë, `python evaluation.py`):

| Pjesa | Vlera | Arsyeja |
|---|---:|---|
| Materiali | 0 | 1100 − 1100 |
| Pozicioni | +5 | ushtarët +20 (d4) − 10 (g6); D f3 +10, D d5 −15 |
| Siguria e mbretit | −5 | e bardha +15 − 10 = +5; e zeza +30 − 20 = +10 |
| Mobiliteti | −6 | D f3: 17 katrorë (+34), D d5: 20 katrorë (−40) |
| **Gjithsej** | **−6** | pothuajse barazim |

Vlerësimi statik nuk e "sheh" që mbretëresha e zezë mund të merret. Këtë e zbulon vetëm kërkimi.

**Thjeshtimi i pranuar:** mobiliteti numëron katrorët e sulmuar, jo lëvizjet legale (lëvizjet legale ekzistojnë
vetëm për anën në radhë). Prandaj mbretëresha e lidhur f3 merr kredi për 17 katrorë, edhe pse legalisht ka vetëm
2 lëvizje. Lidhjet trajtohen saktë nga kërkimi, i cili përdor `legal_moves`.

## 6. Detajet e implementimit

### 6.1 Ndarja e punës me `python-chess`

| `python-chess` ofron | E implementuam ne |
|---|---|
| paraqitjen e tabelës, leximin e FEN-it | funksionin e vlerësimit (`evaluation.py`) |
| lëvizjet legale (shahu, lidhjet, promovimi, en passant) | MiniMax dhe Alpha-Beta (`search.py`) |
| `push` / `pop` (luaj / zhbëj lëvizjen) | numërimin e nyjeve, PV-në, vlerat e matit dhe patit |
| `is_checkmate`, `is_stalemate`, `is_insufficient_material` | eksperimentet, verifikimin, tabelat, grafikun |

Libraria nuk përmban asnjë algoritëm kërkimi ose vlerësimi.

**Të dy skenarët:** FEN-i ka 6 fusha dhe vetëm e dyta (`w` / `b`) tregon kush është në radhë. `load_position`
ndërron vetëm këtë fushë, kështu që figurat mbeten të njëjta (kjo kontrollohet edhe në teste):

```
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1     White to move
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 b - - 0 1     Black to move
```

Në pozicionin fillestar e bardha ka vetëm **8 lëvizje legale**: mbretëresha f3 është e lidhur te mbreti g2 nga
mbretëresha d5, kështu që mund të luajë vetëm Qe4 ose Qxd5; ushtari f2 bllokohet nga mbretëresha e vet dhe d4 nga
mbretëresha e zezë; 6 lëvizjet e tjera janë të mbretit. E zeza ka **28 lëvizje**.

### 6.2 Matjet

- **Nyjet e eksploruara:** çdo thirrje e funksionit të kërkimit mbi një pozicion numërohet si një nyje (rrënja,
  nyjet e brendshme, gjethet dhe pozicionet përfundimtare). Rregulli është i njëjtë për të dy algoritmet.
- **Koha:** `time.perf_counter()` vetëm rreth thirrjes së kërkimit, pa printimin dhe përgatitjen.
- Çdo kërkim fillon nga e njëjta tabelë e re. `main.py` ndalon me gabim nëse MiniMax dhe Alpha-Beta japin vlerë
  ose PV të ndryshëm.

### 6.3 Testet (`test_minimax.py`, 12 teste)

- Ndërrimi i radhës nuk i ndryshon figurat; e bardha ka 8 lëvizje legale (lidhja).
- Pozicioni simetrik vlen 0; pozicioni i pasqyruar (`board.mirror()`, ngjyrat të ndërruara) ka vlerë të kundërt;
  mbretëresha shtesë vlen > 800.
- Pati vlen 0 (dhe kërkimi viziton vetëm 1 nyje); rrënja ku e bardha është mat vlen −100 000.
- Mati me 1 lëvizje gjendet për të dy ngjyrat: Rd8# me +99 999 dhe, në pozicionin e pasqyruar, Rd1# me −99 999.
- Alpha-Beta == MiniMax (vlera dhe PV) për të dy anët në thellësitë 1–3, me më pak nyje nga thellësia 2.
- Tabela mbetet e pandryshuar pas kërkimit (çdo `push` ka `pop`-in e vet).
- E bardha gjen Qxd5.

## 7. Rezultatet eksperimentale

Të matura më 22/12/2026 me `python main.py`: Apple M4 Pro, Python 3.14.5, python-chess 2.0.0, një ekzekutim për
çdo test. Vlerësimi në centipawn nga këndvështrimi i të bardhës.

### 7.1 White to move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Score | Principal Variation |
|:---:|:---|---:|---:|:---:|---:|:---|
| **1** | MiniMax | 9 | 0.4 | Qxd5 | 955 | 1. Qxd5 |
| **1** | Alpha-Beta | 9 | 0.3 | Qxd5 | 955 | 1. Qxd5 |
| **2** | MiniMax | 214 | 6.0 | Qxd5 | 957 | 1. Qxd5 f6 |
| **2** | Alpha-Beta | 25 | 0.5 | Qxd5 | 957 | 1. Qxd5 f6 |
| **3** | MiniMax | 4,547 | 130.7 | Qxd5 | 977 | 1. Qxd5 f6 2. f4 |
| **3** | Alpha-Beta | 292 | 7.5 | Qxd5 | 977 | 1. Qxd5 f6 2. f4 |
| **4** | MiniMax | 109,986 | 3199.0 | Qxd5 | 968 | 1. Qxd5 f5 2. f4 Kh7 |
| **4** | Alpha-Beta | 849 | 16.2 | Qxd5 | 968 | 1. Qxd5 f5 2. f4 Kh7 |

### 7.2 Black to move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Score | Principal Variation |
|:---:|:---|---:|---:|:---:|---:|:---|
| **1** | MiniMax | 29 | 0.9 | Qxf3+ | -967 | 1... Qxf3+ |
| **1** | Alpha-Beta | 29 | 0.9 | Qxf3+ | -967 | 1... Qxf3+ |
| **2** | MiniMax | 508 | 15.4 | Qxd4 | 0 | 1... Qxd4 2. Qxf7+ |
| **2** | Alpha-Beta | 197 | 5.6 | Qxd4 | 0 | 1... Qxd4 2. Qxf7+ |
| **3** | MiniMax | 12,720 | 382.3 | Qxd4 | -235 | 1... Qxd4 2. Kh2 Qxf2+ |
| **3** | Alpha-Beta | 2,652 | 78.9 | Qxd4 | -235 | 1... Qxd4 2. Kh2 Qxf2+ |
| **4** | MiniMax | 289,748 | 8763.0 | Qxd4 | -103 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |
| **4** | Alpha-Beta | 14,723 | 418.7 | Qxd4 | -103 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |

Në të 8 krahasimet Alpha-Beta dha **të njëjtën vlerë, të njëjtën lëvizje dhe të njëjtin PV** si MiniMax.

## 8. Krahasimi i performancës

| Ana | Thellësia | Nyjet MiniMax | Nyjet Alpha-Beta | Nyje të kursyera | Përshpejtimi (koha) |
|:---|:---:|---:|---:|---:|---:|
| White | 1 | 9 | 9 | 0.0% | 1.3× |
| White | 2 | 214 | 25 | 88.3% | 11.4× |
| White | 3 | 4,547 | 292 | 93.6% | 17.5× |
| White | 4 | 109,986 | 849 | 99.2% | 197.1× |
| Black | 1 | 29 | 29 | 0.0% | 1.0× |
| Black | 2 | 508 | 197 | 61.2% | 2.7× |
| Black | 3 | 12,720 | 2,652 | 79.2% | 4.8× |
| Black | 4 | 289,748 | 14,723 | 94.9% | 20.9× |

![Nyjet dhe koha sipas thellësisë](results/chart.svg)

Boshti y është logaritmik: rritja eksponenciale b<sup>d</sup> duket si vijë e drejtë.

## 9. Diskutimi i rezultateve

**Lëvizjet optimale.**
- **White to move: 1. Qxd5** në çdo thellësi, me vlerë ≈ +960. Mbretëresha e lidhur e merr mbretëreshën e
  zezë të pambrojtur dhe e bardha fiton një mbretëreshë.
- **Black to move:** e zeza nuk mund ta fitojë mbretëreshën, sepse f3 mbrohet nga mbreti. Në thellësinë 4
  algoritmi zgjedh **1... Qxd4** (fiton ushtarin d4), me vlerë −103, pra e zeza del përpara rreth një ushtar.

**Efekti i horizontit.** Rezultatet e të zezës ndryshojnë sipas thellësisë:
- **Thellësia 1:** Qxf3+ duket si fitim i mbretëreshës (−967), sepse kërkimi ndalet para 2. Kxf3.
- **Thellësia 2:** e sheh rimarrjen dhe kalon te Qxd4. Tani mashtrohet në anën tjetër: mendon se 2. Qxf7+ e
  rimerr ushtarin (vlera 0), sepse nuk e sheh 2... Kxf7.
- **Thellësia 3:** e sheh Kxf7, kështu që e bardha shmang Qxf7+ dhe vlera stabilizohet në favor të të zezës.

Kërkimi me thellësi fikse mund të japë përgjigje të gabuara me siguri të plotë kur një shkëmbim ndërpritet në mes.

**Pse Alpha-Beta eksploron më pak nyje.**
- **Thellësia 1:** nuk ka prerje. Në rrënjë β = +∞ dhe të gjithë fëmijët janë gjethe, kështu që α ≥ β nuk ndodh
  kurrë. Prerja kërkon të paktën dy nivele: garancia e njërit lojtar i pret opsionet e tjetrit.
- **Thellësia 2 për të bardhën, 25 nyje, e verifikuar me dorë:**
  - Rrënja: 1 nyje.
  - Qxd5, e para në listë: 1 nyje + 9 përgjigjet e të zezës = 10 nyje, dhe α = 957.
  - Secila nga 7 lëvizjet e tjera: përgjigjja e parë e gjeneruar e të zezës (1... Kh8) jep vlerë 1–21, shumë nën
    957, kështu që β ≤ α dhe pjesa tjetër pritet. Kjo bën 2 nyje secila, 14 gjithsej.
  - Gjithsej: 1 + 10 + 14 = 25.
- **Renditja e lëvizjeve shpjegon dallimin ndërmjet anëve.**
  - Për të bardhën, lëvizja më e mirë Qxd5 gjenerohet **e para**, kështu që kërkimi është afër rastit më të mirë.
    Në thellësinë 4 Alpha-Beta viziton vetëm 0.8% të nyjeve.
  - Për të zezën, Qxd4 është e **21-a nga 28** lëvizje, kështu që shumë lëvizje më të dobëta kërkohen para se
    kufijtë të ngushtohen. Në thellësinë 4 viziton 5.1% të nyjeve.

**Ndikimi i thellësisë.**
- MiniMax rritet me faktor ≈ 21–25 për çdo ply (p.sh. e bardha 214 → 4 547 → 109 986), që përputhet me
  faktorin e degëzimit në këtë pozicion.
- Alpha-Beta rritet shumë më ngadalë dhe në mënyrë të pabarabartë: kalimi nga thellësia çift në tek (2 → 3) kushton më
  shumë (×11.7 për të bardhën, ×13.5 për të zezën) se kalimi tek → çift (3 → 4: ×2.9 dhe ×5.6). Kjo përputhet me
  formulën b<sup>⌈d/2⌉</sup> + b<sup>⌊d/2⌋</sup> − 1, ku vetëm njëri term rritet me b në secilin hap.
- Kursimi rritet me thellësinë: nga 0% në d = 1 deri në 99.2% / 94.9% në d = 4.

**Koha** ndjek numrin e nyjeve, sepse kostoja për nyje (gjenerimi i lëvizjeve + vlerësimi) është afërsisht konstante.
Përshpejtimi në kohë është pak më i madh se raporti i nyjeve (p.sh. 197× kundrejt 130× për të bardhën në d = 4),
sepse `board.legal_moves` gjeneron lëvizjet një nga një: kur Alpha-Beta ndërpret me `break`, lëvizjet e mbetura nuk
gjenerohen fare. Kohët nën 1 ms janë të zhurmshme dhe ndryshojnë pak në çdo ekzekutim. Numri i nyjeve është
deterministik dhe është masa më e drejtë e punës.

**Kufizimet.**
- Nuk ka *quiescence search*, prandaj efekti i horizontit mbetet (shih të zezën në d = 1, 2).
- Nuk ka renditje të lëvizjeve dhe tabelë transpozicionesh. Të dyja do t'i ulnin edhe më shumë nyjet e Alpha-Beta,
  por e para mund ta ndryshonte lëvizjen e zgjedhur kur dy lëvizje kanë vlerë të barabartë.
- Përsëritja dhe rregulli i 50 lëvizjeve nuk trajtohen, sepse nuk mund të ndodhin brenda 4 ply nga ky pozicion.
- Vlera "optimale" është optimale vetëm brenda thellësisë së kërkimit dhe sipas funksionit tonë të vlerësimit.

## 10. Përfundimi

- MiniMax dhe Alpha-Beta u implementuan nga fillimi, me një funksion vlerësimi që merr parasysh materialin,
  pozicionin e figurave, sigurinë e mbretit dhe mobilitetin. Mati dhe pati trajtohen saktë.
- **Lëvizjet optimale** në thellësinë 4: White to move **1. Qxd5** (+968), Black to move **1... Qxd4** (−103).
- Eksperimentet vërtetojnë tri pohimet e detyrës:
  1. **Alpha-Beta redukton nyjet:** në thellësinë 4 nga 109 986 në 849 (−99.2%) për të bardhën dhe nga 289 748 në
     14 723 (−94.9%) për të zezën.
  2. **Rezultati optimal ruhet:** vlera, lëvizja dhe PV janë identike në të 8 krahasimet.
  3. **Efikasiteti përmirësohet:** 197× dhe 21× më shpejt në thellësinë 4. Përfitimi rritet me thellësinë dhe varet
     nga renditja e lëvizjeve.
