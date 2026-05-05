from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import sys
from typing import Final, Self

import sympy as sp


@dataclass(frozen=True, match_args=False, slots=True)
class Vector:
    x: int | Fraction
    y: int | Fraction
    z: int | Fraction

    @classmethod
    def parse(cls, coordinates_string: str) -> Self:
        x, y, z = map(int, coordinates_string.strip().split(", "))
        return cls(x, y, z)

    def __add__(self, other: Self) -> Self:
        return self.__class__(
            self.x + other.x, self.y + other.y, self.z + other.z
        )

    def __rmul__(self, other: int | Fraction) -> Self:
        return self.__class__(other * self.x, other * self.y, other * self.z)


@dataclass(frozen=True, match_args=False, kw_only=True, slots=True)
class Hailstone:
    p: Vector
    v: Vector

    @classmethod
    def parse(cls, hailstone_string: str) -> Self:
        position, velocity = map(
            Vector.parse, hailstone_string.strip().split(" @ ")
        )
        return cls(p=position, v=velocity)


def parse_hailstones(hailstones_string: str) -> list[Hailstone]:
    return list(map(Hailstone.parse, hailstones_string.strip().splitlines()))


def solve_for_xy_intersection(
    hailstone_1: Hailstone, hailstone_2: Hailstone,
) -> tuple[Fraction, Fraction] | None:
    v_1, v_2 = hailstone_1.v, hailstone_2.v
    det = v_2.x * v_1.y - v_1.x * v_2.y
    if det == 0:
        return None
    p_1, p_2 = hailstone_1.p, hailstone_2.p
    t_1 = Fraction(-v_2.y * (p_2.x - p_1.x) + v_2.x * (p_2.y - p_1.y), det)
    t_2 = Fraction(-v_1.y * (p_2.x - p_1.x) + v_1.x * (p_2.y - p_1.y), det)
    return t_1, t_2


def count_intersections_in_xy_test_area(
    hailstones: list[Hailstone], test_area_min: Vector, test_area_max: Vector,
) -> int:
    num_intersections = 0
    for i in range(0, len(hailstones) - 1):
        for j in range(i + 1, len(hailstones)):
            times = solve_for_xy_intersection(hailstones[i], hailstones[j])
            if times is None:
                continue  # Hailstones on parallel paths
            t_i, t_j = times
            if t_i < 0 or t_j < 0:
                continue  # Crossing in the past for at least one hailstone
            q_i = hailstones[i].p + t_i * hailstones[i].v
            q_j = hailstones[j].p + t_j * hailstones[j].v
            assert q_j.x == q_i.x and q_j.y == q_i.y
            if not test_area_min.x <= q_i.x <= test_area_max.x:
                continue  # Outside test area in x
            if not test_area_min.y <= q_i.y <= test_area_max.y:
                continue  # Outside test area in y
            num_intersections += 1
    return num_intersections


def convert_to_int_carefully(x) -> int:
    i = int(x)
    assert i == x
    return i


def solve_for_rock_position(hailstones: list[Hailstone]) -> Vector:
    rock_px = sp.Symbol("px", integer=True)
    rock_py = sp.Symbol("py", integer=True)
    rock_pz = sp.Symbol("pz", integer=True)
    rock_vx = sp.Symbol("vx", integer=True)
    rock_vy = sp.Symbol("vy", integer=True)
    rock_vz = sp.Symbol("vz", integer=True)
    unknowns = [rock_px, rock_py, rock_pz, rock_vx, rock_vy, rock_vz]
    system = []
    for i, hailstone in enumerate(hailstones):
        t_i = sp.Symbol(f"t_{i}", nonnegative=True, rational=True)
        unknowns.append(t_i)
        x_equation = sp.Eq(
            rock_px + t_i * rock_vx,  # type: ignore
            hailstone.p.x + t_i * hailstone.v.x  # type: ignore
        )
        y_equation = sp.Eq(
            rock_py + t_i * rock_vy,  # type: ignore
            hailstone.p.y + t_i * hailstone.v.y,  # type: ignore
        )
        z_equation = sp.Eq(
            rock_pz + t_i * rock_vz,  # type: ignore
            hailstone.p.z + t_i * hailstone.v.z,  # type: ignore
        )
        system.extend([x_equation, y_equation, z_equation])
        if len(system) > len(unknowns) + 10:
            break  # We now have more than enough equations
    solutions_list = sp.solve(system, unknowns, dict=True)
    assert len(solutions_list) == 1
    solution = solutions_list.pop()
    return Vector(
        convert_to_int_carefully(solution[rock_px]),
        convert_to_int_carefully(solution[rock_py]),
        convert_to_int_carefully(solution[rock_pz]),
    )


LEAST_XY_VALUES: Final[dict[str, int]] = {
    "example_1": 7, "input": 200_000_000_000_000,
}
MOST_XY_VALUES: Final[dict[str, int]] = {
    "example_1": 27, "input": 400_000_000_000_000,
}


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        hailstones = parse_hailstones(f.read())
    least_xy = LEAST_XY_VALUES[Path(file_name).stem]
    most_xy = MOST_XY_VALUES[Path(file_name).stem]
    xy_test_area_min = Vector(least_xy, least_xy, 0)
    xy_test_area_max = Vector(most_xy, most_xy, 0)
    num_intersections_in_xy_test_area = count_intersections_in_xy_test_area(
        hailstones, xy_test_area_min, xy_test_area_max,
    )
    print("part 1:", num_intersections_in_xy_test_area)

    rock_p = solve_for_rock_position(hailstones)
    print("part 2:", rock_p.x + rock_p.y + rock_p.z)


if __name__ == "__main__":
    main(sys.argv[1])
