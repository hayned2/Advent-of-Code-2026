import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day2_input.txt')
lines = input.readlines()
input.close()

program = lines[0]
waypoints = 'roygbv'
position = 'r'
distance = 0

# Counts will be needed for part 2
counts = {}
for color in waypoints:
    counts[color] = 0

# Part 1 - Go over the program and count distance from each step. r --> r counts as 6 steps, not 0
for waypoint in program:
    next_distance = (waypoints.find(waypoint) - waypoints.find(position)) % len(waypoints)
    if next_distance == 0:
        next_distance = len(waypoints)
    distance += next_distance
    position = waypoint
    counts[waypoint] += 1
print("The distance the program will make the robot travel is:", distance)

# Part 2 - No need to rearrange, the optimal program will be sorted in reverse (still starting with 'r' though), and we can use the counts to calculate the distance
max_distance = 0
shift_distance = len(waypoints)
reversed_waypoints = waypoints[0] + waypoints[1:][::-1]
for waypoint in reversed_waypoints:
    # The trick in this part is that there is a color that will not appear a single time in the program, so there will be a color shift of less than 5 at some point
    if counts[waypoint] > 0:
        max_distance += (len(waypoints) * (counts[waypoint] - 1)) + shift_distance
        shift_distance = len(waypoints) - 1
    else:
        shift_distance -= 1
print("The maximum distance the rearranged program can make the robot travel is:", max_distance)

