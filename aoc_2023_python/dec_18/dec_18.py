from collections import namedtuple
import sys


Vector = namedtuple("Vector", ["x", "y"])


RIGHT = Vector(x=+1, y=0)
LEFT = Vector(x=-1, y=0)
DOWN = Vector(x=0, y=-1)
UP = Vector(x=0, y=+1)
DIRECTION_VECTOR = {
    "R": RIGHT, "L": LEFT, "D": DOWN, "U": UP,
    "0": RIGHT, "1": DOWN, "2": LEFT, "3": UP,
}


def add(vector_a, vector_b):
    vector_sum = Vector(x=vector_a.x + vector_b.x, y=vector_a.y + vector_b.y)
    return vector_sum


def mul(vector, scalar):
    scaled_vector = Vector(x=vector.x * scalar, y=vector.y * scalar)
    return scaled_vector


Instruction = namedtuple("Instruction", ["direction", "meters"])


def parse_dig_plan(string):
    dig_plan = []
    for line in string.strip().split("\n"):
        stripped_line = line.strip()
        direction, meters, _color = stripped_line.split()
        instruction = Instruction(
            direction=DIRECTION_VECTOR[direction], meters=int(meters)
        )
        dig_plan.append(instruction)
    return dig_plan


def perimeter_length(perimeter):
    length = 0
    for i in range(len(perimeter) - 1):
        j = i + 1
        xi = perimeter[i].x
        yi = perimeter[i].y
        xj = perimeter[j].x
        yj = perimeter[j].y
        dx = abs(xi - xj)
        dy = abs(yi - yj)
        assert dx == 0 or dy == 0
        length += dx + dy
    return length


class Lagoon:

    def __init__(self, start):
        self.perimeter = [start]

    def dig(self, instruction):
        step = mul(instruction.direction, instruction.meters)
        self.perimeter.append(add(self.perimeter[-1], step))

    def total_volume(self):
        assert self.perimeter[0] == self.perimeter[-1]
        border_volume = perimeter_length(self.perimeter) // 2 + 1
        # https://en.wikipedia.org/wiki/Shoelace_formula#Trapezoid_formula
        trapezoid_formula_sum = 0
        for i in range(len(self.perimeter) - 1):
            j = i + 1
            xi = self.perimeter[i].x
            yi = self.perimeter[i].y
            xj = self.perimeter[j].x
            yj = self.perimeter[j].y
            trapezoid_formula_term = (yi + yj) * (xi - xj)
            trapezoid_formula_sum += trapezoid_formula_term
        interior_volume = abs(trapezoid_formula_sum) // 2
        return border_volume + interior_volume


def parse_swapped_dig_plan(string):
    swapped_dig_plan = []
    for line in string.strip().split("\n"):
        stripped_line = line.strip()
        _wrong_direction, _wrong_meters, wrong_color = stripped_line.split()
        hex_code = wrong_color.lstrip("(#").rstrip(")")
        assert len(hex_code) == 6
        correct_instruction = Instruction(
            meters=int(hex_code[:5], base=16),
            direction=DIRECTION_VECTOR[hex_code[5]],
        )
        swapped_dig_plan.append(correct_instruction)
    return swapped_dig_plan


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        dig_plan = parse_dig_plan(f.read())
    lagoon = Lagoon(start=Vector(x=0, y=0))
    for instruction in dig_plan:
        lagoon.dig(instruction)
    print("part 1:", lagoon.total_volume())

    with open(file_name, "r", encoding="ascii") as f:
        swapped_dig_plan = parse_swapped_dig_plan(f.read())
    corrected_lagoon = Lagoon(start=Vector(x=0, y=0))
    for correct_instruction in swapped_dig_plan:
        corrected_lagoon.dig(correct_instruction)
    print("part 2:", corrected_lagoon.total_volume())


if __name__ == "__main__":
    main(sys.argv[1])
