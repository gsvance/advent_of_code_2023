use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_03/input.txt";

fn read_engine_schematic(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug)]
struct Horizontal {
    chars: Vec<char>,
}

impl Horizontal {
    fn new(line: &str) -> Self {
        let chars: Vec<char> = line.chars().collect();
        if chars.len() == 0 {
            panic!("a schematic horizontal has zero length");
        }
        Self { chars }
    }

    fn len(&self) -> i32 {
        self.chars.len().try_into().unwrap()
    }

    fn get(&self, x: i32) -> Option<char> {
        if x < 0 || x >= self.len() {
            None
        } else {
            let x: usize = x.try_into().unwrap();
            Some(self.chars[x])
        }
    }
}

#[derive(Debug)]
struct Schematic {
    horizontals: Vec<Horizontal>,
}

impl Schematic {
    fn new(raw_schematic: &str) -> Self {
        let mut horizontals = Vec::new();
        for line in raw_schematic.lines() {
            let horizontal = Horizontal::new(line);
            horizontals.push(horizontal);
        }
        if horizontals.len() == 0 {
            panic!("the schematic has zero horizontals");
        }
        for horizontal in horizontals.iter() {
            if horizontal.len() != horizontals[0].len() {
                panic!("the schematic horizontals have inconsistent lengths");
            }
        }
        Self { horizontals }
    }

    fn horizontals(&self) -> i32 {
        self.horizontals.len().try_into().unwrap()
    }

