from collections import namedtuple
import operator
import sys


ACCEPTED = "A"
REJECTED = "R"
START = "in"


OPS = {"<": operator.lt, ">": operator.gt}


Condition = namedtuple("Condition", "key op value")
Rule = namedtuple("Rule", "condition action")


def parse_rule(string):
    if ":" not in string:
        return Rule(condition=None, action=string)
    condition_string, action = string.split(":")
    i = 0
    while condition_string[i] not in OPS:
        i += 1
    key = condition_string[:i]
    op = OPS[condition_string[i]]
    value = int(condition_string[i+1:])
    return Rule(
        condition=Condition(key=key, op=op, value=value), action=action
    )


def parse_workflow(string):
    name, rules_string = string.strip().rstrip("}").split("{")
    rules = list(map(parse_rule, rules_string.split(",")))
    return name, rules


CATEGORIES = set("xmas")


def parse_part(string):
    stripped_string = string.strip().lstrip("{").rstrip("}")
    part = {}
    for key_value_pair in stripped_string.split(","):
        key, value = key_value_pair.split("=")
        part[key] = int(value)
    assert set(part.keys()) == CATEGORIES
    return part


def apply_rules(part, rules):
    for rule in rules:
        if rule.condition is None:
            part["status"] = rule.action
            return
        key = rule.condition.key
        op = rule.condition.op
        value = rule.condition.value
        if op(part[key], value):
            part["status"] = rule.action
            return
    assert False, "ran out of rules?"


def sort_part(part, workflows):
    part["status"] = START
    while part["status"] not in (ACCEPTED, REJECTED):
        rules = workflows[part["status"]]
        apply_rules(part, rules)


def add_ratings(part):
    return sum(part[key] for key in CATEGORIES)


RATING_MIN = 1
RATING_MAX = 4000


Span = namedtuple("Span", "lo hi")


def size(span):
    assert span.hi >= span.lo
    return span.hi - span.lo + 1


def full_part_space():
    part_space = {}
    for key in CATEGORIES:
        part_space[key] = Span(lo=RATING_MIN, hi=RATING_MAX)
    part_space["status"] = START
    return part_space


def cardinality(part_space):
    card = 1
    for key in CATEGORIES:
        card *= size(part_space[key])
    return card


NULL_SPAN = Span(lo=0, hi=0)


def space_split(part_space, condition):
    span = part_space[condition.key]
    assert span.lo <= span.hi
    if_true = part_space.copy()
    if_false = part_space.copy()
    if condition.op is operator.lt:
        if condition.value > span.hi:
            if_false[condition.key] = NULL_SPAN
        elif condition.value <= span.lo:
            if_true[condition.key] = NULL_SPAN
        else:
            if_true[condition.key] = Span(lo=span.lo, hi=condition.value - 1)
            if_false[condition.key] = Span(lo=condition.value, hi=span.hi)
    elif condition.op is operator.gt:
        if condition.value < span.lo:
            if_false[condition.key] = NULL_SPAN
        elif condition.value >= span.hi:
            if_true[condition.key] = NULL_SPAN
        else:
            if_true[condition.key] = Span(lo=condition.value + 1, hi=span.hi)
            if_false[condition.key] = Span(lo=span.lo, hi=condition.value)
    else:
        assert False
    return if_true, if_false


def apply_workflows(part_space, workflows):
    new_part_spaces = []
    for rule in workflows[part_space["status"]]:
        if rule.condition is None:
            part_space["status"] = rule.action
            new_part_spaces.append(part_space)
        else:
            if_true, if_false = space_split(part_space, rule.condition)
            if_true["status"] = rule.action
            new_part_spaces.append(if_true)
            part_space = if_false
    return new_part_spaces


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        workflows_section, parts_section = f.read().strip().split("\n\n")
    workflows = dict(map(parse_workflow, workflows_section.split("\n")))
    parts = list(map(parse_part, parts_section.split("\n")))
    accepted_part_ratings_sum = 0
    for part in parts:
        sort_part(part, workflows)
        if part["status"] == ACCEPTED:
            accepted_part_ratings_sum += add_ratings(part)
    print("part 1:", accepted_part_ratings_sum)

    del parts
    distinct_combinations = 0
    part_spaces = [full_part_space()]
    while part_spaces:
        new_part_spaces = []
        for part_space in part_spaces:
            if part_space["status"] == ACCEPTED:
                distinct_combinations += cardinality(part_space)
            elif (
                part_space["status"] != REJECTED
                and cardinality(part_space) > 0
            ):
                new_part_spaces.extend(apply_workflows(part_space, workflows))
        part_spaces = new_part_spaces
    print("part 2:", distinct_combinations)


if __name__ == "__main__":
    main(sys.argv[1])
