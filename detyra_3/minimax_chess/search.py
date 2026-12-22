"""Search algorithms: MiniMax (and later Alpha-Beta Pruning).

Conventions used everywhere:
- White is MAX (wants a high score), Black is MIN (wants a low score).
- Scores come from evaluate(), always from White's point of view.
- depth = how many more plies (half-moves) we are allowed to search.
- ply   = how many plies we are away from the root (used for mate scores).
- Every call of a search function on a position counts as one node.
"""

import time

import chess

from evaluation import evaluate

# Bigger than any possible evaluation, so a mate always beats material.
MATE_SCORE = 100000

# Number of positions visited in the current search.
nodes_explored = 0


def terminal_score(board, ply):
    """Score of a position where the game is over.

    Checkmate: the side to move has lost. We subtract ply so that a
    quicker mate gets a bigger number (MAX prefers mating fast, and the
    losing side prefers to be mated as late as possible).
    Stalemate / insufficient material: draw = 0.
    """
    if board.is_checkmate():
        if board.turn == chess.WHITE:
            return -(MATE_SCORE - ply)    # White is mated -> good for Black
        return MATE_SCORE - ply           # Black is mated -> good for White
    return 0


def is_game_over(board):
    return (board.is_checkmate()
            or board.is_stalemate()
            or board.is_insufficient_material())


def minimax(board, depth, ply=0):
    """Plain MiniMax. Returns (score, principal_variation)."""
    global nodes_explored
    nodes_explored += 1

    if is_game_over(board):
        return terminal_score(board, ply), []
    if depth == 0:
        return evaluate(board), []

    maximizing = board.turn == chess.WHITE
    best_score = -float("inf") if maximizing else float("inf")
    best_pv = []

    for move in board.legal_moves:
        board.push(move)                              # make the move
        score, child_pv = minimax(board, depth - 1, ply + 1)
        board.pop()                                   # undo the move

        # MAX keeps the highest score, MIN keeps the lowest.
        if (maximizing and score > best_score) or (not maximizing and score < best_score):
            best_score = score
            best_pv = [move] + child_pv

    return best_score, best_pv


def alphabeta(board, depth, alpha=-float("inf"), beta=float("inf"), ply=0):
    """MiniMax with Alpha-Beta Pruning. Returns (score, principal_variation).

    alpha = best score MAX (White) is already guaranteed on this path
    beta  = best score MIN (Black) is already guaranteed on this path
    If alpha >= beta, the opponent will never allow this position,
    so the remaining moves cannot change the result and are skipped.
    """
    global nodes_explored
    nodes_explored += 1

    if is_game_over(board):
        return terminal_score(board, ply), []
    if depth == 0:
        return evaluate(board), []

    maximizing = board.turn == chess.WHITE
    best_score = -float("inf") if maximizing else float("inf")
    best_pv = []

    for move in board.legal_moves:
        board.push(move)
        score, child_pv = alphabeta(board, depth - 1, alpha, beta, ply + 1)
        board.pop()

        if maximizing:
            if score > best_score:
                best_score = score
                best_pv = [move] + child_pv
            alpha = max(alpha, best_score)      # MAX raises its guarantee
        else:
            if score < best_score:
                best_score = score
                best_pv = [move] + child_pv
            beta = min(beta, best_score)        # MIN lowers its guarantee

        if alpha >= beta:
            break                               # prune the remaining moves

    return best_score, best_pv


def run_search(board, depth, algorithm):
    """Run one search from the root and collect all measurements."""
    global nodes_explored
    nodes_explored = 0

    start = time.perf_counter()
    score, pv = algorithm(board, depth)
    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "score": score,
        "best_move": board.san(pv[0]) if pv else None,
        # variation_san only formats the moves (e.g. "1. Qxd5 Kh6"),
        # it does not search anything.
        "pv": board.variation_san(pv),
        "nodes": nodes_explored,
        "time_ms": elapsed_ms,
    }


if __name__ == "__main__":
    from position import load_position

    for white_to_move in (True, False):
        side = "White" if white_to_move else "Black"
        for depth in (1, 2, 3, 4):
            board = load_position(white_to_move)
            mm = run_search(board, depth, minimax)
            ab = run_search(board, depth, alphabeta)
            for name, result in (("MiniMax", mm), ("AlphaBeta", ab)):
                print(f"{side} | d{depth} | {name:<9} | score {result['score']:>6} | "
                      f"best {result['best_move']:<6} | nodes {result['nodes']:>7} | "
                      f"{result['time_ms']:8.1f} ms | PV: {result['pv']}")
            same = (mm["score"] == ab["score"] and mm["pv"] == ab["pv"])
            print(f"   same score and PV: {same} | "
                  f"Alpha-Beta visited {100 * ab['nodes'] / mm['nodes']:.1f}% of the nodes")
        print()

    # Mate-in-1 check: Rd8 is checkmate (back-rank mate).
    mate_board = chess.Board("6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1")
    result = run_search(mate_board, 1, minimax)
    print("Mate in 1 test:", result["best_move"], "score", result["score"])
