"""Depth First Search with Backtracking for Social Golfers.

Fill slots one by one (week -> group -> position). Before placing a player
check the constraints; if it breaks one, skip it. If no player fits, go back
(backtrack) to the previous slot.

Symmetry breaking (removes equal solutions, keeps search correct):
  - players inside a group are in increasing order
  - groups inside a week are ordered by their first player
  - week 1 is fixed: 0..n-1 in order
"""
import time
from model import is_valid


class Result:
    def __init__(self):
        self.solution = None
        self.nodes = 0
        self.timed_out = False
        self.seconds = 0.0


def dfs_backtracking(problem, max_seconds=None, max_nodes=None):
    n, size, groups = problem.players, problem.size, problem.groups
    per_week = groups * size
    assignment = [None] * problem.slots
    met = [[False] * n for _ in range(n)]  # met[a][b]: a and b already together
    res = Result()
    start = time.time()

    # week 1 fixed
    for i in range(per_week):
        assignment[i] = i
    for g in range(groups):
        members = range(g * size, (g + 1) * size)
        for a in members:
            for b in members:
                if a != b:
                    met[a][b] = True

    def stop():
        if max_nodes is not None and res.nodes >= max_nodes:
            return True
        return max_seconds is not None and time.time() - start > max_seconds

    def solve(i):
        if i == problem.slots:
            return True
        res.nodes += 1
        if res.nodes % 1000 == 0 and stop():
            res.timed_out = True
            return False

        w, g, s = problem.slot_to_pos(i)
        week_start = w * per_week
        group_start = week_start + g * size
        used_in_week = set(assignment[week_start:i])

        for p in range(n):
            if p in used_in_week:                      # C1
                continue
            if s > 0 and p < assignment[i - 1]:        # order inside group
                continue
            if s == 0 and g > 0 and p < assignment[i - size]:  # order of groups
                continue
            if any(met[p][q] for q in assignment[group_start:i]):  # C2
                continue

            assignment[i] = p
            mates = assignment[group_start:i]
            for q in mates:
                met[p][q] = met[q][p] = True
            if solve(i + 1):
                return True
            for q in mates:                            # undo = backtrack
                met[p][q] = met[q][p] = False
            assignment[i] = None
            if res.timed_out:
                return False
        return False

    if solve(per_week):
        res.solution = list(assignment)
        assert is_valid(problem, res.solution)
    res.seconds = time.time() - start
    return res
