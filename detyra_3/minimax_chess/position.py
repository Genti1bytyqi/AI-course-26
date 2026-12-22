"""Starting position and small helpers around the python-chess board.

python-chess gives us only the rules of chess: the board, FEN parsing,
legal move generation, making/undoing moves and checkmate/stalemate
detection. It does not contain any search or evaluation, those are ours.
"""

try:
    import chess  # type: ignore[import-not-found]
except ImportError as exc:
    raise ImportError(
        "The 'python-chess' package is required. Install it with 'pip install python-chess'."
    ) from exc

# Starting position from the assignment (White to move).
START_FEN = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"


def load_position(white_to_move):
    """Return the assignment position with the chosen side to move.

    A FEN has 6 fields separated by spaces:
        pieces  side  castling  en-passant  halfmove  fullmove
    Only the second field ('w' or 'b') says whose turn it is, so we
    replace just that field and leave the pieces exactly as they are.
    """
    fields = START_FEN.split(" ")
    fields[1] = "w" if white_to_move else "b"
    return chess.Board(" ".join(fields))


def is_terminal(board):
    """True if the game is over in this position (no search below it).

    - checkmate: side to move is in check and has no legal moves
    - stalemate: side to move is NOT in check and has no legal moves
    - insufficient material: e.g. only the two kings are left
    """
    return (board.is_checkmate()
            or board.is_stalemate()
            or board.is_insufficient_material())


if __name__ == "__main__":
    # Quick manual check of this step.
    for white_to_move in (True, False):
        board = load_position(white_to_move)
        side = "White" if white_to_move else "Black"
        moves = [board.san(move) for move in board.legal_moves]
        print(f"=== {side} to move ===")
        print(board)
        print("FEN:", board.fen())
        print(f"Legal moves ({len(moves)}):", " ".join(moves))
        print("Terminal:", is_terminal(board))
        print()

    # Known terminal positions to check is_terminal().
    mate = chess.Board("rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3")
    stalemate = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
    print("Fool's mate  -> checkmate:", mate.is_checkmate(), "terminal:", is_terminal(mate))
    print("K+Q vs K     -> stalemate:", stalemate.is_stalemate(), "terminal:", is_terminal(stalemate))
