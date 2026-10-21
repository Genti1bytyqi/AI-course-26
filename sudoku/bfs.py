"""Breadth First Search with Backtracking for Sudoku.

BFS works level by level. Level k = all partial grids with k cells filled
by the search. Steps:
  1. take a grid from the front of the queue
  2. choose an empty cell (the one with fewest candidates - MRV)
  3. for every legal value create a child grid and put it at the END of queue
  4. if the cell has NO legal value the grid is a dead end -> it is dropped
     (this is the backtracking / pruning: a wrong branch is never expanded)
First complete grid found is the answer.
"""
import time
from collections import deque
from model import PEERS, candidates, is_solved


class Result:
    def __init__(self):
        self.solution = None
        self.nodes = 0          # grids taken from the queue
        self.dead_ends = 0      # branches cut by backtracking
        self.max_frontier = 0   # peak queue size (memory cost of BFS)
        self.timed_out = False
        self.seconds = 0.0


def bfs_backtracking(grid, max_seconds=None, max_frontier=None):
    res = Result()
    start = time.time()
    queue = deque([tuple(grid)])

    while queue:
        res.max_frontier = max(res.max_frontier, len(queue))
        if max_seconds is not None and time.time() - start > max_seconds:
            res.timed_out = True
            break
        if max_frontier is not None and len(queue) > max_frontier:
            res.timed_out = True    # out of memory budget
            break

        current = queue.popleft()
        res.nodes += 1

        # MRV: empty cell with fewest candidates
        best_cell, best_vals = None, None
        for i in range(81):
            if current[i] == 0:
                vals = candidates(current, i)
                if best_vals is None or len(vals) < len(best_vals):
                    best_cell, best_vals = i, vals
                    if len(vals) <= 1:
                        break

        if best_cell is None:                 # no empty cell left
            if is_solved(current):
                res.solution = list(current)
                break
            continue
        if not best_vals:                     # dead end -> backtrack
            res.dead_ends += 1
            continue
        for v in best_vals:
            child = list(current)
            child[best_cell] = v
            queue.append(tuple(child))

    res.seconds = time.time() - start
    return res
