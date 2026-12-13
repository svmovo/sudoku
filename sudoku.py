"""
Sudoku Solver - Backtracking
Design and Analysis of Algorithms - Final Project

The grid is filled cell by cell. For every empty cell the program tries the
digits 1..N in order; a digit is accepted only when it does not already
appear in the same row, the same column or the same box. When no digit fits,
the program erases the previous cell and tries the next digit there. That is
the backtracking step.

Run:
    python sudoku.py 9 puzzle9.txt           solve a 9x9 puzzle
    python sudoku.py 4 puzzle4.txt --trace   print every step of the search
    python sudoku.py 9 --count puzzle9.txt   count the solutions (max 2)
    python sudoku.py 9 --generate 7          build a new puzzle with a unique solution
"""

import random
import sys
import time

N = 9            # grid size: 9 (or 4 for the small example)
B = 3            # box size: 3 (or 2)

grid = []        # grid[r][c], 0 means empty
row_used = []    # row_used[r][d] : digit d is already in row r
col_used = []    # col_used[c][d] : digit d is already in column c
box_used = []    # box_used[b][d] : digit d is already in box b

nodes = 0        # digits tested (nodes of the search tree)
backs = 0        # times a cell was erased again
sols = 0         # solutions found
step = 0         # step counter used by the trace
trace_mode = False
limit = 1        # stop after this many solutions


def box_of(r, c):
    return (r // B) * B + (c // B)


def print_grid(g):
    for r in range(N):
        line = "    "
        for c in range(N):
            line += str(g[r][c]) if g[r][c] else "."
            if c % B == B - 1 and c != N - 1:
                line += " | "
            elif c != N - 1:
                line += " "
        print(line)
        if r % B == B - 1 and r != N - 1:
            print("    " + "-" * (2 * N + B - 1))


def find_empty():
    """First empty cell in reading order, or None when the grid is full."""
    for r in range(N):
        for c in range(N):
            if grid[r][c] == 0:
                return r, c
    return None


def solve():
    """Backtracking search. Returns True when the caller must stop (limit reached)."""
    global nodes, backs, sols, step

    empty = find_empty()
    if empty is None:                       # no empty cell: the grid is a solution
        sols += 1
        if sols == 1 and limit == 1:
            print("Solution 1:")
            print_grid(grid)
            print()
        return sols >= limit

    r, c = empty
    b = box_of(r, c)
    for d in range(1, N + 1):
        nodes += 1
        if row_used[r][d] or col_used[c][d] or box_used[b][d]:
            if trace_mode:
                step += 1
                if row_used[r][d]:
                    why = "same row"
                elif col_used[c][d]:
                    why = "same column"
                else:
                    why = "same box"
                print(f"[{step}] ({r},{c}) try {d}  -> rejected ({why})")
            continue

        grid[r][c] = d
        row_used[r][d] = col_used[c][d] = box_used[b][d] = True
        if trace_mode:
            step += 1
            print(f"[{step}] ({r},{c}) try {d}  -> PLACED")

        if solve():
            return True                     # keep the solution, do not undo it

        grid[r][c] = 0                      # backtrack
        row_used[r][d] = col_used[c][d] = box_used[b][d] = False
        backs += 1
        if trace_mode:
            step += 1
            print(f"[{step}] backtrack ({r},{c}) erase {d}")

    return False                            # no digit fits: the caller backtracks


def setup(n):
    global N, B, grid, row_used, col_used, box_used
    global nodes, backs, sols, step

    N = n
    B = 2 if n == 4 else 3
    grid = [[0] * N for _ in range(N)]
    row_used = [[False] * (N + 1) for _ in range(N)]
    col_used = [[False] * (N + 1) for _ in range(N)]
    box_used = [[False] * (N + 1) for _ in range(N)]
    nodes = backs = sols = step = 0


def load_grid(g):
    global grid
    grid = [row[:] for row in g]
    for r in range(N):
        for c in range(N):
            d = grid[r][c]
            if d:
                row_used[r][d] = col_used[c][d] = box_used[box_of(r, c)][d] = True


def read_file(path):
    try:
        with open(path) as f:
            lines = f.readlines()
    except OSError:
        print(f"cannot open {path}")
        return False

    g = [[0] * N for _ in range(N)]
    r = 0
    for line in lines:
        if r == N:
            break
        c = 0
        for ch in line.rstrip("\n"):
            if "1" <= ch <= str(N):
                g[r][c] = int(ch)
                c += 1
            elif ch == "." or ch == "0":
                g[r][c] = 0
                c += 1
            if c == N:
                break
        if c > 0:
            r += 1
    if r < N:
        print(f"the file does not hold {N} rows")
        return False
    load_grid(g)
    return True


def generate(seed):
    """Random complete grid, then cells are removed while the solution stays unique."""
    global limit

    rng = random.Random(seed)
    g = [[0] * N for _ in range(N)]
    r_used = [[False] * (N + 1) for _ in range(N)]
    c_used = [[False] * (N + 1) for _ in range(N)]
    b_used = [[False] * (N + 1) for _ in range(N)]
    digits = list(range(1, N + 1))

    def fill(pos):
        if pos == N * N:
            return True
        r, c = divmod(pos, N)
        b = box_of(r, c)
        rng.shuffle(digits)
        for d in digits:
            if r_used[r][d] or c_used[c][d] or b_used[b][d]:
                continue
            g[r][c] = d
            r_used[r][d] = c_used[c][d] = b_used[b][d] = True
            if fill(pos + 1):
                return True
            g[r][c] = 0
            r_used[r][d] = c_used[c][d] = b_used[b][d] = False
        return False

    fill(0)

    cells = list(range(N * N))
    rng.shuffle(cells)
    for idx in cells:
        r, c = divmod(idx, N)
        keep = g[r][c]
        g[r][c] = 0
        setup(N)
        load_grid(g)
        limit = 2
        solve()
        if sols != 1:
            g[r][c] = keep                  # removing it would break uniqueness

    setup(N)
    load_grid(g)
    print(f"puzzle (seed {seed}):")
    print_grid(g)
    given = sum(1 for row in g for v in row if v)
    print(f"givens: {given}")
    print("solution:")
    limit = 1
    solve()


def main():
    global trace_mode, limit

    n = 9
    filename = ""
    count_mode = False
    gen_mode = False
    seed = 1

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "4" or a == "9":
            n = int(a)
        elif a == "--trace":
            trace_mode = True
        elif a == "--count":
            count_mode = True
        elif a == "--generate":
            gen_mode = True
            if i + 1 < len(args):
                i += 1
                seed = int(args[i])
        elif not a.startswith("-"):
            filename = a
        i += 1

    setup(n)
    if gen_mode:
        generate(seed)
        return
    if filename == "" or not read_file(filename):
        print("usage: python sudoku.py <4|9> <puzzle file> [--trace] [--count]")
        sys.exit(1)

    print("puzzle:")
    print_grid(grid)
    print()

    limit = 2 if count_mode else 1
    start = time.perf_counter()
    solve()
    end = time.perf_counter()
    ms = (end - start) * 1000

    if count_mode:
        found = "2 or more" if sols >= 2 else str(sols)
    else:
        found = str(sols)

    print(f"size             : {N}x{N}")
    print(f"solutions found  : {found}")
    print(f"digits tried     : {nodes}")
    print(f"backtracks       : {backs}")
    print(f"time (ms)        : {ms:.3f}")


if __name__ == "__main__":
    main()
