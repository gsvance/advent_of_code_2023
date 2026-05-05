import sys


EMPTY_SPACE = "."
FORWARD_MIRROR = "/"
BACK_MIRROR = "\\"
PIPE_SPLITTER = "|"
DASH_SPLITTER = "-"


class Contraption:

    def __init__(self, string):
        self.rows = []
        for line in string.strip().split("\n"):
            self.rows.append(list(line))
        self.n_rows = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols = row_lengths.pop()
        self.active_beams = set()
        self.inactive_beams = set()

    def within_bounds(self, r, c):
        return 0 <= r < self.n_rows and 0 <= c < self.n_cols

    def __getitem__(self, rc):
        r, c = rc
        if not self.within_bounds(r, c):
            raise IndexError(repr(rc))
        return self.rows[r][c]

    def add_beam(self, r, c, dr=0, dc=0):
        assert (abs(dr) == 1) != (abs(dc) == 1)  # xor
        beam = (r, c, dr, dc)
        if beam in self.inactive_beams or beam in self.active_beams:
            return
        self.active_beams.add(beam)

    def bounce_all_beams(self):
        while len(self.active_beams) > 0:
            beam = self.active_beams.pop()
            self.inactive_beams.add(beam)
            r, c, dr, dc = beam
            r, c = r + dr, c + dc
            beam = (r, c, dr, dc)
            try:
                tile = self[r, c]
            except IndexError:
                continue  # beam out of bounds
            beam_1, beam_2 = interact(beam, tile)
            self.add_beam(*beam_1)
            if beam_2 is not None:
                self.add_beam(*beam_2)

    def count_energized_tiles(self):
        energized = set()
        for beam in self.inactive_beams:
            r, c, _dr, _dc = beam
            if self.within_bounds(r, c):
                energized.add((r, c))
        return len(energized)


def interact(beam, tile):
    r, c, dr, dc = beam
    if tile == EMPTY_SPACE:
        return beam, None
    if tile == FORWARD_MIRROR:
        if dr != 0:
            dr, dc = 0, -dr
        else:  # dc != 0
            dr, dc = -dc, 0
        return (r, c, dr, dc), None
    if tile == BACK_MIRROR:
        if dr != 0:
            dr, dc = 0, dr
        else:  # dc != 0
            dr, dc = dc, 0
        return (r, c, dr, dc), None
    if tile == PIPE_SPLITTER:
        if dr != 0:
            return beam, None
        return (r, c, -1, 0), (r, c, +1, 0)  # dc != 0
    if tile == DASH_SPLITTER:
        if dc != 0:
            return beam, None
        return (r, c, 0, -1), (r, c, 0, +1)  # dr != 0
    assert False, f"{beam!r} {tile!r}"


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        contraption = Contraption(f.read())
    contraption.add_beam(0, -1, dc=+1)
    contraption.bounce_all_beams()
    num_energized_tiles = contraption.count_energized_tiles()
    print("part 1:", num_energized_tiles)

    with open(file_name, "r", encoding="ascii") as f:
        contraption_string = f.read()
    contraption = Contraption(contraption_string)
    n_rows, n_cols = contraption.n_rows, contraption.n_cols
    most_energized_tiles = 0
    for r in range(n_rows):
        contraption = Contraption(contraption_string)
        contraption.add_beam(r, -1, dc=+1)
        contraption.bounce_all_beams()
        most_energized_tiles = max(
            most_energized_tiles, contraption.count_energized_tiles()
        )
        contraption = Contraption(contraption_string)
        contraption.add_beam(r, n_cols, dc=-1)
        contraption.bounce_all_beams()
        most_energized_tiles = max(
            most_energized_tiles, contraption.count_energized_tiles()
        )
    for c in range(n_cols):
        contraption = Contraption(contraption_string)
        contraption.add_beam(-1, c, dr=+1)
        contraption.bounce_all_beams()
        most_energized_tiles = max(
            most_energized_tiles, contraption.count_energized_tiles()
        )
        contraption = Contraption(contraption_string)
        contraption.add_beam(n_rows, c, dr=-1)
        contraption.bounce_all_beams()
        most_energized_tiles = max(
            most_energized_tiles, contraption.count_energized_tiles()
        )
    print("part 2:", most_energized_tiles)


if __name__ == "__main__":
    main(sys.argv[1])
