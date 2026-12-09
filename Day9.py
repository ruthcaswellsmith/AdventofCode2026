from utils import read_file
from typing import List
from enum import Enum, auto
import numpy as np

class EdgeStatus(Enum):
    BLOCKED = auto()
    CONNECTED = auto()
    UNKNOWWN = auto()

class Edge(str, Enum):
    TOP = "top"
    RIGHT = "right"
    BOTTOM = "bottom"
    LEFT = "left"

    @property
    def delta(self):
        return {
            Edge.TOP: (0, -1),
            Edge.RIGHT: (1, 0),
            Edge.BOTTOM: (0, 1),
            Edge.LEFT: (-1, 0),
        }[self]

class Trace(str, Enum):
    F = 'F'
    SEVEN = '7'
    J = 'J'
    L = 'L'
    UNKNOWN = '.'
    OBSTRUCTION = '#'
    VERTICAL = '|'
    HORIZONTAL = '-'

    @property
    def edges(self):
        return {
            Trace.F: {Edge.TOP, Edge.LEFT},
            Trace.SEVEN: {Edge.TOP, Edge.RIGHT},
            Trace.L: {Edge.BOTTOM, Edge.LEFT},
            Trace.J: {Edge.BOTTOM, Edge.RIGHT},
            Trace.VERTICAL: {Edge.LEFT, Edge.RIGHT},
            Trace.HORIZONTAL: {Edge.TOP, Edge.BOTTOM},
            Trace.OBSTRUCTION: set(Edge),
            Trace.UNKNOWN: set(),
        }[self]

    @property
    def print_time(self):
        return {
            Trace.F: 5,
            Trace.SEVEN: 7,
            Trace.L: 11,
            Trace.J: 13,
            Trace.VERTICAL: 2,
            Trace.HORIZONTAL: 3,
            Trace.OBSTRUCTION: 0,
            Trace.UNKNOWN: 0,
        }[self]

    @classmethod
    def from_blocked(cls, blocked):
        for t in cls:
            if t.edges == set(blocked):
                return t
        return Trace.UNKNOWN

class MainBoard:
    def __init__(self, data: List[str]):
        self.grid = np.array([list(line) for line in data])
        self.max_x, self.max_y = len(data[0]) - 1, len(data) - 1

    @property
    def print_time(self):
        total = 0
        for (row, col), c in np.ndenumerate(self.grid):
            total += Trace(c).print_time * (1 + row + 1000 * col)
        return total

    def deduce_corners(self):
        for pos in np.argwhere(self.grid == Trace.UNKNOWN.value):
            self.grid[tuple(pos)] = self.process_unknown(tuple(pos))

    def deduce_connectors(self):
        for pos in np.argwhere(self.grid == Trace.F.value):
            if pos[1] < self.max_y - 1:
                if self.grid[pos[0], pos[1] + 2] == Trace.SEVEN:
                    self.grid[pos[0], pos[1] + 1] = Trace.HORIZONTAL.value
            if pos[0] < self.max_x - 1:
                if self.grid[pos[0] + 2, pos[1]] == Trace.J:
                    self.grid[pos[0] + 1, pos[1]] = Trace.VERTICAL.value
        for pos in np.argwhere(self.grid == Trace.L.value):
            if pos[1] < self.max_y - 1:
                if self.grid[pos[0], pos[1] + 2] == Trace.J:
                    self.grid[pos[0], pos[1] + 1] = Trace.HORIZONTAL.value
            if pos[0] > 1:
                if self.grid[pos[0] - 2, pos[1]] == Trace.SEVEN:
                    self.grid[pos[0] - 1, pos[1]] = Trace.VERTICAL.value

    def process_unknown(self, pos: tuple[int, int]) -> Trace:
        blocked = set()
        if (pos[0] == 0 or self.grid[pos[0] - 1, pos[1]] in
                (Trace.J, Trace.L, Trace.HORIZONTAL, Trace.OBSTRUCTION)):
            blocked.add(Edge.TOP)
        if (pos[0] == self.max_x or self.grid[pos[0] + 1, pos[1]] in
                (Trace.F, Trace.SEVEN, Trace.HORIZONTAL, Trace.OBSTRUCTION)):
            blocked.add(Edge.BOTTOM)
        if (pos[1] == 0 or self.grid[pos[0], pos[1] - 1] in
                (Trace.J ,Trace.SEVEN, Trace.VERTICAL, Trace.OBSTRUCTION)):
            blocked.add(Edge.LEFT)
        if (pos[1] == self.max_y or self.grid[pos[0], pos[1] + 1] in
                (Trace.F, Trace.L, Trace.VERTICAL, Trace.OBSTRUCTION)):
            blocked.add(Edge.RIGHT)

        return Trace.from_blocked(blocked).value

if __name__ == '__main__':
    filename = 'input/test.txt'
    data = read_file(filename)

    main_board = MainBoard(data)
    main_board.deduce_corners()
    main_board.deduce_connectors()
    print(main_board.print_time)
