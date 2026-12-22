# Search Tree - pjesa e përbashkët për të tre problemet
#
# Çdo problem ka:
#   initial           -> gjendja fillestare (rrënja e pemës)
#   successors(state) -> lista e (veprimi, gjendja_e_re)
#   is_goal(state)    -> True nëse gjendja është qëllimi
#   show(state)       -> tekst i shkurtër për printim
#
# Nyja (Node) ruan: gjendjen, prindin, veprimin që e solli dhe thellësinë.
# Zgjerimi (expand) i një nyje krijon fëmijët e saj -> kështu rritet pema.

from collections import deque


# Nyja e pemës së kërkimit
class Node:
    def __init__(self, state, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action
        self.depth = 0 if parent is None else parent.depth + 1
        self.children = []
        self.repeated = False    # gjendja është edhe te një paraardhës (cikël)

    def expand(self, problem):
        self.children = [Node(s, self, a) for a, s in problem.successors(self.state)]
        return self.children

    def in_ancestors(self):
        """A shfaqet kjo gjendje te ndonjë paraardhës? (cikël në degë)"""
        node = self.parent
        while node is not None:
            if node.state == self.state:
                return True
            node = node.parent
        return False

    def path(self):
        """Rruga nga rrënja deri te kjo nyje."""
        node, path = self, []
        while node is not None:
            path.append(node)
            node = node.parent
        return path[::-1]


def build_tree(problem, max_depth):
    """Ndërton pemën deri në thellësinë max_depth (nivel pas niveli).
    Nyjet që përsërisin gjendje nga dega e tyre nuk zgjerohen."""
    root = Node(problem.initial)
    queue = deque([root])
    while queue:
        node = queue.popleft()
        # Gjendje e përsëritur në degë: e shënojmë dhe s'e zgjerojmë
        if node.in_ancestors():
            node.repeated = True
            continue
        # Ndalojmë te limiti i thellësisë ose te qëllimi
        if node.depth == max_depth or problem.is_goal(node.state):
            continue
        queue.extend(node.expand(problem))
    return root


def print_tree(problem, node, prefix="", last=True):
    """Printon pemën si strukturë direktoriumesh."""
    # Teksti i nyjes: veprimi, gjendja dhe shënimet
    label = problem.show(node.state)
    if node.action is not None:
        label = "[" + node.action + "] " + label
    if problem.is_goal(node.state):
        label += "  [QËLLIMI]"
    if node.repeated:
        label += "  (përsëritje)"

    # Rrënja printohet pa degë, të tjerat me ├── ose └──
    if node.parent is None:
        print(label)
    else:
        print(prefix + ("└── " if last else "├── ") + label)
        prefix += "    " if last else "│   "

    for i, child in enumerate(node.children):
        print_tree(problem, child, prefix, i == len(node.children) - 1)


def tree_stats(root):
    """Kthen numrin e nyjeve në çdo nivel."""
    levels = []
    stack = [root]
    while stack:
        node = stack.pop()
        if node.depth == len(levels):
            levels.append(0)
        levels[node.depth] += 1
        stack.extend(node.children)
    return levels


def bfs(problem):
    """Breadth-First Search (graph search: s'e viziton dy herë të njëjtën gjendje).
    Kthen (nyja_qëllim, nyje_të_zgjeruara)."""
    root = Node(problem.initial)
    if problem.is_goal(root.state):
        return root, 0
    queue = deque([root])
    visited = {root.state}
    expanded = 0
    while queue:
        node = queue.popleft()
        expanded += 1
        # Qëllimin e testojmë kur krijohet fëmija, që të ndalojmë më herët
        for child in node.expand(problem):
            if child.state in visited:
                continue
            if problem.is_goal(child.state):
                return child, expanded
            visited.add(child.state)
            queue.append(child)
    return None, expanded


def dfs(problem):
    """Depth-First Search (backtracking): shko thellë, kthehu kur s'ka fëmijë.
    Kthen (nyja_qëllim, nyje_të_zgjeruara)."""
    expanded = 0
    # Stack (LIFO) e çon kërkimin në thellësi
    stack = [Node(problem.initial)]
    while stack:
        node = stack.pop()
        if problem.is_goal(node.state):
            return node, expanded
        # Cikël në degë: kjo nyje s'zgjerohet
        if node.in_ancestors():
            continue
        expanded += 1
        stack.extend(reversed(node.expand(problem)))   # fëmija i parë del i pari
    return None, expanded


# Printon hapat e zgjidhjes nga fillimi deri te qëllimi
def print_solution(problem, goal, expanded):
    if goal is None:
        print("S'u gjet zgjidhje. Nyje të zgjeruara:", expanded)
        return
    for node in goal.path():
        step = node.action if node.action else "Fillimi"
        print(f"{node.depth:2}. {step:12} {problem.show(node.state)}")
    print("Hapa:", goal.depth, "| nyje të zgjeruara:", expanded)
