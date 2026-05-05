from collections.abc import Iterable, Iterator
from enum import Enum
import sys
from typing import NamedTuple, TypeAlias


class Point(NamedTuple):
    r: int
    c: int


def move_point(point: Point, *, dr: int = 0, dc: int = 0):
    return Point(r=point.r + dr, c=point.c + dc)


class Tile(Enum):
    PATH = "."
    FOREST = "#"
    SLOPE_UP = "^"
    SLOPE_RIGHT = ">"
    SLOPE_DOWN = "v"
    SLOPE_LEFT = "<"


class TrailMap:

    def __init__(self, trail_map_string: str) -> None:
        self.rows: list[list[Tile]] = []
        for line in trail_map_string.strip().splitlines():
            self.rows.append(list(map(Tile, line.strip())))
        self.n_rows: int = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols: int = row_lengths.pop()

    def __str__(self) -> str:
        lines: list[str] = []
        for row in self.rows:
            lines.append("".join(tile.value for tile in row))
        return "\n".join(lines)

    def __getitem__(self, point: Point) -> Tile:
        if not 0 <= point.r < self.n_rows:
            raise IndexError(f"row index {point.r} is out of range")
        if not 0 <= point.c < self.n_cols:
            raise IndexError(f"column index {point.c} is out of range")
        return self.rows[point.r][point.c]

    def __setitem__(self, point: Point, tile: Tile) -> None:
        if not 0 <= point.r < self.n_rows:
            raise IndexError(f"row index {point.r} is out of range")
        if not 0 <= point.c < self.n_cols:
            raise IndexError(f"column index {point.c} is out of range")
        self.rows[point.r][point.c] = tile

    def find_start_and_goal(self) -> tuple[Point, Point]:
        start_points: list[Point] = []
        for c in range(self.n_cols):
            point = Point(r=0, c=c)
            if self[point] == Tile.PATH:
                start_points.append(point)

        goal_points: list[Point] = []
        for c in range(self.n_cols):
            point = Point(r=self.n_rows - 1, c=c)
            if self[point] == Tile.PATH:
                goal_points.append(point)

        assert len(start_points) == len(goal_points) == 1
        return start_points.pop(), goal_points.pop()

    def iter_neighbors(self, point: Point) -> Iterator[Point]:
        match self[point]:
            case Tile.PATH:
                up = move_point(point, dr=-1)
                right = move_point(point, dc=+1)
                down = move_point(point, dr=+1)
                left = move_point(point, dc=-1)
                for dir_ in (up, right, down, left):
                    try:
                        tile = self[dir_]
                    except IndexError:
                        pass
                    else:
                        if tile != Tile.FOREST:
                            yield dir_
            case Tile.FOREST:
                raise ValueError(f"neighbors of forest tile at {point!r}")
            case Tile.SLOPE_UP:
                up = move_point(point, dr=-1)
                assert self[up] != Tile.FOREST
                yield up
            case Tile.SLOPE_RIGHT:
                right = move_point(point, dc=+1)
                assert self[right] != Tile.FOREST
                yield right
            case Tile.SLOPE_DOWN:
                down = move_point(point, dr=+1)
                assert self[down] != Tile.FOREST
                yield down
            case Tile.SLOPE_LEFT:
                left = move_point(point, dc=-1)
                assert self[left] != Tile.FOREST
                yield left
            case _:
                raise RuntimeError("unreachable")

    def replace_slopes_with_paths(self) -> None:
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                point = Point(r=r, c=c)
                match self[point]:
                    case Tile.PATH:
                        pass
                    case Tile.FOREST:
                        pass
                    case Tile.SLOPE_UP:
                        self[point] = Tile.PATH
                    case Tile.SLOPE_RIGHT:
                        self[point] = Tile.PATH
                    case Tile.SLOPE_DOWN:
                        self[point] = Tile.PATH
                    case Tile.SLOPE_LEFT:
                        self[point] = Tile.PATH
                    case _:
                        raise RuntimeError("unreachable")


TrailNode: TypeAlias = Point


