# Blocked N-Queens me A*

Detyra 2 (AI): zgjidhja e
[problemit Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)
me algoritmin A*. Përfshin të paktën tri heuristika dhe një propozim për heuristikë "admissible"
të bazuar në rezultatet eksperimentale. Raporti i plotë është në [REPORT.md](REPORT.md).

Python 3.10+, vetëm libraria standarde.

## Struktura

```
bqueens/
  instance.py       lexuesi/shkruesi i formatit ASP, gjeneratori i rastësishëm, validimi i zgjidhjes
  search.py         BFS, DFS (të painformuara), UCS dhe A* (kërkim në graf me rihapje)
  incremental.py    Formulimi A: vendosja e mbretëreshave rresht pas rreshti + heuristikat h1..h5
  repair.py         Formulimi B: riparimi me numër minimal lëvizjesh + h_pairs, h_conflicted, h_matching
  admissibility.py  h* e saktë në tabela të vogla, kontrollon secilën heuristikë
  benchmark.py      eksperimentet -> results/*.csv, results/summary.md
  __main__.py       ndërfaqja e komandave
instances/          instanca shembull nga faqja e problemit
test_bqueens.py     testet
main.py             demo (instanca shembull, të dy formulimet)
```

## Përdorimi

```bash
python3 main.py                         # demo
python3 -m unittest -v                  # testet

# zgjidhja (parazgjedhur: Formulimi A, A* me heuristikën e propozuar h5_hall)
python3 -m bqueens solve instances/example_4.lp

# heuristika të tjera / algoritme të painformuara
python3 -m bqueens solve instances/example_4.lp --heuristic h3_constrainedness
python3 -m bqueens solve instances/example_4.lp --algorithm bfs     # ose dfs, ucs

# Formulimi B: numri minimal i lëvizjeve nga një vendosje fillestare e rastësishme
python3 -m bqueens solve instances/example_4.lp --formulation repair --heuristic h_matching --seed 2

# instancë e rastësishme (planted = ka zgjidhje me siguri; --unplanted mund të mos ketë zgjidhje)
python3 -m bqueens generate --n 12 --density 0.2 --seed 7 -o instances/n12.lp

python3 -m bqueens heuristics           # lista e heuristikave
python3 -m bqueens benchmark            # të gjitha eksperimentet (~80 min; rezultatet në results/)
python3 -m bqueens benchmark --quick
```

Hyrja është në formatin e garës (`num(1). ... num(N).` dhe `block(i,j).`).
Zgjidhja shtypet si fakte `queen(i,j).` dhe kontrollohet nga validatori.
