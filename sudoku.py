# Sudoku solver using backtracking. Works for 4x4 and 9x9 puzzles.
#
# Usage:
#   python sudoku.py 9 puzzle9.txt
#   python sudoku.py 4 puzzle4.txt --trace
#   python sudoku.py 9 puzzle9.txt --count
#
# A puzzle file has one row per line. A dot or a 0 is an empty cell.

import sys
import time


def read_puzzle(filename, n):
    # Read the puzzle file into a list of rows. Empty cells are stored as 0.
    try:
        file = open(filename)
    except OSError:
        print("Cannot open the file:", filename)
        return None
    lines = file.readlines()
    file.close()

    grid = []
    for line in lines:
        line = line.strip()
        if line == "":
            continue
        row = []
        for ch in line:
            if ch == "." or ch == "0":
                row.append(0)
            elif "1" <= ch <= str(n):
                row.append(int(ch))
            else:
                print("Bad character in the file:", ch)
                return None
        grid.append(row)

    if len(grid) != n:
        print("The file must have", n, "rows")
        return None
    for row in grid:
        if len(row) != n:
            print("Every row must have", n, "cells")
            return None
    return grid


def print_grid(grid):
    n = len(grid)
    box = int(n ** 0.5)               # 2 for a 4x4 grid, 3 for a 9x9 grid
    for r in range(n):
        line = ""
        for c in range(n):
            if grid[r][c] == 0:
                line += ". "
            else:
                line += str(grid[r][c]) + " "
            if c % box == box - 1 and c != n - 1:
                line += "| "
        print(line)
        if r % box == box - 1 and r != n - 1:
            print("-" * len(line))


def why_not(grid, row, col, num):
    # Returns the reason why num cannot go in this cell,
    # or an empty text if it can.
    n = len(grid)
    box = int(n ** 0.5)

    for i in range(n):
        if grid[row][i] == num:
            return "same row"

    for i in range(n):
        if grid[i][col] == num:
            return "same column"

    # top left corner of the box that holds this cell
    start_row = row - row % box
    start_col = col - col % box
    for r in range(start_row, start_row + box):
        for c in range(start_col, start_col + box):
            if grid[r][c] == num:
                return "same box"

    return ""


def is_valid(grid, row, col, num):
    return why_not(grid, row, col, num) == ""


def has_conflict(grid):
    # True if the given numbers of the puzzle already break a rule.
    # Each number is taken out and checked against the rest of the grid.
    n = len(grid)
    for r in range(n):
        for c in range(n):
            num = grid[r][c]
            if num != 0:
                grid[r][c] = 0
                ok = is_valid(grid, r, c, num)
                grid[r][c] = num
                if not ok:
                    return True
    return False


def find_empty(grid):
    # First empty cell in reading order, or None when the grid is full.
    n = len(grid)
    for row in range(n):
        for col in range(n):
            if grid[row][col] == 0:
                return row, col
    return None


def show_step(stats, text):
    stats["steps"] += 1
    print("[" + str(stats["steps"]) + "] " + text)


def solve(grid, stats, trace):
    # Fills the grid one empty cell at a time.
    # Returns True when the grid is solved and False when there is no solution.
    empty = find_empty(grid)
    if empty is None:
        return True
    row, col = empty
    n = len(grid)

    for num in range(1, n + 1):
        stats["tries"] += 1

        if is_valid(grid, row, col, num):
            grid[row][col] = num
            if trace:
                show_step(stats, f"({row},{col}) try {num}  -> PLACED")

            if solve(grid, stats, trace):
                return True

            # the rest of the grid failed, so erase the digit (backtrack)
            grid[row][col] = 0
            stats["backtracks"] += 1
            if trace:
                show_step(stats, f"backtrack ({row},{col}) erase {num}")
        else:
            if trace:
                reason = why_not(grid, row, col, num)
                show_step(stats, f"({row},{col}) try {num}  -> rejected ({reason})")

    # no digit fits in this cell, so the previous cell must change
    return False


def count_solutions(grid, stats, limit):
    # Same search as solve(), but it keeps going after a solution is found.
    # It stops once it has found limit solutions.
    empty = find_empty(grid)
    if empty is None:
        return 1
    row, col = empty
    found = 0

    for num in range(1, len(grid) + 1):
        stats["tries"] += 1
        if is_valid(grid, row, col, num):
            grid[row][col] = num
            found += count_solutions(grid, stats, limit - found)
            grid[row][col] = 0
            stats["backtracks"] += 1
            if found >= limit:
                break
    return found


def main():
    n = 0
    filename = ""
    trace = False
    count = False
    for arg in sys.argv[1:]:
        if arg == "4" or arg == "9":
            n = int(arg)
        elif arg == "--trace":
            trace = True
        elif arg == "--count":
            count = True
        else:
            filename = arg

    if n == 0 or filename == "":
        print("usage: python sudoku.py <4|9> <puzzle file> [--trace] [--count]")
        return

    grid = read_puzzle(filename, n)
    if grid is None:
        return
    if has_conflict(grid):
        print("The puzzle breaks the sudoku rules")
        return

    print("puzzle:")
    print_grid(grid)
    print()

    stats = {"tries": 0, "backtracks": 0, "steps": 0}
    solved = False
    found = 0

    start = time.time()
    if count:
        found = count_solutions(grid, stats, 2)
    else:
        solved = solve(grid, stats, trace)
    ms = (time.time() - start) * 1000

    if not count:
        if solved:
            print("Solution:")
            print_grid(grid)
        else:
            print("No solution")
        print()

    print("size             :", str(n) + "x" + str(n))
    if count:
        if found >= 2:
            print("solutions found  : 2 or more")
        else:
            print("solutions found  :", found)
    print("digits tried     :", stats["tries"])
    print("backtracks       :", stats["backtracks"])
    print("time (ms)        :", round(ms, 3))


# main() runs only when this file is started directly,
# so sudoku_gui.py can import solve() without running it
if __name__ == "__main__":
    main()