    fn verticals(&self) -> i32 {
        self.horizontals[0].len().try_into().unwrap()
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Position {
    x: i32,
    y: i32,
}

impl Schematic {
    fn get(&self, pos: Position) -> Option<char> {
        if pos.y < 0 || pos.y >= self.horizontals() {
            None
        } else {
            let y: usize = pos.y.try_into().unwrap();
            self.horizontals[y].get(pos.x)
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum CharType {
    Digit,
    Symbol,
    Period,
}

impl CharType {
    fn new(c: char) -> Self {
        match c {
            '0' | '1' | '2' | '3' | '4' | '5' | '6' | '7' | '8' | '9' => Self::Digit,
            '*' | '#' | '+' | '$' | '%' | '=' | '-' | '/' | '@' | '&' => Self::Symbol,
            '.' => Self::Period,
            _ => panic!("unknown type of char: {c:?}"),
        }
    }
}

impl Schematic {
    fn get_char_type(&self, pos: Position) -> Option<CharType> {
        self.get(pos).map(CharType::new)
    }
}

impl Horizontal {
    fn get_slice(&self, x: i32, n: u32) -> Option<&[char]> {
        let n_i: i32 = n.try_into().unwrap();
        if x < 0 || x + n_i > self.len() {
            None
        } else {
            let x_0: usize = x.try_into().unwrap();
            let x_n: usize = (x + n_i).try_into().unwrap();
            Some(&self.chars[x_0..x_n])
        }
    }
}

impl Schematic {
    fn get_slice(&self, pos: Position, n: u32) -> Option<&[char]> {
        if pos.y < 0 || pos.y >= self.horizontals() {
            None
        } else {
            let y: usize = pos.y.try_into().unwrap();
            self.horizontals[y].get_slice(pos.x, n)
        }
    }
}

impl Position {
    fn left_by(&self, n: i32) -> Self {
        Self {
            x: self.x - n,
            y: self.y,
        }
    }

    fn right_by(&self, n: i32) -> Self {
        Self {
            x: self.x + n,
            y: self.y,
        }
    }

    fn line_return(&self) -> Self {
        Self {
            x: 0,
            y: self.y + 1,
        }
    }

    fn distance_to(&self, other: &Self) -> u32 {
        let x_diff = self.x.abs_diff(other.x);
        let y_diff = self.y.abs_diff(other.y);
        if x_diff >= y_diff {
            x_diff
        } else {
            y_diff
        }
    }

    fn is_adjacent_to(&self, other: &Self) -> bool {
        self.distance_to(&other) == 1
    }
}

#[derive(Debug, Clone)]
struct Component<'s> {
    schematic: &'s Schematic,
    pos: Position,
    len: u32,
}

impl<'s> Component<'s> {
    fn new(schematic: &'s Schematic, pos: Position) -> Option<Self> {
        match schematic.get_char_type(pos) {
            None => None,
            Some(CharType::Period) => None,
            Some(CharType::Symbol) => Some(Self {
                schematic,
                pos,
                len: 1,
            }),
            Some(CharType::Digit) => {
                let mut len = 1;
                let mut left = pos.left_by(1);
                while let Some(CharType::Digit) = schematic.get_char_type(left) {
                    len += 1;
                    left = left.left_by(1);
                }
                left = left.right_by(1);
                let mut right = pos.right_by(1);
                while let Some(CharType::Digit) = schematic.get_char_type(right) {
                    len += 1;
                    right = right.right_by(1);
                }
                Some(Self {
                    schematic,
                    pos: left,
                    len,
                })
            }
        }
    }

    fn is_symbol(&self) -> bool {
        self.schematic.get_char_type(self.pos) == Some(CharType::Symbol)
    }

    fn is_number(&self) -> bool {
        self.schematic.get_char_type(self.pos) == Some(CharType::Digit)
    }
}

impl PartialEq for Component<'_> {
    fn eq(&self, other: &Self) -> bool {
        let self_ptr = self.schematic as *const Schematic;
        let other_ptr = other.schematic as *const Schematic;
        self_ptr == other_ptr && self.pos == other.pos && self.len == other.len
    }
}

impl Eq for Component<'_> {}

struct ComponentIterator<'s> {
    schematic: &'s Schematic,
    next_pos: Option<Position>,
}

impl<'s> ComponentIterator<'s> {
    fn new(schematic: &'s Schematic) -> Self {
        Self {
            schematic,
            next_pos: Some(Position { x: 0, y: 0 }),
        }
    }

    fn advance(&mut self, n: u32) {
        self.next_pos = match self.next_pos {
            None => None,
            Some(pos) => {
                let n: i32 = n.try_into().unwrap();
                let mut next_pos = pos.right_by(n);
                if next_pos.x >= self.schematic.verticals() {
                    next_pos = next_pos.line_return();
                    if next_pos.y >= self.schematic.horizontals() {
                        None
                    } else {
                        Some(next_pos)
                    }
                } else {
                    Some(next_pos)
                }
            }
        };
    }
}

impl<'s> Iterator for ComponentIterator<'s> {
    type Item = Component<'s>;

    fn next(&mut self) -> Option<Self::Item> {
        let mut component;
        loop {
            match self.next_pos {
                Some(pos) => {
                    component = Component::new(self.schematic, pos);
                }
                None => return None,
            }
            if let Some(_) = component {
                break;
            }
            self.advance(1);
        }
        let component: Component = component.unwrap();
        self.advance(component.len);
        Some(component)
    }
}

impl Schematic {
    fn components(&self) -> ComponentIterator {
        ComponentIterator::new(&self)
    }
}

impl Component<'_> {
    fn positions(&self) -> impl Iterator<Item = Position> {
        let len: i32 = self.len.try_into().unwrap();
        let pos_copy = self.pos;
        (0..len).map(move |dx| pos_copy.right_by(dx))
    }

    fn is_adjacent_to(&self, other: &Self) -> bool {
        for self_pos in self.positions() {
            for other_pos in other.positions() {
                if self_pos.is_adjacent_to(&other_pos) {
                    return true;
                }
            }
        }
        return false;
    }

    fn adjacents(&self) -> impl Iterator<Item = Component> {
        let self_copy = self.clone();
        self.schematic.components().filter(move |component| {
            component != &self_copy && component.is_adjacent_to(&self_copy)
        })
    }

    fn as_slice(&self) -> &[char] {
        self.schematic.get_slice(self.pos, self.len).unwrap()
    }
}

struct Number<'s> {
    component: Component<'s>,
}

