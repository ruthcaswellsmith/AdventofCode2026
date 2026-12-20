from utils import read_file
import networkx as nx
from typing import List, Dict

SIDES = {'L', 'R', 'T', 'B'}
PAIRS = {('L', 'T'), ('L', 'R'), ('L', 'B'), ('T', 'R'), ('T','B'), ('R', 'B')}
SIZE = 19

def process_data(data: List[str]) -> Dict:
    rooms = {}
    while data:
        room = data[0].strip().split(' ')[1].strip('":')
        data = data[2:]
        rooms[room] = {}
        rooms[room]['recursive_map'] = data[:SIZE]
        data = data[SIZE+1:]
        rooms[room]['mundane_map'] = data[:SIZE]
        if data:
            data = data[SIZE+2:]
    return rooms

def get_level_0_costs(rooms: Dict) -> Dict:
    costs = {}
    for room in rooms.keys():
        data = rooms[room]['mundane_map']
        g = nx.grid_2d_graph(len(data), len(data[0]))
        for i in range(SIZE):
            for j in range(SIZE):
                if data[i][j] == '#':
                    g.remove_node((i, j))
        g.add_nodes_from(SIDES)
        g.add_edge('L', (SIZE//2, 0), weight = 0)
        g.add_edge('R', (SIZE//2, SIZE-1), weight = 0)
        g.add_edge('T', (0, SIZE//2), weight = 0)
        g.add_edge('B', (SIZE-1, SIZE//2), weight = 0)

        costs[room] = {0: get_costs(room, g)}

    return costs

def get_level_i_costs(rooms: Dict, costs: Dict, i: int) -> Dict:
    for room in rooms.keys():
        g = nx.Graph()

        data = rooms[room]['recursive_map']
        for row in range(SIZE):
            for col in range(SIZE):
                sub_room = data[row][col]
                for side in SIDES:
                    g.add_node(f"{row}-{col}-{side}")
                for p in PAIRS:
                    g.add_edge(f"{row}-{col}-{p[0]}", f"{row}-{col}-{p[1]}", weight=costs[sub_room][i - 1][p])
                if row > 0:
                    g.add_edge(f"{row}-{col}-T", f"{row - 1}-{col}-B", weight=1)
                if row < SIZE - 1:
                    g.add_edge(f"{row}-{col}-B", f"{row + 1}-{col}-T", weight=1)
                if col > 0:
                    g.add_edge(f"{row}-{col}-L", f"{row}-{col - 1}-R", weight=1)
                if row < SIZE - 1:
                    g.add_edge(f"{row}-{col}-R", f"{row}-{col + 1}-L", weight=1)

        g.add_nodes_from(SIDES)
        for row in range(SIZE):
            g.add_edge('L', f"{row}-0-L", weight=0)
            g.add_edge('R', f"{row}-{SIZE - 1}-R", weight=0)
        for col in range(SIZE):
            g.add_edge('T', f"0-{col}-T", weight=0)
            g.add_edge('B', f"{SIZE - 1}-{col}-B", weight=0)

        costs[room][i] = get_costs(room, g)

    return costs

def get_costs(room: str, g: nx.Graph) -> Dict:
    c = {}
    for p in PAIRS:
        try:
            c[p] = nx.shortest_path_length(g, p[0], p[1], weight='weight')
        except nx.exception.NetworkXNoPath:
            c[p] = float('inf')

    return c

if __name__ == '__main__':
    filename = 'input/Day12.txt'
    data = read_file(filename)

    rooms = process_data(data)

    costs = get_level_0_costs(rooms)

    for i in range(1, 10):
        costs = get_level_i_costs(rooms, costs, i)

    print(f'The answer to Part 1 is {costs['T'][9][('L', 'R')]}')
