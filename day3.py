import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day3_input.txt')
lines = input.readlines()
input.close()

# Track all of the trees in a set
trees = set()
height = len(lines)
width = len(lines[0].strip())
for x in range(0, height):
    for y in range(0, width):
        if lines[x][y] == '#':
            trees.add((x, y))

# Sort the list of tree positions
trees_list = sorted(trees)
squares = 0
all_squares = 0
for x in range(0, len(trees_list)):
    (x1, y1) = trees_list[x]
    for y in range(x + 1, len(trees_list)):
        (x2, y2) = trees_list[y]

        # Get the dimensions of the square
        dx = x2 - x1
        dy = y2 - y1

        # For orthogonal squares, make sure the dimensions are equal
        # Then, assume the two points are opposite corners and check if the other two corners exist
        if dx == dy and (x1, y2) in trees and (x2, y1) in trees:
            squares += 1

        # For rotated squares, we again assume the two points are opposite corners and find the midpoint: ((x1 + x2) / 2, (y1 + y2) / 2)
        # Then, we rotate 90 degrees from the line between them, using the midpoint as the axis, and check if the other two corners exist.
        # To avoid counting duplicates, we skip cases where the diagonal isn't going down and to the right
        if dx > 0 and dy >= 0 and ((x1 + x2 - dy) / 2, (y1 + y2 + dx) / 2) in trees and ((x1 + x2 + dy) / 2, (y1 + y2 - dx) / 2) in trees:
                all_squares += 1
                
print("The total number of orthogonal squares in the grid is:", squares)
print("The total number of squares (including rotated) in the grid is:", all_squares)
