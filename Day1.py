import numpy as np

from collections import defaultdict

from utils import read_file

if __name__ == '__main__':
    filename = 'input/Day1.txt'
    data = read_file(filename)

    counts = defaultdict(int)
    for val in data:
        counts[int(val)] += 1

    counts_sorted = sorted(counts.items(), key=lambda x: x[1], reverse=True)

    print(f"The answer to part 1 is {np.prod([x[0] for x in counts_sorted[0:3]])}")
    print(f"The answer to part 2 is {np.prod([x[0] for x in counts_sorted[-3:]])}")
