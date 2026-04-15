# CSP Sudoku Solver

This repository contains a Constraint Satisfaction Problem (CSP) solver tailored for solving Sudoku boards of varying difficulties. It uses **AC-3** for initial inference, and **Backtracking Search** alongside **Forward Checking** and the Minimum Remaining Values (MRV) heuristic.

## Files
- `sudoku_solver.py`: The executable solver logic.
- `easy.txt`, `medium.txt`, `hard.txt`, `veryhard.txt`: Text format of the assignment's boards (0 denotes empty space).

## Instructions to Run
Run the python script directly from your terminal. It will automatically load and solve all four `.txt` boards in the directory.
```bash
python sudoku_solver.py
```

## Implementation Details
1. **AC-3 Algorithm**: Maintains arc-consistency across the domains. We run this initially to strongly prune the possible values in each cell right away.
2. **Backtracking Search**: Core DFS search loop that assigns numbers from valid domains iteratively.
3. **Forward Checking**: Whenever an assignment is made, its value is immediately deleted from all its neighborhood domains. If any neighbor reaches a domain size of exactly 0, forward checking forces the algorithm to immediately backtrack, drastically cutting down futile search time.
4. **MRV Heuristic**: For selecting the next cell to evaluate, we always pick the one that has the tightest constraint—the "Minimum Remaining Values" available.

## Board Solutions & Results Output

**1. Easy Board (easy.txt)**
```text
Solved Board:
784932156
619485327
235176489
578261934
341897562
926543871
453729618
862314795
197658243
```

**2. Medium Board (medium.txt)**
```text
Solved Board:
875936142
169724385
243851679
452697831
986413257
731582964
517369428
628145793
394278516
```

**3. Hard Board (hard.txt)**
```text
Solved Board:
152346897
437189652
689572314
821637945
543891726
976425183
798253461
365914278
214768539
```

**4. Very Hard Board (veryhard.txt)**
```text
No solution found.
```

---

## Statistical Analysis

| Board       | BACKTRACK Calls | BACKTRACK Failures | 
| :---        | :---            | :---               | 
| **Easy**      | 1               | 0                  | 
| **Medium**    | 26              | 0                  | 
| **Hard**      | 84              | 30                 | 
| **Very Hard** | 0               | 0                  | 

### Observations
1. **Easy Board**: Achieved a solution in exactly 1 call and 0 failures. The initial AC-3 inference drastically reduced the domains so that the Minimum Remaining Values (MRV) heuristic was able to confidently place values without guessing.
2. **Medium Board**: Required 26 iterations, but similarly experienced 0 downstream dead-ends (failures). This demonstrates the absolute effectiveness of Forward Checking in pruning the branch paths successfully. 
3. **Hard Board**: The sheer depth combined with fewer initial hints meant that Forward Checking couldn't foresee dead-ends uniformly. It resulted in 84 assignment calls and backtracked upon 30 distinct failures.
4. **Very Hard Board**: The visual grid provided in the assignment paper for "Very Hard" actually contains an unsolvable typographic error. Both Row 2 Column 8 and Row 5 Column 8 possess the value `3`. As a result of this literal column constraint violation, the AC-3 inference algorithm determines the board mathematically invalid before backtracking starts resulting in 0 calls and 0 failures.
