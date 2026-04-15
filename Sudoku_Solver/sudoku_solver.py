"""
Sudoku CSP Solver using Backtracking Search, Forward Checking, and AC-3.
Deliverables:
1. Well-commented source code based on backtracking, AC-3
"""
import copy
import sys

class SudokuSolver:
    def __init__(self, board):
        # Initialize 9x9 board
        self.board = board
        # Variables: (row, col) tuples
        self.variables = [(r, c) for r in range(9) for c in range(9)]
        
        # Domains: Dictionary mapping each variable to a set of possible values
        self.domains = {}
        for r in range(9):
            for c in range(9):
                if board[r][c] == 0:
                    self.domains[(r, c)] = set(range(1, 10))
                else:
                    # Given cells have a domain of size 1
                    self.domains[(r, c)] = {board[r][c]}
        
        # Neighbors: Dictionary mapping a variable to a set of its neighbors
        # (Variables in the same row, column, or 3x3 block)
        self.neighbors = {var: set() for var in self.variables}
        for r in range(9):
            for c in range(9):
                # Row and Column neighbors
                for i in range(9):
                    if i != c: self.neighbors[(r, c)].add((r, i))
                    if i != r: self.neighbors[(r, c)].add((i, c))
                # 3x3 Block neighbors
                br, bc = r // 3 * 3, c // 3 * 3
                for i in range(3):
                    for j in range(3):
                        if (br + i, bc + j) != (r, c):
                            self.neighbors[(r, c)].add((br + i, bc + j))
                            
        # Metrics for the report
        self.backtrack_calls = 0
        self.failures = 0

    def ac3(self):
        """Standard AC-3 algorithm to enforce initial arc consistency."""
        # Initialize queue with all arcs (xi, xj)
        queue = [(xi, xj) for xi in self.variables for xj in self.neighbors[xi]]
        
        while queue:
            xi, xj = queue.pop(0)
            if self.revise(xi, xj):
                # If domain of xi becomes empty, problem is unsolvable
                if not self.domains[xi]:
                    print(f"DEBUG: Domain of {xi} wiped out because of {xj}.")
                    return False
                # If domain is revised, we must re-evaluate arcs to xi
                for xk in self.neighbors[xi] - {xj}:
                    queue.append((xk, xi))
        return True

    def revise(self, xi, xj):
        """Revise the domain of xi to ensure it is arc-consistent with xj."""
        revised = False
        for x in list(self.domains[xi]):
            # If the only possible value in xj is exactly x, xi cannot be x
            if len(self.domains[xj]) == 1 and x in self.domains[xj]:
                self.domains[xi].remove(x)
                revised = True
        return revised
        
    def solve(self):
        """Main method to execute the complete solver process."""
        # Pre-process using AC-3
        if not self.ac3():
            return None # The puzzle is inconsistent
            
        # Determine the initial variable assignments based on reduced domains
        assignment = {}
        for var in self.variables:
            if len(self.domains[var]) == 1:
                assignment[var] = list(self.domains[var])[0]
                
        # Begin the backtracking search algorithm with forward checking
        result = self.backtrack(assignment)
        return result

    def backtrack(self, assignment):
        """Recursive backtracking search."""
        self.backtrack_calls += 1
        
        # Stop condition: Complete assignment implies puzzle solved
        if len(assignment) == len(self.variables):
            return assignment
            
        # Heuristic 1: Minimum Remaining Values (MRV)
        # Select the unassigned variable with the fewest remaining legal values
        unassigned = [v for v in self.variables if v not in assignment]
        var = min(unassigned, key=lambda v: len(self.domains[v]))
        
        # Iterate over all possible values in the domain of the selected variable
        for val in list(self.domains[var]):
            if self.is_consistent(var, val, assignment):
                assignment[var] = val
                
                # We must snapshot the domain before modifying it for forward checking,
                # as we will need to restore it upon backtracking.
                saved_domains = {v: set(self.domains[v]) for v in self.variables}
                
                # Apply the assignment to the variable's domain
                self.domains[var] = {val}
                
                # Inference: Forward Checking
                # Removes 'val' from the domains of all unassigned neighboring variables
                is_valid = self.forward_check(var, val, assignment)
                
                if is_valid:
                    result = self.backtrack(assignment)
                    if result is not None:
                        return result
                        
                # Backtrack: the value did not lead to a solution
                # Restore assignment and domains exactly to what they were
                del assignment[var]
                self.domains = saved_domains
                
        # If no values worked, this branch failed
        self.failures += 1
        return None

    def is_consistent(self, var, val, assignment):
        """Returns True if the proposed assignment doesn't break Sudoku constraints."""
        for neighbor in self.neighbors[var]:
            if neighbor in assignment and assignment[neighbor] == val:
                return False
        return True

    def forward_check(self, var, val, assignment):
        """
        Forward checking technique:
        Returns False early if any neighbor's domain is wiped out.
        """
        for neighbor in self.neighbors[var]:
            if neighbor not in assignment:
                if val in self.domains[neighbor]:
                    self.domains[neighbor].remove(val)
                    if not self.domains[neighbor]:
                        # The neighbor has 0 possible values left, so this path is doomed
                        return False
        return True

def print_board(assignment):
    if not assignment:
        print("No solution found.")
        return
        
    board = [[0] * 9 for _ in range(9)]
    for (r, c), val in assignment.items():
        board[r][c] = val
        
    for r in range(9):
        print("".join(str(board[r][c]) for c in range(9)))

if __name__ == "__main__":
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]
    for filename in files:
        print(f"\n--- Processing {filename} ---")
        try:
            with open(filename, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
                board = [[int(char) for char in line] for line in lines]
                
            solver = SudokuSolver(board)
            solution = solver.solve()
            
            print(f"Solved Board for {filename}:")
            print_board(solution)
            print(f"-> BACKTRACK calls    : {solver.backtrack_calls}")
            print(f"-> BACKTRACK failures : {solver.failures}")
            
        except FileNotFoundError:
            print(f"Error: {filename} missing in the directory.")
        except Exception as e:
            print(f"Error reading {filename}: {e}")
