from tree import build_tree, print_tree, tree_stats, bfs, dfs, print_solution
from eight_puzzle import EightPuzzle, is_solvable
from missionaries import Missionaries
from workforce import Workforce, print_schedule

# Menuja: problemi dhe thellësia e pemës
print("1. 8-Puzzle")
print("2. Missionaries and Cannibals")
print("3. Rotating Workforce Scheduling")
choice = input("Zgjidh problemin: ")
depth = int(input("Thellësia e pemës për printim (p.sh. 3): "))

# Krijojmë problemin e zgjedhur
if choice == "1":
    text = input("Gjendja fillestare, p.sh. 123046758 (Enter = default): ").strip()
    problem = EightPuzzle([int(ch) for ch in text]) if text else EightPuzzle()
    if not is_solvable(problem.initial):
        print("Kjo gjendje s'ka zgjidhje (numër tek i inversioneve).")
        exit()
elif choice == "2":
    problem = Missionaries()
else:
    problem = Workforce()

# Ndërtojmë pemën dhe e printojmë deri te thellësia e dhënë
print("\n--- Search Tree (deri në thellësinë", depth, ") ---")
root = build_tree(problem, depth)
print_tree(problem, root)
levels = tree_stats(root)
print("Nyje në çdo nivel:", levels, "| gjithsej:", sum(levels))

# DFS për RWS, BFS për dy të tjerët
print("\n--- Zgjidhja ---")
if choice == "3":
    goal, expanded = dfs(problem)          # zgjidhja është gjithmonë në thellësinë 7·n
    print_solution(problem, goal, expanded)
    print()
    print_schedule(goal.state)
else:
    goal, expanded = bfs(problem)          # rruga më e shkurtër
    print_solution(problem, goal, expanded)
