from utils import read_file
import math

def find_step(c) -> int:
    return math.ceil(-.5 + math.sqrt(1-4*c)/2)

def find_pword(pword_start: int, pword_length: int)->str:
    pword = ''
    for pos in range(pword_start, pword_start+pword_length):

        while pos > len(seed):
            c = 2 * len(seed) - 2 * pos
            n = find_step(c)
            # Find out length of previous step then we know where we fall
            L = int(len(seed) + (n-1)*n/2)
            # So we know falls in the (pos - L) position of block n which means it came from 2*n-(pos-L)
            pos = int(2*n - (pos-L))

        pword += seed[pos-1]
    return pword

if __name__ == '__main__':
    filename = 'input/Day8.txt'
    data = read_file(filename)

    seed = data[0].split('Seed: ')[1]
    pword_start = int(data[1].split('Password start: ')[1])
    pword_length = int(data[2].split('Password length: ')[1])

    pword = find_pword(pword_start, pword_length)

    print(f'The answer to Part 1 is {pword}.')

    pword = find_pword(100000000000000 + pword_start, pword_length)

    print(f'The answer to Part 2 is {pword}.')
