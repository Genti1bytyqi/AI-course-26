# Ulja e mysafirëve në tavolina si problem SAT

Detyra 2 (AI), problemi 2: 100 mysafirë, 10 tavolina me nga 10 karriga, çifte që nuk mund të ulen
bashkë, çifte që duhet të ulen bashkë dhe balanci i gjinisë (|#M − #F| ≤ 3 në çdo tavolinë).
Formula SAT dhe shpjegimi i saj janë në [REPORT.md](REPORT.md).

Python 3.10+, vetëm libraria standarde (përfshirë një zgjidhës CDCL të shkruar nga e para).

## Struktura

```
seating/
  instance.py   formati JSON, gjeneratori i rastësishëm, validatori i pavarur
  encoding.py   formula CNF (grupet C1..C8), numëruesi sekuencial, eksporti DIMACS
  solver.py     zgjidhësi CDCL (watched literals, 1-UIP, VSIDS, restarts Luby)
  __main__.py   ndërfaqja e komandave
instances/      instanca shembull (100 mysafirë)
results/        formula DIMACS, uljet e gjetura dhe log-et
test_seating.py testet (krahasim me kërkim shterues në instanca të vogla)
main.py         demo
```

## Përdorimi

```bash
python3 main.py                                          # demo
python3 -m unittest -v                                   # testet

python3 -m seating solve instances/aheng_100.json -o results/aheng_100_seating.json
python3 -m seating encode instances/aheng_100.json -o results/aheng_100.cnf   # DIMACS për çdo zgjidhës
python3 -m seating verify instances/aheng_100.json results/aheng_100_seating.json
python3 -m seating generate --seed 7 --conflicts 400 --together 50 -o instances/new.json
python3 -m seating generate --seed 7 --unplanted -o instances/random.json     # mund të jetë UNSAT
```

Skedari `.cnf` mund të jepet edhe te zgjidhës të jashtëm (p.sh. `minisat`, `kissat`).
