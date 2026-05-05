from collections import namedtuple
import heapq
import itertools as it
import sys


MAX_STRAIGHT = 3
STRAIGHTS = list(range(MAX_STRAIGHT + 1))


Vector = namedtuple("Vector", ["r", "c"])


EAST = Vector(r=0, c=1)
WEST = Vector(r=0, c=-1)
SOUTH = Vector(r=1, c=0)
NORTH = Vector(r=-1, c=0)
DIRECTIONS = [EAST, WEST, SOUTH, NORTH]


def rotate_ccw(vector):
    return Vector(r=vector.c * -1, c=vector.r)


def rotate_cw(vector):
    return Vector(r=vector.c, c=vector.r * -1)


def add(vector_a, vector_b):
    return Vector(r=vector_a.r + vector_b.r, c=vector_a.c + vector_b.c)


CityNode = namedtuple("CityNode", ["position", "facing", "straight"])


class CityMap:

    def __init__(self, string):
        self.rows = []
        for line in string.strip().split("\n"):
            row = [int(block) for block in line.strip()]
            self.rows.append(row)
        self.n_rows = len(self.rows)
        row_lengths = set(len(row) for row in self.rows)
        assert len(row_lengths) == 1
        self.n_cols = row_lengths.pop()

    def __repr__(self):
        return repr(self.__dict__)

    def get(self, position):
        if 0 <= position.r < self.n_rows and 0 <= position.c < self.n_cols:
            return self.rows[position.r][position.c]
        return None

    def to_graph(self, ultra=False):
        graph = Graph()
        straights = STRAIGHTS if not ultra else range(MAX_STRAIGHT_ULTRA + 1)

        for r, c in it.product(range(self.n_rows), range(self.n_cols)):
            position = Vector(r=r, c=c)
            for facing, straight in it.product(DIRECTIONS, straights):
                vertex = CityNode(
                    position=position, facing=facing, straight=straight
                )
                graph.add_vertex(vertex)

        for r, c in it.product(range(self.n_rows), range(self.n_cols)):
            position = Vector(r=r, c=c)
            for facing, straight in it.product(DIRECTIONS, straights):
                from_vertex = CityNode(
                    position=position, facing=facing, straight=straight
                )

                straight_position = add(position, facing)
                straight_heat_loss = self.get(straight_position)
                if (
                    straight_heat_loss is not None
                    and (
                        (not ultra and straight < MAX_STRAIGHT)
                        or (ultra and straight < MAX_STRAIGHT_ULTRA)
                    )
                ):
                    to_vertex = CityNode(
                        position=straight_position, facing=facing,
                        straight=straight + 1
                    )
                    graph.add_edge(from_vertex, to_vertex, straight_heat_loss)

                left_facing = rotate_ccw(facing)
                left_position = add(position, left_facing)
                left_heat_loss = self.get(left_position)
                if (
                    left_heat_loss is not None
                    and (
                        (not ultra)
                        or (ultra and not 0 < straight < MIN_STRAIGHT_ULTRA)
                    )
                ):
                    to_vertex = CityNode(
                        position=left_position, facing=left_facing, straight=1
                    )
                    graph.add_edge(from_vertex, to_vertex, left_heat_loss)

                right_facing = rotate_cw(facing)
                right_position = add(position, right_facing)
                right_heat_loss = self.get(right_position)
                if (
                    right_heat_loss is not None
                    and (
                        (not ultra)
                        or (ultra and not 0 < straight < MIN_STRAIGHT_ULTRA)
                    )
                ):
                    to_vertex = CityNode(
                        position=right_position, facing=right_facing,
                        straight=1
                    )
                    graph.add_edge(from_vertex, to_vertex, right_heat_loss)

        return graph


class Graph:

    def __init__(self):
        self.edges_from = {}

    def __repr__(self):
        return repr(self.__dict__)

    def add_vertex(self, vertex):
        if vertex not in self.edges_from:
            self.edges_from[vertex] = {}

    def add_edge(self, from_vertex, to_vertex, weight):
        self.edges_from[from_vertex][to_vertex] = weight

    def iter_vertices(self):
        yield from self.edges_from.keys()

    def iter_neighbors(self, vertex):
        yield from self.edges_from[vertex].keys()

    def edge_weight(self, from_vertex, to_vertex):
        return self.edges_from[from_vertex][to_vertex]


QueueItem = namedtuple("QueueItem", ["priority", "data"])


class PriorityQueue:

    def __init__(self):
        self.heap = []

    def __repr__(self):
        return repr(self.__dict__)

    def is_empty(self):
        return not bool(self.heap)

    def add_with_priority(self, data, priority):
        item = QueueItem(priority=priority, data=data)
        heapq.heappush(self.heap, item)

    def extract_min(self):
        item = heapq.heappop(self.heap)
        return item.data


INF = float("inf")


def dijkstra_shortest_path(graph, source, dests):
    distance = {vertex: INF for vertex in graph.iter_vertices()}
    distance[source] = 0

    queue = PriorityQueue()
    queue.add_with_priority(source, priority=0)

    visited = set()

    while not queue.is_empty():

        vertex = queue.extract_min()
        if vertex in dests:
            return distance[vertex]
        visited.add(vertex)

        for neighbor in graph.iter_neighbors(vertex):
            if neighbor in visited:
                continue
            new_distance = (
                distance[vertex] + graph.edge_weight(vertex, neighbor)
            )
            if new_distance < distance[neighbor]:
                distance[neighbor] = new_distance
                queue.add_with_priority(neighbor, priority=new_distance)

    raise RuntimeError("dijkstra terminated without finding shortest path")


def find_minimum_heat_loss(city_map, start, end, initial_facing):
    overcomplicated_graph = city_map.to_graph()
    source = CityNode(position=start, facing=initial_facing, straight=0)
    dests = set()
    for facing, straight in it.product(DIRECTIONS, STRAIGHTS):
        dest = CityNode(position=end, facing=facing, straight=straight)
        dests.add(dest)
    return dijkstra_shortest_path(overcomplicated_graph, source, dests)


MIN_STRAIGHT_ULTRA = 4
MAX_STRAIGHT_ULTRA = 10


def find_minimum_heat_loss_ultra(city_map, start, end, initial_facing):
    overcomplicated_graph = city_map.to_graph(ultra=True)
    source = CityNode(position=start, facing=initial_facing, straight=0)
    dests = set()
    dest_straights = range(MIN_STRAIGHT_ULTRA, MAX_STRAIGHT_ULTRA + 1)
    for facing, straight in it.product(DIRECTIONS, dest_straights):
        dest = CityNode(position=end, facing=facing, straight=straight)
        dests.add(dest)
    return dijkstra_shortest_path(overcomplicated_graph, source, dests)


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        city_map = CityMap(f.read())
    lava_pool = Vector(r=0, c=0)
    parts_factory = Vector(r=city_map.n_rows - 1, c=city_map.n_cols - 1)
    minimum_heat_loss = find_minimum_heat_loss(
        city_map, lava_pool, parts_factory, initial_facing=EAST
    )
    print("part 1:", minimum_heat_loss)

    minimum_heat_loss_ultra = find_minimum_heat_loss_ultra(
        city_map, lava_pool, parts_factory, initial_facing=EAST
    )
    print("part 2:", minimum_heat_loss_ultra)


if __name__ == "__main__":
    main(sys.argv[1])
