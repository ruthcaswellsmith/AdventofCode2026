from utils import read_file
from typing import List, Dict
import networkx as nx

KNOWN_LIGHTS = {'1': (47+30j), '2': (29+59j), '3': (56+35j)}
UNKNOWN_LIGHT = '2026'

def traverse_edges(pos, edges):
    delta = 1
    for edge in edges.values():
        for l in edge[:-1]:     # Process up to but not including the next corner
            coords[l] = pos
            pos += delta
        lights.remove_nodes_from(edge[:-1])
        delta *= 1j

def get_transform(coords):
    lights = list(KNOWN_LIGHTS.keys())
    x1, x2, x3 = [coords[l] for l in lights]
    y1, y2, y3 = [KNOWN_LIGHTS[l] for l in lights]

    # let's try a rotation + shift
    a = (y2 - y1) / (x2 - x1)
    b = y1 - a * x1
    if a * x3 + b == y3:
        return lambda x: a * x + b

    # if that doesn't work try mirror, then rotate and shift
    a = (y2 - y1) / (x2 - x1).conjugate()
    b = y1 - a * x1.conjugate()
    if a * x3.conjugate() + b == y3:
        return lambda x: a * x.conjugate() + b

    raise ValueError("No rotation or reflection fits these points")

def get_lights_along_edges(corners) -> Dict:
    edges = list(zip(corners, corners[1:] + corners[:1]))
    return {e: nx.shortest_path(lights, e[0], e[1]) for e in edges}

def get_next_corners(corners: List[str])->Dict[str, str]:
    next_corners = {}
    for c in corners:
        n1, n2 = list(lights.neighbors(c))[:2]
        next_corners[c] = (lights[n1].keys() & lights[n2].keys() - {c}).pop()
    return next_corners

def get_ordered_corners() -> List[str]:
    corners = {l for l in lights if lights.degree(l) == 2}
    # Pick a corner to start from
    start = list(corners)[0]
    # First get size of our grid and determine what order we're going to traverse the edge
    dists = [(c, nx.shortest_path_length(lights, start, c)) for c in corners if c != start]
    size_of_grid = min([dist for _, dist in dists])
    opp_corner = {c for c, dist in dists if dist > size_of_grid}
    cont_corners = corners - opp_corner - {start}
    # Now make a list of corners which is ordered
    return [start, cont_corners.pop(), opp_corner.pop(), cont_corners.pop()]

if __name__ == '__main__':
    filename = 'input/Day6.txt'
    data = read_file(filename)

    # Build our graph
    lights = nx.Graph()
    for line in data:
        l1, rem = line.split('-')
        lights.add_edges_from((l1, b) for b in rem.split(','))

    # We're going to assign coordinates to each of the lights, working
    # our way along the outside edges.  As we go we drop these lights
    # from the graph, then move into the next inner square and repeat
    # until we have one light left

    # Let's get oriented!
    corners = get_ordered_corners()
    pos, coords = -1-1j, {}

    while len(lights.nodes()) > 1:
        # We've moved to an inner square so increase our position diagonally
        pos += 1+1j

        # Save corners of next inner square in the same orientation
        next_corners = get_next_corners(corners)

        # Now tranverse each outside edge
        edges = get_lights_along_edges(corners)
        traverse_edges(pos, edges)

        # Now let's move to next inner square
        corners = [next_corners[c] for c in corners]

    print(f'The answer to Part 1 is {list(lights.nodes)[0]}')

    # Transform our coordinate system
    transform = get_transform(coords)
    unknown_light_coords = transform(coords[UNKNOWN_LIGHT])
    print(f'The answer to Part 2 is {int(unknown_light_coords.real), int(unknown_light_coords.imag)}')



