/*
 * Sudoku Solver - Backtracking
 * Design and Analysis of Algorithms - Final Project
 *
 * The grid is filled cell by cell. For every empty cell the program tries the
 * digits 1..N in order; a digit is accepted only when it does not already
 * appear in the same row, the same column or the same box. When no digit fits,
 * the program erases the previous cell and tries the next digit there. That is
 * the backtracking step.
 *
 * Build:  g++ -O2 -o sudoku sudoku.cpp
 * Run:    ./sudoku 9 puzzle9.txt          solve a 9x9 puzzle
 *         ./sudoku 4 puzzle4.txt --trace  print every step of the search
 *         ./sudoku 9 --count puzzle9.txt  count the solutions (max 2)
 *         ./sudoku 9 --generate 7         build a new puzzle with a unique solution
 */

#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <chrono>
#include <random>
#include <algorithm>
using namespace std;

int N = 9;                       // grid size: 9 (or 4 for the small example)
int B = 3;                       // box size: 3 (or 2)
vector<vector<int>>  grid;       // grid[r][c], 0 means empty
vector<vector<char>> rowUsed;    // rowUsed[r][d]  : digit d is already in row r
vector<vector<char>> colUsed;    // colUsed[c][d]  : digit d is already in column c
vector<vector<char>> boxUsed;    // boxUsed[b][d]  : digit d is already in box b

long long nodes = 0;             // digits tested (nodes of the search tree)
long long backs = 0;             // times a cell was erased again
long long sols  = 0;             // solutions found
long long step  = 0;             // step counter used by the trace
bool traceMode  = false;
int  limit      = 1;             // stop after this many solutions

int boxOf(int r, int c) { return (r / B) * B + (c / B); }

void printGrid(const vector<vector<int>>& g) {
    for (int r = 0; r < N; r++) {
        cout << "    ";
        for (int c = 0; c < N; c++) {
            cout << (g[r][c] ? char('0' + g[r][c]) : '.');
            if (c % B == B - 1 && c != N - 1) cout << " | ";
            else if (c != N - 1) cout << ' ';
        }
        cout << "\n";
        if (r % B == B - 1 && r != N - 1)
            cout << "    " << string(2 * N + B - 1, '-') << "\n";
    }
}

/* First empty cell in reading order; false when the grid is full. */
bool findEmpty(int& row, int& col) {
    for (int r = 0; r < N; r++)
        for (int c = 0; c < N; c++)
            if (grid[r][c] == 0) { row = r; col = c; return true; }
    return false;
}

/* Backtracking search. Returns true when the caller must stop (limit reached). */
bool solve() {
    int r, c;
    if (!findEmpty(r, c)) {                 // no empty cell: the grid is a solution
        sols++;
        if (sols == 1 && limit > 1) { /* counting: nothing to print */ }
        else if (sols == 1) { cout << "Solution 1:\n"; printGrid(grid); cout << "\n"; }
        return sols >= limit;
    }
    int b = boxOf(r, c);
    for (int d = 1; d <= N; d++) {
        nodes++;
        if (rowUsed[r][d] || colUsed[c][d] || boxUsed[b][d]) {
            if (traceMode) {
                cout << "[" << ++step << "] (" << r << "," << c << ") try " << d << "  -> rejected (";
                if (rowUsed[r][d]) cout << "same row";
                else if (colUsed[c][d]) cout << "same column";
                else cout << "same box";
                cout << ")\n";
            }
            continue;
        }
        grid[r][c] = d;
        rowUsed[r][d] = colUsed[c][d] = boxUsed[b][d] = 1;
        if (traceMode) cout << "[" << ++step << "] (" << r << "," << c << ") try " << d << "  -> PLACED\n";

        bool stop = solve();

        if (stop) return true;              // keep the solution, do not undo it

        grid[r][c] = 0;                     // backtrack
        rowUsed[r][d] = colUsed[c][d] = boxUsed[b][d] = 0;
        backs++;
        if (traceMode) cout << "[" << ++step << "] backtrack (" << r << "," << c << ") erase " << d << "\n";
    }
    return false;                           // no digit fits: the caller backtracks
}

void setup(int n) {
    N = n; B = (n == 4 ? 2 : 3);
    grid.assign(N, vector<int>(N, 0));
    rowUsed.assign(N, vector<char>(N + 1, 0));
    colUsed.assign(N, vector<char>(N + 1, 0));
    boxUsed.assign(N, vector<char>(N + 1, 0));
    nodes = backs = sols = step = 0;
}

