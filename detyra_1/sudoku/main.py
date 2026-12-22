from model import PUZZLES, parse, print_grid, objective
import bfs
from landscape import landscape

# Zgjedhim nivelin ose japim gridin tonë
text = input("Niveli (easy / medium / hard) ose 81 karaktere (0 ose . = bosh): ").strip()
puzzle = parse(PUZZLES.get(text, text))

print(f"\nTë dhëna: {sum(1 for v in puzzle if v)}, f(fillimi) = {objective(puzzle)}")
print_grid(puzzle)

# Zgjidhja me BFS dhe statistikat
print("\n--- BFS ---")
solution = bfs.bfs(puzzle)
if solution:
    print_grid(solution)
    print("f =", objective(solution))
elif bfs.timed_out:
    print("U arrit limiti (kohë ose memorie), s'u gjet zgjidhje")
else:
    print("Zgjidhja s'ekziston")
print("nyje:", bfs.nodes, "| dead ends:", bfs.dead_ends, "| radha maks:", bfs.max_queue)

# Landscape është opsional sepse merr kohë
if input("\nLlogarit landscape? (po/jo): ").strip() == "po":
    print("\n--- Landscape ---")
    landscape(puzzle)
