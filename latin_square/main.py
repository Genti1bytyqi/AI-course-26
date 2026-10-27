import iddfs
import backtracking
from model import create_grid, print_grid, objective
from landscape import landscape

n = int(input("Jep n: "))

print("\n--- IDDFS ---")
if n <= 5:
    grid, limit = iddfs.iddfs(n)
    print_grid(grid)
    print("f =", objective(grid), "| limit:", limit, "| nyje:", iddfs.nodes)
else:
    print("IDDFS është shumë i ngadalshëm për n > 5")

print("\n--- Backtracking ---")
grid = create_grid(n)
backtracking.backtracking(grid)
print_grid(grid)
print("f =", objective(grid), "| nyje:", backtracking.nodes)

if n <= 4:
    print("\n--- Landscape ---")
    landscape(n)
