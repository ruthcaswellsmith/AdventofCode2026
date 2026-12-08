from utils import read_file
from typing import List, Tuple, Dict
import numpy as np
from collections import defaultdict
from scipy.linalg import null_space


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

    print(f'The answer to Part 1 is {find_location('SHOVEL')}')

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

    N = null_space(M)
    can_move = np.abs(N).max(axis=1) > 1e-9  # for each point: can it shift at all?

    determined = [n for n, i in location_indices.items() if not can_move[i]]
    if 'X' not in determined:
        raise ValueError('X not determined!')

    coords = tuple([round(s) for s in solution[location_indices['X']]])
    print(f'The answer to Part 2 is {coords}')
