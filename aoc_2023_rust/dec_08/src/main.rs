use std::collections::HashMap;
use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_08/input.txt";

fn read_documents(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Instruction {
    Left,
    Right,
}

impl Instruction {
    fn parse(c: char) -> Self {
        match c {
            'L' => Self::Left,
            'R' => Self::Right,
            _ => panic!("invalid instruction char: {:?}", c),
        }
    }
}

const LABEL_LENGTH: usize = 3;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
struct Label {
    letters: [char; LABEL_LENGTH],
}

const START_LABEL: Label = Label {
    letters: ['A', 'A', 'A'],
};
const END_LABEL: Label = Label {
    letters: ['Z', 'Z', 'Z'],
};

impl Label {
    fn parse(s: &str) -> Self {
        assert_eq!(s.len(), LABEL_LENGTH);
        s.chars().for_each(|c| assert!(c.is_ascii_uppercase()));
        Self {
            letters: s.chars().collect::<Vec<char>>().try_into().unwrap(),
        }
    }
}

#[derive(Debug)]
struct Node {
    label: Label,
    left: Label,
    right: Label,
}

impl Node {
    fn parse(s: &str) -> Self {
        let (label, left_right) = s.split_once(" = ").unwrap();
        let label = Label::parse(label);
        let (left, right) = left_right
            .strip_prefix('(')
            .unwrap()
            .strip_suffix(')')
            .unwrap()
            .split_once(", ")
            .unwrap();
        let left = Label::parse(left);
        let right = Label::parse(right);
        Self { label, left, right }
    }

    fn look_up(&self, ins: Instruction) -> Label {
        match ins {
            Instruction::Left => self.left,
            Instruction::Right => self.right,
        }
    }
}

fn parse_instructions(line: &str) -> Vec<Instruction> {
    let instructions: Vec<_> = line.chars().map(Instruction::parse).collect();
    assert_ne!(instructions.len(), 0);
    instructions
}

fn parse_network(lines: &str) -> HashMap<Label, Node> {
    let network: HashMap<_, _> = lines
        .lines()
        .map(Node::parse)
        .map(|node| (node.label, node))
        .collect();
    assert_ne!(network.len(), 0);
    network
}

/*
// Code for part two

impl Label {
    fn is_starting_node(&self) -> bool {
        self.letters[LABEL_LENGTH - 1] == 'A'
    }

    fn is_ending_node(&self) -> bool {
        self.letters[LABEL_LENGTH - 1] == 'Z'
    }
}

#[derive(Debug)]
struct Stats {
    loop_start: usize,
    loop_period: usize,
    ending_indices: Vec<usize>,
}

impl Stats {
    fn new(start: Label, instructions: &Vec<Instruction>, network: &HashMap<Label, Node>) -> Self {
        let mut current_label = start;
        let mut num_steps: usize = 0;
        let mut index: usize = 0;
        let mut memory = HashMap::new();
        let mut ending_steps = Vec::new();
        memory.insert((index, current_label), num_steps);
        if current_label.is_ending_node() {
            ending_steps.push(num_steps);
        }
        loop {
            let ins = instructions[index];
            let node = &network[&current_label];
            current_label = node.look_up(ins);
            num_steps += 1;
            index = num_steps % instructions.len();
            if let Some(&step) = memory.get(&(index, current_label)) {
                return Self {
                    loop_start: step,
                    loop_period: num_steps - step,
                    ending_indices: ending_steps
                        .into_iter()
                        .filter(|&s| s >= step)
                        .map(|s| s % instructions.len())
                        .collect(),
                };
            }
            memory.insert((index, current_label), num_steps);
            if current_label.is_ending_node() {
                ending_steps.push(num_steps);
            }
        }
    }
}

fn num_unique<T: Eq>(array: &[T]) -> usize {
    let mut unique: Vec<&T> = Vec::new();
    for t in array {
        if !unique.contains(&t) {
            unique.push(t);
        }
    }
    unique.len()
}
*/

fn main() {
    let documents = read_documents(INPUT_FILE_NAME);
    let (instructions_line, network_lines) = documents.split_once("\n\n").unwrap();
    let instructions = parse_instructions(instructions_line);
    let network = parse_network(network_lines);

    let mut num_steps: usize = 0;
    let mut current_label = START_LABEL;
    while current_label != END_LABEL {
        let ins = instructions[num_steps % instructions.len()];
        let node = network.get(&current_label).unwrap();
        current_label = node.look_up(ins);
        num_steps += 1;
    }
    println!("{:?}", num_steps);

    /*
    let starting_labels: Vec<Label> = network
        .keys()
        .map(|label| *label)
        .filter(|label| label.is_starting_node())
        .collect();
    let stats: Vec<_> = starting_labels
        .iter()
        .map(|label| Stats::new(*label, &instructions, &network))
        .collect();
    let mut num_steps: Vec<_> = stats.iter().map(|s| s.loop_start + s.ending_indices[0]).collect();
    let mut index_i: Vec<_> = stats.iter().map(|s| 1 % s.ending_indices.len()).collect();
    println!("{:?}", starting_labels);
    println!("{:?}", stats);
    println!("{:?}", num_steps);
    println!("{:?}", index_i);
    while num_unique(&num_steps) > 1 {
        let b = (0..num_steps.len()).min_by_key(|&i| num_steps[i]).unwrap();
        let k = &mut index_i[b];
        let s = &stats[b];
        let ns = &mut num_steps[b];
        if *k == s.ending_indices.len() - 1 {
            *ns += s.loop_period - s.ending_indices[*k];
            *ns += s.ending_indices[0];
            *k = 0;
        } else {
            *ns += s.ending_indices[*k + 1] - s.ending_indices[*k];
            *k += 1;
        }
    }
    println!("{}", num_steps[0]);
    */
}
