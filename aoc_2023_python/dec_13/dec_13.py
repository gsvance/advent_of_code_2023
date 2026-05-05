import sys


BINARY_MAP = {".": 0, "#": 1}


def binary_encode(chars):
    b = 0
    for c in chars:
        b = (b << 1) | BINARY_MAP[c]
    return b


def reflects_after(sequence, n, num_smudges=0):
    if not 0 < n < len(sequence):
        return True
    num_bit_diffs = 0
    i, j = n - 1, n
    while i >= 0 and j < len(sequence):
        num_bit_diffs += (sequence[i] ^ sequence[j]).bit_count()
        if num_bit_diffs > num_smudges:
            return False
        i, j = i - 1, j + 1
    return num_bit_diffs == num_smudges


class Pattern:

    def __init__(self, string):
        rows = []
        for line in string.strip().split("\n"):
            rows.append(list(line))
        n_rows = len(rows)
        row_lengths = set(len(row) for row in rows)
        assert len(row_lengths) == 1
        n_cols = row_lengths.pop()
        self.encoded_rows = []
        for r in range(n_rows):
            self.encoded_rows.append(binary_encode(rows[r]))
        self.encoded_cols = []
        for c in range(n_cols):
            self.encoded_cols.append(binary_encode(row[c] for row in rows))

    def find_vertical_reflection(self, num_smudges=0):
        for c in range(1, len(self.encoded_cols)):
            if reflects_after(self.encoded_cols, c, num_smudges):
                return c
        return 0

    def find_horizontal_reflection(self, num_smudges=0):
        for r in range(1, len(self.encoded_rows)):
            if reflects_after(self.encoded_rows, r, num_smudges):
                return r
        return 0


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        notes = f.read().strip()
    patterns = list(map(Pattern, notes.split("\n\n")))
    summarized = 0
    for pattern in patterns:
        n_cols = pattern.find_vertical_reflection()
        summarized += n_cols
        n_rows = pattern.find_horizontal_reflection()
        summarized += n_rows * 100
    print("part 1:", summarized)

    summarized_with_smudge = 0
    for pattern in patterns:
        n_cols = pattern.find_vertical_reflection(num_smudges=1)
        summarized_with_smudge += n_cols
        n_rows = pattern.find_horizontal_reflection(num_smudges=1)
        summarized_with_smudge += n_rows * 100
    print("part 2:", summarized_with_smudge)


if __name__ == "__main__":
    main(sys.argv[1])