impl<'s> Number<'s> {
    fn new(component: Component<'s>) -> Option<Self> {
        if component.is_number() {
            Some(Self { component })
        } else {
            None
        }
    }

    fn is_part_number(&self) -> bool {
        for adjacent in self.component.adjacents() {
            if adjacent.is_symbol() {
                return true;
            }
        }
        return false;
    }

    fn parsed_value(&self) -> u32 {
        let string: String = self.component.as_slice().iter().collect();
        string.parse().unwrap()
    }
}

struct NumberIterator<'s> {
    component_iterator: ComponentIterator<'s>,
}

impl<'s> NumberIterator<'s> {
    fn new(component_iterator: ComponentIterator<'s>) -> Self {
        Self { component_iterator }
    }
}

impl<'s> Iterator for NumberIterator<'s> {
    type Item = Number<'s>;

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            let component = self.component_iterator.next();
            match component {
                None => return None,
                Some(component) => {
                    let number = Number::new(component);
                    if let Some(_) = number {
                        return number;
                    }
                }
            }
        }
    }
}

impl Schematic {
    fn numbers(&self) -> NumberIterator {
        NumberIterator::new(self.components())
    }
}

// Code for part 2

impl Component<'_> {
    fn is_asterisk(&self) -> bool {
        self.is_symbol() && self.schematic.get(self.pos) == Some('*')
    }
}

struct Asterisk<'s> {
    component: Component<'s>,
}

impl<'s> Asterisk<'s> {
    fn new(component: Component<'s>) -> Option<Self> {
        if component.is_asterisk() {
            Some(Self { component })
        } else {
            None
        }
    }

    fn is_gear(&self) -> bool {
        let mut number_count: u32 = 0;
        for adjacent in self.component.adjacents() {
            if adjacent.is_number() {
                number_count += 1;
            }
        }
        number_count == 2
    }
}

struct Gear<'s> {
    asterisk: Asterisk<'s>,
}

impl<'s> Gear<'s> {
    fn new(asterisk: Asterisk<'s>) -> Option<Self> {
        if asterisk.is_gear() {
            Some(Self { asterisk })
        } else {
            None
        }
    }

    fn ratio(&self) -> u64 {
        let mut ratio: u64 = 1;
        for adjacent in self.asterisk.component.adjacents() {
            if let Some(number) = Number::new(adjacent) {
                let value: u64 = number.parsed_value().try_into().unwrap();
                ratio *= value;
            }
        }
        ratio
    }
}

struct GearIterator<'s> {
    component_iterator: ComponentIterator<'s>,
}

impl<'s> GearIterator<'s> {
    fn new(component_iterator: ComponentIterator<'s>) -> Self {
        Self { component_iterator }
    }
}

impl<'s> Iterator for GearIterator<'s> {
    type Item = Gear<'s>;

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            let component = self.component_iterator.next();
            match component {
                None => return None,
                Some(component) => {
                    let asterisk = Asterisk::new(component);
                    if let Some(asterisk) = asterisk {
                        let gear = Gear::new(asterisk);
                        if let Some(_) = gear {
                            return gear;
                        }
                    }
                }
            }
        }
    }
}

impl Schematic {
    fn gears(&self) -> GearIterator {
        GearIterator::new(self.components())
    }
}

fn main() {
    let raw_engine_schematic = read_engine_schematic(INPUT_FILE_NAME);
    let engine_schematic = Schematic::new(&raw_engine_schematic);

    let part_numbers: Vec<_> = engine_schematic
        .numbers()
        .filter(|number| number.is_part_number())
        .map(|number| number.parsed_value())
        .collect();
    println!("{}", part_numbers.iter().sum::<u32>());

    let gear_ratios: Vec<_> = engine_schematic.gears().map(|gear| gear.ratio()).collect();
    println!("{}", gear_ratios.iter().sum::<u64>());
}
