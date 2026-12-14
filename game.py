"""Game logic, independent of any user interface."""
from board import Board


class Game:
    """Composition: a Game owns a Board and two Players."""

    def __init__(self, player_x, player_o, first="X"):
        self._board = Board()
        self._players = (player_x, player_o)
        self._scores = {"X": 0, "O": 0, "Draw": 0}
        self._first = Board.SYMBOLS.index(first)
        self._turn = self._first

    @property
    def board(self):
        return self._board

    @property
    def current_player(self):
        return self._players[self._turn]

    @property
    def scores(self):
        return dict(self._scores)

    def play_turn(self):
        """Let the current player move (polymorphism: human or computer)."""
        if self._board.is_over():
            raise RuntimeError("The round is already over")
        player = self.current_player
        self._board.place(player.choose_move(self._board), player.symbol)
        winner = self._board.winner()
        if winner:
            self._scores[winner] += 1
        elif self._board.is_draw():
            self._scores["Draw"] += 1
        else:
            self._turn = 1 - self._turn

    def new_round(self):
        self._board.reset()
        self._turn = self._first
