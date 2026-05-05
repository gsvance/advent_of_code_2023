from collections.abc import Iterable
import sys
from typing import TypeVar


def parse_seeds(string: str) -> list[int]:
    _, *numbers = string.strip().split()
    return [int(n) for n in numbers]


class MyMap:

    def __init__(self) -> None:
        self.ranges: list[tuple[int, int, int]] = []

    def __repr__(self) -> str:
        return repr(self.__dict__)

    def add_range(self, dst_start: int, src_start: int, length: int) -> None:
        self.ranges.append((dst_start, src_start, length))

    def apply(self, num: int) -> int:
        for dst_start, src_start, length in self.ranges:
            num_i = num - src_start
            if 0 <= num_i < length:
                return dst_start + num_i
        return num


def parse_map(string: str) -> tuple[tuple[str, str], MyMap]:
    title, *lines = string.strip().split("\n")
    title_first, _ = title.split()
    src_string, _, dst_string = title_first.split("-")
    map_obj = MyMap()
    for line in lines:
        dst_start, src_start, length = line.strip().split()
        map_obj.add_range(int(dst_start), int(src_start), int(length))
    return (src_string, dst_string), map_obj


class MyRange:

    def __init__(self, start: int, length: int) -> None:
        assert length > 0
        self.start: int = start
        self.length: int = length

    def __repr__(self) -> str:
        return repr(self.__dict__)


def parse_seed_ranges(string: str) -> list[MyRange]:
    _, *numbers = string.strip().split()
    ranges: list[MyRange] = []
    for i in range(len(numbers) // 2):
        start, length = numbers[2 * i], numbers[2 * i + 1]
        ranges.append(MyRange(int(start), int(length)))
    return ranges


class MyRangeMap:

    def __init__(self) -> None:
        self.m: MyMap = MyMap()

    def __repr__(self) -> str:
        return repr(self.__dict__)

    def add_range(self, dst_start: int, src_start: int, length: int) -> None:
        self.m.add_range(dst_start, src_start, length)

    def apply(self, num_range: MyRange) -> MyRange | list[MyRange]:
        results: list[MyRange] = []
        k: int = 0
        while k < num_range.length:
            num: int = num_range.start + k
            found: bool = False
            for dst_start, src_start, length in self.m.ranges:
                num_i: int = num - src_start
                if 0 <= num_i < length:
                    new_length: int = min(length - num_i, num_range.length - k)
                    results.append(MyRange(dst_start + num_i, new_length))
                    k += new_length
                    found = True
                    break
            if not found:
                future_src_starts: list[int] = [
                    src_start for _, src_start, _ in self.m.ranges
                    if src_start > num
                ]
                if len(future_src_starts) > 0:
                    next_src_start: int = min(future_src_starts)
                    new_length: int = min(
                        next_src_start - num, num_range.length - k
                    )
                else:
                    new_length: int = num_range.length - k
                results.append(MyRange(num, new_length))
                k += new_length
        if len(results) > 1:
            return results
        return results[0]


def parse_range_map(string: str) -> tuple[tuple[str, str], MyRangeMap]:
    title, *lines = string.strip().split("\n")
    title_first, _ = title.split()
    src_string, _, dst_string = title_first.split("-")
    map_obj: MyRangeMap = MyRangeMap()
    for line in lines:
        dst_start, src_start, length = line.strip().split()
        map_obj.add_range(int(dst_start), int(src_start), int(length))
    return (src_string, dst_string), map_obj


T = TypeVar("T")


def flatten(nested_list: Iterable[T | list[T]]) -> list[T]:
    flattened: list[T] = []
    for element in nested_list:
        if isinstance(element, list):
            flattened.extend(element)
        else:
            flattened.append(element)
    return flattened


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        seed_string, *map_strings = f.read().split("\n\n")
    seeds = parse_seeds(seed_string)
    maps = dict(parse_map(map_string) for map_string in map_strings)
    soils = list(map(maps["seed", "soil"].apply, seeds))
    ferts = list(map(maps["soil", "fertilizer"].apply, soils))
    waters = list(map(maps["fertilizer", "water"].apply, ferts))
    lights = list(map(maps["water", "light"].apply, waters))
    temps = list(map(maps["light", "temperature"].apply, lights))
    humids = list(map(maps["temperature", "humidity"].apply, temps))
    locs = list(map(maps["humidity", "location"].apply, humids))
    print("part 1:", min(locs))

    del seeds, maps, soils, ferts, waters, lights, temps, humids, locs
    seeds = parse_seed_ranges(seed_string)
    maps = dict(parse_range_map(map_string) for map_string in map_strings)
    soils = flatten(map(maps["seed", "soil"].apply, seeds))
    ferts = flatten(map(maps["soil", "fertilizer"].apply, soils))
    waters = flatten(map(maps["fertilizer", "water"].apply, ferts))
    lights = flatten(map(maps["water", "light"].apply, waters))
    temps = flatten(map(maps["light", "temperature"].apply, lights))
    humids = flatten(map(maps["temperature", "humidity"].apply, temps))
    locs = flatten(map(maps["humidity", "location"].apply, humids))
    print("part 2:", min(loc.start for loc in locs))


if __name__ == "__main__":
    main(sys.argv[1])
