# Blocked N-Queens with A*

Assignment 2 (AI): solve the
[Blocked N-Queens problem](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)
with A*, define at least three heuristics, and propose an admissible heuristic
based on the experimental results. The full write-up is in [REPORT.md](REPORT.md).

Pure Python 3.10+, standard library only.

## Layout

```
bqueens/
  instance.py       ASP parser/writer, random generator, solution validator
  search.py         BFS, DFS (uninformed), UCS and A* (graph search with re-opening)
  incremental.py    Formulation A: place queens row by row + heuristics h1..h5
  repair.py         Formulation B: minimum-move repair + heuristics h_pairs, h_conflicted, h_matching
  admissibility.py  exact h* on small boards, checks every heuristic
  benchmark.py      experiments -> results/*.csv, results/summary.md
  __main__.py       command line interface
instances/          example instance from the problem page
test_bqueens.py     unit tests
main.py             demo (example instance, both formulations)
```

## Usage

```bash
# solve (default: Formulation A, A* with the proposed admissible heuristic h5_hall)
python3 -m bqueens solve instances/example_4.lp

# other heuristics / uninformed algorithms
python3 -m bqueens solve instances/example_4.lp --heuristic h3_constrainedness
python3 -m bqueens solve instances/example_4.lp --algorithm bfs     # or dfs, ucs

# Formulation B: minimum number of moves from a random start placement
python3 -m bqueens solve instances/example_4.lp --formulation repair --heuristic h_matching --seed 2

# random instance (planted = guaranteed solvable; --unplanted may have no solution)
python3 -m bqueens generate --n 12 --density 0.2 --seed 7 -o instances/n12.lp

python3 -m bqueens heuristics           # list heuristics
python3 -m bqueens benchmark            # all experiments (~80 min; results in results/)
python3 -m bqueens benchmark --quick
python3 -m unittest -v
```

Input is the competition format (`num(1). ... num(N).` and `block(i,j).`).
The solution is printed as `queen(i,j).` facts and checked by the validator.
