"""Graphical interface (Tkinter). Run: python main.py"""
import tkinter as tk

from board import opponent_of
from game import Game
from players import (ComputerPlayer, HumanPlayer, MediumStrategy,
                     MinimaxStrategy, RandomStrategy)

BG, CARD, HOVER, WIN = "#14142b", "#23234a", "#32326b", "#2f5d50"
TEXT, MUTED, ACCENT = "#f4f4ff", "#9a9ac4", "#7c5cff"
COLORS = {"X": "#4cc9f0", "O": "#ff6b9d"}
FONT = "Segoe UI"
CELL, GAP = 110, 10
SIZE = 3 * CELL + 2 * GAP
MODES = {
    "2 Players": None,
    "Easy": RandomStrategy,
    "Medium": MediumStrategy,
    "Hard": MinimaxStrategy,
}


class ChoiceBar(tk.Frame):
    """A row of buttons where exactly one is selected."""

    def __init__(self, parent, options, selected, on_change):
        super().__init__(parent, bg=CARD, padx=3, pady=3)
        self._value = selected
        self._on_change = on_change
        self._items = {}
        for option in options:
            item = tk.Label(self, text=option, font=(FONT, 10, "bold"),
                            padx=12, pady=5, cursor="hand2")
            item.pack(side="left")
            item.bind("<Button-1>", lambda _, o=option: self._select(o))
            self._items[option] = item
        self._paint()

    @property
    def value(self):
        return self._value

    def _select(self, option):
        if option != self._value:
            self._value = option
            self._paint()
            self._on_change()

    def _paint(self):
        for option, item in self._items.items():
            active = option == self._value
            item.config(bg=ACCENT if active else CARD,
                        fg=TEXT if active else MUTED)


