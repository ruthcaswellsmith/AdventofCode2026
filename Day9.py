from utils import read_file
from typing import List, Dict
from enum import Enum, auto
import numpy as np
import copy
import sys

sys.setrecursionlimit(100_000)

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
        return TRACE_EDGES[self]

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

    @classmethod
    def from_connected(cls, connected: set):
        return cls.from_edges({e: EdgeStatus.CONNECTED if e in connected else EdgeStatus.BLOCKED
                                     for e in Edge})

TRACE_EDGES = {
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
    }

class MainBoard:
    def __init__(self, data: List[str]):
        self.grid = np.array([list(line) for line in data])
        self.max_row, self.max_col = len(data[0]) - 1, len(data) - 1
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

    def get_edges(self, pos):
        edges = {e: EdgeStatus.UNKNOWN for e in Edge}
        if pos[0] == 0:
            edges[Edge.TOP] = EdgeStatus.BLOCKED
        elif pos[0] == self.max_row:
            edges[Edge.BOTTOM] = EdgeStatus.BLOCKED
        if pos[1] == 0:
            edges[Edge.LEFT] = EdgeStatus.BLOCKED
        elif pos[1] == self.max_col:
            edges[Edge.RIGHT] = EdgeStatus.BLOCKED

        for e in Edge:
            if edges[e] != EdgeStatus.BLOCKED:
                neighbor = add(pos, e.deltas)
                edges[e] = Trace(self.grid[neighbor]).edges[e.opposite]
        return edges

    def deduce_unknowns(self):
        for pos in (tuple(p) for p in np.argwhere(self.grid == Trace.UNKNOWN.value)):
            self.grid[pos] = Trace.from_edges(self.get_edges(pos)).value

    def find_loop(self, pos: tuple[int, int],
                  entry: Edge,
                  board,
                  visited: set[tuple[int, int]],
                  ):

        assert 0 <= pos[0] <= self.max_row and 0 <= pos[1] <= self.max_col, \
            f'Stepped off the grid at {pos}'
        assert board.grid[pos] != '#', f'Entered an obstruction at {pos}'

        if Trace(board.grid[pos]).edges[entry] == EdgeStatus.BLOCKED:
            return None

        if pos == self.start and len(visited) == self.total_traces:
            return board

        if pos in visited:
            return None

        if board.grid[pos] != ".":
            # We know what this trace is let's just follow it
            connected = {e for e, status in Trace(board.grid[pos]).edges.items() if status == EdgeStatus.CONNECTED}
            exit_side, = connected - {entry}
            return self.find_loop(add(pos, exit_side.deltas),
                                      exit_side.opposite,
                                      board,
                                      visited | {pos})

        edges = board.get_edges(pos)
        edges[entry] = EdgeStatus.CONNECTED
        connected = {e for e, status in edges.items() if status == EdgeStatus.CONNECTED}

        if len(connected) > 2:
            return None

        if len(connected) == 2:
            exits = connected - {entry}
        else:
            exits = {e for e, status in edges.items() if status == EdgeStatus.UNKNOWN}

        for exit_side in exits:
            trace = Trace.from_connected({entry, exit_side})
            new_board = copy.deepcopy(board)
            new_board.grid[pos] = trace.value
            new_board.deduce_all_unknowns()
            new_board = self.find_loop(add(pos, exit_side.deltas),
                                      exit_side.opposite,
                                      new_board,
                                      visited | {pos})
            if new_board is not None:
                return new_board
        return None


if __name__ == '__main__':
    filename = 'input/Day9.txt'
    data = read_file(filename)

    main_board = MainBoard(data)

    main_board.deduce_all_unknowns()
    print(f'The answer to Part 1 is {main_board.print_time}.')

    # new_board = main_board.find_loop(main_board.start, Edge.BOTTOM, main_board, set())
    # print(f'The answer to Part 2 is {new_board.print_time}.')
