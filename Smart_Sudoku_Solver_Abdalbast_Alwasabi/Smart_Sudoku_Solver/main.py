import tkinter as tk
from tkinter import ttk, messagebox

PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

class SudokuSolver:
    def __init__(self, board):
        self.board = [row[:] for row in board]
        self.steps = 0

    def candidates(self, row, col):
        used = set(self.board[row])
        used.update(self.board[r][col] for r in range(9))
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                used.add(self.board[r][c])
        return [n for n in range(1, 10) if n not in used]

    def find_empty(self):
        best_cell = None
        best_options = None
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    options = self.candidates(r, c)
                    if not options:
                        return (r, c, [])
                    if best_options is None or len(options) < len(best_options):
                        best_cell = (r, c)
                        best_options = options
                        if len(best_options) == 1:
                            return (r, c, best_options)
        if best_cell is None:
            return None
        return (best_cell[0], best_cell[1], best_options)

    def solve(self):
        self.steps += 1
        empty = self.find_empty()
        if empty is None:
            return True
        row, col, options = empty
        for number in options:
            self.board[row][col] = number
            if self.solve():
                return True
            self.board[row][col] = 0
        return False


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Sudoku Solver")
        self.root.geometry("620x760")
        self.root.minsize(560, 690)
        self.root.configure(bg="#101827")
        self.cells = []
        self.build_ui()
        self.load_puzzle()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Arial", 11, "bold"), padding=10)
        style.configure("TLabel", background="#101827", foreground="#e8eef8", font=("Arial", 11))
        style.configure("Title.TLabel", font=("Arial", 23, "bold"), foreground="#ffffff")
        style.configure("Sub.TLabel", font=("Arial", 10), foreground="#9fb0c8")
        style.configure("Action.TButton", background="#2878e5", foreground="white")
        style.map("Action.TButton", background=[("active", "#1d63c2")])

        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=24, pady=(22, 12))
        ttk.Label(header, text="SMART SUDOKU SOLVER", style="Title.TLabel").pack()
        ttk.Label(header, text="Constraint Satisfaction • Backtracking • MRV", style="Sub.TLabel").pack(pady=(5, 0))

        board_frame = tk.Frame(self.root, bg="#26364d", padx=4, pady=4)
        board_frame.pack(padx=24, pady=15)

        for r in range(9):
            row_cells = []
            for c in range(9):
                bg = "#eaf1fb" if ((r // 3) + (c // 3)) % 2 == 0 else "#dce7f5"
                entry = tk.Entry(
                    board_frame, width=2, justify="center",
                    font=("Arial", 20, "bold"), bd=0,
                    bg=bg, fg="#17263b", insertbackground="#17263b"
                )
                padx = (2, 5 if c in (2, 5) else 2)
                pady = (2, 5 if r in (2, 5) else 2)
                entry.grid(row=r, column=c, padx=padx, pady=pady, ipady=8)
                entry.bind("<KeyRelease>", self.limit_input)
                row_cells.append(entry)
            self.cells.append(row_cells)

        buttons = tk.Frame(self.root, bg="#101827")
        buttons.pack(pady=12)
        ttk.Button(buttons, text="Solve Puzzle", style="Action.TButton", command=self.solve_puzzle).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(buttons, text="Load Example", command=self.load_puzzle).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(buttons, text="Clear Board", command=self.clear_board).grid(row=0, column=2, padx=5, pady=5)

        self.status = tk.Label(
            self.root, text="Enter numbers from 1 to 9, then press Solve Puzzle.",
            bg="#101827", fg="#9fb0c8", font=("Arial", 10), wraplength=540
        )
        self.status.pack(pady=(8, 10))

        footer = tk.Frame(self.root, bg="#101827")
        footer.pack(side="bottom", fill="x", pady=18)
        tk.Label(footer, text="Prepared by: عبدالباسط الوصابي", bg="#101827",
                 fg="#d5dfed", font=("Arial", 11, "bold")).pack()
        tk.Label(footer, text="Python Desktop Application", bg="#101827",
                 fg="#71839d", font=("Arial", 9)).pack(pady=(4, 0))

    def limit_input(self, event):
        widget = event.widget
        value = widget.get()
        if value and (len(value) > 1 or value not in "123456789"):
            widget.delete(0, tk.END)
            if value and value[-1] in "123456789":
                widget.insert(0, value[-1])

    def read_board(self):
        board = []
        for r in range(9):
            row = []
            for c in range(9):
                value = self.cells[r][c].get().strip()
                if value == "":
                    row.append(0)
                elif value in "123456789" and len(value) == 1:
                    row.append(int(value))
                else:
                    raise ValueError("Use only digits from 1 to 9.")
            board.append(row)
        return board

    def valid_initial_board(self, board):
        for r in range(9):
            values = [n for n in board[r] if n != 0]
            if len(values) != len(set(values)):
                return False
        for c in range(9):
            values = [board[r][c] for r in range(9) if board[r][c] != 0]
            if len(values) != len(set(values)):
                return False
        for box_r in range(0, 9, 3):
            for box_c in range(0, 9, 3):
                values = []
                for r in range(box_r, box_r + 3):
                    for c in range(box_c, box_c + 3):
                        if board[r][c] != 0:
                            values.append(board[r][c])
                if len(values) != len(set(values)):
                    return False
        return True

    def solve_puzzle(self):
        try:
            board = self.read_board()
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return
        if not self.valid_initial_board(board):
            self.status.config(text="Conflict detected: a number is repeated in a row, column, or 3×3 box.", fg="#ff8b8b")
            return
        solver = SudokuSolver(board)
        if solver.solve():
            self.show_board(solver.board)
            self.status.config(text=f"Puzzle solved successfully. Search calls: {solver.steps}", fg="#72e6ad")
        else:
            self.status.config(text="No solution exists for this puzzle.", fg="#ff8b8b")

    def show_board(self, board):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, tk.END)
                if board[r][c] != 0:
                    self.cells[r][c].insert(0, str(board[r][c]))

    def load_puzzle(self):
        self.show_board(PUZZLE)
        self.status.config(text="Example puzzle loaded. Press Solve Puzzle to find the solution.", fg="#9fb0c8")

    def clear_board(self):
        self.show_board([[0] * 9 for _ in range(9)])
        self.status.config(text="Board cleared. Enter a puzzle to begin.", fg="#9fb0c8")


if __name__ == "__main__":
    window = tk.Tk()
    app = SudokuApp(window)
    window.mainloop()
