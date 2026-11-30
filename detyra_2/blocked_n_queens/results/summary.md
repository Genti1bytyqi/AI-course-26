# Benchmark summary

## Experiment 1 - Formulation A (incremental), all algorithms

| algorithm | runs | solved | proved unsolvable | hit limit | mean expanded | median expanded | mean ms |
|---|---|---|---|---|---|---|---|
| BFS | 126 | 54 | 1 | 71 | 29,895 | 50,000 | 103.3 |
| DFS | 126 | 102 | 1 | 23 | 12,775 | 585 | 29.5 |
| UCS | 126 | 54 | 1 | 71 | 30,016 | 50,000 | 172.5 |
| A*[h1_remaining] | 126 | 102 | 1 | 23 | 12,775 | 585 | 32.7 |
| A*[h2_dead_end] | 126 | 115 | 1 | 10 | 8,324 | 215 | 101.4 |
| A*[h3_constrainedness] | 126 | 73 | 1 | 52 | 21,970 | 3,171 | 2,658.1 |
| A*[h4_lost_squares] | 126 | 93 | 1 | 32 | 14,327 | 265 | 2,498.1 |
| A*[h5_hall] | 126 | 125 | 1 | 0 | 3,120 | 121 | 71.2 |

Mean expanded nodes per board size (runs that finished; `lim` = runs stopped at the node limit):

| algorithm | N=6 | N=8 | N=10 | N=12 | N=16 | N=20 | N=25 |
|---|---|---|---|---|---|---|---|
| BFS | 66 | 628 | 9,002 | 42,283 (17 lim) | - (18 lim) | - (18 lim) | - (18 lim) |
| DFS | 34 | 93 | 260 | 479 | 5,599 | 25,805 (10 lim) | 27,369 (13 lim) |
| UCS | 77 | 700 | 9,689 | 43,591 (17 lim) | - (18 lim) | - (18 lim) | - (18 lim) |
| A*[h1_remaining] | 34 | 93 | 260 | 479 | 5,599 | 25,805 (10 lim) | 27,369 (13 lim) |
| A*[h2_dead_end] | 18 | 44 | 98 | 171 | 2,226 | 18,293 (4 lim) | 20,553 (6 lim) |
| A*[h3_constrainedness] | 17 | 81 | 549 | 3,812 | 43,957 (16 lim) | - (18 lim) | - (18 lim) |
| A*[h4_lost_squares] | 14 | 31 | 108 | 301 | 4,569 | 28,704 (14 lim) | - (18 lim) |
| A*[h5_hall] | 15 | 32 | 68 | 102 | 1,265 | 11,452 | 8,909 |

## Experiment 2 - Formulation B (repair), A* minimum number of moves

| heuristic | admissible | runs | solved | optimum known | suboptimal cost | h(start) > optimum | mean expanded (solved) | mean ms |
|---|---|---|---|---|---|---|---|---|
| h0_zero | yes | 24 | 19 | 19 | 0 | 0 | 8,372 | 400.2 |
| h_pairs | no | 24 | 24 | 19 | 6 | 18 | 23 | 0.9 |
| h_conflicted | no | 24 | 24 | 19 | 7 | 19 | 32 | 1.2 |
| h_matching | yes | 24 | 24 | 19 | 0 | 0 | 112 | 9.9 |

## Experiment 3a - Exact check, Formulation A (all reachable states)

| heuristic | claimed admissible | states (finite h*) | h > h* | % over | max(h - h*) | mean h/h* | dead ends detected |
|---|---|---|---|---|---|---|---|
| h1_remaining | yes | 318 | 0 | 0.0% | 0 | 1.00 | 0/909 |
| h2_dead_end | yes | 318 | 0 | 0.0% | 0 | 1.00 | 504/909 |
| h3_constrainedness | no | 318 | 260 | 81.8% | 12.00 | 3.73 | 504/909 |
| h4_lost_squares | no | 318 | 240 | 75.5% | 2.40 | 1.58 | 504/909 |
| h5_hall | yes | 318 | 0 | 0.0% | 0 | 1.00 | 619/909 |

## Experiment 3b - Exact check, Formulation B (whole state space)

| heuristic | claimed admissible | states (finite h*) | h > h* | % over | max(h - h*) | mean h/h* | dead ends detected |
|---|---|---|---|---|---|---|---|
| h0_zero | yes | 90790 | 0 | 0.0% | 0 | 0.00 | - |
| h_pairs | no | 90790 | 55610 | 61.3% | 10.00 | 1.30 | - |
| h_conflicted | no | 90790 | 60515 | 66.7% | 4.00 | 1.29 | - |
| h_matching | yes | 90790 | 0 | 0.0% | 0 | 0.57 | - |
