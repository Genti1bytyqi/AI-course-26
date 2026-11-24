# Blocked N-Queens with A* — Report

**Course topics:** uninformed search, informed search (A*), heuristics and admissibility
**Code:** `bqueens/` (Python, standard library only). Reproduce every number below with
`python3 -m bqueens benchmark` (raw data in `results/*.csv`, tables in `results/summary.md`).

---

## 1. The problem

Problem source: [ASP Competition — Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml).

- Place **N queens** on an **N×N** board.
- Some squares are **blocked** and cannot hold a queen.
- No two queens may share a **row, column or diagonal**.
- Blocked squares only forbid placement. They do **not** stop a queen's line of attack (the problem
  statement gives no such exception).
- Input: `num(1). … num(N).` and `block(i,j).` facts. Output: one `queen(i,j).` fact per queen.

Example from the problem page (N = 4, blocked (1,1), (2,2), (4,3)), solved by our program:

```
# . Q .        queen(1,3). queen(2,1). queen(3,4). queen(4,2).
Q # . .
. . . Q
. Q # .
```

Unlike plain N-Queens (which has a solution for every N ≥ 4), a blocked instance **may have no
solution**. A solver must therefore both find solutions and prove that none exist.

## 2. Why A* needs care here

A* finds the **cheapest path** to a goal. In the usual constructive model every solution costs the
same (N placements), so "cheapest" says nothing and f = g + h is often the same for every node.
For that reason we model the problem in two ways:

| | **Formulation A — incremental** | **Formulation B — repair** |
|---|---|---|
| State | queens in rows 1..k, none attacked, none on a blocked square | N queens, one per row, on free squares; conflicts allowed |
| Start | empty board | a given (random) placement |
| Action | put a queen in row k+1 on a free, unattacked square | move one queen to another free square in its row |
| Step cost | 1 | 1 |
| Goal | k = N | no two queens attack each other |
| Meaning of an optimal path | none, every solution costs N | **fewest moves** to repair the placement |
| True remaining cost h\*(s) | N − k if s can be completed, ∞ if not | real minimum number of moves |

In A, the heuristic decides **how fast** a solution is found and whether dead ends are cut early.
In B, it also decides whether the answer is **optimal**. That is where admissibility matters.

Every row needs exactly one queen, so filling rows in order loses no solution. Both state spaces
are finite, so all the graph-search algorithms below are complete.

## 3. Algorithms (`bqueens/search.py`)

- **BFS:** FIFO queue, goal test when a node is generated.
- **DFS:** LIFO stack.
- **UCS:** priority queue on g.
- **A\*:** priority queue on f = g + h. Ties go to the larger g (deeper node), then FIFO.
  A child with h = ∞ is pruned. If a cheaper path to an already-expanded state is found, that
  state is reopened, so A\* stays optimal with any admissible h, even an inconsistent one.

All four are graph searches with duplicate detection and an optional limit on expanded nodes.

## 4. Heuristics (requirement 2)

### Formulation A (`bqueens/incremental.py`)

Let k be the number of queens placed, and the **domain** of an empty row be its free squares
that are not attacked yet.

| Name | Definition | Admissible? | Idea |
|---|---|---|---|
| **h1_remaining** | N − k | yes | Baseline: f = N for every node |
| **h2_dead_end** | ∞ if some empty row has an empty domain, otherwise N − k | yes | Forward checking: detects dead ends early |
| **h3_constrainedness** | Σ over empty rows of N / \|domain\| (∞ if a domain is empty) | **no** | Prefer states where the remaining rows still have many options |
| **h4_lost_squares** | (N − k)·(1 + lost/free), where *lost* = free squares in empty rows that are now attacked | **no** | Least-constraining value: punish placements that remove many squares |
| **h5_hall** *(proposed, §6)* | ∞ if the empty rows cannot be matched to distinct columns, otherwise N − k | yes | Stronger dead-end detection |

h3 and h4 overestimate. In h3 every term is ≥ 1 and is > 1 as soon as one square of a row is
lost, so h3 > N − k = h\*. h4 is > N − k once any square is lost.

### Formulation B (`bqueens/repair.py`)

Conflict graph: one vertex per queen, one edge for every pair of queens that attack each other.

| Name | Definition | Admissible? | Why |
|---|---|---|---|
| **h0_zero** | 0 | yes | A\* turns into UCS. Used as the ground truth for the optimum |
| **h_pairs** | number of attacking pairs (edges) | **no** | One move of a queen that attacks k others removes k pairs |
| **h_conflicted** | number of queens in at least one conflict | **no** | Two queens that both attack a third are both fixed by moving that third queen |
| **h_matching** *(proposed, §6)* | size of a matching in the conflict graph | yes | See §6 |

Small counter-example (no blocked squares, N = 4): all four queens in one column. The true
optimum is 3 moves. h_pairs = 6 and h_conflicted = 4 overestimate it. h_matching = 2 does not.
This case is a unit test.

