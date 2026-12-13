# Sudoku Solver

A backtracking Sudoku solver in Python, written for the final project of **4170307N Design and Analysis of Algorithms** (SIM program, Alexandria National University, Fall 2025/2026).

Team: Ammar Yasser, Habiba Sobhi, Sameh Mahmoud.

The repository follows the three deliverables of the project sheet: the implemented program, a clear step-by-step solved example, and the time and space complexity of the implementation. The report covers all three, in that order.

## Files

| File | What it is |
| --- | --- |
| `sudoku.py` | The complete program. One file, no dependencies, Python 3. |
| `Sudoku_FinalProject.pdf` | The report: the algorithm, why it is correct, the step-by-step example, the complexity analysis. |
| `puzzle4.txt` | The 4 x 4 puzzle used for the step-by-step example. |
| `puzzle9.txt` | The 9 x 9 puzzle used in the report. |

## Run

No build step. Python 3 is enough:

| Command | What it does |
| --- | --- |
| `python3 sudoku.py 9 puzzle9.txt` | Solve the 9 x 9 puzzle and print the grid and the solution. |
| `python3 sudoku.py 4 puzzle4.txt --trace` | Print every step of the search on the 4 x 4 puzzle: each digit tried in each cell and why it was accepted or rejected. |
| `python3 sudoku.py 9 puzzle9.txt --count` | Keep searching after the first solution, so the output shows whether the puzzle has more than one. |
| `python3 sudoku.py 9 --generate 7` | Generate a puzzle from a seed: a random full grid, then cells removed while the solution stays unique. |

A puzzle file holds one row per line, and `.` or `0` marks an empty cell. The size (4 or 9) is given on the command line, and the box size follows from it: 2 for the 4 x 4 grid, 3 for the 9 x 9 grid.

## Results

* The 4 x 4 puzzle (4 givens) is solved in 105 trace steps: 90 digits tried and 15 backtracks. The solution is unique.
* The 9 x 9 puzzle (24 givens) is solved with 543,635 digits tried and 60,373 backtracks, in about 0.25 s on a normal laptop. The solution is unique.
* The report also lists eight generated 9 x 9 puzzles with 24 to 26 givens that needed between 2,636 and 636,517 digits, so the work depends on where the givens sit, not only on how many there are.

The search counts above are the ones in the report; the program makes exactly the same tests and the same number of backtracks. Only the running time changes with the language.

## How it works

The program fills the grid one cell at a time, in reading order. For each empty cell it tries the digits 1 to N and writes one only if it does not already appear in the same row, the same column or the same box. When a cell has no digit left, it erases the digit in the previous cell and tries the next one there. That is the backtracking step.

Three tables, `row_used`, `col_used` and `box_used`, make the test a single comparison instead of a scan of 27 cells. The box of a cell is `(row // B) * B + (column // B)`, where `B` is the box size.

## Complexity

* Time: `O(9^m)` in the worst case, where `m` is the number of empty cells, with `O(1)` work per node.
* Space: `O(m)`, the depth of the recursion; the grid and the three tables have a fixed size.
