# Tic-Tac-Toe (X-O) - OOP Course Project

## How to run
Requires Python 3 with Tkinter.
- Game: `python main.py`
- Tests: `python -m unittest -v`

## Features
- Player vs Player and Player vs Computer
- Difficulty levels: Easy (random), Medium (wins or blocks when possible), Hard (Minimax)
- Choice of symbol (X or O) and of who moves first
- Move validation, win and draw detection, score tracking and new rounds

## Files
| File | Responsibility |
|---|---|
| board.py | Grid, move validation, win and draw detection |
| players.py | Player and Strategy class hierarchies |
| game.py | Turns and scores |
| main.py | Tkinter interface |
| test_game.py | Test cases |
| uml.png | UML class diagram |

## OOP concepts
- **Encapsulation:** the board cells are private and change only through validated methods.
- **Abstraction:** `Player` and `Strategy` are abstract classes.
- **Inheritance:** `HumanPlayer` and `ComputerPlayer` extend `Player`.
- **Polymorphism:** `Game` calls `choose_move()` the same way for any player.
- **Strategy pattern:** difficulty is set by the strategy object given to `ComputerPlayer`.

## Minimax algorithm
The computer tries every empty cell on a copy of the board. A win scores positive
(faster wins score higher) and a draw scores zero. Otherwise the score is the negative
of the opponent's best reply, computed recursively. The computer picks the highest score,
so it never loses.

## Testing
The tests cover all eight winning lines for both symbols, a draw, invalid moves,
the starting player, score updates, and every possible game against the Hard level.
