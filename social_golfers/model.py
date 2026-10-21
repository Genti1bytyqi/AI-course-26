"""Social Golfers Problem - model.

Problem: n = groups * size players, `weeks` weeks. Each week players are split
into `groups` groups of `size`. No two players may share a group more than once.

Representation (state):
    schedule[w][g] = tuple of players in group g of week w
Variables : one slot per (week, group, position) -> weeks * groups * size slots
Domain    : each slot takes a player id in 0 .. n-1
Constraints:
    C1  a player appears once per week
    C2  a pair of players meets at most once over all weeks
Objective : f(schedule) = sum over pairs of max(0, meetings(pair) - 1)
            f = 0  <=>  valid schedule. We minimise f.
"""
from itertools import combinations


class Problem:
    def __init__(self, groups, size, weeks):
        self.groups = groups
        self.size = size
        self.weeks = weeks
        self.players = groups * size

    @property
    def slots(self):
        return self.weeks * self.groups * self.size

    def slot_to_pos(self, i):
        """Flat slot index -> (week, group, position)."""
        per_week = self.groups * self.size
        w, r = divmod(i, per_week)
        g, s = divmod(r, self.size)
        return w, g, s


def objective(problem, assignment):
    """Number of 'extra' meetings. `assignment` is a flat list of players,
    laid out week by week, group by group (length = problem.slots)."""
    meetings = {}
    per_week = problem.groups * problem.size
    for w in range(problem.weeks):
        week = assignment[w * per_week:(w + 1) * per_week]
        for g in range(problem.groups):
            group = week[g * problem.size:(g + 1) * problem.size]
            for pair in combinations(sorted(group), 2):
                meetings[pair] = meetings.get(pair, 0) + 1
    return sum(c - 1 for c in meetings.values() if c > 1)


def is_valid(problem, assignment):
    per_week = problem.groups * problem.size
    for w in range(problem.weeks):
        if sorted(assignment[w * per_week:(w + 1) * per_week]) != list(range(problem.players)):
            return False  # C1 broken
    return objective(problem, assignment) == 0  # C2


def format_schedule(problem, assignment):
    per_week = problem.groups * problem.size
    lines = []
    for w in range(problem.weeks):
        week = assignment[w * per_week:(w + 1) * per_week]
        groups = [",".join(map(str, week[g * problem.size:(g + 1) * problem.size]))
                  for g in range(problem.groups)]
        lines.append(f"Week {w + 1}: " + " | ".join(groups))
    return "\n".join(lines)
