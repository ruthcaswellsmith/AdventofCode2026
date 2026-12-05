from utils import read_file

from typing import Set

from collections import defaultdict
from itertools import product

import sys
sys.setrecursionlimit(10_000)

def press_buttons(current_val: str, outputs: Set[str]):
    if current_val in outputs:
        return
    outputs.add(current_val)
    for b in buttons:
        new_val = b.press(current_val)
        press_buttons(new_val, outputs)


class Button:
    def __init__(self):
        self.name = None

    def press(self, current_val: str):
        raise NotImplementedError

    @classmethod
    def create(cls, val: str, *args, **kwargs):
        subclasses = {
            "Append": Append,
            "Multiply": Multiply,
            "Divide": Divide,
            "Replace": Replace,
            "Octal": Octal,
            "Backspace": Backspace
        }
        val = val.strip(']').strip('[')
        if val == 'oct':
            return subclasses["Octal"]()
        elif val == 'bksp':
            return subclasses["Backspace"]()
        elif '->' in val:
            return subclasses["Replace"](val[0], val[-1:])
        elif '/' in val:
            return subclasses["Divide"](val[-1:])
        elif '*' in val:
            return subclasses["Multiply"](val[-1:])
        else:
            return subclasses["Append"](val)

    @staticmethod
    def limit_new_val(new_val: str, current_val: str) -> str:
        if len(new_val) > 4:
            return current_val
        return new_val

class Append(Button):
    def __init__(self, val: str):
        super().__init__()
        self.name = f'Append{val}'
        self.val = val

    def press(self, current_val: str) -> str:
        if current_val == '0':
            return self.val
        new_val = current_val + self.val
        return self.limit_new_val(new_val, current_val)

class Multiply(Button):
    def __init__(self, val: str):
        super().__init__()
        self.name = f'Multiply{val}'
        self.val = val

    def press(self, current_val: str) -> str:
        new_val = str(int(current_val) * int(self.val))
        return self.limit_new_val(new_val, current_val)

class Divide(Button):
    def __init__(self, val: str):
        super().__init__()
        self.name = f'Divide{val}'
        self.val = val

    def press(self, current_val: str) -> str:
        return str(int(current_val) // int(self.val))

class Replace(Button):
    def __init__(self, val1: str, val2: str):
        super().__init__()
        self.name = f'Replace{val1}with{val2}'
        self.val1 = val1
        self.val2 = val2

    def press(self, current_val: str) -> str:
        return current_val.replace(self.val1, self.val2)

class Octal(Button):
    def __init__(self):
        super().__init__()
        self.name = f'Octal'

    def press(self, current_val: str) -> str:
        new_val = str(oct(int(current_val)))[2:]
        return self.limit_new_val(new_val, current_val)

class Backspace(Button):
    def __init__(self):
        super().__init__()
        self.name = f'Backspace'

    @staticmethod
    def press(current_val: str) -> str:
        if len(current_val) == 1:
            return '0'
        return current_val[:-1]


if __name__ == '__main__':
    filename = 'input/Day5.txt'
    data = read_file(filename)

    buttons = []
    for i, d in enumerate(data[0].split()):
        buttons.append(Button.create(d))

    perms = list(product(buttons, repeat=3))
    outputs = set()
    for perm in perms:
        current_value = '0'
        for b in perm:
             current_value = b.press(current_value)
        outputs.add(current_value)
    print(f'The answer to Part 1 is {sum([int(s) for s in outputs])}')

    outputs = set()
    press_buttons('0', outputs)
    print(f'The answer to Part 2 is {sum([int(s) for s in outputs])}')
