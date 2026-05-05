from collections import deque
from enum import Enum
import math
from pathlib import Path
import sys
from typing import Any, Final, NamedTuple, TypeVar


class Frequency(Enum):
    LOW = 0
    HIGH = 1


class Powered(Enum):
    OFF = 0
    ON = 1


class Pulse(NamedTuple):
    frequency: Frequency
    source: str
    destination: str


BUTTON: Final[str] = "button"
BROADCASTER: Final[str] = "broadcaster"
FINAL_MACHINE: Final[str] = "rx"


FLIP_FLOP: Final[str] = "%"
CONJUNCTION: Final[str] = "&"


class Module:

    def __init__(self, name: str) -> None:
        self.name: str = name
        self.destinations: list[str] = []

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}{self.__dict__!r}"

    def add_destination(self, module_name: str) -> None:
        self.destinations.append(module_name)

    def add_input(self, _module_name: str) -> None:
        pass

    def process_pulse(self, _pulse: Pulse) -> list[Pulse]:
        return []

    def send_pulses(self, frequency: Frequency) -> list[Pulse]:
        pulses: list[Pulse] = []
        for destination in self.destinations:
            pulses.append(Pulse(
                frequency=frequency, source=self.name, destination=destination
            ))
        return pulses


class Broadcaster(Module):

    def __init__(self, name: str) -> None:
        super().__init__(name)
        assert self.name == BROADCASTER

    def process_pulse(self, pulse: Pulse) -> list[Pulse]:
        return self.send_pulses(pulse.frequency)


class FlipFlop(Module):

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.power: Powered = Powered.OFF

    def process_pulse(self, pulse: Pulse) -> list[Pulse]:
        if pulse.frequency == Frequency.HIGH:
            return []
        if self.power == Powered.OFF:
            self.power = Powered.ON
            return self.send_pulses(Frequency.HIGH)
        self.power = Powered.OFF
        return self.send_pulses(Frequency.LOW)


class Conjunction(Module):

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.inputs: dict[str, Frequency] = {}

    def add_input(self, module_name: str) -> None:
        self.inputs[module_name] = Frequency.LOW

    def process_pulse(self, pulse: Pulse) -> list[Pulse]:
        self.inputs[pulse.source] = pulse.frequency
        if all(
            frequency == Frequency.HIGH for frequency in self.inputs.values()
        ):
            return self.send_pulses(Frequency.LOW)
        return self.send_pulses(Frequency.HIGH)


class ModuleConfiguration:

    def __init__(self, string: str) -> None:
        module_dicts = self._parse_input(string)
        self._finish_setup(module_dicts)

    def _parse_input(self, string: str) -> list[dict[str, Any]]:
        module_dicts: list[dict[str, Any]] = []
        for line in string.strip().split("\n"):
            name_part, destinations_part = line.strip().split(" -> ")
            name_part = name_part.strip()
            if name_part[0] in (FLIP_FLOP, CONJUNCTION):
                symbol, name = name_part[0], name_part[1:]
            else:
                symbol, name = None, name_part
            destinations = destinations_part.strip().split(", ")
            module_dicts.append({
                "symbol": symbol, "name": name, "destinations": destinations
            })
        return module_dicts

    def _finish_setup(self, module_dicts: list[dict[str, Any]]) -> None:
        self.modules: dict[str, Module] = {}
        for module_dict in module_dicts:
            name = module_dict["name"]
            assert isinstance(name, str)
            symbol = module_dict["symbol"]
            assert isinstance(symbol, (str, type(None)))
            if symbol == FLIP_FLOP:
                self.modules[name] = FlipFlop(name)
            elif symbol == CONJUNCTION:
                self.modules[name] = Conjunction(name)
            elif name == BROADCASTER:
                self.modules[name] = Broadcaster(name)
            else:
                assert False, repr(module_dict)
            for destination in module_dict["destinations"]:
                assert isinstance(destination, str)
                if destination not in self.modules:
                    self.modules[destination] = Module(destination)
        for module_dict in module_dicts:
            name = module_dict["name"]
            assert isinstance(name, str)
            for destination in module_dict["destinations"]:
                assert isinstance(destination, str)
                self.modules[name].add_destination(destination)
                self.modules[destination].add_input(name)
        self.n_low, self.n_high = 0, 0
        self.n_low_final = 0

    def push_button(self) -> None:
        pulse_queue: deque[Pulse] = deque()
        pulse_queue.append(Pulse(
            frequency=Frequency.LOW, source=BUTTON, destination=BROADCASTER
        ))
        while pulse_queue:
            pulse = pulse_queue.popleft()
            if pulse.frequency == Frequency.LOW:
                self.n_low += 1
                self.n_low_final += int(pulse.destination == FINAL_MACHINE)
            else:  # pulse.frequency == Frequency.HIGH
                self.n_high += 1
            sent_pulses = self.modules[pulse.destination].process_pulse(pulse)
            pulse_queue.extend(sent_pulses)


T = TypeVar("T")


def has_period(data: list[T], period: int) -> bool:
    assert 0 < period < len(data)
    for i in range(period):
        j = i + period
        while j < len(data):
            if data[j] != data[i]:
                return False
            j += period
    return True


def detect_period(data: list[T]) -> int:
    for period in range(1, len(data) // 2):
        if has_period(data, period):
            return period
    raise RuntimeError('too little data to detect period')


def main(file_name: str) -> None:
    with open(file_name, "r", encoding="ascii") as f:
        module_config = ModuleConfiguration(f.read())
    button_pushes = 1_000
    for _ in range(button_pushes):
        module_config.push_button()
    print("part 1:", module_config.n_low * module_config.n_high)

    if Path(file_name).stem == "input":
        with open(file_name, "r", encoding="ascii") as f:
            module_config = ModuleConfiguration(f.read())
        assert FINAL_MACHINE in module_config.modules
        flip_flop_samples: dict[str, list[Powered]] = {}
        for module_name, module in module_config.modules.items():
            if isinstance(module, FlipFlop):
                flip_flop_samples[module_name] = [module.power]
        num_sample_button_pushes = 10_000
        for _ in range(num_sample_button_pushes):
            module_config.push_button()
            for flip_flop_name, flip_flop_list in flip_flop_samples.items():
                flip_flop_module = module_config.modules[flip_flop_name]
                assert isinstance(flip_flop_module, FlipFlop)
                flip_flop_list.append(flip_flop_module.power)
        flip_flop_periods = {
            detect_period(flip_flop_list)
            for flip_flop_list in flip_flop_samples.values()
        }
        overall_period = math.lcm(*flip_flop_periods)
        print("part 2:", overall_period)
    else:
        print("part 2:", "---")


if __name__ == "__main__":
    main(sys.argv[1])
