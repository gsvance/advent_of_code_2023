import sys


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        times_line, distances_line = f.read().strip().split("\n")
    times = [int(t) for t in times_line.split()[1:]]
    distances = [int(d) for d in distances_line.split()[1:]]
    ways_product = 1
    for time, distance in zip(times, distances):
        ways = 0
        for button in range(time + 1):
            speed = button
            my_distance = speed * (time - button)
            if my_distance > distance:
                ways += 1
        ways_product *= ways
    print("part 1:", ways_product)

    long_time = int("".join(times_line.split()[1:]))
    long_distance = int("".join(distances_line.split()[1:]))
    long_ways = 0
    for long_button in range(long_time + 1):
        long_speed = long_button
        my_long_distance = long_speed * (long_time - long_button)
        if my_long_distance > long_distance:
            long_ways += 1
    print("part 2:", long_ways)


if __name__ == "__main__":
    main(sys.argv[1])
