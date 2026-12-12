import os
import heapq
from collections import deque

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day12_input.txt')
lines = input.readlines()
input.close()

rooms = {}
x = 0
while x < len(lines):
    if lines[x].isspace():
        x += 1
        continue
    label = lines[x].strip().split('"')[1]
    x += 2
    recursive = []
    while x < len(lines) and not lines[x].isspace():
        recursive.append(lines[x].strip())
        x += 1
    x += 1
    mundane = []
    while x < len(lines) and not lines[x].isspace():
        mundane.append(lines[x].strip())
        x += 1
    rooms[label] = (recursive, mundane)

directions = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1)
}

opposite_directions = {
    'U': 'D',
    'D': 'U',
    'L': 'R',
    'R': 'L'
}

# Rather than expanding the entire maze, we can calculate the cost of traversing each room from one side to another
# Each room has 12 possible ways to traverse it (U -> D, U -> L, U -> R, D -> U, etc.)
# If two sides of a room cannot be reached from one another, the cost is infinity
# We can then use these costs to calculate the cost of traversing larger rooms made up of smaller rooms

# Find the distance from a starting tile to every other reachable tile in a mundane room
def BFS(room, start):
    queue = deque([start])
    distances = {start: 0}
    while len(queue) > 0:
        current = queue.popleft()
        for dy, dx in directions.values():
            y = current[0] + dy
            x = current[1] + dx
            adjacent_tile = (y, x)
            if y < 0 or x < 0 or y >= len(room) or x >= len(room[y]):
                continue
            if adjacent_tile not in distances and room[y][x] == '.':
                distances[adjacent_tile] = distances[current] + 1
                queue.append(adjacent_tile)
    return distances

# Calculate the cost of traveling between each pair of doorways in a mundane room
def get_mundane_costs(room):
    size = len(room)
    midpoint = size // 2
    doorways = {
        'U': (0, midpoint),
        'D': (size - 1, midpoint),
        'L': (midpoint, 0),
        'R': (midpoint, size - 1)
    }
    costs = {}
    for entrance, start in doorways.items():
        # Run a BFS starting from the entrance to find all reachable tiles
        distances = BFS(room, start)
        for exit, end in doorways.items():
            if entrance != exit:
                costs[(entrance, exit)] = distances.get(end, float('inf'))
    return costs

# Calculate the initial traversal costs for all mundane rooms
room_costs = {}
for label in rooms:
    room_costs[label] = get_mundane_costs(rooms[label][1])

# When traversing a recursive room, we no longer keep track of individual tiles
# Instead, we keep track of which smaller room we're in and which doorway we're standing at
# (2, 3, 'L') - Standing at the left doorway of the room at row 2, column 3
# From this position, we can either:
# 1. Cross into the room to our left, arriving at (2, 2, 'R') at a cost of 1 step
# 2. Travel through our current room to another doorway, using its previously calculated traversal cost

# Find the cheapest way to reach every doorway from any of the given starting doorways
def dijkstra(room, room_costs, starting_doorways):
    distances = {}
    queue = []

    # All starting doorways can be reached at a cost of 0
    for doorway in starting_doorways:
        distances[doorway] = 0
        heapq.heappush(queue, (0, doorway))

    while len(queue) > 0:
        distance, current = heapq.heappop(queue)
        y, x, doorway = current

        # Ignore paths that are more expensive than one we've already found
        if distance > distances[current]:
            continue

        # Cross into the adjacent room through our current doorway
        dy, dx = directions[doorway]
        new_y, new_x = y + dy, x + dx
        if 0 <= new_y < len(room) and 0 <= new_x < len(room[new_y]):
            # Enter through the opposite doorway of the adjacent room
            adjacent = (new_y, new_x, opposite_directions[doorway])
            new_distance = distance + 1
            if new_distance < distances.get(adjacent, float('inf')):
                distances[adjacent] = new_distance
                heapq.heappush(queue, (new_distance, adjacent))

        # Travel through our current room to one of its other doorways
        label = room[y][x]
        for exit in directions:
            if exit == doorway:
                continue
            # Use the traversal cost calculated at the previous level of recursion
            traversal_cost = room_costs[label].get((doorway, exit), float('inf'))
            adjacent = (y, x, exit)
            new_distance = distance + traversal_cost
            if new_distance < distances.get(adjacent, float('inf')):
                distances[adjacent] = new_distance
                heapq.heappush(queue, (new_distance, adjacent))

    return distances

# Calculate the cost of traveling between each pair of sides of a recursive room
def get_recursive_costs(room, room_costs):
    # Find every possible doorway along each side of the room
    doorways = {
        'U': [(0, x, 'U') for x in range(len(room[0]))],
        'D': [(len(room) - 1, x, 'D') for x in range(len(room[-1]))],
        'L': [(y, 0, 'L') for y in range(len(room))],
        'R': [(y, len(room[y]) - 1, 'R') for y in range(len(room))]
    }

    costs = {}
    for entrance in directions:
        # Find the cheapest way to reach every doorway from any entrance along this side
        distances = dijkstra(room, room_costs, doorways[entrance])

        # Find the cheapest doorway to reach along each of the other three sides
        for exit in directions:
            if entrance == exit:
                continue
            minimum = float('inf')
            for doorway in doorways[exit]:
                minimum = min(minimum, distances.get(doorway, float('inf')))
            costs[(entrance, exit)] = minimum

    return costs

# The input is designed such that we can reduce every recursive room to just its 12 traversal costs
# Rather than actually expanding the rooms, we repeatedly calculate new traversal costs using the previous costs
# Level 0 - Mundane rooms
# Level 1 - Recursive rooms containing mundane rooms
# Level 2 - Recursive rooms containing level 1 rooms
# ...
# Level 9 - Recursive rooms containing level 8 rooms

for level in range(1, 10):
    new_room_costs = {}

    for label in rooms:
        new_room_costs[label] = get_recursive_costs(rooms[label][0], room_costs)

    # Only update the costs after calculating them for every room, since every room at this level
    # needs to use the costs from the previous level
    room_costs = new_room_costs

# Find the cheapest way to travel from the left side of room T to its right side
print("The fewest steps required to traverse room T is", room_costs['T'][('L', 'R')])