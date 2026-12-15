from networkx.utils.rcm import connected_cuthill_mckee_ordering

from utils import read_file
from typing import List, Dict
from enum import Enum, auto
import numpy as np
import copy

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
        blocked = {e for e, status in edges.items() if status == EdgeStatus.BLOCKED}
        connected = {e for e, status in edges.items() if status == EdgeStatus.CONNECTED}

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
        self.start = (0, 0)
        self.total_traces = np.sum(self.grid != '#')

    @property
    def print_time(self):
        total = 0
        for (row, col), c in np.ndenumerate(self.grid):
            total += Trace(c).print_time * (1 + row + 1000 * col)
        return total

    def deduce_all_unknowns(self):
        changed = True
        while changed:
            saved = self.grid.copy()
            self.deduce_unknowns()
            if np.array_equal(saved, self.grid):
                changed = False

    def deduce_unknowns(self):
        for pos in (tuple(p) for p in np.argwhere(self.grid == Trace.UNKNOWN.value)):
            edges = {e: EdgeStatus.UNKNOWN for e in Edge}
            if pos[0] == 0:
                edges[Edge.TOP] = EdgeStatus. BLOCKED
            elif pos[0] == self.max_x:
                edges[Edge.BOTTOM] = EdgeStatus.BLOCKED
            if pos[1] == 0:
                edges[Edge.LEFT] = EdgeStatus.BLOCKED
            elif pos[1] == self.max_y:
                edges[Edge.RIGHT] = EdgeStatus.BLOCKED

            for e in Edge:
                if edges[e] != EdgeStatus.BLOCKED:
                    new_pos = add(pos, e.deltas)
                    edges[e] = Trace(self.grid[new_pos]).edges[e.opposite]

            self.grid[pos] = Trace.from_edges(edges).value

    def find_loop(self, pos: tuple[int, int],
                  entry: Edge,
                  grid: np.array,
                  visited: set[tuple[int, int]],
                  ) -> np.array:

        if Trace[grid[pos]] == EdgeStatus.BLOCKED:
            return None

        if pos == self.start and len(visited) == self.total_traces:
            return grid

        if pos in visited:
            return None

        edges = Trace[self.grid[pos]].edges
        edges[entry] = EdgeStatus.CONNECTED
        connected = {e for e, status in edges.items() if status == EdgeStatus.CONNECTED}

        if len(connected) > 2:
            return None

        if len(connected) == 2:
            possibilities = [Trace.from_edges(edges)]
        else:
            possibilities = []
            unknowns = {e for e, status in edges.items() if status == EdgeStatus.UNKNOWN}
            for e in unknowns:
                edges[e] = EdgeStatus.CONNECTED
                blocked = [e for e in Edge if edges[e] != EdgeStatus.CONNECTED]
                for e in blocked:
                    edges[e] = EdgeStatus.BLOCKED
                possibilities.append(Trace.from_edges(edges))

        for p in possibilities:
            connected = [e for e in Edge if edges[e] == EdgeStatus.CONNECTED]
            exit = [c for c in connected if c != entry][0]
            new_board = copy.deepcopy(grid)
            new_board.grid[pos] = p.value
            new_board.deduce_all_unknowns()
            new_grid = self.find_loop(add(pos, exit.deltas),
                                      exit.opposite,
                                      new_board.grid,
                                      visited | {pos})
            if new_grid is not None:
                return new_grid
            return None

        raise ValueError(f'No loop found!')

if __name__ == '__main__':
    filename = 'input/Day9.txt'
    data = read_file(filename)

    main_board = MainBoard(data)

    main_board.deduce_all_unknowns()
    print(f'The answer to Part 1 is {main_board.print_time}.')

    main_board.find_loop()
    print(f'The answer to Part 2 is {main_board.print_time}.')
