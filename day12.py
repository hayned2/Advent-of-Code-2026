import heapq
import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day12_input.txt')
lines = input.readlines()
input.close()

current_room = None
mode = "recursive"
rooms = {}
x = 0
while x < len(lines):
    label = lines[x][6:-3]
    x += 2
    recursive = []
    while not lines[x].isspace():
        recursive.append(lines[x].strip())
        x += 1
    x += 1
    mundane = []
    while x < len(lines) and not lines[x].isspace():
        mundane.append(lines[x].strip())
        x += 1
    rooms[label] = (recursive, mundane)
    x += 2

def BFS_mundane(room, start):
    queue = [start]
    distances = {start: 0}
    while len(queue) > 0:
        current = queue.pop(0)
        for direction in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            adjacent_tile = (current[0] + direction[0], current[1] + direction[1])
            if adjacent_tile not in distances and adjacent_tile[0] >= 0 and adjacent_tile[1] >= 0 and adjacent_tile[0] < len(room) and adjacent_tile[1] < len(room[0]) and room[adjacent_tile[0]][adjacent_tile[1]] == '.':
                distances[adjacent_tile] = distances[current] + 1
                queue.append(adjacent_tile)
    return distances

def build_mundane_graph(mundane_room):
    height = len(mundane_room)
    width = len(mundane_room[0])
    midpoint_y = height // 2
    midpoint_x = width // 2
    doorways = {
        "U": (0, midpoint_x),
        "L": (midpoint_y, 0),
        "D": (height - 1, midpoint_x),
        "R": (midpoint_y, width - 1)
    }
    graph = {}
    for label, doorway in doorways.items():
        graph[label] = {}
        distances = BFS_mundane(mundane_room, doorway)
        for label2, doorway2 in doorways.items():
            if label != label2 and doorway2 in distances:
                graph[label][label2] = distances[doorway2]
    return graph

def Dijkstra_recursive(room, start, graphs, layer):
    queue = [(0, start)]
    distances = {start: 0}
    directions = {
        "U": (-1, 0),
        "L": (0, -1),
        "D": (1, 0),
        "R": (0, 1)
    }
    opposites = {
        "U": "D",
        "L": "R",
        "D": "U",
        "R": "L"
    }
    height = len(room)
    width = len(room[0])
    def relax(state, distance):
        if distance < distances.get(state, float("inf")):
            distances[state] = distance
            heapq.heappush(queue, (distance, state))
    while queue:
        distance, current = heapq.heappop(queue)
        if distance != distances[current]:
            continue
        y, x, doorway = current
        room_label = room[y][x]
        # Option 1: Travel within the current subroom
        internal_graph = graphs[room_label][layer - 1]
        for exit_door, cost in internal_graph[doorway].items():
            next_state = (y, x, exit_door)
            relax(next_state, distance + cost)
        # Option 2: Cross into an adjacent subroom
        dy, dx = directions[doorway]
        ny, nx = y + dy, x + dx
        if 0 <= ny < height and 0 <= nx < width:
            next_state = (ny, nx, opposites[doorway])
            relax(next_state, distance + 1)
    return distances

def recursive_expansion(graphs, recursive_room, layer):
    height = len(recursive_room)
    width = len(recursive_room[0])
    midpoint_y = height // 2
    midpoint_x = width // 2
    doorways = {
        "U": (0, midpoint_x, "U"),
        "L": (midpoint_y, 0, "L"),
        "D": (height - 1, midpoint_x, "D"),
        "R": (midpoint_y, width - 1, "R")
    }
    graph = {}
    for label, doorway in doorways.items():
        graph[label] = {}
        distances = Dijkstra_recursive(recursive_room, doorway, graphs, layer)
        for label2, doorway2 in doorways.items():
            if label != label2 and doorway2 in distances:
                graph[label][label2] = distances[doorway2]
    return graph

graphs = {}
for room in rooms:
    graphs[room] = {}
    graphs[room][0] = build_mundane_graph(rooms[room][1])
for layer in range(1, 10):
    for room in rooms:
        graphs[room][layer] = recursive_expansion(
            graphs, rooms[room][0], layer
        )
print(graphs["T"][9]["L"]["R"])