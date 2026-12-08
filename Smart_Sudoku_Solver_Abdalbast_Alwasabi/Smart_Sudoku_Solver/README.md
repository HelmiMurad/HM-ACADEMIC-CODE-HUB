# Smart Sudoku Solver

**Project title:** Smart Sudoku Solver  
**Prepared by:** عبدالباسط الوصابي  
**Language:** Python  
**Algorithm:** Constraint Satisfaction Problem (CSP), Backtracking, and Minimum Remaining Values (MRV)

## Project idea
This desktop application solves a Sudoku puzzle. The user can enter a puzzle manually or load the included example, then press **Solve Puzzle** to see the completed grid.

## Features
- Interactive 9×9 Sudoku board.
- Load an example puzzle.
- Enter numbers from 1 to 9.
- Detect repeated numbers in rows, columns, and 3×3 boxes.
- Solve the puzzle using backtracking and the MRV heuristic.
- Clear the board and try another puzzle.

## Requirements
- Python 3.9 or newer
- Tkinter (included with most standard Python installations)

No external Python packages are required.

## How to run
1. Install Python.
2. Extract the project ZIP file.
3. Open a terminal inside the project folder.
4. Run:

```bash
python main.py
```

On some Windows installations, use:

```bash
py main.py
```

## How the algorithm works
1. The program searches for an empty cell.
2. It calculates the valid numbers for that cell by checking its row, column, and 3×3 box.
3. MRV selects the empty cell with the fewest valid choices.
4. The algorithm tries one candidate number.
5. If the choice leads to a dead end, it removes that number and tries another candidate. This is backtracking.
6. The process continues until the board is complete or no solution exists.

## Project structure
- `main.py` — complete Python application and solving algorithm.
- `report_ar.md` — short Arabic project report.
- `presentation_outline_ar.md` — suggested presentation outline.
- `sample_puzzle.txt` — example puzzle; zero means an empty cell.

## Note
The application is designed for educational demonstration. The included example is a standard Sudoku puzzle with a valid solution.
