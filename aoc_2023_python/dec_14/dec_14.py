import sys


ROUND_ROCK = "O"
CUBE_ROCK = "#"
EMPTY_SPACE = "."


class Platform:

    def __init__(self, string):
        self.rows = []
        for line in string.strip().split("\n"):
            self.rows.append(list(line))
        self.n_rows = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols = row_lengths.pop()

    def within_bounds(self, r, c):
        return 0 <= r < self.n_rows and 0 <= c < self.n_cols

    def __getitem__(self, rc):
        r, c = rc
        if not self.within_bounds(r, c):
            raise IndexError(repr(rc))
        return self.rows[r][c]

    def __setitem__(self, rc, value):
        r, c = rc
        if not self.within_bounds(r, c):
            raise IndexError(repr(rc))
        self.rows[r][c] = value

    def roll_rock_north(self, r, c):
        if self[r, c] != ROUND_ROCK:
            return
        d = 0
        while r - d > 0 and self[r - d - 1, c] == EMPTY_SPACE:
            d += 1
        if d > 0:
            self[r, c] = EMPTY_SPACE
            self[r - d, c] = ROUND_ROCK

    def tilt_north(self):
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                self.roll_rock_north(r, c)

    def compute_total_load(self):
        total_load = 0
        for r in range(self.n_rows):
            load_r = self.n_rows - r
            for c in range(self.n_cols):
                if self[r, c] == ROUND_ROCK:
                    total_load += load_r
        return total_load

    def roll_rock_south(self, r, c):
        if self[r, c] != ROUND_ROCK:
            return
        d = 0
        while r + d < self.n_rows - 1 and self[r + d + 1, c] == EMPTY_SPACE:
            d += 1
        if d > 0:
            self[r, c] = EMPTY_SPACE
            self[r + d, c] = ROUND_ROCK

    def tilt_south(self):
        for r in reversed(range(self.n_rows)):
            for c in range(self.n_cols):
                self.roll_rock_south(r, c)

    def roll_rock_west(self, r, c):
        if self[r, c] != ROUND_ROCK:
            return
        d = 0
        while c - d > 0 and self[r, c - d - 1] == EMPTY_SPACE:
            d += 1
        if d > 0:
            self[r, c] = EMPTY_SPACE
            self[r, c - d] = ROUND_ROCK

    def tilt_west(self):
        for c in range(self.n_cols):
            for r in range(self.n_rows):
                self.roll_rock_west(r, c)

    def roll_rock_east(self, r, c):
        if self[r, c] != ROUND_ROCK:
            return
        d = 0
        while c + d < self.n_cols - 1 and self[r, c + d + 1] == EMPTY_SPACE:
            d += 1
        if d > 0:
            self[r, c] = EMPTY_SPACE
            self[r, c + d] = ROUND_ROCK

    def tilt_east(self):
        for c in reversed(range(self.n_cols)):
            for r in range(self.n_rows):
                self.roll_rock_east(r, c)

    def spin_cycle(self):
        self.tilt_north()
        self.tilt_west()
        self.tilt_south()
        self.tilt_east()

    def binary_encode(self):
        b = 0
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                b <<= 1
                if self[r, c] == ROUND_ROCK:
                    b |= 1
        return b

    def binary_decode(self, b):
        for r in reversed(range(self.n_rows)):
            for c in reversed(range(self.n_cols)):
                if b & 1 == 1:
                    assert self[r, c] != CUBE_ROCK
                    self[r, c] = ROUND_ROCK
                elif self[r, c] == ROUND_ROCK:
                    self[r, c] = EMPTY_SPACE
                b >>= 1


def detect_cycle(sequence):
    t, h = 1, 2
    while sequence[t] != sequence[h]:
        t, h = t + 1, h + 2
    start = 0
    t = 0
    while sequence[t] != sequence[h]:
        t, h = t + 1, h + 1
        start += 1
    length = 1
    h = t + 1
    while sequence[t] != sequence[h]:
        h += 1
        length += 1
    return start, length


def extrapolate_cycle(sequence, i):
    try:
        start, length = detect_cycle(sequence)
    except IndexError:
        start, length = None, None
    if start is None and length is None:
        raise ValueError("sequence too short to extrapolate cycle")
    k = (i - start) % length
    return sequence[start + k]


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        platform = Platform(f.read())
    platform.tilt_north()
    total_load = platform.compute_total_load()
    print("part 1:", total_load)

    with open(file_name, "r", encoding="ascii") as f:
        platform = Platform(f.read())
    trials = []
    trials.append(platform.binary_encode())
    num_trials = 500
    while len(trials) < num_trials:
        platform.spin_cycle()
        trials.append(platform.binary_encode())
    num_cycles = 1_000_000_000
    final_b = extrapolate_cycle(trials, num_cycles)
    platform.binary_decode(final_b)
    total_load_afterward = platform.compute_total_load()
    print("part 2:", total_load_afterward)


if __name__ == "__main__":
    main(sys.argv[1])
