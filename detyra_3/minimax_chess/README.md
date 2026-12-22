# MiniMax me Alpha-Beta Pruning në shah (Endgame)

Detyra 3 (AI): gjetja e lëvizjes optimale për të dy lojtarët në pozicionin
`8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8` me **MiniMax** dhe **Alpha-Beta Pruning**, dhe krahasimi i
performancës në thellësitë 1–4. Teoria, implementimi dhe rezultatet janë në [REPORT.md](REPORT.md).

Python 3.10+ dhe libraria [`python-chess`](https://python-chess.readthedocs.io/), **vetëm për rregullat
e shahut** (tabela, FEN, lëvizjet legale, shahmati/pati). Funksioni i vlerësimit, MiniMax, Alpha-Beta,
numërimi i nyjeve dhe variacioni kryesor janë të shkruara nga ne.

## Instalimi

```bash
cd detyra_3/minimax_chess
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Përdorimi

```bash
.venv/bin/python main.py            # 16 eksperimentet -> results/ (~13 s)
.venv/bin/python -m unittest -v     # testet (~1 s)

.venv/bin/python position.py        # pozicioni, lëvizjet legale për të dy anët
.venv/bin/python evaluation.py      # vlerësimi i pozicionit, pjesë për pjesë
.venv/bin/python search.py          # MiniMax vs Alpha-Beta në terminal
```

## Struktura

```
position.py       FEN-i fillestar, ndërrimi i radhës (w/b), is_terminal
evaluation.py     funksioni i vlerësimit: materiali, pozicioni, siguria e mbretit, mobiliteti
search.py         minimax(), alphabeta(), rezultatet përfundimtare (mat/pat), run_search()
main.py           eksperimentet: 2 anë × 4 thellësi × 2 algoritme, verifikimi, tabelat
chart.py          grafiku SVG (pa librari grafike)
test_minimax.py   testet
results/          results.md, results.csv, chart.svg (rezultatet reale)
```
