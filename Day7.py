from utils import read_file
from typing import List, Union, Tuple, Dict
import numpy as np
from collections import Counter
from collections import defaultdict
from itertools import combinations
import math
import matplotlib.pyplot as plt

from scipy.linalg import null_space

UNKNOWN = (-99999, -99999)

def find_location(location: str) -> Tuple:

    inst_type, details = instructions[location][0]

    if inst_type == 'at':
        return details
    elif inst_type == 'between':
        loc1 = find_location(details[0])
        loc2 = find_location(details[1])
        return (loc1[0] + loc2[0])//2, (loc1[1] + loc2[1])//2
    else:
        loc2 = find_location(details[1])
        return details[0][0] + loc2[0], details[0][1] + loc2[1]

def process_data(data: List[str])->Dict:
    instructions = defaultdict(list)
    for line in data:
        location, rem = line.split(' is ')
        if 'at' in rem:
            instructions[location].append(('at', tuple([int(s.strip()) for s in rem.strip('at').split(',')])))
        elif 'between' in rem:
            instructions[location].append(('between', tuple(rem.strip('between ').split(' and '))))
        else:
            point, loc = rem.split(' from ')
            instructions[location].append(('from', (tuple([int(s) for s in point.split(',')]), loc)))
    return instructions


if __name__ == '__main__':
    filename = 'input/Day7.txt'
    data = read_file(filename)

    instructions = process_data(data)

    # print(f'The answer to Part 1 is {find_location('SHOVEL')}')

    num_eq = len(data)
    # Get a set of all unique locations
    locations = set()
    for loc, insts in instructions.items():
        locations.add(loc)
        for inst in insts:
            if inst[0] == 'between':
                locations.add(inst[1][0])
                locations.add(inst[1][1])
            elif inst[0] == 'from':
                locations.add(inst[1][1])

    location_indices = {loc:i for i, loc in enumerate(locations)}
    M = np.zeros((num_eq, len(location_indices)))
    rhs = np.zeros((num_eq, 2))


    eq_num = 0
    for k, v in instructions.items():
        ind = location_indices[k]
        for inst in v:
            if inst[0] == 'at':
                M[eq_num, ind] = 1
                rhs[eq_num] = inst[1]
            elif inst[0] == 'between':
                M[eq_num, ind] = -2
                ind1, ind2 = location_indices[inst[1][0]], location_indices[inst[1][1]]
                M[eq_num, ind1] = 1
                M[eq_num, ind2] = 1
            else:
                M[eq_num, ind] = 1
                ind2 = location_indices[inst[1][1]]
                M[eq_num, ind2] = -1
                rhs[eq_num] = inst[1][0]
            eq_num += 1
    solution, residuals, rank, _ = np.linalg.lstsq(M, rhs, rcond=None)
    print('h')

    N = null_space(M)  # every way the points could shift
    # without breaking any equation
    can_move = np.abs(N).max(axis=1) > 1e-9  # for each point: can it shift at all?

    determined = [n for n, i in col.items() if not can_move[i]]
    print('i')
    # # # Let's find out how many knowns we have and define those
    # knowns = {k: v[1] for k, v in results.items() if v != UNKNOWN}
    # unknowns = {k: v for k, v in instructions.items() if k not in knowns}
    # unknown_indices = {}
    # for i, unknown in enumerate(unknowns.keys()):
    #     unknown_indices[unknown] = i
    #
    # M = np.zeros((len(unknowns), len(unknowns)), dtype=int)
    # rhs = np.zeros()
    # print('f')
    # t = find_location('BWSHG')
    # results = {}
    # for loc in instructions.keys():
    #     results[loc] = find_location(loc)
    #
    # # # Let's try looking at just locations that are known
    # locations = {k: v for k, v in results.items() if v != UNKNOWN}
    # pairs = combinations(locations.keys(), 2)
    # # find slopes for all these combinations
    # slopes = {}
    # lines = Counter()
    # for pair in pairs:
    #     dy, dx = locations[pair[0]][1] - locations[pair[1]][1], \
    #         locations[pair[0]][0] - locations[pair[1]][0]
    #     if dy < 0:
    #         dy, dx = -1*dy, -1*dx
    #     gcd = math.gcd(dx, dy)
    #     dy, dx = (dy//gcd, dx//gcd)
    #     # Ignore vertical lines for now
    #     # Calculate intercept for this line
    #     if dx != 0:
    #         slopes[pair] = (dx, dy)
    #         intercept = -(dy/dx) * locations[pair[0]][0] + locations[pair[0]][1]
    #         lines[((dx, dy), intercept)] += 1
    #
    # print('h')
    # counts = Counter(slopes.values())
    # most_common_slopes = counts.most_common(100)
    # # Check if any of the top ones are perpendicular
    # perpendicular = []
    # for i, (slope1, _) in enumerate(most_common_slopes[:-1]):
    #     for (slope2, _) in most_common_slopes[i:]:
    #         if slope1[0] != 0 and slope2[0] != 0:
    #             if (slope2[1] * slope1[1]) / (slope2[0] * slope1[0]) == -1:
    #                 perpendicular.append((slope1, slope2))
    #
    # if len(perpendicular) >= 1:
    #     print(f'We have a pair of perpendicular lines')
    # elif len(perpendicular) == 0:
    #     raise ValueError(f'No perpendicular lines')
    # else:
    #     raise ValueError(f'Too many perpendicular lines')
    #
    # slope1 = perpendicular[0][0]
    # slope2 = perpendicular[0][1]
    #
    # pairs1 = {p for p, s in slopes.items() if s == slope1}
    # pairs2 = {p for p, s in slopes.items() if s == slope2}
    #
    print('h')
    # group1 = {k: v for k, v in instructions2.items() if v[1] < 14000}
    # group2 = {k: v for k, v in instructions2.items() if v[1] > 14000}
    # #
    for (x, y) in solution:
        plt.scatter(x, y, color='blue')

    plt.gca().set_aspect('equal')
    plt.show()

    # print('f')
    # print(f'The answer to Part 2 is {find_shovel_location('X')}')
