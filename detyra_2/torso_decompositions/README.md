# Torso Decompositions me metaheuristika të kërkimit lokal

Detyra 2 (AI), problemi 4: zgjidhja e problemit
[SpOC-3 Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About)
(ESA, GECCO 2024) me algoritme metaheuristike. Modeli, algoritmet dhe rezultatet janë në
[REPORT.md](REPORT.md).

Python 3.10+, vetëm libraria standarde.

## Struktura

```
torso/
  graph.py         leximi i grafit (bitset), procesi i eliminimit, fitnesi (si UDP zyrtar i ESA-s)
  greedy.py        heuristikat konstruktive min-degree / min-fill (GRASP me barazime të rastësishme)
  peel.py          heuristika "peeling" për frontin Pareto (gjerësia kundrejt t)
  local_search.py  Simulated Annealing / Hill Climbing mbi renditjen, me vlerësim inkremental
  pareto.py        hypervolume dhe zgjedhja optimale e 20 pikave (programim dinamik)
  bounds.py        kufij të poshtëm për gjerësinë (MMD+, klika)
  optimize.py      optimizuesi i plotë (paralel), ruan pishinën dhe skedarin e dorëzimit
  experiments.py   eksperimentet krahasuese -> results/experiments.md
  __main__.py      ndërfaqja e komandave
data/              grafet easy / medium / hard (nga github.com/esa/SpOC3)
results/           dorëzimet (submission_*.json), log-et, pishinat e zgjidhjeve, eksperimentet
test_torso.py      testet
main.py            demo
```

## Përdorimi

```bash
python3 main.py                                   # demo (~1 min) + kontrolli i dorëzimeve
python3 -m unittest -v                            # testet

python3 -m torso optimize easy --hours 5 --workers 3 --slice 30     # optimizimi (ruhet pas çdo raundi)
python3 -m torso optimize easy --hours 1 --skip-construct           # vazhdon nga results/easy_pool.json
python3 -m torso evaluate easy results/submission_easy.json         # fitnesi i 20 vektorëve dhe score
python3 -m torso info hard                                          # n, m, kufiri i poshtëm
python3 -m torso.experiments                                        # eksperimentet e raportit
```

## Dorëzimi

`results/submission_easy.json`, `submission_medium.json`, `submission_hard.json` janë në formatin e
ESA-s (`decisionVector` me 20 vektorë `[p_1, ..., p_n, t]`, `problem` = `small-graph` /
`medium-graph` / `large-graph`, `challenge` = `spoc-3-torso-decompositions`) dhe mund të ngarkohen
direkt në <https://optimize.esa.int/submit>.
