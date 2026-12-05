import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day4_input.txt')
lines = input.readlines()
input.close()

"""
    - Imagine we have rgbr?b??br as our barcode. 
    - We know that there are only three letters 'r', 'g', and 'b'
    - We know their indexes: 'r': {0, 3, 9}, 'g': {1}, 'b': {2, 5, 8}
    - For a pattern to work, each letter needs to take up the same 'slot' in the pattern 
        - A pattern of length 3 has three slots: _._._, for example
    - To calculate the slots a letter takes up, we run `index mod pattern_size` for all indexes the letter appears in
    - For a pattern of size 2:
        - 'r' would take up both slots 0 % 2 = 0, 3 % 2 = 1, 9 % 2 = 1 (r.r)
        - This leaves no room for 'g' and 'b', so 2 won't work
    - For a pattern of size 3:
        - 'r' only takes up the first slot: 0 % 3 = 0, 3 % 3 = 0, 9 % 3 = 0 (r._._)
        - 'g' takes up the second slot: 1 % 3 = 1 (r.g._)
        - 'b' takes up the third slot: 2 % 3 = 2, 5 % 3 = 2, 8 % 3 = 2 (r.g.b)
    - Since we were able to place all the letters in a slot, a pattern of size 3 works

    - We can also handle letters taking up multiple slots:
        - Consider barcode ?vvy??
        - We know the letters and indexes: 'v': {1, 2}, 'y': {3}
        - For a pattern of size 2:
            - 'v' takes up both slots: 1 % 2 = 1, 2 % 2 = 0 (v.v)
            - This leaves no room for 'y' so 2 won't work
        - For a pattern of size 3:
            - 'v' takes up the last 2 slots: 1 % 3 = 1, 2 % 3 = 2 (_.v.v)
            - 'y' takes up the first slot: 3 % 3 = 0 (y.v.v)
        - That means a pattern of size 3 works here since we placed all the letters in a slot, and it handles letters taking up multiple slots!
"""
def translate_barcode(line):
    letters = {}
    # Get the positions of each letter in the barcode
    for letter in 'roygbv':
        if letter in line:
            indices = [i for i, char in enumerate(line) if letter == char]
            letters[letter] = set(indices)

    # If there's only a single letter or all wildcards, the answer is 1
    if len(letters) <= 1:
        return 1

    # Start with smaller pattern sizes and keep incrementing up until we find one that works
    pattern_size = len(letters)
    for length in range(len(letters), len(line)):
        right_length = True
        slots = set()
        for letter in letters:
            # Calculate the 'slots' in the pattern this letter takes up
            mods = set([position % length for position in letters[letter]])
            for slot in mods:
                # If this slot is already taken by another letter, this pattern size is not possible
                if slot in slots:
                    right_length = False
                    break
                slots.add(slot)
        if right_length:
            return pattern_size
        else:
            pattern_size += 1
    return pattern_size

instructions = 0
for line in lines:
    instructions += translate_barcode(line.strip())
print("The sum of all instructions to print each barcode is", instructions)

giant_barcode = "".join(lines).replace("\n", "")
print("The number of instructions to print the giant barcode is", translate_barcode(giant_barcode))