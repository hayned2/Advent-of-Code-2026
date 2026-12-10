import heapq
import math
import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day10_input.txt')
lines = input.readlines()
input.close()

# Flashbacks to Data Structures in college...
# Going for a BFS approach
# I've noticed the robots cannot overlap, they're all in their own separate arenas
# So calculate each robot individually
def robot_rally(obstacles, robots, shelters):
    total_moves = 0
    for robot in robots:
        total_moves += find_shelter(obstacles, robot, shelters)
    return total_moves

def find_shelter(obstacles, robot, shelters):
    queue = {robot}
    visited = {robot}
    moves = 0
    while len(queue) > 0:
        next_queue = set()
        for position in queue:
            if position in shelters:
                return moves
            for direction in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                next_position = (position[0] + direction[0], position[1] + direction[1])
                if next_position in obstacles or next_position in visited:
                    continue
                visited.add(next_position)
                next_queue.add(next_position)
        queue = next_queue
        moves += 1
    return math.inf

# BFS is too slow for part 2, especially with my 2nd input having 12 robots in it
# Have to switch to A* for a more targeted approach (getting the Wikipedia pseudo-code up in the other screen)
# Pre-computing the distance of each space to the nearest shelter. Basically a flood-fill since each puzzle is fully enclosed.
def get_distances(obstacles, shelters):
    queue = set(shelters)
    distances = {}
    for shelter in shelters:
        distances[shelter] = 0
    moves = 0
    while len(queue) > 0:
        next_queue = set()
        for position in queue:
            for direction in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                next_position = (position[0] + direction[0], position[1] + direction[1])
                if next_position in obstacles or next_position in distances:
                    continue
                distances[next_position] = moves + 1
                next_queue.add(next_position)
        queue = next_queue
        moves += 1
    return distances

# A* goes brrrrr
# Heuristic is focused on minimizing the farthest robot's distance from the shelter
def robot_rally2(obstacles, robots, shelters):
    distances = get_distances(obstacles, shelters)

    robots = frozenset(robots)
    queue = [(max((distances[robot] for robot in robots)), 0, robots)]
    visited = {robots: 0}

    while len(queue) > 0:
        _, moves, current_robots = heapq.heappop(queue)

        if moves > visited[current_robots]:
            continue

        if current_robots == shelters:
            return moves

        for direction in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            next_robots = set()
            for robot in current_robots:
                next_position = (robot[0] + direction[0], robot[1] + direction[1])
                if next_position in obstacles:
                    next_position = robot
                next_robots.add(next_position)

            next_robots = frozenset(next_robots)
            next_moves = moves + 1

            if next_robots in visited and next_moves >= visited.get(next_robots):
                continue

            visited[next_robots] = next_moves
            priority = next_moves + max((distances[robot] for robot in next_robots))
            heapq.heappush(queue, (priority, next_moves, next_robots))

    return math.inf

moves = 1
moves2 = 1
robots = set()
shelters = set()
obstacles = set()
for y in range(len(lines) + 1):
    if y == len(lines) or lines[y].isspace():
        current_moves = robot_rally(obstacles, robots, shelters)
        moves *= current_moves
        current_moves2 = robot_rally2(obstacles, robots, shelters)
        moves2 *= current_moves2
        obstacles = set()
        robots = set()
        shelters = set()
    else:
        for x in range(len(lines[y])):
            if lines[y][x] == '@':
                robots.add((y, x))
            elif lines[y][x] == 'S':
                shelters.add((y, x))
            elif lines[y][x] == '#':
                obstacles.add((y, x))

print("The product of the minimum moves needed for individual commands is", moves)
print("The product of the minimum moves needed for grouped commands is", moves2)