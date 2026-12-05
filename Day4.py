from utils import read_file

import re

COLORS = r"[roygbv]"

def match_repeating_pattern(pattern: str, repeat: str) -> bool:
    """return True if a repeat of a pattern matches a regular expression,
     match_repeating_pattern('..bg.v..', 'xvbg' would return True but
     match_repeating_pattern('..bg.v..', 'bgxv' would return False)."""

    if not repeat:
        return False

    if re.match(pattern, (len(pattern)//len(repeat) + 1) * repeat[:len(pattern)]):
        return True

    return False

def place_color_in_repeat(repeat: str, color: str, pos_in_rep: int):
    """Takes a pattern and returns a pattern with color, or returns
    None if color cannot fit in pattern."""
    if repeat[pos_in_rep] in ['.', color]:
        # We can replace a . with color (or it sits on top of same color)
        return repeat[:pos_in_rep] + color + repeat[pos_in_rep + 1:]
    else:
        # This color won't fit in the existing pattern
        return None

def find_min_instructions(barcode: str) -> str:
    # First replace ? with .
    barcode = barcode.replace('?', '.')

    # Find min number of unique colors
    colors = set(barcode.replace('.', ''))

    # Edge cases that are easy to solve
    if len(colors) == 0:
        return '.'
    elif len(colors) == 1:
        return colors.pop()

    repeat_length, found = len(colors) - 1, False

    # Search for a matching repeat
    while not found:
        repeat_length += 1
        repeat = barcode[:repeat_length]
        rem_colors = [(m.group(), m.start()) for m in re.finditer(COLORS, barcode)]

        # while we have room in the repeat and we have remaining colors
        while '.' in repeat and len(rem_colors) > 0:
            # get the next color
            color, pos = rem_colors[0]
            pos_in_rep = pos % len(repeat)
            repeat = place_color_in_repeat(repeat, color, pos_in_rep)
            if not repeat:
                break
            rem_colors = rem_colors[1:]

        found = match_repeating_pattern(barcode, repeat)

    return repeat

def process_barcodes(data: list[str]):

    barcodes = {}

    for barcode in data:

        # There are duplicate barcodes, so if we've processed it just increase the count
        if barcode in barcodes:
            count, instructions = barcodes[barcode]
            barcodes[barcode] = (count+1, instructions)
        else:
            instructions = find_min_instructions(barcode)
            barcodes[barcode] = (1, instructions)

    return barcodes

if __name__ == '__main__':
    filename = 'input/Day4.txt'
    data = read_file(filename)

    barcodes = process_barcodes(data)
    print(f"The answer to part 1 is "
          f"{sum([count * len(instructions) for (count, instructions) in barcodes.values()])}")

    barcodes = process_barcodes(["".join(data)])
    print(f"The answer to part 2 is "
          f"{sum([count * len(instructions) for (count, instructions) in barcodes.values()])}")
