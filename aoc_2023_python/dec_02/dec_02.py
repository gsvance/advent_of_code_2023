import sys


def parse_game(line):
    game = {}
    id_part, sets_part = line.split(": ")
    game["id"] = int(id_part.split()[1])
    game["sets"] = []
    for set_part in sets_part.split("; "):
        my_set = {"red": 0, "green": 0, "blue": 0}
        cubes = set_part.split(", ")
        for cube in cubes:
            num, color = cube.split()
            my_set[color] = int(num)
        game["sets"].append(my_set)
    return game


LIMITS = {'red': 12, 'green': 13, 'blue': 14}


def is_possible(game):
    for my_set in game["sets"]:
        for color, limit in LIMITS.items():
            if my_set[color] > limit:
                return False
    return True


def minimum_set(game):
    min_set = {"red": 0, "green": 0, "blue": 0}
    for my_set in game["sets"]:
        for color, num in my_set.items():
            min_set[color] = max(min_set[color], num)
    return min_set


def cube_power(my_set):
    return my_set["red"] * my_set["green"] * my_set["blue"]


def main(file_name):
    id_sum = 0
    with open(file_name, "r", encoding="ascii") as f:
        for line in f:
            game = parse_game(line)
            if is_possible(game):
                id_sum += game["id"]
    print("part 1:", id_sum)

    power_sum = 0
    with open(file_name, "r", encoding="ascii") as f:
        for line in f:
            game = parse_game(line)
            my_set = minimum_set(game)
            power_sum += cube_power(my_set)
    print("part 2:", power_sum)


if __name__ == "__main__":
    main(sys.argv[1])
