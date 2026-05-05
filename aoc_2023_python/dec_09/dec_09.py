import sys


def parse_history(line):
    return [int(x) for x in line.strip().split()]


def extend_by_one(history):
    n = len(history)
    diffs = [history[i + 1] - history[i] for i in range(n - 1)]
    if all(d == 0 for d in diffs):
        diffs.append(0)
    else:
        extend_by_one(diffs)
    history.append(history[-1] + diffs[-1])


def extend_back_one(history):
    n = len(history)
    diffs = [history[i + 1] - history[i] for i in range(n - 1)]
    if all(d == 0 for d in diffs):
        diffs.insert(0, 0)
    else:
        extend_back_one(diffs)
    history.insert(0, history[0] - diffs[0])


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        histories = [parse_history(line) for line in f]
    for history in histories:
        extend_by_one(history)
    next_values_sum = sum(history[-1] for history in histories)
    print("part 1:", next_values_sum)

    for history in histories:
        history.pop()
        extend_back_one(history)
    previous_values_sum = sum(history[0] for history in histories)
    print("part 2:", previous_values_sum)


if __name__ == "__main__":
    main(sys.argv[1])
