from utils import read_file
import networkx as nx
from collections import defaultdict
from typing import List, Dict
from enum import Enum, auto
import numpy as np


if __name__ == '__main__':
    filename = 'input/Day10.txt'
    data = read_file(filename)

    rs = []
    while "" in data:
        rs.append(data[:data.index("")])
        data = data[data.index("") + 1:]
    rs.append(data)

    regions = []
    robots = defaultdict(list)
    for region_num, r in enumerate(rs):
        region = nx.grid_2d_graph(len(r), len(r[0]))
        nx.set_node_attributes(region, {n: False for n in region.nodes}, name='Shelter')

        # remove walls from the graph and identify robots and shelters
        for i in range(len(r)):
            for j in range(len(r[i])):
                if r[i][j] == '#':
                    region.remove_node((i, j))
                elif r[i][j] == '@':
                    robots[region_num].append((i, j))
                elif r[i][j] == 'S':
                    region.nodes[(i, j)]['Shelter'] = True
        regions.append(region)

    # Get distance from each robot to its shelter
    # (from looking at input, each robot can only reach its own shelter)
    dists = defaultdict(list)
    for region_num, region in enumerate(regions):
        shelters = [n for n, d in region.nodes(data=True) if d.get('Shelter')]
        for i, robot in enumerate(robots[region_num]):
            dists[region_num].append(nx.shortest_path_length(region, robot, shelters[i]))

    print(f'The answer to Part 1 is {np.prod([sum(v) for v in dists.values()])}')
