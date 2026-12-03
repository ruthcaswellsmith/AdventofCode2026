from utils import read_file

if __name__ == '__main__':
    filename = 'input/Day3.txt'
    data = read_file(filename)
    max_x, max_y = len(data), len(data[0])

    trees = {}
    for i in range(max_x):
        for j in range(max_y):
            if data[i][j] == '#':
                trees[(i, j)] = 0

    # Count non-rotated squares
    for (x, y) in trees:
        for delta in range(1, min(max_x -x + 1, max_y -y) + 1):
            if (x + delta, y) in trees and (x, y + delta) in trees and \
                    (x + delta, y + delta) in trees:
                trees[(x, y)] += 1

    print(f"The answer to part 1 is {sum(trees.values())}")

    # Count rotated squares
    for (x, y) in trees:
        for j in range(1, max(max_x - x, x) + 1):
            for i in range(1, max(max_y - y, y) + 1):
                if (x + i, y + j) in trees and (x + j, y - i) in trees and \
                        (x + i + j, y - i + j) in trees:
                    trees[(x, y)] += 1

    print(f"The answer to part 2 is {sum(trees.values())}")
    