## 5. Experiments and results (the results of requirement 2)

**Setup**
- Random instances: N ∈ {6, 8, 10, 12, 16, 20, 25}, blocked density ∈ {10%, 20%, 30%}, 3 seeds each.
- *planted*: a hidden random solution is kept free, so the instance is solvable. *unplanted*: the
  blocked squares are uniform, so the instance may be unsolvable.
- 126 instances × 8 algorithms. Limit: 50 000 expanded nodes per run.
- Every returned solution was checked by an independent validator. All of them were valid.

### 5.1 Experiment 1 — Formulation A, all algorithms

| algorithm | solved | proved unsolvable | hit limit | median expanded | mean ms |
|---|---|---|---|---|---|
| BFS | 54 | 1 | 71 | 50 000 | 103 |
| UCS | 54 | 1 | 71 | 50 000 | 173 |
| DFS | 102 | 1 | 23 | 585 | 30 |
| A\*[h1_remaining] | 102 | 1 | 23 | 585 | 33 |
| A\*[h2_dead_end] | 115 | 1 | 10 | 215 | 101 |
| A\*[h3_constrainedness] | 73 | 1 | 52 | 3 171 | 2 658 |
| A\*[h4_lost_squares] | 93 | 1 | 32 | 265 | 2 498 |
| **A\*[h5_hall]** | **125** | **1** | **0** | **121** | **71** |

Mean expanded nodes per board size. "lim" counts runs that hit the limit; they are left out of the mean.

| algorithm | N=6 | N=8 | N=10 | N=12 | N=16 | N=20 | N=25 |
|---|---|---|---|---|---|---|---|
| BFS | 66 | 628 | 9 002 | 42 283 (17 lim) | all lim | all lim | all lim |
| DFS / A\*[h1] | 34 | 93 | 260 | 479 | 5 599 | 25 805 (10 lim) | 27 369 (13 lim) |
| A\*[h2] | 18 | 44 | 98 | 171 | 2 226 | 18 293 (4 lim) | 20 553 (6 lim) |
| A\*[h3] | 17 | 81 | 549 | 3 812 | 43 957 (16 lim) | all lim | all lim |
| A\*[h4] | 14 | 31 | 108 | 301 | 4 569 | 28 704 (14 lim) | all lim |
| **A\*[h5]** | 15 | 32 | 68 | 102 | 1 265 | 11 452 | 8 909 |

### 5.2 Experiment 2 — Formulation B, minimum-move repair

Planted instances, N ∈ {5, 6, 7, 8}, density 15%, 6 seeds, random start placement, limit 100 000 nodes.

| heuristic | admissible | solved | **suboptimal answers** | h(start) > optimum | mean expanded |
|---|---|---|---|---|---|
| h0_zero (UCS) | yes | 19 / 24 | 0 | 0 | 8 372 |
| h_pairs | no | 24 / 24 | **6 of 19** (up to +3 moves at N=8) | 18 of 19 | 23 |
| h_conflicted | no | 24 / 24 | **7 of 19** (up to +2 moves) | 19 of 19 | 32 |
| **h_matching** | yes | **24 / 24** | **0** | 0 | 112 |

Notes:
- UCS hit the limit on 5 of the 6 N = 8 cases. On the 19 instances where UCS finished,
  A\*[h_matching] gave exactly the same cost every time.
- "Suboptimal" is counted against the UCS optimum, so only those 19 instances are included.
- If h_matching's optimum is used as the reference (valid by §6), h_pairs returns 14 extra moves
  in total over all 24 runs, and h_conflicted returns 14.

### 5.3 Experiment 3 — Exact check against h\*

On small boards (N ∈ {5, 6}, 5 seeds) we computed the true h\* for **every** state:
- Formulation A: complete DFS over all reachable partial placements.
- Formulation B: multi-source BFS from all solutions. Moves can be undone, so this distance is
  exactly h\*.

**Formulation A** (318 completable states, 909 dead-end states):

| heuristic | h > h\* | max(h − h\*) | dead ends detected |
|---|---|---|---|
| h1_remaining | 0 % | 0 | 0 / 909 |
| h2_dead_end | 0 % | 0 | 504 / 909 |
| h3_constrainedness | 81.8 % | 12.0 | 504 / 909 |
| h4_lost_squares | 75.5 % | 2.4 | 504 / 909 |
| **h5_hall** | **0 %** | **0** | **619 / 909** |

**Formulation B** (90 790 states):

| heuristic | h > h\* | max(h − h\*) | mean h / h\* |
|---|---|---|---|
| h0_zero | 0 % | 0 | 0.00 |
| h_pairs | 61.3 % | 10 | 1.30 |
| h_conflicted | 66.7 % | 4 | 1.29 |
| **h_matching** | **0 %** | **0** | **0.57** |

### 5.4 What the results show

