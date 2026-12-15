# A small Tkinter window for the Sudoku solver. It uses solve() from sudoku.py.
#
# Run it with:  python sudoku_gui.py
#
# Buttons:
#   Check  colors the digits you typed (green = correct, red = wrong)
#   Hint   fills one random empty cell with the correct digit
#   Solve  runs the backtracking solver and fills all the empty cells
#   Reset  goes back to the original puzzle

import os
import random
import sys
import time
import tkinter as tk

from sudoku import read_puzzle, solve

SIZE = 9

# puzzle9.txt is in the same folder as this file
folder = os.path.dirname(os.path.abspath(__file__))
PUZZLE_FILE = os.path.join(folder, "puzzle9.txt")

puzzle = read_puzzle(PUZZLE_FILE, SIZE)
if puzzle is None:
    sys.exit()

state = {
    "puzzle": puzzle,    # the original puzzle, 0 means empty
    "answer": None,      # the solved grid, filled the first time it is needed
    "stats": None,       # digits tried, backtracks and time of the solver
}


def only_one_digit(text):
    # lets a cell be empty or hold a single digit from 1 to 9
    if text == "":
        return True
    return len(text) == 1 and text in "123456789"


def copy_grid(grid):
    new_grid = []
    for row in grid:
        new_grid.append(row[:])
    return new_grid


def get_answer():
    # solves the puzzle the first time and keeps the result
    if state["answer"] is None:
        answer = copy_grid(state["puzzle"])
        stats = {"tries": 0, "backtracks": 0, "steps": 0}
        start = time.time()
        solve(answer, stats, False)
        stats["ms"] = (time.time() - start) * 1000
        state["answer"] = answer
        state["stats"] = stats
    return state["answer"]


def show_puzzle():
    # the given digits are gray and locked, the other cells are empty
    for r in range(SIZE):
        for c in range(SIZE):
            cell = cells[r][c]
            cell.config(state="normal", bg="white", fg="black", font=("Arial", 20))
            cell.delete(0, tk.END)
            if state["puzzle"][r][c] != 0:
                cell.insert(0, str(state["puzzle"][r][c]))
                cell.config(state="readonly", readonlybackground="lightgray",
                            font=("Arial", 20, "bold"))


def put_number(r, c, num):
    cell = cells[r][c]
    cell.delete(0, tk.END)
    cell.insert(0, str(num))
    cell.config(fg="blue", bg="white")


def check_numbers():
    answer = get_answer()
    wrong = 0
    empty = 0
    for r in range(SIZE):
        for c in range(SIZE):
            if state["puzzle"][r][c] != 0:
                continue
            cell = cells[r][c]
            text = cell.get()
            if text == "":
                empty += 1
                cell.config(bg="white")
            elif int(text) == answer[r][c]:
                cell.config(bg="lightgreen")
            else:
                cell.config(bg="salmon")
                wrong += 1

    if wrong > 0:
        status.config(text="Wrong digits: " + str(wrong))
    elif empty > 0:
        status.config(text="No mistakes so far. Empty cells left: " + str(empty))
    else:
        status.config(text="Well done! The puzzle is solved.")


def give_hint():
    answer = get_answer()
    empty_cells = []
    for r in range(SIZE):
        for c in range(SIZE):
            if state["puzzle"][r][c] == 0 and cells[r][c].get() == "":
                empty_cells.append((r, c))

    if len(empty_cells) == 0:
        status.config(text="There are no empty cells left.")
        return
    r, c = random.choice(empty_cells)
    put_number(r, c, answer[r][c])
    status.config(text="Hint: row " + str(r + 1) + ", column " + str(c + 1))


def solve_clicked():
    status.config(text="Solving...")
    root.update()
    answer = get_answer()
    for r in range(SIZE):
        for c in range(SIZE):
            if state["puzzle"][r][c] == 0:
                put_number(r, c, answer[r][c])

    stats = state["stats"]
    status.config(text="Solved. Digits tried: " + str(stats["tries"]) +
                  ", backtracks: " + str(stats["backtracks"]) +
                  ", time: " + str(round(stats["ms"])) + " ms")


def reset_clicked():
    show_puzzle()
    status.config(text="Fill the empty cells, or use the buttons.")


root = tk.Tk()
root.title("Sudoku Solver")

board = tk.Frame(root)
board.pack(padx=10, pady=10)

check_digit = root.register(only_one_digit)

cells = []
for r in range(SIZE):
    row_of_cells = []
    for c in range(SIZE):
        cell = tk.Entry(board, width=2, font=("Arial", 20), justify="center",
                        validate="key", validatecommand=(check_digit, "%P"))
        # a bigger gap after every third column and row shows the 3x3 boxes
        gap_right = 6 if c % 3 == 2 else 1
        gap_bottom = 6 if r % 3 == 2 else 1
        cell.grid(row=r, column=c, padx=(1, gap_right), pady=(1, gap_bottom))
        row_of_cells.append(cell)
    cells.append(row_of_cells)

buttons = tk.Frame(root)
buttons.pack(pady=5)
tk.Button(buttons, text="Check", width=8, command=check_numbers).pack(side="left", padx=3)
tk.Button(buttons, text="Hint", width=8, command=give_hint).pack(side="left", padx=3)
tk.Button(buttons, text="Solve", width=8, command=solve_clicked).pack(side="left", padx=3)
tk.Button(buttons, text="Reset", width=8, command=reset_clicked).pack(side="left", padx=3)

status = tk.Label(root, text="", font=("Arial", 12))
status.pack(padx=10, pady=(0, 10))

show_puzzle()
reset_clicked()

root.mainloop()
