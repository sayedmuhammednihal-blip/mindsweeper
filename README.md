# Minesweeper (Python + Tkinter)

A beginner-friendly implementation of Minesweeper written in pure Python using Tkinter.

## How to run ✅

1. Make sure you have Python 3 installed.
2. Run: `python minesweeper.py` from this folder.

## Controls 🎮

- Left-click: reveal a cell
- Right-click: toggle a flag
- New Game button: restart

## Design overview 🔧

- `Board` class: responsible for the game state (mine positions, numbers, revealed/flagged cells). It:
  - Places mines safely on the first click (no mines on the first clicked cell or its immediate neighbors).
  - Computes neighbor counts (0-8) for each non-mine cell.
  - Reveals cells with a flood-fill for zeros.

- `MinesweeperGUI` class: builds the Tkinter GUI and binds clicks to board actions:
  - Updates the visual buttons when cells are revealed or flagged.
  - Handles game-over (reveals all mines) and win detection.

## Notes for students 💡

- Mines are placed only after the first click to ensure the first move is never a mine.
- The `reveal` method performs a breadth-first search to uncover all connected zero cells.
- The GUI uses `Button.bind('<Button-1>')` for left-click and `Button.bind('<Button-3>')` for right-click.

## Customization

Change the constants at the top of `minesweeper.py` to alter board size or mine count:

```python
ROWS = 9
COLS = 9
MINES = 10
```

Feel free to explore and extend (timer, difficulty presets, icons instead of text, etc.).

---

Enjoy learning and playing! 🎉
