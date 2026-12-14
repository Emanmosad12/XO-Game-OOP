"""Players: an abstract base class and its children."""
import random
from abc import ABC, abstractmethod

from board import opponent_of


class Player(ABC):
    """Common data for every player."""

    def __init__(self, name, symbol):
        self._name = name
        self._symbol = symbol

    @property
    def name(self):
        return self._name

    @property
    def symbol(self):
        return self._symbol

    @property
    def is_human(self):
        return False

    @abstractmethod
    def choose_move(self, board):
        """Return the index of the chosen cell."""


class HumanPlayer(Player):
    """A human picks by clicking; the GUI passes the click to the player."""

    def __init__(self, name, symbol):
        super().__init__(name, symbol)
        self._selected = None

    @property
    def is_human(self):
        return True

    def select(self, index):
        self._selected = index

    def choose_move(self, board):
        if self._selected not in board.available_moves():
            raise ValueError("Choose an empty cell")
        move, self._selected = self._selected, None
        return move


class ComputerPlayer(Player):
    """A computer player that delegates its thinking to a strategy."""

    def __init__(self, symbol, strategy, name="Computer"):
        super().__init__(name, symbol)
        self._strategy = strategy

    def choose_move(self, board):
        return self._strategy.pick(board.copy(), self.symbol)


class Strategy(ABC):
    """Strategy pattern: each difficulty level is one class."""

    @abstractmethod
    def pick(self, board, symbol):
        """Return a cell index."""


class RandomStrategy(Strategy):
    def pick(self, board, symbol):
        return random.choice(board.available_moves())


class MediumStrategy(RandomStrategy):
    """Win if possible, else block, else play randomly."""

    def pick(self, board, symbol):
        for target in (symbol, opponent_of(symbol)):
            for move in board.available_moves():
                trial = board.copy()
                trial.place(move, target)
                if trial.winner() == target:
                    return move
        return super().pick(board, symbol)


class MinimaxStrategy(Strategy):
    """Minimax algorithm: it never loses."""

    def pick(self, board, symbol):
        return max(board.available_moves(),
                   key=lambda move: self._score(board, move, symbol))

    def _score(self, board, move, symbol):
        """Value of a move for `symbol`: positive = win, 0 = draw."""
        trial = board.copy()
        trial.place(move, symbol)
        if trial.winner():
            return 1 + len(trial.available_moves())  # faster wins score more
        if trial.is_draw():
            return 0
        rival = opponent_of(symbol)
        return -max(self._score(trial, m, rival) for m in trial.available_moves())
