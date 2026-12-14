"""The 3x3 game board."""


class Board:
    """Holds the grid. The cells are private and change only through methods."""

    EMPTY = " "
    SYMBOLS = ("X", "O")
    WIN_LINES = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
        (0, 4, 8), (2, 4, 6),             # diagonals
    )

    def __init__(self):
        self.__cells = [self.EMPTY] * 9

    @property
    def cells(self):
        """A read-only copy of the grid."""
        return tuple(self.__cells)

    def place(self, index, symbol):
        """Put a symbol in a cell, after validating the move."""
        if symbol not in self.SYMBOLS:
            raise ValueError("Symbol must be X or O")
        if not isinstance(index, int) or not 0 <= index < 9:
            raise ValueError("Cell index must be an integer from 0 to 8")
        if self.__cells[index] != self.EMPTY:
            raise ValueError("Cell is already taken")
        self.__cells[index] = symbol

    def available_moves(self):
        return [i for i, cell in enumerate(self.__cells) if cell == self.EMPTY]

    def winning_line(self):
        """The three winning indexes, or None."""
        for a, b, c in self.WIN_LINES:
            if self.__cells[a] != self.EMPTY and self.__cells[a] == self.__cells[b] == self.__cells[c]:
                return (a, b, c)
        return None

    def winner(self):
        line = self.winning_line()
        return self.__cells[line[0]] if line else None

    def is_draw(self):
        return self.winner() is None and not self.available_moves()

    def is_over(self):
        return self.winner() is not None or self.is_draw()

    def copy(self):
        clone = Board()
        clone.__cells = list(self.__cells)
        return clone

    def reset(self):
        self.__cells = [self.EMPTY] * 9


def opponent_of(symbol):
    return "O" if symbol == "X" else "X"
