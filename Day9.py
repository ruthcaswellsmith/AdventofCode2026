from networkx.generators.community import connected_caveman_graph

from utils import read_file
from typing import List, Dict
from enum import Enum, auto
import numpy as np

def add(a, b):
    return tuple(x + y for x, y in zip(a, b))

class EdgeStatus(Enum):
    BLOCKED = auto()
    CONNECTED = auto()
    UNKNOWN = auto()

class Edge(Enum):
    TOP = auto()
    RIGHT = auto()
    BOTTOM = auto()
    LEFT = auto()

    @property
    def deltas(self):
        return {
            Edge.TOP: (-1, 0),
            Edge.BOTTOM: (1, 0),
            Edge.RIGHT: (0, 1),
            Edge.LEFT: (0, -1)
        }[self]

    @property
    def opposite(self):
        return {Edge.TOP: Edge.BOTTOM, Edge.BOTTOM: Edge.TOP,
                Edge.LEFT: Edge.RIGHT, Edge.RIGHT: Edge.LEFT}[self]

class Trace(str, Enum):
    F = 'F'
    SEVEN = '7'
    J = 'J'
    L = 'L'
    VERTICAL = '|'
    HORIZONTAL = '-'
    UNKNOWN = '.'
    OBSTRUCTION = '#'

    @property
    def edges(self):
        return {
            Trace.F: {Edge.TOP: EdgeStatus.BLOCKED,
                      Edge.RIGHT: EdgeStatus.CONNECTED,
                      Edge.BOTTOM: EdgeStatus.CONNECTED,
                      Edge.LEFT: EdgeStatus.BLOCKED},
            Trace.SEVEN: {Edge.TOP: EdgeStatus.BLOCKED,
                          Edge.RIGHT: EdgeStatus.BLOCKED,
                          Edge.BOTTOM: EdgeStatus.CONNECTED,
                          Edge.LEFT: EdgeStatus.CONNECTED},
            Trace.J: {Edge.TOP: EdgeStatus.CONNECTED,
                      Edge.RIGHT: EdgeStatus.BLOCKED,
                      Edge.BOTTOM: EdgeStatus.BLOCKED,
                      Edge.LEFT: EdgeStatus.CONNECTED},
            Trace.L: {Edge.TOP: EdgeStatus.CONNECTED,
                      Edge.RIGHT: EdgeStatus.CONNECTED,
                      Edge.BOTTOM: EdgeStatus.BLOCKED,
                      Edge.LEFT: EdgeStatus.BLOCKED},
            Trace.VERTICAL: {Edge.TOP: EdgeStatus.CONNECTED,
                             Edge.RIGHT: EdgeStatus.BLOCKED,
                             Edge.BOTTOM: EdgeStatus.CONNECTED,
                             Edge.LEFT: EdgeStatus.BLOCKED},
            Trace.HORIZONTAL: {Edge.TOP: EdgeStatus.BLOCKED,
                               Edge.RIGHT: EdgeStatus.CONNECTED,
                               Edge.BOTTOM: EdgeStatus.BLOCKED,
                               Edge.LEFT: EdgeStatus.CONNECTED},
            Trace.UNKNOWN: {Edge.TOP: EdgeStatus.UNKNOWN,
                            Edge.RIGHT: EdgeStatus.UNKNOWN,
                            Edge.BOTTOM: EdgeStatus.UNKNOWN,
                            Edge.LEFT: EdgeStatus.UNKNOWN},
            Trace.OBSTRUCTION: {Edge.TOP: EdgeStatus.BLOCKED,
                                Edge.RIGHT: EdgeStatus.BLOCKED,
                                Edge.BOTTOM: EdgeStatus.BLOCKED,
                                Edge.LEFT: EdgeStatus.BLOCKED},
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
    def from_edges(cls, edges: Dict[Edge, EdgeStatus]):
        blocked = {e for e, status in edges if status == EdgeStatus.BLOCKED}
        connected = {e for e, status in edges if status == EdgeStatus.CONNECTED}

        if len(blocked) == 2:
            connected = set(Edge) - blocked
        elif len(connected) == 2:
            blocked = set(Edge) - connected
        else:
            return cls.UNKNOWN

        all_edges = {e: EdgeStatus.CONNECTED if e in connected else EdgeStatus.BLOCKED
                for e in Edge}
        for t in cls:
            if t.edges == all_edges:
                return t
        raise ValueError(f"No trace matches {all_edges}")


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

    def deduce_unknowns(self):
        edges = {e: EdgeStatus.UNKNOWN for e in Edge}

        for pos in (tuple(p) for p in np.argwhere(self.grid == Trace.UNKNOWN.value)):
            if pos[0] == 0:
                edges[Edge.TOP] = EdgeStatus. BLOCKED
            elif pos[0] == self.max_x:
                edges[Edge.BOTTOM] = EdgeStatus.BLOCKED
            elif pos[1] == 0:
                edges[Edge.LEFT] = EdgeStatus.BLOCKED
            elif pos[1] == self.max_y:
                edges[Edge.RIGHT] = EdgeStatus.BLOCKED
            else:
                pass

            for e in Edge:
                if e not in edges:
                    new_pos = add(pos, e.deltas)
                    edges[e] = Trace(self.grid[new_pos]).edges[e.opposite]

            self.grid[pos] = Trace.from_edges(edges)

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
