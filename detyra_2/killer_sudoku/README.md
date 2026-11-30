# Killer Sudoku me Constraint Programming (CSP)

Detyra 2 (AI), problemi 3: zgjidhja e enigmës [Killer Sudoku](https://sudoku.com/killer) si problem me
kufizime (CSP). Modeli, algoritmet dhe rezultatet janë në [REPORT.md](REPORT.md).

Python 3.10+, vetëm libraria standarde.

## Struktura

```
killer/
  puzzle.py     formati i enigmës, vizatimi me kufijtë e kafazeve, validatori i pavarur
  csp.py        modeli CSP, propaguesit (AC për ≠, GAC për kafazet, hidden singles) dhe kërkimi
                bt / fc / mac / mac+ me renditje static ose mrv
  generator.py  gjeneratori i enigmave me zgjidhje unike (easy / medium / hard)
  benchmark.py  eksperimentet -> results/benchmark.csv, results/summary.md
  __main__.py   ndërfaqja e komandave
puzzles/        12 enigma (4 për secilin nivel)
test_killer.py  testet
main.py         demo
```

## Përdorimi

```bash
python3 main.py                                              # demo
python3 -m unittest -v                                       # testet (~30 s)

python3 -m killer solve puzzles/hard_1.txt                   # MAC+ me MRV
python3 -m killer solve puzzles/hard_1.txt --count           # kontrollon edhe unicitetin
python3 -m killer solve puzzles/hard_1.txt --method fc --order static
python3 -m killer generate --level hard --seed 9 -o puzzles/new.txt
python3 -m killer benchmark                                  # të gjitha eksperimentet
```

## Formati i enigmës

Një kafaz për rresht: `shuma: qelizat`. Rreshtat A–I (lart poshtë), kolonat 1–9 (majtas djathtas).

```
# komentet fillojnë me '#'
11: A1 A2
19: A3 B3 C3 C4
...
```

Një enigmë nga sudoku.com mund të shkruhet në këtë format dhe të zgjidhet me `solve`. Programi kontrollon
që çdo qelizë është në saktësisht një kafaz, që kafazet janë të lidhura dhe që shumat japin 405.
