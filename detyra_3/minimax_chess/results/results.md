# Results

Start position (FEN): `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1`

Score in centipawns from White's point of view (+ good for White, - good for Black).

## White to move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Score | Principal Variation |
|:---:|:---|---:|---:|:---:|---:|:---|
| **1** | MiniMax | 9 | 0.4 | Qxd5 | 955 | 1. Qxd5 |
| **1** | Alpha-Beta | 9 | 0.3 | Qxd5 | 955 | 1. Qxd5 |
| **2** | MiniMax | 214 | 6.0 | Qxd5 | 957 | 1. Qxd5 f6 |
| **2** | Alpha-Beta | 25 | 0.5 | Qxd5 | 957 | 1. Qxd5 f6 |
| **3** | MiniMax | 4,547 | 130.7 | Qxd5 | 977 | 1. Qxd5 f6 2. f4 |
| **3** | Alpha-Beta | 292 | 7.5 | Qxd5 | 977 | 1. Qxd5 f6 2. f4 |
| **4** | MiniMax | 109,986 | 3199.0 | Qxd5 | 968 | 1. Qxd5 f5 2. f4 Kh7 |
| **4** | Alpha-Beta | 849 | 16.2 | Qxd5 | 968 | 1. Qxd5 f5 2. f4 Kh7 |

## Black to move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Score | Principal Variation |
|:---:|:---|---:|---:|:---:|---:|:---|
| **1** | MiniMax | 29 | 0.9 | Qxf3+ | -967 | 1... Qxf3+ |
| **1** | Alpha-Beta | 29 | 0.9 | Qxf3+ | -967 | 1... Qxf3+ |
| **2** | MiniMax | 508 | 15.4 | Qxd4 | 0 | 1... Qxd4 2. Qxf7+ |
| **2** | Alpha-Beta | 197 | 5.6 | Qxd4 | 0 | 1... Qxd4 2. Qxf7+ |
| **3** | MiniMax | 12,720 | 382.3 | Qxd4 | -235 | 1... Qxd4 2. Kh2 Qxf2+ |
| **3** | Alpha-Beta | 2,652 | 78.9 | Qxd4 | -235 | 1... Qxd4 2. Kh2 Qxf2+ |
| **4** | MiniMax | 289,748 | 8763.0 | Qxd4 | -103 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |
| **4** | Alpha-Beta | 14,723 | 418.7 | Qxd4 | -103 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |

## Alpha-Beta vs MiniMax

| Side | Depth | MiniMax nodes | Alpha-Beta nodes | Nodes saved | Speed-up (time) |
|:---|:---:|---:|---:|---:|---:|
| White | 1 | 9 | 9 | 0.0% | 1.3x |
| White | 2 | 214 | 25 | 88.3% | 11.4x |
| White | 3 | 4,547 | 292 | 93.6% | 17.5x |
| White | 4 | 109,986 | 849 | 99.2% | 197.1x |
| Black | 1 | 29 | 29 | 0.0% | 1.0x |
| Black | 2 | 508 | 197 | 61.2% | 2.7x |
| Black | 3 | 12,720 | 2,652 | 79.2% | 4.8x |
| Black | 4 | 289,748 | 14,723 | 94.9% | 20.9x |

Both algorithms returned the same score and principal variation in every test.

![chart](chart.svg)