void loadGrid(const vector<vector<int>>& g) {
    grid = g;
    for (int r = 0; r < N; r++)
        for (int c = 0; c < N; c++) {
            int d = grid[r][c];
            if (d) { rowUsed[r][d] = colUsed[c][d] = boxUsed[boxOf(r, c)][d] = 1; }
        }
}

bool readFile(const string& path) {
    ifstream in(path);
    if (!in) { cout << "cannot open " << path << "\n"; return false; }
    vector<vector<int>> g(N, vector<int>(N, 0));
    string line; int r = 0;
    while (getline(in, line) && r < N) {
        int c = 0;
        for (char ch : line) {
            if (ch >= '1' && ch <= char('0' + N)) g[r][c++] = ch - '0';
            else if (ch == '.' || ch == '0') g[r][c++] = 0;
            if (c == N) break;
        }
        if (c > 0) r++;
    }
    if (r < N) { cout << "the file does not hold " << N << " rows\n"; return false; }
    loadGrid(g);
    return true;
}

/* Random complete grid, then cells are removed while the solution stays unique. */
void generate(unsigned seed) {
    mt19937 rng(seed);
    vector<int> digits(N);
    for (int i = 0; i < N; i++) digits[i] = i + 1;
    vector<vector<int>> g(N, vector<int>(N, 0));
    // fill the grid randomly with backtracking
    vector<char> rU(N * (N + 1)), cU(N * (N + 1)), bU(N * (N + 1));
    auto full = [&](auto&& self, int pos) -> bool {
        if (pos == N * N) return true;
        int r = pos / N, c = pos % N, b = boxOf(r, c);
        shuffle(digits.begin(), digits.end(), rng);
        for (int d : digits) {
            if (rU[r * (N + 1) + d] || cU[c * (N + 1) + d] || bU[b * (N + 1) + d]) continue;
            g[r][c] = d;
            rU[r * (N + 1) + d] = cU[c * (N + 1) + d] = bU[b * (N + 1) + d] = 1;
            if (self(self, pos + 1)) return true;
            g[r][c] = 0;
            rU[r * (N + 1) + d] = cU[c * (N + 1) + d] = bU[b * (N + 1) + d] = 0;
        }
        return false;
    };
    full(full, 0);

    vector<int> cells(N * N);
    for (int i = 0; i < N * N; i++) cells[i] = i;
    shuffle(cells.begin(), cells.end(), rng);
    for (int idx : cells) {
        int r = idx / N, c = idx % N, keep = g[r][c];
        g[r][c] = 0;
        setup(N); loadGrid(g); limit = 2;
        solve();
        int found = (int)sols;
        if (found != 1) g[r][c] = keep;      // removing it would break uniqueness
    }
    setup(N); loadGrid(g);
    cout << "puzzle (seed " << seed << "):\n"; printGrid(g);
    int given = 0;
    for (auto& row : g) for (int v : row) given += (v != 0);
    cout << "givens: " << given << "\n";
    cout << "solution:\n";
    limit = 1; nodes = backs = 0;
    solve();
}

int main(int argc, char* argv[]) {
    vector<string> args(argv + 1, argv + argc);
    int n = 9; string file; bool countMode = false, genMode = false; unsigned seed = 1;
    for (size_t i = 0; i < args.size(); i++) {
        string a = args[i];
        if (a == "4" || a == "9") n = stoi(a);
        else if (a == "--trace") traceMode = true;
        else if (a == "--count") countMode = true;
        else if (a == "--generate") { genMode = true; if (i + 1 < args.size()) seed = stoul(args[++i]); }
        else if (a[0] != '-') file = a;
    }
    setup(n);
    if (genMode) { generate(seed); return 0; }
    if (file.empty() || !readFile(file)) { cout << "usage: sudoku <4|9> <puzzle file> [--trace] [--count]\n"; return 1; }

    cout << "puzzle:\n"; printGrid(grid); cout << "\n";
    limit = countMode ? 2 : 1;
    auto start = chrono::steady_clock::now();
    solve();
    auto end = chrono::steady_clock::now();
    double ms = chrono::duration<double, milli>(end - start).count();

    cout << "size             : " << N << "x" << N << "\n";
    cout << "solutions found  : " << (countMode ? (sols >= 2 ? "2 or more" : to_string(sols)) : to_string(sols)) << "\n";
    cout << "digits tried     : " << nodes << "\n";
    cout << "backtracks       : " << backs << "\n";
    cout << "time (ms)        : " << fixed << ms << "\n";
    return 0;
}
