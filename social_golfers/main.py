from math import factorial
from model import Problem, print_schedule, objective
import dfs
import landscape

# Lexojmë instancën nga përdoruesi
groups = int(input("Numri i grupeve (p.sh. 8): "))
size = int(input("Lojtarë në grup (p.sh. 4): "))
weeks = int(input("Numri i javëve (p.sh. 3): "))

problem = Problem(groups, size, weeks)
print(f"\n{problem.players} lojtarë, {groups} grupe x {size}, {weeks} javë")

# Kërkimi me DFS, me limit 30 sekonda
print("\n--- DFS ---")
solution = dfs.dfs(problem, max_seconds=30)
if solution:
    print_schedule(problem, solution)
    print("f =", objective(problem, solution), "| nyje:", dfs.nodes)
elif dfs.timed_out:
    print("Timeout 30s, s'u gjet zgjidhje | nyje:", dfs.nodes)
else:
    print("Zgjidhja s'ekziston | nyje:", dfs.nodes)

# Landscape: i plotë për instanca të vogla, me mostra për më të mëdha
print("\n--- Landscape ---")
if factorial(problem.players) ** weeks <= 100_000:
    landscape.print_stats(landscape.exhaustive_landscape(problem))
elif problem.players <= 12:
    landscape.print_stats(landscape.sample_landscape(problem))
else:
    print("Instanca shumë e madhe për landscape (provo p.sh. 2 x 2 x 2 ose 3 x 2 x 3)")
