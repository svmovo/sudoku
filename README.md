# Sudoku Solver

A backtracking Sudoku solver in Python, written for the final project of **4170307N Design and Analysis of Algorithms** (SIM program, Alexandria National University, Fall 2025 / 2026).

Team: Ammar Yasser, Habiba Sobhi, Sameh Mahmoud.

The report (`Sudoku_FinalProject.pdf`) follows the three deliverables of the project sheet: the implemented program, a step-by-step solved example, and the time and space complexity.

## Files

| File | What it is |
| --- | --- |
| `sudoku.py` | The solver. One file, Python 3, no other packages. |
| `sudoku_gui.py` | A small window (Tkinter) with the 9 x 9 puzzle. It uses the solver in `sudoku.py`. |
| `Sudoku_FinalProject.pdf` | The report. |
| `puzzle4.txt` | The 4 x 4 puzzle used for the step-by-step example. |
| `puzzle9.txt` | The 9 x 9 puzzle. |
| `puzzles/` | Eight more 9 x 9 puzzles, used for the measurements in the report. |

## How to run

```
python3 sudoku.py 9 puzzle9.txt              # solve the 9 x 9 puzzle
python3 sudoku.py 4 puzzle4.txt --trace      # print every step of the 4 x 4 search
python3 sudoku.py 9 puzzle9.txt --count      # check that the puzzle has exactly one solution
python3 sudoku_gui.py                        # open the window
```

A puzzle file has one row per line. A dot or a 0 is an empty cell.

## The window

The given digits are gray. Type digits into the empty cells and use the buttons:

* **Check** colors the digits you typed (green is correct, red is wrong).
* **Hint** fills one empty cell with the correct digit.
* **Solve** runs the backtracking solver, fills the grid and shows the digits tried, the backtracks and the time.
* **Reset** goes back to the original puzzle.

## How it works

The program fills the grid one empty cell at a time, in reading order. In each empty cell it tries the digits 1 to N and writes a digit only if it is not already in the same row, the same column or the same box. When a cell has no digit left, the program erases the digit in the previous cell and tries the next one there. That erasing step is the backtracking.

A test looks at one row, one column and one box (at most 27 cells in a 9 x 9 grid), so every test costs a constant amount of work.

## Results

* 4 x 4 puzzle: 105 steps in the trace (90 digits tried, 15 backtracks).
* 9 x 9 puzzle (`puzzle9.txt`): 543,635 digits tried and 60,373 backtracks. `--count` finds exactly one solution.
* The eight puzzles in `puzzles/` have a similar number of givens (23 to 26) but need between 20,909 and 1,115,679 digits tried, because the work depends on where the givens are.

## Complexity

* **Time:** O(9^m) in the worst case, where m is the number of empty cells. Each node of the search costs O(1).
* **Space:** O(m), the depth of the recursion. The grid itself has a fixed size.