class TicTacToeApp:
    def __init__(self, root):
        self._root = root
        self._pending = None  # scheduled computer move
        self._hover = None
        root.title("XO Game")
        root.configure(bg=BG, padx=28, pady=18)
        root.resizable(False, False)

        title = tk.Frame(root, bg=BG)
        title.pack()
        for letter, color in (("X", COLORS["X"]), ("  ", TEXT), ("O", COLORS["O"])):
            tk.Label(title, text=letter, bg=BG, fg=color,
                     font=(FONT, 28, "bold")).pack(side="left")

        self._mode = ChoiceBar(root, MODES, "Medium", self._start)
        self._mode.pack(pady=(4, 8))
        options = tk.Frame(root, bg=BG)
        options.pack()
        bars = []
        for text in ("You", "Starts"):
            tk.Label(options, text=text, bg=BG, fg=MUTED,
                     font=(FONT, 10)).pack(side="left", padx=(10, 4))
            bars.append(ChoiceBar(options, ("X", "O"), "X", self._start))
            bars[-1].pack(side="left")
        self._symbol, self._first = bars

        scores = tk.Frame(root, bg=BG)
        scores.pack(pady=12)
        self._score_labels = {}
        for key, color in (("X", COLORS["X"]), ("Draw", MUTED), ("O", COLORS["O"])):
            card = tk.Frame(scores, bg=CARD, width=104, height=64)
            card.pack(side="left", padx=5)
            card.pack_propagate(False)
            tk.Label(card, text=key, bg=CARD, fg=color,
                     font=(FONT, 10, "bold")).pack(pady=(5, 0))
            self._score_labels[key] = tk.Label(card, bg=CARD, fg=TEXT,
                                               font=(FONT, 18, "bold"))
            self._score_labels[key].pack()

        self._status = tk.Label(root, bg=BG, fg=TEXT, font=(FONT, 15, "bold"))
        self._status.pack(pady=(0, 8))

        self._canvas = tk.Canvas(root, width=SIZE, height=SIZE, bg=BG,
                                 highlightthickness=0, cursor="hand2")
        self._canvas.pack()
        self._canvas.bind("<Button-1>", lambda e: self._click(self._cell_at(e.x, e.y)))
        self._canvas.bind("<Motion>", lambda e: self._move(self._cell_at(e.x, e.y)))
        self._canvas.bind("<Leave>", lambda _: self._move(None))

        button = tk.Label(root, text="New round", bg=ACCENT, fg=TEXT,
                          font=(FONT, 12, "bold"), padx=30, pady=8, cursor="hand2")
        button.pack(pady=(16, 0))
        button.bind("<Button-1>", lambda _: self._new_round())
        self._start()

    def _start(self):
        """Create a new game for the selected options (scores restart)."""
        strategy = MODES[self._mode.value]
        mine = self._symbol.value
        other = opponent_of(mine)
        player1 = HumanPlayer("Player 1", mine)
        player2 = (ComputerPlayer(other, strategy()) if strategy
                   else HumanPlayer("Player 2", other))
        x, o = (player1, player2) if mine == "X" else (player2, player1)
        self._game = Game(x, o, first=self._first.value)
        self._new_round()

    def _new_round(self):
        if self._pending:
            self._root.after_cancel(self._pending)
            self._pending = None
        self._game.new_round()
        self._refresh()
        self._schedule_computer()

    def _schedule_computer(self):
        if not self._game.board.is_over() and not self._game.current_player.is_human:
            self._pending = self._root.after(450, self._play)

    @staticmethod
    def _cell_at(x, y):
        """Cell index under the mouse, or None for the gaps."""
        column, dx = divmod(x, CELL + GAP)
        row, dy = divmod(y, CELL + GAP)
        if 0 <= column < 3 and 0 <= row < 3 and dx < CELL and dy < CELL:
            return row * 3 + column
        return None

    def _can_play(self, index):
        return (self._game.current_player.is_human
                and not self._game.board.is_over()
                and index in self._game.board.available_moves())

    def _move(self, index):
        if index != self._hover:
            self._hover = index
            self._draw_board()

    def _click(self, index):
        if self._can_play(index):
            self._game.current_player.select(index)
            self._play()

    def _play(self):
        self._pending = None
        self._game.play_turn()
        self._refresh()
        self._schedule_computer()

    def _draw_board(self):
        self._canvas.delete("all")
        board = self._game.board
        line = board.winning_line()
        for i, symbol in enumerate(board.cells):
            left, top = (i % 3) * (CELL + GAP), (i // 3) * (CELL + GAP)
            if line and i in line:
                fill = WIN
            elif i == self._hover and self._can_play(i):
                fill = HOVER
            else:
                fill = CARD
            self._canvas.create_rectangle(left, top, left + CELL, top + CELL,
                                          fill=fill, width=0)
            a, b = 30, CELL - 30
            if symbol == "X":
                for x1, x2 in ((a, b), (b, a)):
                    self._canvas.create_line(left + x1, top + a, left + x2, top + b,
                                             fill=COLORS["X"], width=10,
                                             capstyle="round")
            elif symbol == "O":
                self._canvas.create_oval(left + a, top + a, left + b, top + b,
                                         outline=COLORS["O"], width=10)
        if line:
            points = []
            for i in (line[0], line[2]):
                points += [(i % 3) * (CELL + GAP) + CELL / 2,
                           (i // 3) * (CELL + GAP) + CELL / 2]
            self._canvas.create_line(*points, fill=TEXT, width=6, capstyle="round")

    def _refresh(self):
        board = self._game.board
        player = self._game.current_player
        if board.winner():
            message, color = f"{player.name} wins!", COLORS[player.symbol]
        elif board.is_draw():
            message, color = "It's a draw!", MUTED
        else:
            message = f"{player.name}'s turn ({player.symbol})"
            color = COLORS[player.symbol]
        self._status.config(text=message, fg=color)
        for key, value in self._game.scores.items():
            self._score_labels[key].config(text=value)
        self._draw_board()


if __name__ == "__main__":
    window = tk.Tk()
    TicTacToeApp(window)
    window.mainloop()
