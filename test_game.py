"""Run: python -m unittest -v"""
import unittest

from board import Board
from game import Game
from players import (ComputerPlayer, MinimaxStrategy, HumanPlayer, MediumStrategy,
                     Player)


class BoardTests(unittest.TestCase):
    def test_row_wins(self):
        board = Board()
        for i in (0, 1, 2):
            board.place(i, "X")
        self.assertEqual(board.winner(), "X")

    def test_all_win_lines(self):
        for symbol in Board.SYMBOLS:
            for line in Board.WIN_LINES:
                board = Board()
                for i in line:
                    board.place(i, symbol)
                self.assertEqual(board.winner(), symbol)

    def test_draw(self):
        board = Board()
        for i, symbol in enumerate("XOXXOOOXX"):
            board.place(i, symbol)
        self.assertTrue(board.is_draw())
        self.assertIsNone(board.winner())

    def test_taken_cell_rejected(self):
        board = Board()
        board.place(4, "X")
        with self.assertRaises(ValueError):
            board.place(4, "O")

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            Board().place(9, "X")
        with self.assertRaises(ValueError):
            Board().place(0, "Z")


class PlayerTests(unittest.TestCase):
    def test_player_is_abstract(self):
        with self.assertRaises(TypeError):
            Player("a", "X")

    def test_medium_blocks(self):
        board = Board()
        board.place(0, "X")
        board.place(1, "X")
        self.assertEqual(MediumStrategy().pick(board, "O"), 2)

    def test_hard_never_loses(self):
        """Try every possible sequence of human moves."""
        computer = ComputerPlayer("O", MinimaxStrategy())
        cache = {}

        def explore(board):
            for move in board.available_moves():
                trial = board.copy()
                trial.place(move, "X")
                self.assertNotEqual(trial.winner(), "X")
                if trial.is_over():
                    continue
                if trial.cells not in cache:
                    cache[trial.cells] = computer.choose_move(trial)
                trial.place(cache[trial.cells], "O")
                if not trial.is_over():
                    explore(trial)

        explore(Board())  # human starts

        opening = Board()  # computer starts
        opening.place(computer.choose_move(opening), "O")
        explore(opening)


class GameTests(unittest.TestCase):
    def test_o_can_start(self):
        game = Game(HumanPlayer("A", "X"), HumanPlayer("B", "O"), first="O")
        self.assertEqual(game.current_player.symbol, "O")

    def test_win_updates_score(self):
        x, o = HumanPlayer("A", "X"), HumanPlayer("B", "O")
        game = Game(x, o)
        for move in (0, 3, 1, 4, 2):
            game.current_player.select(move)
            game.play_turn()
        self.assertEqual(game.scores["X"], 1)
        with self.assertRaises(RuntimeError):
            game.play_turn()


if __name__ == "__main__":
    unittest.main()
