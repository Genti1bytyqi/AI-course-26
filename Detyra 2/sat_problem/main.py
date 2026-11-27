"""Demo: ulja e 100 mysafirëve në 10 tavolina si problem SAT.

    python3 main.py              # zgjidh instancat shembull
    python3 main.py <args...>    # njësoj si: python3 -m seating <args...>
"""
import sys

from seating.__main__ import main


def demo() -> None:
    for name, note in [("aheng_100", "planted, 300 conflicts, 40 together pairs"),
                       ("aheng_100_hard", "planted, 600 conflicts, 60 together pairs"),
                       ("aheng_100_random", "fully random, expected UNSAT")]:
        print("=" * 70 + f"\n{name}.json ({note})\n" + "=" * 70)
        main(["solve", f"instances/{name}.json"])
        print()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(main(sys.argv[1:]))
    demo()
