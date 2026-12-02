# Eksperimentet krahasuese

Gjeneruar nga `python3 -m torso.experiments`.

## E1 — Metodat konstruktive (pa kërkim lokal)

HV i 20 pikave më të mira (më i madh = më mirë; rezultati në tabelë është −HV).

| graf | 20 vektorë të rastësishëm | min-degree | min-fill | peeling (min-degree) |
|---|---:|---:|---:|---:|
| easy | 1,417,067 | 1,813,181 | 1,813,181 | 1,823,990 |
| medium | 1,206,014 | 1,595,084 | 1,624,714 | 1,622,604 |
| hard | 4,217,675 | 4,793,652 | — | 5,497,636 |

min-fill në grafin hard nuk u ekzekutua (shumë i ngadaltë për 254 000 brinjë).

## E2 — Gjerësia me t = 0 (easy): Hill Climbing kundrejt Simulated Annealing

Fillimi: renditja min-fill, gjerësia 21. Koha 90 s për ekzekutim.

| metoda | seed | gjerësia | Σ 4^(d−w) (barazimi) | iteracione |
|---|---|---:|---:|---:|
| HC | 1 | 21 | 1.603 | 93,764 |
| HC | 2 | 21 | 1.603 | 98,680 |
| HC | 3 | 21 | 1.602 | 77,979 |
| SA | 1 | 21 | 1.603 | 59,691 |
| SA | 2 | 20 | 4.695 | 66,731 |
| SA | 3 | 21 | 1.603 | 62,185 |

## E3 — Pikat e frontit (easy): HC kundrejt SA për "zvogëlo t me gjerësi ≤ w"

Fillimi: pika e peeling. Koha 60 s për ekzekutim. Vlera = t mesatare (3 seed), më e vogël = më mirë.

| pika fillestare (w, t) | HC: t | SA: t |
|---|---:|---:|
| (3, 1088) | 1068.3 (1067–1069) | 1068.7 (1068–1069) |
| (9, 1038) | 992.7 (986–996) | 956.0 (942–979) |
| (14, 688) | 641.7 (636–651) | 651.0 (638–659) |

Koha totale: 1744 s.
