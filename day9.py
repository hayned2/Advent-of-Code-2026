import copy
import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day9_input.txt')
lines = input.readlines()
input.close()

TRACES = {
    "du": "|",
    "lr": "-",
    "dr": "F",
    "dl": "7",
    "ru": "L",
    "lu": "J"
}

TRACE_COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
    "#": 0,
    ".": 0
}

# Read the board, track down which traces are damaged, the dimensions, and how many obstacles there are
board = {}
damaged_traces = set()
height = len(lines)
width = len(lines[0].strip())
total_obstacles = 0
for y in range(height):
    board[y] = {}
    for x in range(width):
        board[y][x] = lines[y][x]
        if lines[y][x] == '.':
            damaged_traces.add((y, x))
        elif lines[y][x] == '#':
            total_obstacles += 1

# Go through and set the traces that can only be a single possibility
while True:
    updated_traces = set()
    for trace in damaged_traces:
        # If 2 traces connect to a damaged trace, the damaged trace _has_ to connect those two traces
        # Otherwise, if there are only 2 open traces next to a damaged trace, it has to connect those two openings
        (y, x) = trace
        open_sides = ""
        trace_sides = ""
        # Check up
        if y - 1 in board and board[y - 1][x] in '|F7.':
            open_sides += "u"
            if board[y - 1][x] in '|F7':
                trace_sides += "u"
        # Check down
        if y + 1 in board and board[y + 1][x] in '|LJ.':
            open_sides += "d"
            if board[y + 1][x] in '|LJ':
                trace_sides += "d"
        # Check left
        if x - 1 in board[y] and board[y][x - 1] in '-FL.':
            open_sides += "l"
            if board[y][x - 1] in '-FL':
                trace_sides += "l"
        # Check right
        if x + 1 in board[y] and board[y][x + 1] in '-7J.':
            open_sides += "r"
            if board[y][x + 1] in '-7J':
                trace_sides += "r"
        if len(trace_sides) == 2:
            needed_trace = "".join(sorted(trace_sides))
        elif len(open_sides) == 2:
            needed_trace = "".join(sorted(open_sides))
        else:
            continue
        board[y][x] = TRACES[needed_trace]
        updated_traces.add(trace)
    if len(updated_traces) > 0:
        damaged_traces.difference_update(updated_traces)
    else:
        break

# Helper function for printing the board
def print_board(board):
    for y in range(height):
        row = ""
        for x in range(width):
            row += board[y][x]
        print(row)

# Helper function for calculating the cost of printing a board
def print_cost(board):
    print_time = 0
    for y in range(height):
        for x in range(width):
            print_time += (1 + (y * 1) + (x * 1000)) * TRACE_COSTS[board[y][x]]
    print(print_time)
print_cost(board)

# Replace all open damaged traces with their "possibilities"
for trace in damaged_traces:
    board[trace[0]][trace[1]] = {"F", "J", "L", "7", "-", "|"}

