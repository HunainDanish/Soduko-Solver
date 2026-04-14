import copy

# ---------------------------
# Function to load Sudoku grid from file
# Each line becomes a row of integers
# ---------------------------
def load_grid(file_name):
    with open(file_name, "r") as f:
        return [[int(ch) for ch in line.strip()] for line in f]


# ---------------------------
# Function to print Sudoku grid
# ---------------------------
def display(grid):
    for row in grid:
        print(" ".join(map(str, row)))


# ---------------------------
# Build constraint graph
# Each cell stores its neighbors (same row, column, box)
# ---------------------------
def build_graph():
    graph = {}
    for r in range(9):
        for c in range(9):
            node = (r, c)
            adj = set()

            # Row and column neighbors
            for i in range(9):
                adj.add((r, i))
                adj.add((i, c))

            # 3x3 subgrid neighbors
            sr, sc = 3 * (r // 3), 3 * (c // 3)
            for i in range(sr, sr + 3):
                for j in range(sc, sc + 3):
                    adj.add((i, j))

            adj.discard(node)  # remove itself
            graph[node] = adj

    return graph


# ---------------------------
# AC-3 Algorithm
# Maintains arc consistency
# ---------------------------
def enforce_arc_consistency(domains, graph):
    # Initialize all arcs
    arcs = [(x, y) for x in domains for y in graph[x]]

    while arcs:
        xi, xj = arcs.pop(0)

        # Remove inconsistent values
        if remove_inconsistent(domains, xi, xj):
            # If domain becomes empty → failure
            if not domains[xi]:
                return False

            # Add related arcs again
            for xk in graph[xi]:
                if xk != xj:
                    arcs.append((xk, xi))

    return True


# ---------------------------
# Remove values that violate constraint xi ≠ xj
# ---------------------------
def remove_inconsistent(domains, xi, xj):
    changed = False

    for val in set(domains[xi]):
        # If no value in xj satisfies constraint
        if not any(val != other for other in domains[xj]):
            domains[xi].remove(val)
            changed = True

    return changed


# ---------------------------
# Forward Checking
# Removes assigned value from neighbors
# ---------------------------
def propagate(domains, var, val, graph):
    for neighbor in graph[var]:
        if val in domains[neighbor]:
            domains[neighbor] = domains[neighbor] - {val}

            # Failure if domain becomes empty
            if not domains[neighbor]:
                return False

    return True


# ---------------------------
# MRV Heuristic
# Select variable with smallest domain
# ---------------------------
def choose_variable(domains):
    return min(
        [v for v in domains if len(domains[v]) > 1],
        key=lambda x: len(domains[x])
    )


# ---------------------------
# Check if puzzle is solved
# ---------------------------
def finished(domains):
    return all(len(domains[v]) == 1 for v in domains)


# ---------------------------
# Backtracking Search
# ---------------------------
CALLS = 0
DEADENDS = 0


def search(domains, graph):
    global CALLS, DEADENDS
    CALLS += 1

    # If all variables assigned → solution found
    if finished(domains):
        return domains

    # Select variable using MRV
    var = choose_variable(domains)

    # Try values in sorted order
    for val in sorted(domains[var]):
        temp = copy.deepcopy(domains)
        temp[var] = {val}

        # Apply forward checking
        if propagate(temp, var, val, graph):

            # Apply AC-3 for further pruning
            if enforce_arc_consistency(temp, graph):

                result = search(temp, graph)
                if result:
                    return result

    # No valid assignment → failure
    DEADENDS += 1
    return None


# ---------------------------
# Main solver function
# ---------------------------
def run_solver(grid):
    graph = build_graph()

    # Initialize domains
    domains = {}
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                domains[(r, c)] = set(range(1, 10))
            else:
                domains[(r, c)] = {grid[r][c]}

    # Initial AC-3 propagation
    enforce_arc_consistency(domains, graph)

    result = search(domains, graph)

    # Convert result into grid format
    output = [[0] * 9 for _ in range(9)]
    for (r, c), v in result.items():
        output[r][c] = list(v)[0]

    return output


# ---------------------------
# Program Entry Point
# ---------------------------
if __name__ == "__main__":
    puzzles = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]

    for file in puzzles:
        CALLS = 0
        DEADENDS = 0

        sudoku = load_grid(file)
        solved = run_solver(sudoku)

        print(f"\nSolved: {file}")
        display(solved)

        print("Backtrack Calls:", CALLS)
        print("Failures:", DEADENDS)