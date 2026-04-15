from copy import deepcopy
from collections import deque

# Counters for backtracking
backtrack_calls = 0
backtrack_failures = 0

# Reading board from file
def read_board(filename):
    board = []
    with open(filename, 'r') as f:
        for line in f:
            board.append([int(x) for x in line.strip()])
    return board

# Initializing domains for each cell
def init_domains(board):
    domains = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                domains[(r, c)] = set(range(1, 10))
            else:
                domains[(r, c)] = {board[r][c]}
    return domains

# Get neighbors
def get_neighbors(cell):
    r, c = cell
    neighbors = set()

    # Row and Column
    for i in range(9):
        neighbors.add((r, i))
        neighbors.add((i, c))

    # 3x3 Box
    br, bc = 3 * (r // 3), 3 * (c // 3)
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            neighbors.add((i, j))

    neighbors.remove(cell)
    return neighbors

# AC-3 Algorithm
def ac3(domains):
    queue = deque()

    for xi in domains:
        for xj in get_neighbors(xi):
            queue.append((xi, xj))

    while queue:
        xi, xj = queue.popleft()
        if revise(domains, xi, xj):
            if len(domains[xi]) == 0:
                return False
            for xk in get_neighbors(xi):
                if xk != xj:
                    queue.append((xk, xi))
    return True

# Revise function for AC-3
def revise(domains, xi, xj):
    revised = False
    to_remove = set()

    for x in domains[xi]:
        # Remove x if no possible y satisfies x != y
        if not any(x != y for y in domains[xj]):
            to_remove.add(x)

    if to_remove:
        domains[xi] -= to_remove
        revised = True

    return revised

# Checking completeness
def is_complete(domains):
    return all(len(domains[v]) == 1 for v in domains)

# Select variable (MRV)
def select_unassigned_variable(domains):
    unassigned = [v for v in domains if len(domains[v]) > 1]
    return min(unassigned, key=lambda var: len(domains[var]))

# Forward checking
def forward_check(domains, var, value):
    new_domains = deepcopy(domains)
    new_domains[var] = {value}

    for neighbor in get_neighbors(var):
        if value in new_domains[neighbor]:
            new_domains[neighbor].remove(value)
            if len(new_domains[neighbor]) == 0:
                return None

    return new_domains

# Backtracking search
def backtrack(domains):
    global backtrack_calls, backtrack_failures
    backtrack_calls += 1

    if is_complete(domains):
        return domains

    var = select_unassigned_variable(domains)

    for value in domains[var]:
        new_domains = forward_check(domains, var, value)

        if new_domains is not None:
            if ac3(new_domains):
                result = backtrack(new_domains)
                if result is not None:
                    return result

    backtrack_failures += 1
    return None

# Solve Sudoku function
def solve_sudoku(filename):
    global backtrack_calls, backtrack_failures

    backtrack_calls = 0
    backtrack_failures = 0

    board = read_board(filename)
    domains = init_domains(board)

    if not ac3(domains):
        return None, backtrack_calls, backtrack_failures

    result = backtrack(domains)

    if result:
        solved = [[list(result[(r, c)])[0] for c in range(9)] for r in range(9)]
        return solved, backtrack_calls, backtrack_failures
    else:
        return None, backtrack_calls, backtrack_failures

# Printing the board
def print_board(board):
    for row in board:
        print(" ".join(map(str, row)))

# Main function to run
if __name__ == "__main__":
    boards = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]

    for b in boards:
        solution, calls, fails = solve_sudoku(b)

        print(f"\n--- {b} ---")

        if solution:
            print_board(solution)
        else:
            print("No solution found")

        print(f"Backtrack Calls: {calls}")
        print(f"Failures: {fails}")