from pathlib import Path
import sys


class Image:

    def __init__(self, string):
        rows = []
        for line in string.strip().split("\n"):
            rows.append(list(line))
        self.n_rows = len(rows)
        row_lengths = set(len(row) for row in rows)
        assert len(row_lengths) == 1
        self.n_cols = row_lengths.pop()
        self._scan_rows(rows)

    def _scan_rows(self, rows):
        self.galaxies = []
        self.empty_rows = set(range(self.n_rows))
        self.empty_cols = set(range(self.n_cols))
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                if rows[r][c] != "#":
                    continue
                self.galaxies.append((r, c))
                self.empty_rows.discard(r)
                self.empty_cols.discard(c)


def shortest_path_with_expansion(image, i, j, expansion=2):
    ri, ci = image.galaxies[i]
    rj, cj = image.galaxies[j]
    path_length = 0
    for r in range(min(ri, rj) + 1, max(ri, rj) + 1):
        if r in image.empty_rows:
            path_length += expansion
        else:
            path_length += 1
    for c in range(min(ci, cj) + 1, max(ci, cj) + 1):
        if c in image.empty_cols:
            path_length += expansion
        else:
            path_length += 1
    return path_length


LARGER_EXPANSION_AMOUNTS = {"example_1": 10, "example_2": 100, "input": 10**6}


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        image = Image(f.read())
    shortest_paths_sum = 0
    for i in range(len(image.galaxies) - 1):
        for j in range(i + 1, len(image.galaxies)):
            shortest_paths_sum += shortest_path_with_expansion(image, i, j)
    print("part 1:", shortest_paths_sum)

    expansion_amount = LARGER_EXPANSION_AMOUNTS[Path(file_name).stem]
    expanded_paths_sum = 0
    for i in range(len(image.galaxies) - 1):
        for j in range(i + 1, len(image.galaxies)):
            expanded_paths_sum += shortest_path_with_expansion(
                image, i, j, expansion=expansion_amount
            )
    print("part 2:", expanded_paths_sum)


if __name__ == "__main__":
    main(sys.argv[1])
