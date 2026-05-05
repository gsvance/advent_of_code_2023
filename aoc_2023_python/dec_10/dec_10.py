from fractions import Fraction
import sys


START = "S"
CONNECTS_NORTH = set("|LJS")
CONNECTS_SOUTH = set("|7FS")
CONNECTS_EAST = set("-LFS")
CONNECTS_WEST = set("-J7S")


class Diagram:

    def __init__(self, string):
        self.rows = []
        for line in string.split("\n"):
            self.rows.append(list(line))
        self.n_rows = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols = row_lengths.pop()

    def __getitem__(self, xy):
        x, y = xy
        r = self.n_rows - 1 - y
        c = x
        if 0 <= r < self.n_rows and 0 <= c < self.n_cols:
            return self.rows[r][c]
        raise IndexError(f"position {xy!r} is out of bounds")

    def find_start(self):
        sx, sy = [], []
        for y in range(self.n_rows):
            for x in range(self.n_cols):
                if self[x, y] == START:
                    sx.append(x)
                    sy.append(y)
        assert len(sx) == 1 and len(sy) == 1
        return sx.pop(), sy.pop()

    def connects(self, x1, y1, x2, y2):
        dx = x2 - x1
        dy = y2 - y1
        assert abs(dx) + abs(dy) == 1
        try:
            p1, p2 = self[x1, y1], self[x2, y2]
        except IndexError:
            return False
        if dx == +1:
            return p1 in CONNECTS_EAST and p2 in CONNECTS_WEST
        if dx == -1:
            return p1 in CONNECTS_WEST and p2 in CONNECTS_EAST
        if dy == +1:
            return p1 in CONNECTS_NORTH and p2 in CONNECTS_SOUTH
        if dy == -1:
            return p1 in CONNECTS_SOUTH and p2 in CONNECTS_NORTH
        assert False


def circumnavigate(diagram):
    sx, sy = diagram.find_start()
    x, y = None, None
    for dx, dy in [(+1, 0), (-1, 0), (0, +1), (0, -1)]:
        if diagram.connects(sx, sy, sx + dx, sy + dy):
            x, y = sx + dx, sy + dy
            break
    assert x is not None and y is not None
    prev_x, prev_y = sx, sy
    n_steps = 1
    while (x, y) != (sx, sy):
        found_next_pipe = False
        for dx, dy in [(+1, 0), (-1, 0), (0, +1), (0, -1)]:
            if (x + dx, y + dy) == (prev_x, prev_y):
                continue
            if diagram.connects(x, y, x + dx, y + dy):
                prev_x, prev_y = x, y
                x, y = x + dx, y + dy
                n_steps += 1
                found_next_pipe = True
                break
        assert found_next_pipe
    return n_steps


def record_main_loop(diagram):
    records = set()
    sx, sy = diagram.find_start()
    x, y = None, None
    for dx, dy in [(+1, 0), (-1, 0), (0, +1), (0, -1)]:
        if diagram.connects(sx, sy, sx + dx, sy + dy):
            x, y = sx + dx, sy + dy
            records.add((x, y))
            break
    assert x is not None and y is not None
    prev_x, prev_y = sx, sy
    while (x, y) != (sx, sy):
        found_next_pipe = False
        for dx, dy in [(+1, 0), (-1, 0), (0, +1), (0, -1)]:
            if (x + dx, y + dy) == (prev_x, prev_y):
                continue
            if diagram.connects(x, y, x + dx, y + dy):
                prev_x, prev_y = x, y
                x, y = x + dx, y + dy
                records.add((x, y))
                found_next_pipe = True
                break
        assert found_next_pipe
    return records


def integer(frac):
    assert frac.denominator == 1
    return frac.numerator


H = Fraction("1/2")


def outer_grid_fill(diagram):
    main_loop = record_main_loop(diagram)
    outer_tiles = main_loop.copy()
    done, todo = set(), set()
    todo.add((-H, -H))
    while len(todo) > 0:
        grid_x, grid_y = todo.pop()
        for dx, dy in [(-H, -H), (-H, +H), (+H, -H), (+H, +H)]:
            x, y = integer(grid_x + dx), integer(grid_y + dy)
            try:
                diagram[x, y]
            except IndexError:
                pass
            else:
                outer_tiles.add((x, y))
        for dx, dy in [(-1, 0), (+1, 0), (0, -1), (0, +1)]:
            new_x, new_y = (grid_x + dx), (grid_y + dy)
            if (new_x, new_y) in done:
                continue
            if new_x < -1 or new_y < -1:
                continue
            if new_x > diagram.n_cols or new_y > diagram.n_rows:
                continue
            if dx != 0:
                x = integer(grid_x + dx * H)
                y1, y2 = integer(grid_y + H), integer(grid_y - H)
                if (x, y1) in main_loop and (x, y2) in main_loop:
                    if diagram.connects(x, y1, x, y2):
                        continue
            elif dy != 0:
                y = integer(grid_y + dy * H)
                x1, x2 = integer(grid_x + H), integer(grid_x - H)
                if (x1, y) in main_loop and (x2, y) in main_loop:
                    if diagram.connects(x1, y, x2, y):
                        continue
            todo.add((new_x, new_y))
        done.add((grid_x, grid_y))
    return outer_tiles


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        diagram = Diagram(f.read().strip())
    print("part 1:", circumnavigate(diagram) // 2)

    outer_tiles = outer_grid_fill(diagram)
    print("part 2:", diagram.n_rows * diagram.n_cols - len(outer_tiles))


if __name__ == "__main__":
    main(sys.argv[1])
