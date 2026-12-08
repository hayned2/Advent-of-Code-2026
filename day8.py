import math
import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day8_input.txt')
lines = input.readlines()
input.close()

seed = lines[0].split(": ")[-1].strip()
start = int(lines[1].split(": ")[-1].strip())
length = int(lines[2].split(": ")[-1].strip())

pass_password_word = seed
counter = 0
while len(pass_password_word) < start + length:
    new_chunk = pass_password_word[counter:2 * counter + 1][::-1]
    pass_password_word += new_chunk
    counter += 1
print("The pass password word starting at position", start, "is", pass_password_word[start - 1:start + length - 1])

# Part 2 wants an incalculably-long password: 100000000000000 (one-hundred trillion)
start += 100000000000000

# Instead of generating the string, trace each desired character backwards through the chunks it was copied from until we reach the seed.
def get_character_at_index(current_index):
    # Iterate until we get an index within the original seed
    while current_index >= len(seed):
        # We need to figure out which index our desired index came from
        # Step 1: Figure out which number chunk our desired index is in (the counter)
        
        # The previous chunks each have lengths 1, 2, 3, ..., counter
        # If we sum all these, we get to the index at the start of our desired index's chunk
        # chunk_start = sum(1,2,3,...,counter)
        # To calculate that sum, we can use the "Gaussian Summation Formula": 
        # sum(1,2,3,...,counter) = (counter * (counter + 1) / 2) = chunk_start
        # counter ^ 2 + counter = chunk_start * 2
        # counter ^ 2 + counter - (2 * chunk_start) = 0
        ## They're really making me break out the quadratic formula for this...
        # x = (-b +- sqrt(b^2 - 4ac)) / 2a
        # x = counter; a = 1; b = 1, c = (-2 * chunk_start)
        # counter = (-1 +- sqrt(1 - 4 * -2 * chunk_start)) / 2 = (+-sqrt(8 * chunk_start - 1) - 1) / 2
        # Two solutions, but counter can't be negative so we only need the positive one
        # We don't know the chunk_start, but we know the current_index
        # If we plug in the current_index, counter might end up being irrational. 
        # But we can use a `floor` operation to get to the last "finished" counter
        # Also ignore the seed for now, since it doesn't factor into the generated chunk lengths or counter values
        counter = math.floor((math.sqrt(8 * (current_index - len(seed)) + 1) - 1) / 2)

        # Step 2: Calculate the chunk_start for the desired index (and add the seed back since we are dealing with actual indexes)
        chunk_start = ((counter * (counter + 1)) // 2) + len(seed)

        # Step 3: Calculate the offset between the current_index and the chunk_start
        offset = current_index - chunk_start

        # Step 4: Calculate the index that the current_index was copied from
        # The chunk was copied from indexes `counter` to `counter + counter` --> 2 * counter = prev_chunk_end
        # We know the offset from chunk_start to current_index, and it equals the offset from prev_chunk_end to prev_index
        # prev_index = prev_chunk_end - offset
        current_index = 2 * counter - offset

    # We have traced the character back to its original position in the seed.
    return seed[current_index]

# Build the password letter by letter
pass_password_word = ""
for index in range(start - 1, start + length - 1):
    pass_password_word += get_character_at_index(index)
print("The pass password word starting at position", start, "is", pass_password_word)

# Can we stop with the math problems please?