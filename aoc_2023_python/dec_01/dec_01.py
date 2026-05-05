from pathlib import Path
import sys


def calibration_value(line):
    first = next(filter(str.isdigit, line))
    last = next(filter(str.isdigit, reversed(line)))
    return int(f"{first}{last}")


DIGITS = "one, two, three, four, five, six, seven, eight, nine".split(", ")


def get_digit(i, line):
    if line[i].isdigit():
        return int(line[i])
    for d, digit in enumerate(DIGITS):
        if line.find(digit, i) == i:
            return d + 1
    return None


def real_calibration_value(line):
    i = 0
    while True:
        first = get_digit(i, line)
        if first is not None:
            break
        i += 1
    j = len(line) - 1
    while True:
        last = get_digit(j, line)
        if last is not None:
            break
        j -= 1
    return int(f"{first}{last}")


def main(file_name):
    if Path(file_name).stem != "example_2":
        total = 0
        with open(file_name, "r", encoding="ascii") as f:
            for line in f:
                total += calibration_value(line.strip())
        print("part 1:", total)
    else:
        print("part 1:", "---")

    real_total = 0
    with open(file_name, "r", encoding="ascii") as f:
        for line in f:
            real_total += real_calibration_value(line.strip())
    print("part 2:", real_total)


if __name__ == "__main__":
    main(sys.argv[1])
