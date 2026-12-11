import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day11_input.txt')
lines = input.readlines()
input.close()

# Run through the instructions line-by-line
def update_acc(acc, line):
    if 'if' in line:
        conditional = eval(str(acc) + line[-2] + line[-1])
        if not conditional:
            return acc
    if '+' in line:
        acc += int(line[4])
    else:
        acc = int(line[2]) - acc
    return acc

acc = 2026
for line in lines:
    line = line.strip().split(" ")
    acc = update_acc(acc, line)
print("Item '2026' can be found at location", acc)

# For part 2, rather than keeping track of every possible starting number, we keep track of how many ways we can arrive at each number after each instruction
# Instead of storing every number individually, we can store ranges of numbers and the number of times they can appear:
# (0, 0, 1) - Each number from 0 to 0 appears once
# (1, 4, 2) - Each number from 1 to 4 appears twice
# (5, inf, 1) - Each number from 5 to infinity appears once

# Combine overlapping ranges by adding their counts together, splitting them where necessary
# i.e. turn [(0,3,5),(2,5,1)] into [(0,1,5),(2,3,6),(4,5,1)]
def merge_ranges(ranges):
    # Track the positions where the total count of appearances changes
    events = {}
    for minimum, maximum, count in ranges:
        # Increase the count at the beginning of each range
        if minimum not in events:
            events[minimum] = 0
        events[minimum] += count
        # Decrease the count immediately after the end of each range
        if maximum != float('inf'):
            if maximum + 1 not in events:
                events[maximum + 1] = 0
            events[maximum + 1] -= count

    # Walk through the positions in order, keeping a running count of appearances
    merged = []
    count = 0
    previous = None
    for position in sorted(events):
        # No need to split the range if the count doesn't change
        if events[position] == 0:
            continue
        # Every number between two events has the same count
        if previous is not None and count > 0:
            merged.append((previous, position - 1, count))
        # Update the starting position and count for the next range
        count += events[position]
        previous = position
    # If the count never drops back to 0, the last range extends to infinity
    if count > 0:
        merged.append((previous, float('inf'), count))
    return merged

# Apply an instruction to an entire range instead of each individual number
def transform_range(minimum, maximum, line):
    # Addition shifts both ends of the range (1-5 + 10 becomes 11-15)
    if '+' in line:
        offset = int(line[4])
        return minimum + offset, maximum + offset
    # Subtraction in this form flips the range (10 - 1-5 becomes 5-9)
    else:
        offset = int(line[2])
        return offset - maximum, offset - minimum

# Start with every possible integer appearing exactly once
ranges = [(-float('inf'), float('inf'), 1)]

for line in lines:
    line = line.strip().split()
    new_ranges = []
    for minimum, maximum, count in ranges:
        # If there's no conditional, transform the entire range
        if 'if' not in line:
            new_minimum, new_maximum = transform_range(minimum, maximum, line)
            new_ranges.append((new_minimum, new_maximum, count))
            continue
        # Split the range into numbers that satisfy the condition and numbers that don't
        # i.e. a range of 1-10 with a condition of acc > 5 becomes 6-10 (true) and 1-5 (false)
        # Ranges that are outside the condition threshold entirely (such as (-10,-1)) should remain unchanged
        operator = line[-2]
        threshold = int(line[-1])
        if operator == '<':
            true_minimum, true_maximum = minimum, min(maximum, threshold - 1)
            false_minimum, false_maximum = max(minimum, threshold), maximum
        else:
            true_minimum, true_maximum = max(minimum, threshold + 1), maximum
            false_minimum, false_maximum = minimum, min(maximum, threshold)
        # Transform the true range
        if true_minimum <= true_maximum:
            new_minimum, new_maximum = transform_range(true_minimum, true_maximum, line)
            new_ranges.append((new_minimum, new_maximum, count))
        # Leave the false range unchanged
        if false_minimum <= false_maximum:
            new_ranges.append((false_minimum, false_maximum, count))
    # Combine overlapping ranges
    ranges = merge_ranges(new_ranges)

# Find the range with 2026 in it and print the count for it
for minimum, maximum, count in ranges:
    if minimum <= 2026 <= maximum:
        print("The number of location IDs that corresponding to item '2026' is", count)
        break