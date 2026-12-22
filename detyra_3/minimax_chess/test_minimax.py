"""Unit tests for Detyra 3. Run with:  python -m unittest -v"""

import unittest

import chess

import search
from evaluation import evaluate
from position import load_position
from search import MATE_SCORE, alphabeta, minimax, run_search

# White plays Rd8# (back-rank mate).
WHITE_MATES_IN_1 = "6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1"
# Black king h8 is not in check but has no legal move.
STALEMATE = "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"
# Fool's mate: White is already checkmated.
WHITE_IS_MATED = "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3"


class TestPosition(unittest.TestCase):
    def test_side_to_move_changes_only_the_turn(self):
        white = load_position(white_to_move=True)
        black = load_position(white_to_move=False)
        self.assertEqual(white.board_fen(), black.board_fen())  # same pieces
        self.assertEqual(white.turn, chess.WHITE)
        self.assertEqual(black.turn, chess.BLACK)

    def test_white_queen_is_pinned(self):
        # Only Qxd5 and Qe4 are possible for the pinned queen + 6 king moves.
        self.assertEqual(load_position(True).legal_moves.count(), 8)


class TestEvaluation(unittest.TestCase):
    def test_symmetric_position_is_zero(self):
        self.assertEqual(evaluate(chess.Board()), 0)

    def test_mirrored_position_has_opposite_score(self):
        for board in (load_position(True), chess.Board(WHITE_MATES_IN_1)):
            self.assertEqual(evaluate(board.mirror()), -evaluate(board))

    def test_extra_queen_is_worth_about_900(self):
        board = load_position(True)
        board.push_san("Qxd5")
        self.assertGreater(evaluate(board), 800)


class TestTerminalPositions(unittest.TestCase):
    def test_stalemate_is_a_draw(self):
        for algorithm in (minimax, alphabeta):
            result = run_search(chess.Board(STALEMATE), 3, algorithm)
            self.assertEqual(result["score"], 0)
            self.assertEqual(result["nodes"], 1)     # nothing to search below
            self.assertIsNone(result["best_move"])

    def test_checkmated_root(self):
        result = run_search(chess.Board(WHITE_IS_MATED), 3, minimax)
        self.assertEqual(result["score"], -MATE_SCORE)


class TestMateInOne(unittest.TestCase):
    def test_white_finds_mate(self):
        for algorithm in (minimax, alphabeta):
            result = run_search(chess.Board(WHITE_MATES_IN_1), 2, algorithm)
            self.assertEqual(result["best_move"], "Rd8#")
            self.assertEqual(result["score"], MATE_SCORE - 1)

    def test_black_finds_mate(self):
        # Same position with colours swapped: now Black mates with Rd1#.
        board = chess.Board(WHITE_MATES_IN_1).mirror()
        for algorithm in (minimax, alphabeta):
            result = run_search(board, 2, algorithm)
            self.assertEqual(result["best_move"], "Rd1#")
            self.assertEqual(result["score"], -(MATE_SCORE - 1))


class TestAlphaBetaMatchesMiniMax(unittest.TestCase):
    def test_same_result_fewer_nodes(self):
        for white_to_move in (True, False):
            for depth in (1, 2, 3):
                with self.subTest(white_to_move=white_to_move, depth=depth):
                    mm = run_search(load_position(white_to_move), depth, minimax)
                    ab = run_search(load_position(white_to_move), depth, alphabeta)
                    self.assertEqual(mm["score"], ab["score"])
                    self.assertEqual(mm["pv"], ab["pv"])
                    self.assertLessEqual(ab["nodes"], mm["nodes"])
                    if depth >= 2:                     # pruning needs 2 plies
                        self.assertLess(ab["nodes"], mm["nodes"])

    def test_search_does_not_change_the_board(self):
        board = load_position(False)
        before = board.fen()
        search.alphabeta(board, 3)
        search.minimax(board, 2)
        self.assertEqual(board.fen(), before)


class TestAssignmentPosition(unittest.TestCase):
    def test_white_wins_the_queen(self):
        result = run_search(load_position(True), 3, alphabeta)
        self.assertEqual(result["best_move"], "Qxd5")
        self.assertGreater(result["score"], 800)


if __name__ == "__main__":
    unittest.main()