class TrailGraph:

    def __init__(self, trail_map: TrailMap) -> None:
        self.adjacent: dict[TrailNode, dict[TrailNode, int]] = {}
        for r in range(trail_map.n_rows):
            for c in range(trail_map.n_cols):
                point = Point(r=r, c=c)
                if trail_map[point] == Tile.FOREST:
                    continue
                self.add_node(point)
                for neighbor in trail_map.iter_neighbors(point):
                    self.add_edge(point, neighbor)

    def add_node(self, node: TrailNode) -> None:
        if node not in self.adjacent:
            self.adjacent[node] = {}

    def add_edge(
        self, from_node: TrailNode, to_node: TrailNode, weight: int = 1,
    ) -> None:
        assert from_node != to_node
        assert weight > 0
        self.add_node(from_node)
        self.add_node(to_node)
        self.adjacent[from_node][to_node] = weight

    def del_edge(self, from_node: TrailNode, to_node: TrailNode) -> None:
        try:
            _ = self.adjacent[from_node].pop(to_node, None)
        except KeyError:
            pass

    def del_node(self, node: TrailNode) -> None:
        for other_node in self.adjacent:
            self.del_edge(other_node, node)
        _ = self.adjacent.pop(node, None)

    def _do_pruning_pass(self, dont_prune: frozenset[TrailNode]) -> None:
        initial_nodes = frozenset(node for node in self.adjacent)

        for maybe_prune in initial_nodes:
            if maybe_prune in dont_prune:
                continue  # Ignore nodes we aren't allowed to prune

            # Tabulate all other nodes that have outgoing or incoming edges
            outgoing = frozenset(node for node in self.adjacent[maybe_prune])
            incoming = frozenset(
                node for node, node_edges in self.adjacent.items()
                if maybe_prune in node_edges
            )

            # Prune this node if it has no ways in or no ways out
            if len(outgoing) == 0 or len(incoming) == 0:
                self.del_node(maybe_prune)

            # Prone this node if the only ways in or out are through the same
            # one other node
            elif len(outgoing) == 1 and outgoing == incoming:
                other_node = next(iter(outgoing))
                weight_1 = self.adjacent[maybe_prune][other_node]
                weight_2 = self.adjacent[other_node][maybe_prune]
                assert weight_1 == weight_2
                self.del_node(maybe_prune)

            # Prune this node if it's the only stop on a one-way route between
            # two other nodes, but make sure to keep the route as an edge
            elif len(outgoing) == len(incoming) == 1 and outgoing != incoming:
                node_1, node_2 = next(iter(incoming)), next(iter(outgoing))
                weight_1 = self.adjacent[node_1][maybe_prune]
                weight_2 = self.adjacent[maybe_prune][node_2]
                self.add_edge(node_1, node_2, weight_1 + weight_2)
                self.del_node(maybe_prune)

            # Prune this node if the situation is similar to the one-way route
            # case with a useless backtrack to node_1, but again keep the route
            # as an edge
            elif (
                len(outgoing) == 2 and len(incoming) == 1
                and incoming.issubset(outgoing)
            ):
                node_1 = next(iter(incoming))
                node_2 = next(iter(outgoing - incoming))
                weight_1 = self.adjacent[node_1][maybe_prune]
                weight_2 = self.adjacent[maybe_prune][node_2]
                weight_1r = self.adjacent[maybe_prune][node_1]
                assert weight_1 == weight_1r
                self.add_edge(node_1, node_2, weight_1 + weight_2)
                self.del_node(maybe_prune)

            # Prune this node if the situation is again similar to the one-way
            # route case with a useless backtrack from node_2, but once again
            # keep the route as an edge
            elif (
                len(outgoing) == 1 and len(incoming) == 2
                and outgoing.issubset(incoming)
            ):
                node_1 = next(iter(incoming - outgoing))
                node_2 = next(iter(outgoing))
                weight_1 = self.adjacent[node_1][maybe_prune]
                weight_2 = self.adjacent[maybe_prune][node_2]
                weight_2r = self.adjacent[node_2][maybe_prune]
                assert weight_2 == weight_2r
                self.add_edge(node_1, node_2, weight_1 + weight_2)
                self.del_node(maybe_prune)

            # Prune this node if it's the only stop on a fully two-way route
            # between two other nodes, but make sure to keep the route as an
            # edge once more
            elif (
                len(outgoing) == 2 and len(incoming) == 2
                and outgoing == incoming
            ):
                node_1, node_2 = iter(outgoing)
                weight_1 = self.adjacent[node_1][maybe_prune]
                weight_2 = self.adjacent[maybe_prune][node_2]
                weight_1r = self.adjacent[maybe_prune][node_1]
                weight_2r = self.adjacent[node_2][maybe_prune]
                assert weight_1 == weight_1r
                assert weight_2 == weight_2r
                self.add_edge(node_1, node_2, weight_1 + weight_2)
                self.add_edge(node_2, node_1, weight_2 + weight_1)
                self.del_node(maybe_prune)

    def prune(self, *, dont_prune: Iterable[TrailNode] | None = None) -> None:
        dont_prune = (
            frozenset() if dont_prune is None else frozenset(dont_prune)
        )
        previous_len_adjacent = -1
        while len(self.adjacent) != previous_len_adjacent:
            previous_len_adjacent = len(self.adjacent)
            self._do_pruning_pass(dont_prune)

    def iter_neighbors(
        self, node: TrailNode,
    ) -> Iterator[tuple[TrailNode, int]]:
        yield from self.adjacent[node].items()


def longest_hike_recursive(
    trail_graph: TrailGraph, current: Point, goal: Point, visited: set[Point],
) -> int:
    if current == goal:
        return 0
    visited.add(current)
    longest = -(10 ** 12)
    for neighbor, weight in trail_graph.iter_neighbors(current):
        if neighbor in visited:
            continue
        neighbor_longest = longest_hike_recursive(
            trail_graph, neighbor, goal, visited,
        )
        longest = max(longest, weight + neighbor_longest)
    visited.remove(current)
    return longest


def find_longest_hike_length(
    trail_graph: TrailGraph, start: Point, goal: Point,
) -> int:
    visited: set[Point] = set()
    return longest_hike_recursive(trail_graph, start, goal, visited)


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        trail_map = TrailMap(f.read())
    start, goal = trail_map.find_start_and_goal()
    trail_graph = TrailGraph(trail_map)
    trail_graph.prune(dont_prune={start, goal})
    longest_hike_length = find_longest_hike_length(trail_graph, start, goal)
    print("part 1:", longest_hike_length)

    trail_map.replace_slopes_with_paths()
    dry_trail_graph = TrailGraph(trail_map)
    dry_trail_graph.prune(dont_prune={start, goal})
    longest_dry_hike_length = find_longest_hike_length(
        dry_trail_graph, start, goal,
    )
    print("part 2:", longest_dry_hike_length)


if __name__ == "__main__":
    main(sys.argv[1])