1. **Uninformed search does not scale.** BFS and UCS must visit every partial placement at depth
   k before depth k + 1. They give up from N = 12 onward. DFS dives to depth N directly and does
   much better.
2. **A\* with h1 behaves exactly like DFS** (the same node counts in every run). With f = N
   everywhere, only the tie-break (deeper first) decides the order. A heuristic that is the same
   for all nodes gives no information, which is why h1 counts as an uninformed baseline.
3. **Dead-end detection is what helps in Formulation A.** h2 already prunes many states that
   cannot be completed and solves 115 of 126.
4. **Inadmissible h3 and h4 make things worse here.** They make f grow as the board fills up. A\*
   then keeps jumping back to shallow, unconstrained nodes and behaves more like breadth-first
   search: mean frontier 135 000–167 000 nodes versus 54 for h1, plus 40–60× more time per node.
   In A they cannot return a wrong answer, because every goal costs N. But they cost a lot of
   effort.
5. **In Formulation B, overestimation costs optimality.** h_pairs and h_conflicted are very
   fast (23–32 nodes), but about one answer in three uses more moves than needed. The exact check
   explains why: they overestimate in 61–67 % of all states.
6. **What makes a good admissible heuristic.** From h2 and h3/h4: the useful signal in A is
   proving that a state is dead, not ranking the live states. From h_pairs and h_conflicted: the
   useful signal in B is counting conflicts, but not counting the same move twice. These two
   lessons give the heuristics in §6.

## 6. Proposed admissible heuristics (requirement 3)

### 6.1 h_matching for Formulation B — the main proposal

> **h_matching(s)** = size of a matching M in the conflict graph of s, i.e. a set of attacking
> pairs in which no queen appears twice. M is built greedily, taking pairs of low-degree queens
> first.

**Proof of admissibility.**
1. Let X be the set of queens moved by an optimal repair. Every attacking pair in s must lose its
   conflict. A pair whose two queens both stay still keeps its conflict, so every edge has at
   least one end in X. That makes X a vertex cover, and h\*(s) ≥ |X| ≥ minimum vertex cover.
2. The edges of a matching share no vertex. A vertex cover needs a different vertex for each of
   them, so minimum vertex cover ≥ |M|.
3. Together: **h_matching(s) = |M| ≤ h\*(s)**. Also h = 0 exactly at goal states.

It is built from the conflict counts in h_pairs and h_conflicted, but removes their
double-counting. A queen in many conflicts can be counted only once, because it can be in at most
one matched pair. It costs O(N²) per state.

**Evidence.**
- It never overestimated in the 90 790 exactly-checked states.
- It returned the true optimum in every case where the optimum is known.
- It expands about **75× fewer nodes than UCS** (112 vs 8 372 on average, and UCS fails at N = 8).
- It is less informed than the inadmissible heuristics (mean h/h\* = 0.57). That is the price of
  the optimality guarantee.

Note: a maximum matching would be the strongest bound of this kind. A greedy (maximal) matching is
smaller or equal, so it is still admissible, and it is cheaper to compute.

### 6.2 h5_hall for Formulation A

> **h5_hall(s)** = ∞ if the empty rows cannot each be assigned a **different** column from their
> domains (no perfect bipartite matching rows → columns, i.e. Hall's condition fails);
> otherwise N − k.

**Proof of admissibility.** Ignoring the diagonal rule among the queens still to place gives a
relaxed problem. Any real completion of s is also a completion of the relaxed problem, and the
relaxed completion gives every empty row its own column. So if s can be completed, the matching
exists and h5 = N − k = h\*(s). h5 returns ∞ only for states that truly cannot be completed, where
h\* = ∞. Hence h5 ≤ h\* always.

It extends h2: an empty domain is the special case of Hall's condition with one row. It also catches
cases such as *two rows whose only free column is the same one*, which h2 misses. In the exact
check it detected **619 / 909** dead ends versus **504** for h2. It was the only algorithm to solve
**all 125 solvable instances** and proved the unsolvable one. It expanded 2.7× fewer nodes than h2
and 4× fewer than DFS on average.

## 7. Conclusion

- **Uninformed search** (BFS, UCS) fails quickly. DFS works only because solutions are deep.
- **A\* with a constant h** is just DFS. A heuristic has to tell states apart to help.
- **Inadmissible heuristics** were either slow (h3, h4 in Formulation A) or fast but wrong about
  optimality (h_pairs, h_conflicted in Formulation B).
- **The two proposed admissible heuristics** keep A\* correct and optimal and give the best results:
  - h5_hall: dead-end pruning by a row/column matching relaxation.
  - h_matching: a matching lower bound on the vertex cover of the conflict graph.

## 8. Reproducing

```bash
python3 -m unittest -v          # 13 tests
python3 -m bqueens solve instances/example_4.lp
python3 -m bqueens solve instances/example_4.lp --formulation repair --seed 2
python3 -m bqueens benchmark                # ~80 min on a laptop; --quick for a smoke test
```
