import os
from z3 import *

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day7_input.txt')
lines = input.readlines()
input.close()

# Part 1, before it got annoying
# Parse the input and save the information that we need
# '4' means it's a known coordinate (A is at x,y)
# '5' means it's an offset coordinate (A is +x,+y from B)
# '6' means it's a between coordinate (A is between B and C)
locations = {}
for line in lines:
    line = line.strip().split(" ")
    location = line[0]
    if len(line) == 4:
        locations[location] = tuple(['4'] + [int(num) for num in line[-1].split(",")])
    elif len(line) == 5:
        locations[location] = tuple(['5'] + [line[-1]] + [int(num) for num in line[2].split(",")])
    else:
        locations[location] = ('6', line[-3], line[-1])

# Recursive function, starting with a location, attempt to follow related instructions
def follow_instructions(locations, current_location):
    instructions = locations[current_location]
    # Known coordinate, return it
    if instructions[0] == '4':
        return instructions
    # Offset coordinate, calculate the other coordinate and then apply the offset
    elif instructions[0] == '5':
        destination_instructions = follow_instructions(locations, instructions[1])
        new_instructions = ('4', destination_instructions[1] + instructions[2], destination_instructions[2] + instructions[3])
        locations[current_location] = new_instructions
        return new_instructions
    # Between coordinate, calculate the other two coordinates then find the midpoint
    elif instructions[0] == '6':
        destination1_instructions = follow_instructions(locations, instructions[1])
        destination2_instructions = follow_instructions(locations, instructions[2])
        new_instructions = ('4', int((destination1_instructions[1] + destination2_instructions[1]) / 2), int((destination1_instructions[2] + destination2_instructions[2]) / 2))
        locations[current_location] = new_instructions
        return new_instructions
shovel_coords = follow_instructions(locations, "SHOVEL")
print("The shovel can be found at", shovel_coords[1:])

# Part 2 is where it gets annoying
# Finding 'X' requires tracking locations that never appear on the left side of an instruction
# i.e. 'X is +x,+y from Z', but then there's never a statement like 'Z is at 0,0' you can fall back on, Z is only ever on the right-side of an instruction
# I hoped we could solve this by reversing instructions: 'Z is -x,-y from X' for example, but that ends up in a loop that requires simultaneous resolutions
# So! Back to linear algebra (ugh). Just turn every instruction into some constraints and let the computer do all the work for you.
solver = Solver()
locations = {}
# Helper function to declare and find Z3 variables
def get_location(location):
    if location not in locations:
        locations[location] = (Real(location + "_x"), Real(location + "_y"))
    return locations[location]

for line in lines:
    line = line.strip().split(" ")
    # Known coordinate, set A = coordinate
    if len(line) == 4:
        coords = [int(num) for num in line[-1].split(",")]
        x, y = get_location(line[0])
        solver.add(x == coords[0])
        solver.add(y == coords[1])
    # Offset coordiante, set A = B + offset
    elif len(line) == 5:
        offset = [int(num) for num in line[2].split(",")]
        x1, y1 = get_location(line[0])
        x2, y2 = get_location(line[-1])
        solver.add(x1 == x2 + offset[0])
        solver.add(y1 == y2 + offset[1])
    # Between coordinate, set A = (B + C) / 2
    else:
        x1, y1 = get_location(line[0])
        x2, y2 = get_location(line[3])
        x3, y3 = get_location(line[5])
        solver.add(x1 == (x2 + x3) / 2)
        solver.add(y1 == (y2 + y3) / 2)

# Weeeeeeeeeeeee
result = solver.check()
if result == sat:
    model = solver.model()
    x, y = get_location("SHOVEL")
    print("Z3 tells me the SHOVEL can be found at", tuple([model[x], model[y]]))
    x, y = get_location("X")
    print("Z3 tells me the X can be found at", tuple([model[x], model[y]]))

# Such a boring conclusion, it's a math problem at this point, not a coding one