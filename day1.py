import os
from collections import Counter

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day1_input.txt')
lines = input.readlines()
input.close()

# Count frequencies of each ID
IDs = {}
for line in lines:
    ID = int(line)
    if ID not in IDs:
        IDs[ID] = 1
    else:
        IDs[ID] += 1

# Handy dandy library to turn a dict into a sorted list of tuples
ordered_IDs = Counter(IDs).most_common()
print("The gizmos, contraptions, and apparatuses have a product ID of", ordered_IDs[0][0] * ordered_IDs[1][0] * ordered_IDs[2][0])
print("The thingamabobs, thingamajigs, and screws have a product ID of", ordered_IDs[-1][0] * ordered_IDs[-2][0] * ordered_IDs[-3][0])