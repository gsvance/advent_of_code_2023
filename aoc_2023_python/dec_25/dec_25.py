from collections.abc import Iterator
from dataclasses import dataclass
import heapq
import random
import sys
import time
from typing import Final


@dataclass(order=True, frozen=True, match_args=False, slots=True)
class PriorityQueueItem:
    priority: int
    data: str


class PriorityQueue:

    def __init__(self) -> None:
        self.heap: list[PriorityQueueItem] = []

    def is_empty(self) -> bool:
        return not bool(self.heap)

    def add_with_priority(self, data: str, priority: int) -> None:
        item = PriorityQueueItem(priority=priority, data=data)
        heapq.heappush(self.heap, item)

    def extract_min(self) -> str:
        item = heapq.heappop(self.heap)
        return item.data


HUGE: Final[int] = 2**63 - 1


class WiringDiagram:

    def __init__(self, wiring_diagram_string: str) -> None:
        self.wires: dict[str, set[str]] = {}

        for line in wiring_diagram_string.strip().splitlines():
            name, connected_names = line.strip().split(": ")
            self.add_component(name.strip())
            for connected_name in connected_names.strip().split():
                self.add_wire(name.strip(), connected_name.strip())

    def add_component(self, name: str) -> None:
        if name not in self.wires:
            self.wires[name] = set()

    def add_wire(self, name_1: str, name_2: str) -> None:
        assert name_1 != name_2
        self.add_component(name_1)
        self.add_component(name_2)
        self.wires[name_1].add(name_2)
        self.wires[name_2].add(name_1)

    def del_wire(self, name_1: str, name_2: str) -> None:
        assert name_1 != name_2
        try:
            self.wires[name_1].discard(name_2)
        except KeyError:
            pass
        try:
            self.wires[name_2].discard(name_1)
        except KeyError:
            pass

    def iter_components(self) -> Iterator[str]:
        yield from self.wires.keys()

    def iter_wires(self) -> Iterator[tuple[str, str]]:
        for name, connected_names in self.wires.items():
            for connected_name in connected_names:
                if name < connected_name:
                    yield (name, connected_name)

    def iter_connected_components(
        self, name: str, *, max_steps: int = 1,
    ) -> Iterator[str]:
        assert max_steps >= 1
        connected_components: set[str] = {name}
        for _ in range(max_steps):
            more_components: set[str] = set()
            for some_name in connected_components:
                more_components.update(self.wires[some_name])
            connected_components.update(more_components)
        connected_components.remove(name)
        yield from connected_components

    def shortest_path(self, name_1: str, name_2: str) -> list[str]:
        queue = PriorityQueue()
        queue.add_with_priority(name_1, 0)
        distance: dict[str, int] = {name_1: 0}
        visited: set[str] = set()
        came_from: dict[str, str] = {}

        broke_from_loop = False
        while not queue.is_empty():

            current = queue.extract_min()
            if current in visited:
                continue
            if current == name_2:
                broke_from_loop = True
                break
            visited.add(current)

            for connected_name in self.iter_connected_components(current):
                if connected_name in visited:
                    continue
                new_distance = distance[current] + 1
                if new_distance < distance.get(connected_name, HUGE):
                    distance[connected_name] = new_distance
                    queue.add_with_priority(connected_name, new_distance)
                    came_from[connected_name] = current

        if not broke_from_loop:
            raise RuntimeError(f"no path found from {name_1!r} to {name_2!r}")

        current, path = name_2, [name_2]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        return path[::-1]

    def group_size(self, name: str) -> int:
        frontier = {name}
        visited: set[str] = set()

        while len(frontier) > 0:
            current = frontier.pop()
            visited.add(current)
            for connected_name in self.iter_connected_components(current):
                if connected_name not in visited:
                    frontier.add(connected_name)

        return len(visited)


SAMPLING_TIME: Final[float] = 0.33  # seconds


def find_most_used_wire_with_statistics(
    wiring_diagram: WiringDiagram,
) -> tuple[str, str]:
    components = list(wiring_diagram.iter_components())
    wire_use_stats: dict[tuple[str, str], int] = {}

    start_time = time.perf_counter()
    while time.perf_counter() - start_time < SAMPLING_TIME:
        component_1, component_2 = random.sample(components, k=2)
        path = wiring_diagram.shortest_path(component_1, component_2)
        for k in range(0, len(path) - 1):
            if path[k] < path[k + 1]:
                wire = (path[k], path[k + 1])
            else:
                wire = (path[k + 1], path[k])
            wire_use_stats[wire] = wire_use_stats.get(wire, 0) + 1

    most_used_wire = max(
        wire_use_stats.keys(), key=lambda wire: wire_use_stats[wire],
    )
    return most_used_wire


NUM_DISCONNECTS: Final[int] = 3


def main(file_name: str) -> None:
    random_algorithm_worked = False
    while not random_algorithm_worked:
        with open(file_name, "r", encoding="ascii") as f:
            wiring_diagram = WiringDiagram(f.read())
        total_size = len(list(wiring_diagram.iter_components()))
        remove_this_wire: tuple[str, str] | None = None
        for _ in range(NUM_DISCONNECTS):
            remove_this_wire = find_most_used_wire_with_statistics(
                wiring_diagram
            )
            wiring_diagram.del_wire(*remove_this_wire)
        assert remove_this_wire is not None
        component_1, component_2 = remove_this_wire
        group_1_size = wiring_diagram.group_size(component_1)
        group_2_size = wiring_diagram.group_size(component_2)
        if group_1_size + group_2_size == total_size:
            group_size_product = group_1_size * group_2_size
            print("part 1:", group_size_product)
            random_algorithm_worked = True

    print("part 2:", "*")


if __name__ == "__main__":
    main(sys.argv[1])
