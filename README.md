# ai_class_homework
Detyrat semestrale në AI – Python 3, pa librari të jashtme (përveç Detyrës 3, që përdor `python-chess` vetëm për rregullat e shahut).

| # | Detyra | Algoritmi | Folderi |
|---|---|---|---|
| 1 | Social Golfers | DFS me backtracking | [detyra_1/social_golfers/](detyra_1/social_golfers/) |
| 2 | Sudoku | BFS me backtracking | [detyra_1/sudoku/](detyra_1/sudoku/) |
| 3 | Latin Square | IDDFS dhe backtracking | [detyra_1/latin_square/](detyra_1/latin_square/) |
| 4 | Search Trees: 8-Puzzle, Missionaries and Cannibals, Rotating Workforce Scheduling | Search Tree, BFS, DFS | [detyra_1/search_trees/](detyra_1/search_trees/) |
| 5 | Blocked N-Queens | A* (heuristika admissible), BFS, DFS, UCS | [detyra_2/blocked_n_queens/](detyra_2/blocked_n_queens/) |
| 6 | SAT Problem: ulja e mysafirëve në tavolina | Formula SAT (CNF), zgjidhës CDCL | [detyra_2/sat_problem/](detyra_2/sat_problem/) |
| 7 | Killer Sudoku | Constraint Programming (BT, FC, MAC, MRV) | [detyra_2/killer_sudoku/](detyra_2/killer_sudoku/) |
| 8 | Torso Decompositions (SpOC-3) | Metaheuristika: kërkim lokal (Simulated Annealing, Hill Climbing) | [detyra_2/torso_decompositions/](detyra_2/torso_decompositions/) |
| 9 | MiniMax në shah (endgame) | MiniMax, Alpha-Beta Pruning | [detyra_3/minimax_chess/](detyra_3/minimax_chess/) |

Struktura:

- [detyra_1/](detyra_1/) – detyrat 1–4
- [detyra_2/](detyra_2/) – detyrat 5–8
- [detyra_3/](detyra_3/) – detyra 9

Çdo folder ka `README.md` me modelin dhe rezultatet.

```
cd detyra_<n>/<folderi>
python3 main.py          # ekzekuton detyrën
python3 -m unittest -v   # teste
```
