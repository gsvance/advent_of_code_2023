from collections.abc import Iterator
from dataclasses import dataclass
import sys
from typing import Final, Self


@dataclass(frozen=True, match_args=False, kw_only=True, slots=True)
class Vector:
    x: int = 0
    y: int = 0
    z: int = 0

    @classmethod
    def parse(cls, coords_string: str) -> Self:
        x, y, z = map(int, coords_string.strip().split(","))
        return cls(x=x, y=y, z=z)

    def __add__(self, other: Self) -> Self:
        return self.__class__(
            x=self.x + other.x, y=self.y + other.y, z=self.z + other.z
        )


@dataclass(match_args=False, slots=True)
class Brick:
    end_1: Vector
    end_2: Vector

    def __post_init__(self) -> None:
        assert (
            sum([self.extends_in_x, self.extends_in_y, self.extends_in_z])
            in (1, 0)
        )

    @classmethod
    def parse(cls, brick_string: str) -> Self:
        end_1, end_2 = map(Vector.parse, brick_string.strip().split("~"))
        return cls(end_1, end_2)

    @property
    def extends_in_x(self) -> bool:
        return self.end_1.x != self.end_2.x

    @property
    def extends_in_y(self) -> bool:
        return self.end_1.y != self.end_2.y

    @property
    def extends_in_z(self) -> bool:
        return self.end_1.z != self.end_2.z

    @property
    def x_min(self) -> int:
        return min(self.end_1.x, self.end_2.x)

    @property
    def x_max(self) -> int:
        return max(self.end_1.x, self.end_2.x)

    @property
    def y_min(self) -> int:
        return min(self.end_1.y, self.end_2.y)

    @property
    def y_max(self) -> int:
        return max(self.end_1.y, self.end_2.y)

    @property
    def z_min(self) -> int:
        return min(self.end_1.z, self.end_2.z)

    @property
    def z_max(self) -> int:
        return max(self.end_1.z, self.end_2.z)

    def iter_points(self) -> Iterator[Vector]:
        if self.extends_in_x:
            return (
                Vector(x=self.x_min + i, y=self.end_1.y, z=self.end_1.z)
                for i in range(self.x_max - self.x_min + 1)
            )
        if self.extends_in_y:
            return (
                Vector(x=self.end_1.x, y=self.y_min + i, z=self.end_1.z)
                for i in range(self.y_max - self.y_min + 1)
            )
        if self.extends_in_z:
            return (
                Vector(x=self.end_1.x, y=self.end_1.y, z=self.z_min + i)
                for i in range(self.z_max - self.z_min + 1)
            )
        return iter([self.end_1])

    def move(self, *, dx: int = 0, dy: int = 0, dz: int = 0) -> None:
        delta = Vector(x=dx, y=dy, z=dz)
        self.end_1 += delta
        self.end_2 += delta


GROUND_Z: Final[int] = 0


def let_settle(bricks: list[Brick]) -> None:
    settled_points: set[Vector] = set()
    bricks.sort(key=lambda brick: brick.z_min)
    for brick in bricks:
        while brick.z_min - 1 > GROUND_Z:
            brick.move(dz=-1)
            if any(point in settled_points for point in brick.iter_points()):
                brick.move(dz=+1)
                break
        settled_points.update(brick.iter_points())
    bricks.sort(key=lambda brick: brick.z_min)


def tabulate_point_supporters(bricks: list[Brick]) -> dict[Vector, int]:
    point_supporters: dict[Vector, int] = {}
    for brick in bricks:
        brick.move(dz=+1)
        for point in brick.iter_points():
            assert point not in point_supporters
            point_supporters[point] = id(brick)
        brick.move(dz=-1)
    return point_supporters


def tabulate_brick_supporters(
    bricks: list[Brick], point_supporters: dict[Vector, int],
) -> dict[int, set[int]]:
    brick_supporters: dict[int, set[int]] = {}
    for brick in bricks:
        brick_supporters[id(brick)] = set()
        for point in brick.iter_points():
            point_supporter = point_supporters.get(point)
            if point_supporter is not None and point_supporter != id(brick):
                brick_supporters[id(brick)].add(point_supporter)
    return brick_supporters


def find_sole_supporters(brick_supporters: dict[int, set[int]]) -> set[int]:
    sole_supporters: set[int] = set()
    for supporter_set in brick_supporters.values():
        if len(supporter_set) == 1:
            sole_supporters.add(next(iter(supporter_set)))
    return sole_supporters


def count_sole_supporters(bricks: list[Brick]) -> int:
    point_supporters = tabulate_point_supporters(bricks)
    brick_supporters = tabulate_brick_supporters(bricks, point_supporters)
    sole_supporters = find_sole_supporters(brick_supporters)
    return len(sole_supporters)


def count_bricks_that_would_fall(bricks: list[Brick], brick_id: int) -> int:
    settled_points: set[Vector] = set()

    brick_index = 0
    while id(bricks[brick_index]) != brick_id:
        settled_points.update(bricks[brick_index].iter_points())
        brick_index += 1

    fall_count = 0
    for brick in bricks[brick_index+1:]:
        if brick.z_min - 1 == GROUND_Z:
            settled_points.update(brick.iter_points())
            continue
        brick.move(dz=-1)
        stable = any(point in settled_points for point in brick.iter_points())
        brick.move(dz=+1)
        fall_count += int(not stable)
        if stable:
            settled_points.update(brick.iter_points())
    return fall_count


def add_up_bricks_that_would_fall(bricks: list[Brick]) -> int:
    point_supporters = tabulate_point_supporters(bricks)
    brick_supporters = tabulate_brick_supporters(bricks, point_supporters)
    sole_supporters = find_sole_supporters(brick_supporters)

    sum_num_bricks_that_would_fall = 0
    for brick in bricks:
        if id(brick) in sole_supporters:
            sum_num_bricks_that_would_fall += (
                count_bricks_that_would_fall(bricks, id(brick))
            )
        else:
            sum_num_bricks_that_would_fall += 0

    return sum_num_bricks_that_would_fall


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        bricks = list(map(Brick.parse, f.read().strip().split("\n")))
    let_settle(bricks)
    num_sole_supporters = count_sole_supporters(bricks)
    num_can_be_safely_disintegrated = len(bricks) - num_sole_supporters
    print("part 1:", num_can_be_safely_disintegrated)

    sum_num_bricks_that_would_fall = add_up_bricks_that_would_fall(bricks)
    print("part 2:", sum_num_bricks_that_would_fall)


if __name__ == "__main__":
    main(sys.argv[1])
