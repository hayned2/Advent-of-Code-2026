import math
import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day6_input.txt')
lines = input.readlines()
input.close()

# Build a dictionary of connected lights
light_grid = {}
for line in lines:
    line = line.strip().split("-")
    light1 = line[0]
    lights2 = line[1].split(",")
    if light1 not in light_grid:
        light_grid[light1] = set()
    light_grid[light1].update(lights2)
    for light in lights2:
        if light not in light_grid:
            light_grid[light] = set()
        light_grid[light].add(light1)

# Start by locating all the corners and edges (lights with only 2 or 3 adjacent lights)
edges = set()
seen_lights = set()
corners = set()
for light in light_grid:
    if len(light_grid[light]) == 3:
        edges.add(light)
    elif len(light_grid[light]) == 2:
        seen_lights.add(light)
        corners.add(light)

# We are going to iterate into the square layer by layer, counting on the fact that the square has a single light in the center
while len(edges) > 1:
    seen_lights.update(edges)
    next_edges = set()
    for light in edges:
        for next_light in light_grid[light]:
            if next_light not in seen_lights:
                next_edges.add(next_light)
    edges = next_edges.copy()
print("The light in the very center of the square is", edges.pop())

# To calculate the coordinate position of '2026' we need to to build a relative coordinate system and then translate it using the known coordinates
known_coordinates = {
    "1": (47, 30),
    "2": (29, 59),
    "3": (56, 35)
}

# To build our relative coordinate system, we need two corners that are on adjacent sides to each other
# Pick a random corner and walk down the edge until we reach another corner
corner_one = corners.pop()
current_light = list(light_grid[corner_one])[0]
seen_lights = set([corner_one])
while len(light_grid[current_light]) == 3:
    seen_lights.add(current_light)
    for light in light_grid[current_light]:
        if light not in seen_lights and len(light_grid[light]) != 4:
            current_light = light
            break
corner_two = current_light

# A breadth-first-search algorithm to calculate how far all lights are from a given starting light
def BFS(grid, starting_point):
    distances = {}
    to_explore = set([starting_point])
    current_distance = 0
    while len(to_explore) > 0:
        next_to_explore = set()
        for point in to_explore:
            if point not in distances:
                distances[point] = current_distance
                for adjacent_point in grid[point]:
                    if adjacent_point not in distances:
                        next_to_explore.add(adjacent_point)
        current_distance += 1
        to_explore = next_to_explore.copy()
    return distances

# Given the length of the square and the sets of distances from the two adjacent corners, we can build a relative coordinate system
length_of_side = math.sqrt(len(light_grid)) - 1
distances_from_corner_one = BFS(light_grid, corner_one)
distances_from_corner_two = BFS(light_grid, corner_two)
relative_coordinates = {}
for light in light_grid:
    x = (distances_from_corner_one[light] - distances_from_corner_two[light] + length_of_side) / 2
    y = (distances_from_corner_one[light] + distances_from_corner_two[light] - length_of_side) / 2
    relative_coordinates[light] = (int(x), int(y))

# Manually examining the relative vs. known coordinates, I was able to confirm the square still axis-aligned (I was worried about arbitrary rotated squares like in day 3)
# Depending on which corners were chosen, our relative coordinate system may have been rotated in multiples of 90 degrees, flipped, or both
# We need to modify our relative coordinate system to align with the known coordinate system's orientation

# Calculate the displacement between two lights in both coordinate systems
relative_dx = relative_coordinates["2"][0] - relative_coordinates["1"][0]
relative_dy = relative_coordinates["2"][1] - relative_coordinates["1"][1]
known_dx = known_coordinates["2"][0] - known_coordinates["1"][0]
known_dy = known_coordinates["2"][1] - known_coordinates["1"][1]

# Compare the absolute displacements to determine whether the axes are swapped
if (abs(relative_dx), abs(relative_dy)) == (abs(known_dy), abs(known_dx)):
    for light, (x, y) in relative_coordinates.items():
        relative_coordinates[light] = (y, x)
    relative_dx, relative_dy = relative_dy, relative_dx

# Compare the signs of the displacements to determine which axes are inverted
if relative_dx != known_dx:
    for light, (x, y) in relative_coordinates.items():
        relative_coordinates[light] = (-x, y)
if relative_dy != known_dy:
    for light, (x, y) in relative_coordinates.items():
        relative_coordinates[light] = (x, -y)

# Now that both coordinate systems have the same orientation, calculate the translation offset using one of the known lights
offset_x = known_coordinates["1"][0] - relative_coordinates["1"][0]
offset_y = known_coordinates["1"][1] - relative_coordinates["1"][1]

# Verify our transformation against all three known lights
for light, (x, y) in known_coordinates.items():
    relative_x, relative_y = relative_coordinates[light]
    assert (relative_x + offset_x, relative_y + offset_y) == (x, y)

# Translate the target light's relative coordinates
print("The light '2026' can be found at coordinates", str(relative_coordinates["2026"][0] + offset_x) + "," + str(relative_coordinates["2026"][1] + offset_y))