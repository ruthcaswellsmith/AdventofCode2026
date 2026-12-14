from utils import read_file
import operator
import numpy as np

OPS = {
    '+': operator.add,
    '-': operator.sub,
    '<': operator.lt,
    '>': operator.gt
}

def merge(lows: np.array, highs: np.array):
    order = np.argsort(lows, kind='stable')
    lows, highs = lows[order], highs[order]
    reach = np.maximum.accumulate(highs)
    starts = np.flatnonzero(np.concatenate([[True], lows[1:] > reach[:-1]]))
    return lows[starts], np.maximum.reduceat(highs, starts)

def evaluate_instructions(initial_value: int) -> int:
    acc = initial_value
    for inst in instructions:
        acc = inst.evaluate(acc)
    return acc

class Conditional:
    def __init__(self, line: str):
        if '<' in line:
            self.comparison = operator.lt
        else:
            self.comparison = operator.gt
        self.value = int(line.split(' ')[-1])

    def evaluate(self, val: int) -> bool:
        return self.comparison(val, self.value)

class Instruction:
    def __init__(self, line: str):
        if "if" in line:
            pts = line.split(' if acc ')
            line = pts[0]
            self.conditional = Conditional(pts[1])
        else:
            self.conditional = None

        if "+" in line:
            self.operator = operator.add
            self.value = int(line.split(' + ')[-1])
        else:
            self.operator = operator.sub
            self.value = int(line.split(' - ')[0])

    def evaluate(self, val: int) -> int:
        if self.conditional:
            if not self.conditional.evaluate(val):
                return val
        return self.operator(self.value, val)

    def undo(self, val):
        if self.operator == operator.add:
            return val + self.value
        else:
            return self.value - val


if __name__ == '__main__':
    filename = 'input/Day11.txt'
    data = read_file(filename)

    instructions = [Instruction(line.split('acc = ')[1]) for line in data]

    acc = 2026
    print(f'The answer to Part 1 is {evaluate_instructions(acc)}')

    # We're going to start the start of ranges in one numpy array and the ends in another
    lows = np.array([2026])
    highs = np.array([2027])

    for i, inst in enumerate(instructions[::-1]):
        if inst.operator == operator.add:
            undone_lows, undone_highs = lows - inst.value, highs - inst.value
        else:
            undone_lows, undone_highs = inst.value - highs + 1, inst.value - lows + 1

        if inst.conditional:
            if inst.conditional.comparison == operator.lt:
                # intersect with (-inf, conditional.value)
                true_lows, true_highs = \
                    undone_lows, np.minimum(undone_highs, inst.conditional.value)
                # intersect with (conditional.value, inf)
                false_lows, false_highs = \
                    np.maximum(lows, inst.conditional.value), highs
            else:
                # intersect with (conditional.value + 1, inf)
                true_lows, true_highs = \
                    np.maximum(undone_lows, inst.conditional.value + 1), undone_highs
                # intersect with (-inf, conditional.value + 1)
                false_lows, false_highs = \
                    lows, np.minimum(highs, inst.conditional.value + 1)

            # We may have empty ranges now
            non_empty_true, non_empty_false = true_lows < true_highs, false_lows < false_highs

            # Now union the intersections and merge results
            lows, highs = merge(
                np.concatenate([true_lows[non_empty_true], false_lows[non_empty_false]]), \
                np.concatenate([true_highs[non_empty_true], false_highs[non_empty_false]])
            )
        else:
            lows, highs = merge(undone_lows, undone_highs)
    print(f'The answer to Part 2 is {np.sum(highs - lows)}')
