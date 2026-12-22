"""Evaluation function: gives a chess position a number.

The score is always from WHITE's point of view, in centipawns
(100 = one pawn):
    score > 0  -> White is better
    score < 0  -> Black is better
Every part below computes (White's value - Black's value), so the
total is automatically from White's view and a symmetric position is 0.
"""

import chess

# 1. Material values (classic textbook values, in centipawns).
#    The king has no material value: it can never be captured.
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# 2. Placement weights.
PAWN_ADVANCE_BONUS = 10          # per rank a pawn has moved forward
CENTER_BONUS = {                 # per step closer to the centre
    chess.KNIGHT: 10,
    chess.BISHOP: 5,
    chess.QUEEN: 5,
}
CENTER_SQUARES = [chess.D4, chess.E4, chess.D5, chess.E5]

# 3. King safety weights.
PAWN_SHIELD_BONUS = 15           # per own pawn next to the king
KING_ZONE_ATTACK_PENALTY = 10    # per square next to the king attacked by enemy
KING_CENTER_BONUS = 10           # endgame: per step closer to the centre

# 4. Mobility weight.
MOBILITY_BONUS = 2               # per square a piece can move to / attacks


def distance_to_center(square):
    """0 for d4/e4/d5/e5, 3 for the corners (king-step distance)."""
    return min(chess.square_distance(square, center) for center in CENTER_SQUARES)


def material(board):
    """Part 1: sum of piece values, White minus Black."""
    score = 0
    for piece_type, value in PIECE_VALUES.items():
        score += value * len(board.pieces(piece_type, chess.WHITE))
        score -= value * len(board.pieces(piece_type, chess.BLACK))
    return score


def placement(board):
    """Part 2: where the pieces stand.

    - pawns: bonus for every rank they have advanced
      (White pawns start on rank 2, Black pawns on rank 7)
    - knights, bishops, queens: bonus for being near the centre
    """
    score = 0
    for color, sign in ((chess.WHITE, 1), (chess.BLACK, -1)):
        for square in board.pieces(chess.PAWN, color):
            rank = chess.square_rank(square)            # 0..7 (rank 1..8)
            advanced = rank - 1 if color == chess.WHITE else 6 - rank
            score += sign * PAWN_ADVANCE_BONUS * advanced

        for piece_type, bonus in CENTER_BONUS.items():
            for square in board.pieces(piece_type, color):
                score += sign * bonus * (3 - distance_to_center(square))
    return score


def king_safety(board):
    """Part 3: is the king safe?

    While the opponent still has a queen, the king is in danger:
      + bonus for each own pawn standing next to the king (a shield)
      - penalty for each square next to the king the enemy attacks
    Without an enemy queen (endgame), the king becomes an active piece
    and should walk to the centre instead.
    """
    score = 0
    for color, sign in ((chess.WHITE, 1), (chess.BLACK, -1)):
        king_square = board.king(color)
        enemy = not color

        if board.pieces(chess.QUEEN, enemy):
            king_zone = board.attacks(king_square)       # squares next to king
            shield = king_zone & board.pieces(chess.PAWN, color)
            attacked = [sq for sq in king_zone if board.is_attacked_by(enemy, sq)]
            score += sign * PAWN_SHIELD_BONUS * len(shield)
            score -= sign * KING_ZONE_ATTACK_PENALTY * len(attacked)
        else:
            score += sign * KING_CENTER_BONUS * (3 - distance_to_center(king_square))
    return score


def mobility(board):
    """Part 4: positional advantage = how many squares the pieces control.

    For knights, bishops, rooks and queens we count the squares they
    attack that are not occupied by their own pieces. (We do not use
    board.legal_moves here because that only works for the side to move.)
    """
    score = 0
    for color, sign in ((chess.WHITE, 1), (chess.BLACK, -1)):
        own_pieces = board.occupied_co[color]
        for piece_type in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
            for square in board.pieces(piece_type, color):
                reachable = board.attacks(square) & ~chess.SquareSet(own_pieces)
                score += sign * MOBILITY_BONUS * len(reachable)
    return score


def evaluate(board):
    """Total static score of the position, from White's point of view."""
    return material(board) + placement(board) + king_safety(board) + mobility(board)


if __name__ == "__main__":
    from position import load_position

    board = load_position(white_to_move=True)
    print(board)
    print("material   :", material(board))
    print("placement  :", placement(board))
    print("king safety:", king_safety(board))
    print("mobility   :", mobility(board))
    print("TOTAL      :", evaluate(board))
    print()

    # Sanity checks
    print("Standard start position (symmetric), expect 0:", evaluate(chess.Board()))
    print("Mirrored assignment position, expect", -evaluate(board), ":",
          evaluate(board.mirror()))
    after_qxd5 = load_position(white_to_move=True)
    after_qxd5.push_san("Qxd5")
    print("After Qxd5 (White up a queen):", evaluate(after_qxd5))
