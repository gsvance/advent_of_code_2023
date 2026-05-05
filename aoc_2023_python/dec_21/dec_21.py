from collections.abc import Iterator
from pathlib import Path
import sys
from typing import Final, NamedTuple

import scipy.optimize as spo


class Point(NamedTuple):
    r: int
    c: int


def move_point(point: Point, dr: int = 0, dc: int = 0) -> Point:
    return Point(r=point.r + dr, c=point.c + dc)


def iter_neighbors(point: Point) -> Iterator[Point]:
    yield move_point(point, dr=-1)
    yield move_point(point, dr=+1)
    yield move_point(point, dc=-1)
    yield move_point(point, dc=+1)


STARTING_POSITION: Final[str] = "S"
GARDEN_PLOT: Final[str] = "."
ROCK: Final[str] = "#"


class GardenMap:

    def __init__(self, string: str) -> None:
        self.rows: list[list[str]] = []
        for line in string.strip().split("\n"):
            self.rows.append(list(line.strip()))
        self.n_rows: int = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols: int = row_lengths.pop()

    def get(self, point: Point) -> str | None:
        if not 0 <= point.r < self.n_rows:
            return None
        if not 0 <= point.c < self.n_cols:
            return None
        return self.rows[point.r][point.c]

    def find_starting_position(self) -> Point:
        candidates: set[Point] = set()
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                point = Point(r=r, c=c)
                if self.get(point) == STARTING_POSITION:
                    candidates.add(point)
        assert len(candidates) == 1
        return candidates.pop()

    def count_reachable_plots(self, num_steps: int) -> int:
        active_elves: set[Point] = set()
        active_elves.add(self.find_starting_position())

        if num_steps % 2 == 1:
            start_elf = active_elves.pop()
            for neighbor_elf in iter_neighbors(start_elf):
                if self.get(neighbor_elf) in (GARDEN_PLOT, STARTING_POSITION):
                    active_elves.add(neighbor_elf)
            step_start = 1
        else:
            step_start = 0

        stale_elves: set[Point] = set()
        tally = 0

        for _two_step in range(step_start, num_steps, 2):

            next_active_elves: set[Point] = set()

            for active_elf in active_elves:
                for neighbor_elf in iter_neighbors(active_elf):
                    if (
                        self.get(neighbor_elf)
                        not in (GARDEN_PLOT, STARTING_POSITION)
                    ):
                        continue
                    for neighbor_two_elf in iter_neighbors(neighbor_elf):
                        if (
                            neighbor_two_elf in stale_elves
                            or neighbor_two_elf in active_elves
                        ):
                            continue
                        if (
                            self.get(neighbor_two_elf)
                            in (GARDEN_PLOT, STARTING_POSITION)
                        ):
                            next_active_elves.add(neighbor_two_elf)

            tally += len(stale_elves)
            stale_elves, active_elves = active_elves, next_active_elves

        return len(active_elves) + len(stale_elves) + tally


class InfiniteGardenMap(GardenMap):

    def get(self, point: Point) -> str | None:
        wrapped_r = point.r % self.n_rows
        wrapped_c = point.c % self.n_cols
        wrapped_point = Point(r=wrapped_r, c=wrapped_c)
        return super().get(wrapped_point)


def quadratic(x: float, a: float, b: float, c: float) -> float:
    return a * x**2 + b * x + c


STEPS_VALUES: Final[dict[str, int]] = {"example_1": 6, "input": 64}

BIG_STEPS_VALUES: Final[dict[str, int]] = {
    "example_1": 5_000, "input": 26_501_365
}


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        garden_map = GardenMap(f.read())
    num_steps = STEPS_VALUES[Path(file_name).stem]
    num_reachable_plots = garden_map.count_reachable_plots(num_steps)
    print("part 1:", num_reachable_plots)

    del garden_map
    with open(file_name, "r", encoding="ascii") as f:
        infinite_garden_map = InfiniteGardenMap(f.read())
    big_num_steps = BIG_STEPS_VALUES[Path(file_name).stem]
    assert infinite_garden_map.n_rows == infinite_garden_map.n_cols
    num_steps_modulus = big_num_steps % infinite_garden_map.n_rows
    fit_x_data, fit_y_data = [], []
    for i in range(3, 7):
        x = num_steps_modulus + i * infinite_garden_map.n_rows
        y = infinite_garden_map.count_reachable_plots(x)
        fit_x_data.append(x)
        fit_y_data.append(y)
    guesses = [0.5, 1.0, 1.0]
    result = spo.curve_fit(quadratic, fit_x_data, fit_y_data, guesses)
    big_num_reachable_plots = round(quadratic(big_num_steps, *(result[0])))
    print("part 2:", big_num_reachable_plots)


if __name__ == "__main__":
    main(sys.argv[1])
