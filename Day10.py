from utils import read_file
from typing import List
import heapq
import networkx as nx
import numpy as np
import sys

sys.setrecursionlimit(30_000)

def add(a, b):
    return tuple(x + y for x, y in zip(a, b))

class Region:
    def __init__(self, data: List[str]):
        self.grid = nx.grid_2d_graph(len(data), len(data[0]))
        nx.set_node_attributes(self.grid, {n: False for n in self.grid.nodes}, name='Shelter')
        robot_list = []
        for i in range(len(data)):
            for j in range(len(data[i])):
                if data[i][j] == '#':
                    self.grid.remove_node((i, j))
                elif data[i][j] == '@':
                    robot_list.append((i, j))
                elif data[i][j] == 'S':
                    self.grid.nodes[(i, j)]['Shelter'] = True
        self.robot_positions = tuple(robot_list)
        self.min_dists_for_all_nodes = {}
        self.calc_min_dists()

    @property
    def num_robots(self) -> int:
        return len(self.robot_positions)

    @property
    def shelters(self) -> tuple:
        return tuple([n for n, d in self.grid.nodes(data=True) if d.get('Shelter')])

    def min_dists(self, positions: tuple) -> tuple:
        return tuple([self.min_dists_for_all_nodes[i][pos] \
                      for i, pos in enumerate(positions)])

    def calc_min_dists(self):
        for i in range(self.num_robots):
            shelter = self.shelters[i]
            min_dists = {}
            # For each shelter, calculate min dist from each node
            for n in self.grid.nodes:
                try:
                    min_dists[n] = nx.shortest_path_length(self.grid, n, shelter)
                except nx.exception.NetworkXNoPath:
                    pass
            self.min_dists_for_all_nodes[i] = min_dists

    def get_new_pos(self, pos: tuple, delta: tuple) -> tuple:
        new_pos = add(pos, delta)
        return new_pos if self.grid.has_edge(pos, new_pos) else pos

    def get_new_robot_positions(self, positions: tuple, delta: tuple):
        return tuple(self.get_new_pos(pos, delta) for pos in positions)

    def get_min_dist_broadcast_mode(self) -> int:
        h = []
        start = self.robot_positions
        best = {start: 0}
        heapq.heappush(h, (max(self.min_dists(start)), 0, start))

        while h:
            priority, steps, pos = heapq.heappop(h)
            if steps > best[pos]:
                continue
            if pos == self.shelters:
                print(f'Found a solution {steps}')
                return steps

            for delta in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
                new_positions = self.get_new_robot_positions(pos, delta)
                if steps + 1 < best.get(new_positions, float('inf')):
                    best[new_positions] = steps + 1
                    priority = steps + 1 + max(self.min_dists(new_positions))
                    heapq.heappush(h, (priority, steps + 1, new_positions))
        raise ValueError('Path not found')

if __name__ == '__main__':
    filename = 'input/Day10.txt'
    data = read_file(filename)

    rs = []
    while "" in data:
        rs.append(data[:data.index("")])
        data = data[data.index("") + 1:]
    rs.append(data)

    regions = [Region(r) for r in rs]

    print(f'The answer to Part 1 is '
          f'{np.prod([sum(r.min_dists(r.robot_positions)) for r in regions])}')

    print(f'The answer to Part 2 is '
          f'{np.prod([r.get_min_dist_broadcast_mode() for r in regions])}')
