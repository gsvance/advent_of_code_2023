from pathlib import Path
import sys


def hash_algorithm(string):
    current_value = 0
    for character in string:
        if character == "\n":
            continue
        ascii_code = ord(character)
        current_value += ascii_code
        current_value *= 17
        current_value %= 256
    return current_value


class LensBoxes:

    def __init__(self):
        self.boxes = []
        for _i_box in range(256):
            self.boxes.append([])

    def remove(self, label):
        i_box = hash_algorithm(label)
        box = self.boxes[i_box]
        num_slots_filled = len(box)
        for i_slot in range(num_slots_filled):
            lens_label, _lens_focal_length = box[i_slot]
            if lens_label == label:
                del box[i_slot]
                return

    def insert(self, label, focal_length):
        i_box = hash_algorithm(label)
        box = self.boxes[i_box]
        num_slots_filled = len(box)
        for i_slot in range(num_slots_filled):
            lens_label, _lens_focal_length = box[i_slot]
            if lens_label == label:
                box[i_slot] = (label, focal_length)
                return
        box.append((label, focal_length))

    def compute_total_focusing_power(self):
        total = 0
        for i_box, box in enumerate(self.boxes):
            for i_slot, slot in enumerate(box):
                _lens_label, lens_focal_length = slot
                total += (i_box + 1) * (i_slot + 1) * lens_focal_length
        return total


def parse_step(string):
    i = 0
    while string[i].isalpha():
        i += 1
    label = string[:i]
    operation = string[i]
    try:
        focal_length = int(string[i + 1])
    except IndexError:
        focal_length = None
    return label, operation, focal_length


def main(file_name):
    with open(file_name, "r", encoding="ascii") as f:
        initialization_sequence = f.read().strip().split(",")
    sum_of_hashed_steps = sum(
        hash_algorithm(step) for step in initialization_sequence
    )
    print("part 1:", sum_of_hashed_steps)

    if Path(file_name).stem != "example_1":
        boxes = LensBoxes()
        for step in initialization_sequence:
            label, operation, focal_length = parse_step(step)
            if operation == "-":
                boxes.remove(label)
            elif operation == "=":
                boxes.insert(label, focal_length)
            else:
                assert False, repr(operation)
        total_focusing_power = boxes.compute_total_focusing_power()
        print("part 2:", total_focusing_power)
    else:
        print("part 2:", "---")


if __name__ == "__main__":
    main(sys.argv[1])
