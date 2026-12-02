from utils import read_file

ORDERED = 'roygbvroygbv'
REORDERED = 'rvbgyo'

def count_steps(p: str) -> int:
    steps = distances['r'+p[0]]
    for ind in range(len(p[:-1])):
        steps += distances[p[ind]+p[ind+1]]
    return steps


if __name__ == '__main__':
    filename = 'input/Day2.txt'
    data = read_file(filename)
    program = data[0]

    distances = {}
    for letter1 in ORDERED[:6]:
        for letter2 in ORDERED[:6]:
            distances[letter1+letter2] = ORDERED[ORDERED.find(letter1)+1:].find(letter2) + 1

    print(f"The answer to part 1 is {count_steps(program)}")

    new_program = ''
    for letter in REORDERED:
        count = program.count(letter)
        for i in range(count):
            new_program += letter
    print(f"The answer to part 2 is {count_steps(new_program)}")
