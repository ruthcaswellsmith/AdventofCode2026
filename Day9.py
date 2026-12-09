from utils import read_file

PRINT_TIMES = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13
}

def calculate_print_time(data)->int:

    print_time = 0
    for i, line in enumerate(data):
        for j, trace in enumerate(line):
            if trace not in ['.', '#']:
                print_time += PRINT_TIMES[trace]*(1 + i + 1000*j)
    return print_time

if __name__ == '__main__':
    filename = 'input/test.txt'
    data = read_file(filename)

    print(calculate_print_time(data))