# Helper function to restrict the possibilities of an open trace
def propagate(board):
    # Start by checking every open trace
    to_check = set()
    for y in range(height):
        for x in range(width):
            if type(board[y][x]) == set:
                to_check.add((y, x))
    while len(to_check) > 0:
        next_to_check = set()
        # Go through every trace, and eliminate possibilities that cannot work
        for (y, x) in to_check:
            trace = board[y][x]
            candidates = trace if type(trace) == set else {trace}
            bad_traces = set()
            # For example, if a trace is on the top row it can't be one of |, L, or J
            # Or if a trace's neighbor above doesn't have a connector that can go down, it also can't be |, L, or J
            for potential_trace in candidates:
                # Check up
                if potential_trace in '|LJ':
                    if y - 1 not in board or not set(board[y - 1][x]).intersection('|F7'):
                        bad_traces.add(potential_trace)
                        continue
                else:
                    if y - 1 in board and set(board[y - 1][x]).issubset('|F7'):
                        bad_traces.add(potential_trace)
                        continue
                # Check down
                if potential_trace in '|F7':
                    if y + 1 not in board or not set(board[y + 1][x]).intersection('|LJ'):
                        bad_traces.add(potential_trace)
                        continue
                else:
                    if y + 1 in board and set(board[y + 1][x]).issubset('|LJ'):
                        bad_traces.add(potential_trace)
                        continue
                # Check left
                if potential_trace in '-7J':
                    if x - 1 not in board[y] or not set(board[y][x - 1]).intersection('-FL'):
                        bad_traces.add(potential_trace)
                        continue
                else:
                    if x - 1 in board[y] and set(board[y][x - 1]).issubset('-FL'):
                        bad_traces.add(potential_trace)
                        continue
                # Check right
                if potential_trace in '-FL':
                    if x + 1 not in board[y] or not set(board[y][x + 1]).intersection('-7J'):
                        bad_traces.add(potential_trace)
                        continue
                else:
                    if x + 1 in board[y] and set(board[y][x + 1]).issubset('-7J'):
                        bad_traces.add(potential_trace)
                        continue
            if len(bad_traces) == len(candidates):
                return False
            if type(trace) == set:
                if len(bad_traces) > 0:
                    trace.difference_update(bad_traces)
                    # Only recheck traces that are adjacent to ones we just modified
                    if y - 1 in board:
                        next_to_check.add((y - 1, x))
                    if y + 1 in board:
                        next_to_check.add((y + 1, x))
                    if x - 1 in board[y]:
                        next_to_check.add((y, x - 1))
                    if x + 1 in board[y]:
                        next_to_check.add((y, x + 1))
                if len(trace) == 1:
                    board[y][x] = trace.pop()
        to_check = next_to_check
    return True

# Helper function to detect loops formed that are not part of the large single closed loop
def check_for_small_loops(board):
    visited = set()
    total_nodes = (width * height) - total_obstacles
    for y in range(height):
        for x in range(width):
            if (y, x) in visited:
                continue
            if type(board[y][x]) == set or board[y][x] == '#':
                continue
            loop_visited = set()
            to_visit = {(y, x)}
            closed_loop = True
            while len(to_visit) > 0:
                (current_y, current_x) = to_visit.pop()
                trace = board[current_y][current_x]
                if type(trace) == set:
                    closed_loop = False
                    continue
                loop_visited.add((current_y, current_x))
                if trace in '|LJ' and current_y - 1 in board and (current_y - 1, current_x) not in loop_visited:
                    to_visit.add((current_y - 1, current_x))
                if trace in '|F7' and current_y + 1 in board and (current_y + 1, current_x) not in loop_visited:
                    to_visit.add((current_y + 1, current_x))
                if trace in '-7J' and current_x - 1 in board[current_y] and (current_y, current_x - 1) not in loop_visited:
                    to_visit.add((current_y, current_x - 1))
                if trace in '-FL' and current_x + 1 in board[current_y] and (current_y, current_x + 1) not in loop_visited:
                    to_visit.add((current_y, current_x + 1))
            visited.update(loop_visited)
            if closed_loop and len(loop_visited) < total_nodes:
                return True
    return False

# Recursive solver
def solve(board):
    if not propagate(board):
        return None
    if check_for_small_loops(board):
        return None
    next_trace = None
    next_trace_size = 2026
    for y in range(height):
        for x in range(width):
            if type(board[y][x]) != str and len(board[y][x]) < next_trace_size:
                next_trace = (y, x)
                next_trace_size = len(board[y][x])
    if next_trace is None:
        return board
    (y, x) = next_trace
    for candidate_trace in board[y][x]:
        new_board = copy.deepcopy(board)
        new_board[y][x] = candidate_trace
        result = solve(new_board)
        if result is not None:
            return result
    return None

new_board = solve(board)
print_cost(new_board)

# Finally, a non-math problem... 