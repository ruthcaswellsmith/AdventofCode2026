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

def find_min_instructions(barcode: str) -> str:
    # First replace ? with .
    barcode = barcode.replace('?', '.')

    # First find min number of unique colors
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

        # while we have room in the repeat and we have colors left to fill it
        while '.' in repeat and len(rem_colors) > 0:
            # get the next color
            color, pos = rem_colors[0]
            pos_in_patt = pos % len(repeat)
            repeat = place_color_in_patt(repeat, color, pos_in_patt)
            if repeat:
                rem_colors = rem_colors[1:]
            else:
                # this pattern doesn't work
                break

        found = match_repeating_pattern(barcode, repeat)

    return repeat

def place_color_in_patt(repeat: str, color: str, pos_in_patt: int):
    if repeat[pos_in_patt] == '.':
        # We can add this color to the pattern
        return repeat[:pos_in_patt] + color + repeat[pos_in_patt + 1:]
    elif repeat[pos_in_patt] == color:
        # Pattern still works as is but we should get the next color
        return repeat
    else:
        # This color won't fit in the existing pattern so we need to increase the pattern length
        return None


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
