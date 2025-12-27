"""
Simple Minesweeper (Tkinter, beginner-friendly)

How to run: python minesweeper.py

Controls:
- Left click to reveal a cell
- Right click to toggle a flag
- Click "New Game" to restart

Features:
- Safe first click (no mine or neighbor will contain a mine on the initial click)
- Flood-fill reveal for zeros
- Win/lose detection

Author: GitHub Copilot (example educational code)
"""

import tkinter as tk
from tkinter import messagebox
import random
from collections import deque

# --- Configuration (easy-to-change) ---
ROWS = 9
COLS = 9
MINES = 10
BUTTON_SIZE = 2  # visual button text width

# Color mapping for numbers (classic Minesweeper style)
NUMBER_COLORS = {
    1: 'blue',
    2: 'green',
    3: 'red',
    4: 'dark blue',
    5: 'maroon',
    6: 'turquoise',
    7: 'black',
    8: 'gray'
}

class Board:
    """Game data model for Minesweeper"""
    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.mines_count = mines
        self.reset()

    def reset(self):
        self.mines = [[False]*self.cols for _ in range(self.rows)]
        self.numbers = [[0]*self.cols for _ in range(self.rows)]
        self.revealed = [[False]*self.cols for _ in range(self.rows)]
        self.flagged = [[False]*self.cols for _ in range(self.rows)]
        self.placed = False  # whether mines have been placed yet
        self.revealed_count = 0

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r, c):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if self.in_bounds(nr, nc):
                    yield nr, nc

    def place_mines(self, safe_r, safe_c):
        """Place mines randomly except the safe cell and its neighbors."""
        all_cells = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        # Exclude safe cell and its neighbors
        forbidden = {(safe_r, safe_c)}
        for (nr, nc) in list(self.neighbors(safe_r, safe_c)):
            forbidden.add((nr, nc))
        available = [cell for cell in all_cells if cell not in forbidden]
        chosen = random.sample(available, self.mines_count)
        for r, c in chosen:
            self.mines[r][c] = True
        self.compute_numbers()
        self.placed = True

    def compute_numbers(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.mines[r][c]:
                    self.numbers[r][c] = -1
                else:
                    count = 0
                    for nr, nc in self.neighbors(r, c):
                        if self.mines[nr][nc]:
                            count += 1
                    self.numbers[r][c] = count

    def reveal(self, r, c):
        """Reveal a cell; return False if a mine was revealed (loss), else list of revealed cells."""
        if self.revealed[r][c] or self.flagged[r][c]:
            return []
        if self.mines[r][c]:
            # Revealed a mine -> game over
            self.revealed[r][c] = True
            self.revealed_count += 1
            return None

        revealed_cells = []
        # BFS flood-fill for zeros
        q = deque()
        q.append((r, c))
        while q:
            cr, cc = q.popleft()
            if self.revealed[cr][cc] or self.flagged[cr][cc]:
                continue
            self.revealed[cr][cc] = True
            self.revealed_count += 1
            revealed_cells.append((cr, cc))
            if self.numbers[cr][cc] == 0:
                for nr, nc in self.neighbors(cr, cc):
                    if not self.revealed[nr][nc] and not self.flagged[nr][nc]:
                        q.append((nr, nc))
        return revealed_cells

    def toggle_flag(self, r, c):
        if self.revealed[r][c]:
            return
        self.flagged[r][c] = not self.flagged[r][c]

    def flagged_count(self):
        return sum(1 for r in range(self.rows) for c in range(self.cols) if self.flagged[r][c])

    def check_win(self):
        return self.revealed_count == (self.rows * self.cols - self.mines_count)


class MinesweeperGUI:
    def __init__(self, master, rows=ROWS, cols=COLS, mines=MINES):
        self.master = master
        self.master.title('Minesweeper')
        self.board = Board(rows, cols, mines)
        self.buttons = [[None]*cols for _ in range(rows)]

        # Top frame for controls
        top = tk.Frame(master)
        top.pack(padx=4, pady=4)
        self.info_label = tk.Label(top, text=f'Mines: {self.board.mines_count}   Flags: 0')
        self.info_label.pack(side='left', padx=(0, 10))
        new_btn = tk.Button(top, text='New Game', command=self.new_game)
        new_btn.pack(side='left')

        # Grid frame
        grid = tk.Frame(master)
        grid.pack()

        for r in range(rows):
            for c in range(cols):
                b = tk.Button(grid, width=BUTTON_SIZE*2, height=1, text='',
                              font=('Helvetica', 12, 'bold'))
                b.grid(row=r, column=c)
                b.bind('<Button-1>', lambda e, rr=r, cc=c: self.on_left_click(rr, cc))
                b.bind('<Button-3>', lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                self.buttons[r][c] = b

    def new_game(self):
        self.board = Board(self.board.rows, self.board.cols, self.board.mines_count)
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                b = self.buttons[r][c]
                b.config(text='', state='normal', relief='raised', fg='black', bg='SystemButtonFace')
        self.update_info()

    def update_info(self):
        self.info_label.config(text=f'Mines: {self.board.mines_count}   Flags: {self.board.flagged_count()}')

    def on_left_click(self, r, c):
        if not self.board.placed:
            self.board.place_mines(r, c)
        if self.board.flagged[r][c] or self.board.revealed[r][c]:
            return
        result = self.board.reveal(r, c)
        if result is None:
            # Hit a mine
            self.reveal_all_mines()
            self.update_buttons()
            messagebox.showerror('Game Over', 'You hit a mine!')
            self.disable_all()
            return
        else:
            for (rr, cc) in result:
                self.update_button(rr, cc)
        if self.board.check_win():
            self.update_buttons()
            messagebox.showinfo('You Win', 'Congratulations! You cleared the board!')
            self.disable_all()
        self.update_info()

    def on_right_click(self, r, c):
        # toggle flag
        if self.board.revealed[r][c]:
            return
        self.board.toggle_flag(r, c)
        b = self.buttons[r][c]
        if self.board.flagged[r][c]:
            b.config(text='⚑', fg='red')
        else:
            b.config(text='')
        self.update_info()

    def reveal_all_mines(self):
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                if self.board.mines[r][c]:
                    b = self.buttons[r][c]
                    b.config(text='*', bg='pink')

    def update_button(self, r, c):
        b = self.buttons[r][c]
        b.config(state='disabled', relief='sunken', bg='lightgrey')
        val = self.board.numbers[r][c]
        if val > 0:
            b.config(text=str(val), fg=NUMBER_COLORS.get(val, 'black'))

    def update_buttons(self):
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                if self.board.revealed[r][c]:
                    self.update_button(r, c)
                elif self.board.flagged[r][c]:
                    self.buttons[r][c].config(text='⚑', fg='red')
                else:
                    self.buttons[r][c].config(text='')

    def disable_all(self):
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                self.buttons[r][c].config(state='disabled')


def main():
    root = tk.Tk()
    app = MinesweeperGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
