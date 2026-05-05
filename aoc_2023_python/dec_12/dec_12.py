import sys


OPERATIONAL_SPRING = "."
DAMAGED_SPRING = "#"
UNKNOWN_SPRING = "?"


def parse_record(line):
    conditions, groups = line.strip().split()
    record = {
        "conditions": list(conditions),
        "groups": list(map(int, groups.split(","))),
    }
    return record


def count_arrangements(record):
    conditions, groups = record["conditions"], record["groups"]
    return count_arrangements_recursive(conditions, groups)


memo = {}


def count_arrangements_recursive(conditions, groups, inside_group=False):
    c_g_ig = (tuple(conditions), tuple(groups), inside_group)
    try:
        return memo[c_g_ig]
    except KeyError:
        pass

    if conditions == []:
        return int(
            (groups == [] and not inside_group)
            or (groups == [0] and inside_group)
        )

    count = 0
    con = conditions.pop()

    if con == OPERATIONAL_SPRING and inside_group:
        grp = groups.pop()
        if grp == 0:
            count += count_arrangements_recursive(
                conditions, groups, inside_group=False
            )
        groups.append(grp)

    elif con == OPERATIONAL_SPRING and not inside_group:
        count += count_arrangements_recursive(
            conditions, groups, inside_group=False
        )

    elif con == DAMAGED_SPRING and inside_group:
        groups[-1] -= 1
        if groups[-1] >= 0:
            count += count_arrangements_recursive(
                conditions, groups, inside_group=True
            )
        groups[-1] += 1

    elif con == DAMAGED_SPRING and not inside_group:
        if groups != []:
            groups[-1] -= 1
            count += count_arrangements_recursive(
                conditions, groups, inside_group=True
            )
            groups[-1] += 1

    elif con == UNKNOWN_SPRING:
        conditions.append(DAMAGED_SPRING)
        count += count_arrangements_recursive(
            conditions, groups, inside_group=inside_group
        )
        conditions[-1] = OPERATIONAL_SPRING
        count += count_arrangements_recursive(
            conditions, groups, inside_group=inside_group
        )
        conditions.pop()

    else:
        assert False, repr(con)

    conditions.append(con)
    memo[c_g_ig] = count
    return count


UNFOLDING_FACTOR = 5


def unfold(record):
    unfolded_conditions, unfolded_groups = [], []
    for u in range(UNFOLDING_FACTOR):
        if u > 0:
            unfolded_conditions.append(UNKNOWN_SPRING)
        unfolded_conditions.extend(record["conditions"])
        unfolded_groups.extend(record["groups"])
    unfolded_record = {
        "conditions": unfolded_conditions, "groups": unfolded_groups
    }
    return unfolded_record


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        records = [parse_record(line) for line in f]
    arrangements_sum = 0
    for record in records:
        arrangements_sum += count_arrangements(record)
    print("part 1:", arrangements_sum)

    unfolded_arrangements_sum = 0
    for record in records:
        unfolded_arrangements_sum += count_arrangements(unfold(record))
    print("part 2:", unfolded_arrangements_sum)


if __name__ == "__main__":
    main(sys.argv[1])
