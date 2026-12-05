import os

# Parse input file
input = open(os.path.dirname(os.path.realpath(__file__)) + '/day5_input.txt')
lines = input.readlines()
input.close()

# Parse the buttons and strip the unnecessary brackets
buttons = lines[0].strip().replace("[", "").replace("]", "").split(" ")

# Individual button functions
def append(display, number):
    if display == "0":
        return number
    return display + number

def multiply(display, number):
    return str(int(display) * int(number))

def divide(display, number):
    return str(int(display) // int(number))

def replace(display, chars):
    return display.replace(chars[0], chars[1])

def octal(display):
    return oct(int(display))[2:]

def backspace(display):
    if len(display) == 1:
        return "0"
    return display[:-1]

# Parse the button label and call the corresponding button function
def press_button(display, button):
    if button.isnumeric():
        return append(display, button)
    elif "*" in button:
        return multiply(display, button[1:])
    elif "/" in button:
        return divide(display, button[1:])
    elif "->" in button:
        return replace(display, button.split("->"))
    elif "oct" == button:
        return octal(display)
    elif "bksp" == button:
        return backspace(display)
    return display

# Part 1, press every combination of 3 buttons and store the results in a set to be summed up
numbers = set()
for button1 in buttons:
    for button2 in buttons:
        for button3 in buttons:
            display = "0"
            for button in (button1, button2, button3):
                display = press_button(display, button)
                numbers.add(int(display))
print("The sum of all unique numbers you can produce with at most 3 button presses is", sum(numbers))

# Part 2, from each unique value we can display, we will try pressing every button once and see if new values come up to explore from
seen_values = set()
to_explore = set([0])
while len(to_explore) > 0:
    current_display = to_explore.pop()
    seen_values.add(current_display)
    for button in buttons:
        next_display = int(press_button(str(current_display), button))
        # Buttons that make a 5+ digit number are treated as no-ops
        if next_display > 9999:
            continue
        if next_display not in seen_values:
            to_explore.add(next_display)
print("The sum of all possible numbers you can display on the microwave is", sum(seen_values))
    
