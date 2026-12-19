from utils import read_file
from typing import List
from enum import Enum
import networkx as nx

def add(a: tuple, b: tuple) -> tuple:
    return tuple(x + y for x, y in zip(a, b))

class Trace(str, Enum):
    F = 'F'
    SEVEN = '7'
    J = 'J'
    L = 'L'
    VERTICAL = '|'
    HORIZONTAL = '-'

    @property
    def print_time(self):
        return {
            Trace.F: 5,
            Trace.SEVEN: 7,
            Trace.L: 11,
            Trace.J: 13,
            Trace.VERTICAL: 2,
            Trace.HORIZONTAL: 3
        }[self]

    @property
    def connected(self):
        return CONNECTED[self]

    @property
    def blocked(self):
        return ALL_DIRECTIONS - CONNECTED[self]


ALL_DIRECTIONS = {(-1, 0), (1, 0), (0, -1), (0, 1)}

CONNECTED = {
    Trace.F: {(1, 0), (0, 1)},
    Trace.L: {(-1, 0), (0, 1)},
    Trace.J: {(-1, 0), (0, -1)},
    Trace.SEVEN: {(1, 0), (0, -1)},
    Trace.VERTICAL: {(-1, 0), (1, 0)},
    Trace.HORIZONTAL: {(0, 1), (0, -1)}
}

TRACE_FROM_CONNECTED = \
    {frozenset(dirs): trace for trace, dirs in CONNECTED.items()}

class MainBoard:
    def __init__(self, data: List[str]):
        self.grid = nx.grid_2d_graph(len(data), len(data[0]))
        for i in range(len(data)):
            for j in range(len(data[i])):
                if data[i][j] == '#':
                    self.grid.remove_node((i, j))
                elif data[i][j] in Trace:
                    for blocked in Trace(data[i][j]).blocked:
                        try:
                            self.grid.remove_edge((i, j), add((i, j), blocked))
                        except nx.NetworkXError:
                            pass
        self.max_row, self.max_col = len(data[0]), len(data)
        self.start = (0, 0)
        self.total_traces = len(self.grid.nodes)

    @property
    def print_time(self):
        print_time = 0
        for pos in self.grid.nodes:
            r, c = pos
            print_time += self.trace_of(pos).print_time * (1 + r + 1000 * c) \
                    if self.grid.degree(pos) == 2 else 0
        return print_time

    def to_grid(self):
        grid = [['#'] * self.max_col for _ in range(self.max_row)]
        for pos in self.grid.nodes:
            r, c = pos
            grid[r][c] = self.trace_of(pos).value if self.grid.degree(pos) == 2 else '.'
        return '\n'.join(''.join(row) for row in grid)

    def trace_of(self, pos: tuple):
        r, c = pos
        dirs = frozenset((nr - r, nc - c) for nr, nc in self.grid.neighbors(pos))
        return TRACE_FROM_CONNECTED[dirs]

    def deduce_unknowns(self, start=None):
        if start is None:
            stack = [n for n in self.grid.nodes if self.grid.degree(n) != 2]
        else:
            stack = start

        while stack:
            pos = stack.pop()
            if self.grid.degree(pos) == 2:
                continue

            # Get neighbors
            connected = set()
            for n in self.grid.neighbors(pos):
                if self.grid.degree(n) == 2:
                    # The neighbor is known and this is a connected edge
                    connected.add(n)
            if len(connected) == 2:
                # this trace is known and we can drop the other edges
                # those neighbors now have new info so we can put them, and if they
                # are now known, their neighbors also, on the stack
                unconnected_neighbors = set(list(self.grid.neighbors(pos))) - connected
                for n in unconnected_neighbors:
                    self.grid.remove_edge(pos, n)
                    stack.append(n)
                    if self.grid.degree(n) == 2:
                        stack.extend(self.grid.neighbors(n))

    def find_big_loop(self):
        connected_view = nx.subgraph_view(self.grid,
                              filter_edge=lambda u, v: \
                                  self.grid.degree(u) == 2 or self.grid.degree(v) == 2)

        while True:
            before = self.grid.number_of_edges()
            print(before)
            stack = [n for n in self.grid.nodes if self.grid.degree(n) != 2]
            while stack:
                pos = stack.pop()
                if self.grid.degree(pos) == 2:
                    continue

                connected = set()
                for n in self.grid.neighbors(pos):
                    if self.grid.degree(n) == 2:
                        connected.add(n)
                unconnected_neighbors = set(self.grid.neighbors(pos)) - connected

                if len(connected) == 2:
                    edges_to_remove = unconnected_neighbors
                else:
                    edges_to_remove = []
                    for n in unconnected_neighbors:
                        if nx.has_path(connected_view, pos, n):
                            # Using this edge would create a loop
                            if (nx.shortest_path_length(connected_view, pos, n) + 1 == \
                                    self.total_traces):
                                continue
                            edges_to_remove.append(n)
                    if edges_to_remove:
                        stack.append(pos)

                for n in edges_to_remove:
                    # remove the edge to this neighbor.  It now has new info, so
                    # we can put it, and if it is now know, any of its neighbors on the stack
                    self.grid.remove_edge(pos, n)
                    stack.append(n)
                    if self.grid.degree(n) == 2:
                        stack.extend(self.grid.neighbors(n))

            if self.grid.number_of_edges() == before:
                break


if __name__ == '__main__':
    filename = 'input/Day9.txt'
    data = read_file(filename)

    main_board = MainBoard(data)

    main_board.deduce_unknowns()
    print(f'The answer to Part 1 is {main_board.print_time}.')

    main_board.find_big_loop()
    print(f'The answer to Part 2 is {main_board.print_time}.')
