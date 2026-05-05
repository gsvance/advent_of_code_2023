import itertools as it
import math
from pathlib import Path
import sys


def parse_node(line):
    name, left_right = line.strip().split(" = ")
    left, right = left_right.lstrip("(").rstrip(")").split(", ")
    return name, {"L": left, "R": right}


START_NODE = "AAA"
END_NODE = "ZZZ"


def count_steps(instructions, nodes):
    instruction_queue = it.cycle(instructions)
    num_steps = 0
    current_node = START_NODE
    while current_node != END_NODE:
        num_steps += 1
        instruction = next(instruction_queue)
        current_node = nodes[current_node][instruction]
    return num_steps


def is_a_start_node(node):
    return node.endswith("A")


def is_an_end_node(node):
    return node.endswith("Z")


def count_ghost_steps(instructions, nodes):
    start_nodes = [node for node in nodes if is_a_start_node(node)]
    periods = []
    for start_node in start_nodes:
        instruction_queue = it.cycle(instructions)
        num_steps = 0
        current_node = start_node
        while not is_an_end_node(current_node):
            num_steps += 1
            instruction = next(instruction_queue)
            current_node = nodes[current_node][instruction]
        periods.append(num_steps)
    big_period = 1
    while len(periods) > 0:
        big_period = math.lcm(big_period, periods.pop())
    return big_period


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        instructions_line, node_lines = f.read().strip().split("\n\n")
    instructions = instructions_line.strip()
    nodes = dict(
        parse_node(node_line) for node_line in node_lines.strip().split("\n")
    )

    if Path(file_name).stem != "example_3":
        print("part 1:", count_steps(instructions, nodes))
    else:
        print("part 1:", "---")

    print("part 2:", count_ghost_steps(instructions, nodes))


if __name__ == "__main__":
    main(sys.argv[1])
