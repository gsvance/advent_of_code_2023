import sys


def is_digit(ch):
    return (ch is not None) and ch.isdigit()


def is_symbol(ch):
    return (ch is not None) and (not ch.isdigit()) and (ch != '.')


class Schematic:

    def __init__(self, string):
        self.rows = [[]]
        for ch in string:
            if ch == '\n':
                self.rows.append([])
            else:
                self.rows[-1].append(ch)
        if len(self.rows[-1]) == 0:
            self.rows.pop()
        self.n_rows = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols = list(row_lengths)[0]

    def get(self, r, c):
        if 0 <= r < self.n_rows and 0 <= c < self.n_cols:
            return self.rows[r][c]
        return None

    def iter_numbers(self):
        for r in range(self.n_rows):
            c = 0
            while c < self.n_cols:
                ch = self.get(r, c)
                if is_digit(ch):
                    digits, neighbors = self.extract_number(r, c)
                    c += len(digits)
                    yield digits, neighbors
                else:
                    c += 1

    def extract_number(self, r, c):
        n = 0
        digits = []
        while is_digit(ch := self.get(r, c + n)):
            digits.append(ch)
            n += 1
        assert len(digits) > 0
        neighbors = []
        neighbors.append((self.get(r, c - 1), r, c - 1))
        neighbors.append((self.get(r, c + len(digits)), r, c + len(digits)))
        for i in range(len(digits) + 2):
            neighbors.append((self.get(r - 1, c - 1 + i), r - 1, c - 1 + i))
            neighbors.append((self.get(r + 1, c - 1 + i), r + 1, c - 1 + i))
        return digits, neighbors


def main(file_name):
    with open(file_name, 'r', encoding='ascii') as f:
        schematic = Schematic(f.read())
    part_number_sum = 0
    for digits, neighbors in schematic.iter_numbers():
        has_symbol = any(is_symbol(n) for n, _r, _c in neighbors)
        if has_symbol:
            part_number = int("".join(digits))
            part_number_sum += part_number
    print('part 1:', part_number_sum)

    gears = {}
    for digits, neighbors in schematic.iter_numbers():
        for n, r, c in neighbors:
            if n != '*':
                continue
            if (r, c) not in gears:
                gears[r, c] = []
            gears[r, c].append(int("".join(digits)))
    gear_ratio_sum = 0
    for _gear, numbers in gears.items():
        if len(numbers) == 2:
            gear_ratio = numbers[0] * numbers[1]
            gear_ratio_sum += gear_ratio
    print('part 2:', gear_ratio_sum)


if __name__ == "__main__":
    main(sys.argv[1])
